// The dialogue bridge (2026-12-03): with VILLAGE_DIALOGUE_BRIDGE set (e.g. http://127.0.0.1:8765), a villager's side of
// the conversation comes from the conversation system in Python (tools/dialogue_server.py): it reads the line, keeps the
// records, decides what moves and writes the reply; this side shows the reply, the buttons it asks for, and applies what
// moved to the inventories. The messages carry no village words (people and things are data ids), so the next game
// can use the same bridge. Unset, the game's own dialogue runs as before.

#include "VillageDialogueSubsystem.h"
#include "VillageCharacter.h"
#include "VillageClockSubsystem.h"
#include "VillageDialogueLog.h"
#include "VillageData.h"
#include "VillageInventorySubsystem.h"
#include "VillageMemorySubsystem.h"
#include "VillageQuestSubsystem.h"
#include "Dom/JsonObject.h"
#include "HttpModule.h"
#include "Interfaces/IHttpRequest.h"
#include "Interfaces/IHttpResponse.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

namespace VillageBridgeDetail
{
	FString BridgeJson(const TSharedRef<FJsonObject>& Obj)
	{
		FString Raw;
		FJsonSerializer::Serialize(Obj, TJsonWriterFactory<>::Create(&Raw));
		return Raw;
	}

	TSharedRef<IHttpRequest, ESPMode::ThreadSafe> BridgePost(const FString& Url, const FString& Body)
	{
		TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Http = FHttpModule::Get().CreateRequest();
		Http->SetURL(Url);
		Http->SetVerb(TEXT("POST"));
		Http->SetHeader(TEXT("Content-Type"), TEXT("application/json; charset=utf-8"));
		Http->SetContentAsString(Body);
		Http->SetTimeout(180.0f); // a cold model load on the Python side can take a while
		return Http;
	}
}

void UVillageDialogueSubsystem::BridgeSay(const AVillageCharacter* Npc, const FString& Line, const FString& Button,
	TFunction<void(const FVillageNPCResponse&)> OnDone)
{
	const FString Id = Npc->EntityID;
	TSharedRef<FJsonObject> Body = MakeShared<FJsonObject>();
	Body->SetStringField(TEXT("to"), Id);
	if (Button.IsEmpty())
	{
		Body->SetStringField(TEXT("line"), Line);
	}
	else
	{
		Body->SetStringField(TEXT("button"), Button);
	}
	// the game's clock: the server passes the same nights (the villagers meet each morning) and sets the time of day
	if (const UVillageClockSubsystem* Clock = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageClockSubsystem>() : nullptr)
	{
		Body->SetNumberField(TEXT("day"), Clock->GetDay());
		Body->SetNumberField(TEXT("hour"), Clock->GetHour());
	}
	const FString Raw = VillageBridgeDetail::BridgeJson(Body);
	UE_LOG(LogVillageLLM, Log, TEXT("[%s] bridge <- %s"), *Id, *Raw);
	TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Http = VillageBridgeDetail::BridgePost(BridgeUrl / TEXT("say"), Raw);
	Http->OnProcessRequestComplete().BindLambda([Self = TWeakObjectPtr<UVillageDialogueSubsystem>(this), Id, OnDone]
		(FHttpRequestPtr, FHttpResponsePtr Resp, bool bConnected)
	{
		FVillageNPCResponse R;
		const FString Text = bConnected && Resp.IsValid() ? Resp->GetContentAsString() : FString();
		TSharedPtr<FJsonObject> J;
		bool bAnswered = false;
		if (!Text.IsEmpty() && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), J) && J.IsValid())
		{
			J->TryGetBoolField(TEXT("ok"), bAnswered);
		}
		if (bAnswered)
		{
			R.bOk = true;
			R.Dialogue = J->GetStringField(TEXT("reply"));
			TArray<FString> Buttons;
			const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
			if (J->TryGetArrayField(TEXT("buttons"), Arr))
			{
				for (const TSharedPtr<FJsonValue>& V : *Arr)
				{
					Buttons.Add(V->AsString());
				}
			}
			UVillageDialogueSubsystem* S = Self.Get();
			if (S)
			{
				S->LastBridgeButtons.Add(Id, Buttons);
				// what moved in the talk, from the player's side: the same amount the other way for the villager
				UVillageInventorySubsystem* Inv = S->GetGameInstance() ? S->GetGameInstance()->GetSubsystem<UVillageInventorySubsystem>() : nullptr;
				const TSharedPtr<FJsonObject>* Change = nullptr;
				if (Inv && J->TryGetObjectField(TEXT("inventory_change"), Change))
				{
					for (const auto& KV : (*Change)->Values)
					{
						const FString Item(KV.Key);
						const int32 Delta = static_cast<int32>(KV.Value->AsNumber());
						Inv->Add(TEXT("player"), Item, Delta);
						Inv->Add(Id, Item, -Delta);
						UE_LOG(LogVillageLLM, Log, TEXT("[%s] bridge moved: player %+d %s"), *Id, Delta, *Item);
					}
				}
			}
			UE_LOG(LogVillageLLM, Log, TEXT("[%s] bridge -> %s (buttons: %s)"), *Id, *R.Dialogue, *FString::Join(Buttons, TEXT(",")));
		}
		else
		{
			R.Dialogue = TEXT("...");
			R.Error = Text.IsEmpty() ? FString(TEXT("dialogue bridge unreachable (is tools/dialogue_server.py running?)")) : Text;
			UE_LOG(LogVillageLLM, Warning, TEXT("[%s] bridge failed: %s"), *Id, *R.Error);
		}
		OnDone(R);
	});
	Http->ProcessRequest();
}

