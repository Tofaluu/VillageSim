#pragma once

#include "CoreMinimal.h"
#include "Interfaces/IHttpRequest.h"

/** One chat turn. Role is "user" or "assistant" (the system prompt travels separately). */
struct FVillageChatMessage
{
	FString Role;
	FString Content;
};

struct FVillageLLMRequest
{
	FString SystemPrompt;
	TArray<FVillageChatMessage> Messages;
	/** JSON-schema text (schemas/npc_action_schema.json) the reply must conform to. */
	FString SchemaJson;
	float Temperature = 0.7f;
	int32 MaxTokens = 220;
	/** Context window to allocate. Ollama's own default is small and silently truncates long prompts; ~2k tokens are used per NPC call. */
	int32 NumCtx = 4096;
	/** Queue priority (UVillageDialogueSubsystem::Submit): 0 = a player is waiting, 1 = background (gossip, idle chatter). */
	int32 Priority = 0;
	/** Groups requests so they can be cancelled together, e.g. the NPC's entity id. */
	FString Tag;
	/** Give up after this long (background work is short-lived so a stalled call cannot hold up the queue: spec Q2). */
	float TimeoutSeconds = 90.0f;
};

/** Always invoked on the game thread. Content is the raw JSON text the model produced. */
using FVillageLLMCallback = TFunction<void(bool bOk, const FString& Content, const FString& Error)>;

/** A swappable LLM provider. Backends hold no UObject pointers; callbacks may outlive the caller, so capture weak pointers. */
class VILLAGESIMHD2D_API IVillageLLMBackend
{
public:
	virtual ~IVillageLLMBackend() = default;
	virtual void Request(const FVillageLLMRequest& Req, FVillageLLMCallback Callback) = 0;
	virtual FString GetName() const = 0;
	/** Optional: load the model ahead of the first real request. */
	virtual void Warmup() {}
	/** Abort the request in flight (its callback then reports failure). Ollama stops generating when the connection closes. */
	virtual void CancelActive() {}
};

/**
 * Local Ollama. Uses the native /api/chat endpoint because its `format` field takes the JSON schema directly and
 * constrains decoding to it (small models otherwise drift off-schema). The reply is received whole, then the dialogue
 * text is typewritten by the UI.
 */
class VILLAGESIMHD2D_API FOllamaBackend : public IVillageLLMBackend
{
public:
	FOllamaBackend(const FString& InBaseUrl, const FString& InModel) : BaseUrl(InBaseUrl), Model(InModel) {}
	virtual void Request(const FVillageLLMRequest& Req, FVillageLLMCallback Callback) override;
	virtual FString GetName() const override { return FString::Printf(TEXT("ollama:%s"), *Model); }
	virtual void Warmup() override;
	virtual void CancelActive() override;

private:
	TWeakPtr<IHttpRequest, ESPMode::ThreadSafe> Active;
	FString BaseUrl;
	FString Model;
};

/** Cloud fallback / quality reference. The API key comes from the GEMINI_API_KEY environment variable and is never logged. */
class VILLAGESIMHD2D_API FGeminiBackend : public IVillageLLMBackend
{
public:
	FGeminiBackend(const FString& InApiKey, const FString& InModel) : ApiKey(InApiKey), Model(InModel) {}
	virtual void Request(const FVillageLLMRequest& Req, FVillageLLMCallback Callback) override;
	virtual FString GetName() const override { return FString::Printf(TEXT("gemini:%s"), *Model); }

private:
	FString ApiKey;
	FString Model;
};
