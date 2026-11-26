#include "VillageLLMBackend.h"

#include "Dom/JsonObject.h"
#include "HttpModule.h"
#include "Interfaces/IHttpRequest.h"
#include "Interfaces/IHttpResponse.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

namespace
{
	FString Serialize(const TSharedRef<FJsonObject>& Obj)
	{
		FString Out;
		const TSharedRef<TJsonWriter<>> Writer = TJsonWriterFactory<>::Create(&Out);
		FJsonSerializer::Serialize(Obj, Writer);
		return Out;
	}

	FString SerializeCondensed(const TSharedRef<FJsonObject>& Obj)
	{
		FString Out;
		const TSharedRef<TJsonWriter<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>> Writer =
			TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Out);
		FJsonSerializer::Serialize(Obj, Writer);
		return Out;
	}

	FString SystemWithSchema(const FVillageLLMRequest& Req, const TSharedPtr<FJsonObject>& Schema)
	{
		if (Schema.IsValid())
		{
			// Grammar-constrained decoding forces JSON tokens before the model reads any field instruction;
			// without the schema in the prompt, hybrid thinking models with think=false echo the user line into the reply field.
			return Req.SystemPrompt + TEXT("\nReply with JSON matching this JSON schema:\n") + SerializeCondensed(Schema.ToSharedRef());
		}
		if (!Req.SchemaJson.IsEmpty())
		{
			return Req.SystemPrompt + TEXT("\nReply with JSON matching this JSON schema:\n") + Req.SchemaJson;
		}
		return Req.SystemPrompt;
	}

	TSharedPtr<FJsonObject> Parse(const FString& Text)
	{
		TSharedPtr<FJsonObject> Obj;
		const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
		FJsonSerializer::Deserialize(Reader, Obj);
		return Obj;
	}

	/** Sends the request; Extract pulls the model text out of the provider's JSON reply. */
	void Send(const TSharedRef<IHttpRequest, ESPMode::ThreadSafe>& Http, const FString& Body, FVillageLLMCallback Callback,
		TFunction<FString(const TSharedPtr<FJsonObject>&)> Extract, float TimeoutSeconds = 90.0f)
	{
		Http->SetVerb(TEXT("POST"));
		Http->SetHeader(TEXT("Content-Type"), TEXT("application/json"));
		Http->SetContentAsString(Body);
		Http->SetTimeout(TimeoutSeconds);
		Http->OnProcessRequestComplete().BindLambda(
			[Callback, Extract](FHttpRequestPtr, FHttpResponsePtr Resp, bool bConnected)
			{
				if (!bConnected || !Resp.IsValid())
				{
					Callback(false, FString(), TEXT("could not reach the LLM server (is Ollama running?)"));
					return;
				}
				if (Resp->GetResponseCode() != 200)
				{
					Callback(false, FString(), FString::Printf(TEXT("HTTP %d"), Resp->GetResponseCode()));
					return;
				}
				const FString Text = Extract(Parse(Resp->GetContentAsString()));
				if (Text.IsEmpty())
				{
					Callback(false, FString(), TEXT("empty or unrecognised reply"));
					return;
				}
				Callback(true, Text, FString());
			});
		Http->ProcessRequest();
	}

	TSharedRef<FJsonObject> TextMessage(const FString& Role, const FString& Content)
	{
		TSharedRef<FJsonObject> M = MakeShared<FJsonObject>();
		M->SetStringField(TEXT("role"), Role);
		M->SetStringField(TEXT("content"), Content);
		return M;
	}
}

void FOllamaBackend::Request(const FVillageLLMRequest& Req, FVillageLLMCallback Callback)
{
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("model"), Model);
	Root->SetBoolField(TEXT("stream"), false);
	Root->SetBoolField(TEXT("think"), false); // X2: spend the interactive token budget on the answer, not hidden reasoning
	Root->SetStringField(TEXT("keep_alive"), TEXT("30m"));

	const TSharedPtr<FJsonObject> Schema = Parse(Req.SchemaJson);
	TArray<TSharedPtr<FJsonValue>> Msgs;
	Msgs.Add(MakeShared<FJsonValueObject>(TextMessage(TEXT("system"), SystemWithSchema(Req, Schema))));
	for (const FVillageChatMessage& M : Req.Messages)
	{
		Msgs.Add(MakeShared<FJsonValueObject>(TextMessage(M.Role, M.Content)));
	}
	Root->SetArrayField(TEXT("messages"), Msgs);

	if (Schema.IsValid())
	{
		Root->SetObjectField(TEXT("format"), Schema); // grammar-constrained decoding
	}
	TSharedRef<FJsonObject> Opts = MakeShared<FJsonObject>();
	Opts->SetNumberField(TEXT("temperature"), Req.Temperature);
	Opts->SetNumberField(TEXT("num_predict"), Req.MaxTokens);
	Opts->SetNumberField(TEXT("num_ctx"), Req.NumCtx);
	Root->SetObjectField(TEXT("options"), Opts);

	TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Http = FHttpModule::Get().CreateRequest();
	Http->SetURL(BaseUrl / TEXT("api/chat"));
	Active = Http;
	const FString Tag = Req.Tag;
	Send(Http, Serialize(Root), MoveTemp(Callback), [Tag](const TSharedPtr<FJsonObject>& R) -> FString
	{
		const TSharedPtr<FJsonObject>* Message = nullptr;
		FString Text;
		if (R.IsValid())
		{
			// spec RS3a: where each call's time goes (Ollama reports nanoseconds): loading the model, reading the prompt, writing
			auto Ms = [&R](const TCHAR* F) { double V = 0.0; R->TryGetNumberField(F, V); return static_cast<int64>(V / 1.0e6); };
			auto Num = [&R](const TCHAR* F) { int64 V = 0; R->TryGetNumberField(F, V); return V; };
			UE_LOG(LogTemp, Log, TEXT("[llm] tag=%s load=%lld ms prompt=%lld tok %lld ms gen=%lld tok %lld ms"), *Tag, Ms(TEXT("load_duration")),
				Num(TEXT("prompt_eval_count")), Ms(TEXT("prompt_eval_duration")), Num(TEXT("eval_count")), Ms(TEXT("eval_duration")));
		}
		if (R.IsValid() && R->TryGetObjectField(TEXT("message"), Message))
		{
			(*Message)->TryGetStringField(TEXT("content"), Text);
		}
		return Text;
	}, Req.TimeoutSeconds);
}