void UVillageDialogueSubsystem::ScriptedTrade(const AVillageCharacter* Npc, const FVillagePlayerAction& Action,
	TFunction<void(const FVillageNPCResponse&)> OnDone)
{
	// Trading is a game feature with a linear script (owner, 2026-12-03): the menu's quote and trade are the game's own rules
	// (UVillageQuestSubsystem), the villager's line is fixed (data/trade_script.json), no model; a finished trade is recorded
	// on the bridge so the villager remembers it and both sides agree on what the player carries.
	const FString Id = Npc->EntityID;
	UGameInstance* GI = GetGameInstance();
	UVillageQuestSubsystem* Quests = GI ? GI->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
	UVillageInventorySubsystem* Inv = GI ? GI->GetSubsystem<UVillageInventorySubsystem>() : nullptr;
	const UVillageMemorySubsystem* Mem = GI ? GI->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	FVillageNPCResponse R;
	R.bOk = true;
	if (!Quests || !Inv)
	{
		R.Dialogue = TEXT("...");
		OnDone(R);
		return;
	}
	const FString Pending = Quests->PendingKind(Id); // the quote being answered, for Accept / Decline
	TMap<FString, int32> Before;
	for (const FString& Item : Inv->ItemsOf(TEXT("player")))
	{
		Before.Add(Item, Inv->Count(TEXT("player"), Item));
	}
	const int32 Trust = Mem ? Mem->GetRelationship(Id, TEXT("player")).Trust : 0;
	const FVillageQuestResult Q = Quests->HandleAction(Id, Action.Kind, Trust, FVillageGift(), Action.Items);

	const FString File = TEXT("data/trade_script.json");
	const TSharedPtr<FJsonObject> Script = VillageData::Json(File);
	FString Key = Q.Event.IsEmpty() ? FString(TEXT("other")) : Q.Event;
	if (Q.Event == TEXT("quoted"))
	{
		Key = Action.Kind == TEXT("sell") ? TEXT("quoted_sell") : TEXT("quoted_buy");
	}
	FString Line = VillageData::Str(Script, Key, File, VillageData::Str(Script, TEXT("other"), File, TEXT("...")));
	Line.ReplaceInline(TEXT("{items}"), *Inv->Describe(Action.Items));
	Line.ReplaceInline(TEXT("{price}"), *FString::FromInt(Q.Price));
	R.Dialogue = Line;
	UE_LOG(LogVillageLLM, Log, TEXT("[%s] menu trade %s (pending %s) -> %s: %s"), *Id, *Action.Kind, *Pending, *Q.Event, *Line);

	if (Q.Event == TEXT("traded"))
	{
		// what moved for the player, told to the bridge with the record of it
		TSharedRef<FJsonObject> Change = MakeShared<FJsonObject>();
		TSet<FString> Items;
		Before.GetKeys(Items);
		Items.Append(Inv->ItemsOf(TEXT("player")));
		TArray<FString> Parts;
		for (const FString& Item : Items)
		{
			const int32 Delta = Inv->Count(TEXT("player"), Item) - Before.FindRef(Item);
			if (Delta != 0)
			{
				Change->SetNumberField(Item, Delta);
				Parts.Add(FString::Printf(TEXT("%+d %s"), Delta, *Item));
			}
		}
		TSharedRef<FJsonObject> Body = MakeShared<FJsonObject>();
		Body->SetStringField(TEXT("type"), TEXT("trade"));
		Body->SetStringField(TEXT("to"), Id);
		Body->SetObjectField(TEXT("inventory_change"), Change);
		if (IsBridged())
		{
			VillageBridgeDetail::BridgePost(BridgeUrl / TEXT("event"), VillageBridgeDetail::BridgeJson(Body))->ProcessRequest();
		}
		UE_LOG(LogVillageLLM, Log, TEXT("[%s] menu trade moved: player %s"), *Id, *FString::Join(Parts, TEXT(", ")));
	}
	OnDone(R);
}

void UVillageDialogueSubsystem::BridgeEvent(const FString& Type)
{
	if (!IsBridged())
	{
		return;
	}
	TSharedRef<FJsonObject> Body = MakeShared<FJsonObject>();
	Body->SetStringField(TEXT("type"), Type);
	VillageBridgeDetail::BridgePost(BridgeUrl / TEXT("event"), VillageBridgeDetail::BridgeJson(Body))->ProcessRequest();
}