void FOllamaBackend::CancelActive()
{
	if (const TSharedPtr<IHttpRequest, ESPMode::ThreadSafe> Http = Active.Pin())
	{
		Http->CancelRequest(); // closes the connection: Ollama stops generating; the callback reports a failure
	}
}

void FOllamaBackend::Warmup()
{
	// An /api/generate call with no prompt just loads the model into VRAM and keeps it there.
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("model"), Model);
	Root->SetStringField(TEXT("keep_alive"), TEXT("30m"));
	// spec RS3a: loaded with the context size every request uses; any other size makes Ollama reload the model on the next call
	TSharedRef<FJsonObject> Opts = MakeShared<FJsonObject>();
	Opts->SetNumberField(TEXT("num_ctx"), FVillageLLMRequest().NumCtx);
	Root->SetObjectField(TEXT("options"), Opts);
	TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Http = FHttpModule::Get().CreateRequest();
	Http->SetURL(BaseUrl / TEXT("api/generate"));
	Send(Http, Serialize(Root), [](bool, const FString&, const FString&) {}, [](const TSharedPtr<FJsonObject>&) { return FString(TEXT("ok")); });
}

void FGeminiBackend::Request(const FVillageLLMRequest& Req, FVillageLLMCallback Callback)
{
	if (ApiKey.IsEmpty())
	{
		Callback(false, FString(), TEXT("GEMINI_API_KEY is not set"));
		return;
	}
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();

	// Gemini's response schema is a restricted OpenAPI subset, so the full schema goes in the prompt and JSON mode is forced.
	TSharedRef<FJsonObject> SysPart = MakeShared<FJsonObject>();
	SysPart->SetStringField(TEXT("text"), SystemWithSchema(Req, Parse(Req.SchemaJson)));
	TSharedRef<FJsonObject> Sys = MakeShared<FJsonObject>();
	Sys->SetArrayField(TEXT("parts"), {MakeShared<FJsonValueObject>(SysPart)});
	Root->SetObjectField(TEXT("systemInstruction"), Sys);

	TArray<TSharedPtr<FJsonValue>> Contents;
	for (const FVillageChatMessage& M : Req.Messages)
	{
		TSharedRef<FJsonObject> Part = MakeShared<FJsonObject>();
		Part->SetStringField(TEXT("text"), M.Content);
		TSharedRef<FJsonObject> C = MakeShared<FJsonObject>();
		C->SetStringField(TEXT("role"), M.Role == TEXT("assistant") ? TEXT("model") : TEXT("user"));
		C->SetArrayField(TEXT("parts"), {MakeShared<FJsonValueObject>(Part)});
		Contents.Add(MakeShared<FJsonValueObject>(C));
	}
	Root->SetArrayField(TEXT("contents"), Contents);

	TSharedRef<FJsonObject> Gen = MakeShared<FJsonObject>();
	Gen->SetStringField(TEXT("responseMimeType"), TEXT("application/json"));
	Gen->SetNumberField(TEXT("temperature"), Req.Temperature);
	Gen->SetNumberField(TEXT("maxOutputTokens"), Req.MaxTokens * 4);
	Root->SetObjectField(TEXT("generationConfig"), Gen);

	TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Http = FHttpModule::Get().CreateRequest();
	Http->SetURL(FString::Printf(TEXT("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"), *Model));
	Http->SetHeader(TEXT("x-goog-api-key"), ApiKey); // header, not URL, so it never lands in logs
	Send(Http, Serialize(Root), MoveTemp(Callback), [](const TSharedPtr<FJsonObject>& R) -> FString
	{
		const TArray<TSharedPtr<FJsonValue>>* Cands = nullptr;
		if (!R.IsValid() || !R->TryGetArrayField(TEXT("candidates"), Cands) || Cands->Num() == 0)
		{
			return FString();
		}
		const TSharedPtr<FJsonObject>* Content = nullptr;
		const TArray<TSharedPtr<FJsonValue>>* Parts = nullptr;
		FString Text;
		if ((*Cands)[0]->AsObject()->TryGetObjectField(TEXT("content"), Content) && (*Content)->TryGetArrayField(TEXT("parts"), Parts) && Parts->Num() > 0)
		{
			(*Parts)[0]->AsObject()->TryGetStringField(TEXT("text"), Text);
		}
		return Text;
	});
}
