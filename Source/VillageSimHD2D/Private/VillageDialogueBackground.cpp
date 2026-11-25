// UVillageDialogueSubsystem, part 3 of 4: lines nobody typed for: overheard news, remarks, the opening line of a villager who speaks first, goodbyes (spec G4, C1-C4, LG3).
#include "VillageDialogueSubsystem.h"
#include "VillageDialogueLog.h"
#include "VillageData.h"

#include "Dom/JsonObject.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "VillageCharacter.h"
#include "VillageInventorySubsystem.h"
#include "VillageLifeSubsystem.h"
#include "VillageMemorySubsystem.h"
#include "VillagePrompts.h"
#include "VillageQuestSubsystem.h"

void UVillageDialogueSubsystem::RequestGossipLine(const AVillageCharacter* Speaker, const FString& ListenerName, const FString& Fact, TFunction<void(const FString&)> OnLine)
{
	if (!Speaker || !Backend)
	{
		OnLine(FString());
		return;
	}
	FVillageLLMRequest Req;
	const FString Persona = Speaker->Persona.IsEmpty() ? FString::Printf(TEXT("You are %s, a villager."), *Speaker->DisplayName) : Speaker->Persona;
	Req.SystemPrompt = Persona + TEXT("\n\nIt is evening at the tavern and you are chatting with ") + ListenerName + TEXT(". ")
		+ TEXT("Tell them, in one short sentence in your own voice, this news about the traveller: \"") + Fact + TEXT("\". ")
		+ VillagePrompts::Rules(Speaker->DisplayName);
	Req.Messages.Add({TEXT("user"), TEXT("(go ahead and tell them)")});
	Req.SchemaJson = SchemaJson;
	Req.Priority = 2; // background: a player waiting for an answer always goes first, then lines the player is about to see (RS1)
	Req.Tag = TEXT("gossip");
	Req.MaxTokens = 120;
	const FString SpeakerId = Speaker->EntityID;
	const VillagePrompts::FClaimCheckInput ClaimIn = BuildClaimCheckInput(Speaker, FString(), Fact);
	const FString Context = Req.SystemPrompt + TEXT("\n") + ClaimIn.Brief;
	Submit(Req, [OnLine, SpeakerId, Context, ClaimIn](bool bOk, const FString& Content, const FString& Error)
	{
		FString Line;
		if (bOk)
		{
			Line = ParseResponse(Content).Dialogue;
			if (VillagePrompts::LeaksCharacter(Line, ClaimIn.AllPlayerSaidText)
				|| VillagePrompts::Ungrounded(Line, Context).Num() > 0
				|| VillagePrompts::RoleMismatches(Line, ClaimIn.People, ClaimIn.SpeakerName).Num() > 0
				|| VillagePrompts::ClaimMismatches(ClaimIn, Line).Num() > 0)
			{
				Line.Reset(); // the caller uses a plain fallback line instead
			}
		}
		OnLine(Line);
	});
}

void UVillageDialogueSubsystem::RequestRemark(const AVillageCharacter* Speaker, const FString& Situation, TFunction<void(const FString&)> OnLine)
{
	if (!Speaker || !Backend)
	{
		OnLine(FString());
		return;
	}
	const TSharedPtr<FJsonObject> P = VillageData::Json(TEXT("prompts/life.json")); // spec X1: re-read when edited
	FString Template;
	P->TryGetStringField(TEXT("remark"), Template);
	FString Memory;
	if (const UVillageMemorySubsystem* Mem = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
	{
		Memory = Mem->BuildPromptSection(Speaker->EntityID, TEXT("player"));
	}
	const FString Persona = Speaker->Persona.IsEmpty() ? FString::Printf(TEXT("You are %s, a villager."), *Speaker->DisplayName) : Speaker->Persona;
	FVillageLLMRequest Req;
	Req.SystemPrompt = Template.Replace(TEXT("{persona}"), *Persona).Replace(TEXT("{memory}"), *Memory).Replace(TEXT("{situation}"), *Situation)
		.Replace(TEXT("{rules}"), *VillagePrompts::Rules(Speaker->DisplayName));
	Req.Messages.Add({TEXT("user"), TEXT("(say it)")});
	Req.SchemaJson = SchemaJson;
	Req.Priority = 1; // a line the player is about to see (speaking first, confronting): ahead of other background work (spec RS1)
	Req.Tag = TEXT("remark");
	Req.MaxTokens = 120;
	const VillagePrompts::FClaimCheckInput ClaimIn = BuildClaimCheckInput(Speaker, FString(), Situation);
	const FString Context = Req.SystemPrompt + TEXT("\n") + ClaimIn.Brief;
	const UVillageMemorySubsystem* MemNow = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>();
	const bool bFirstMeeting = !MemNow || MemNow->GetAcquaintance(Speaker->EntityID, TEXT("player")).Conversations <= 0;
	TSet<FString> Here;
	if (const UVillageLifeSubsystem* Life = Speaker->GetWorld() ? Speaker->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
	{
		if (Life->Find(Speaker->EntityID))
		{
			Here = Life->PlacesHereOf(Speaker->EntityID);
		}
	}
	const TArray<TPair<FString, FString>> PlaceForms = FVillageLife::PlaceForms();
	Submit(Req, [OnLine, Context, ClaimIn, bFirstMeeting, Here, PlaceForms](bool bOk, const FString& Content, const FString& Error)
	{
		FString Line = bOk ? TrimToSentences(ParseResponse(Content).Dialogue, 1) : FString();
		if (VillagePrompts::LeaksCharacter(Line, ClaimIn.AllPlayerSaidText)
			|| VillagePrompts::Ungrounded(Line, Context).Num() > 0
			|| (bFirstMeeting && VillagePrompts::FirstMeetingMismatches(Line).Num() > 0)
			|| VillagePrompts::RoleMismatches(Line, ClaimIn.People, ClaimIn.SpeakerName).Num() > 0
			|| (Here.Num() > 0 && VillagePrompts::WrongPlaces(Line, Here, PlaceForms).Num() > 0)
			|| VillagePrompts::ClaimMismatches(ClaimIn, Line).Num() > 0)
		{
			Line.Reset(); // nothing is better than an out-of-character or made-up line
		}
		OnLine(Line);
	});
}

namespace
{
	TSharedPtr<FJsonObject> LifePromptsD() { return VillageData::Json(TEXT("prompts/life.json")); } // spec X1: re-read when edited

	FString StoredReply(const FString& Line)
	{
		TSharedRef<FJsonObject> Stored = MakeShared<FJsonObject>();
		Stored->SetStringField(TEXT("dialogue"), Line);
		Stored->SetStringField(TEXT("emotion"), TEXT("neutral"));
		Stored->SetStringField(TEXT("audio_bark"), TEXT("grunt"));
		FString Out;
		FJsonSerializer::Serialize(Stored, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Out));
		return Out;
	}
}

void UVillageDialogueSubsystem::SeedOpening(const FString& EntityId, const FString& Line)
{
	TArray<FVillageChatMessage>& H = History.FindOrAdd(EntityId);
	const bool bFirstAssistant = !H.ContainsByPredicate([](const FVillageChatMessage& M) { return M.Role == TEXT("assistant"); });
	H.Add({TEXT("user"), TEXT("(you walk up to the player)")});
	H.Add({TEXT("assistant"), StoredReply(Line)});
	if (bFirstAssistant)
	{
		RecordVariety(EntityId, true, false, Line);
	}
	while (H.Num() > MaxHistoryMessages)
	{
		H.RemoveAt(0);
	}
}

void UVillageDialogueSubsystem::RequestGoodbye(const AVillageCharacter* Npc, const FString& Why, TFunction<void(const FString&)> OnLine)
{
	const TSharedPtr<FJsonObject>& P = LifePromptsD();
	TArray<FString> Fallback;
	P->TryGetStringArrayField(TEXT("goodbye_fallback"), Fallback);
	const FString Plain = Fallback.Num() > 0 ? Fallback[FMath::RandRange(0, Fallback.Num() - 1)] : FString(TEXT("I must be going."));
	if (!Npc || !Backend)
	{
		OnLine(Plain);
		return;
	}
	FString Words = Why;
	const TSharedPtr<FJsonObject>* Reasons = nullptr;
	if (P->TryGetObjectField(TEXT("leave_reasons"), Reasons))
	{
		(*Reasons)->TryGetStringField(Why, Words);
	}
	if (Why.StartsWith(TEXT("angry at player")))
	{
		P->TryGetStringField(TEXT("leave_reason_angry"), Words);
	}
	else if (Why.StartsWith(TEXT("afraid of player")))
	{
		P->TryGetStringField(TEXT("leave_reason_afraid"), Words);
	}
	FString Note, Cue;
	P->TryGetStringField(TEXT("goodbye"), Note);
	P->TryGetStringField(TEXT("goodbye_cue"), Cue);
	FVillageAppraisal A;
	A.Notes = Note.Replace(TEXT("{why}"), *Words);
	FVillageLLMRequest Req;
	Req.SystemPrompt = BuildSystemPrompt(Npc, A);
	Req.Messages = History.FindOrAdd(Npc->EntityID);
	Req.Messages.Add({TEXT("user"), Cue});
	Req.SchemaJson = SchemaJson;
	Req.Tag = Npc->EntityID;
	FString Context = Req.SystemPrompt;
	for (const FVillageChatMessage& M : Req.Messages)
	{
		Context += TEXT(" ") + M.Content;
	}
	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	const FString Id = Npc->EntityID;
	const VillagePrompts::FClaimCheckInput ClaimIn = BuildClaimCheckInput(Npc);
	const bool bFirstMeeting = !GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>()
		|| GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>()->GetAcquaintance(Id, TEXT("player")).Conversations <= 0;
	Submit(Req, [WeakThis, Id, Plain, Context, ClaimIn, bFirstMeeting, OnLine](bool bOk, const FString& Content, const FString& Error)
	{
		FString Line = bOk ? TrimToSentences(ParseResponse(Content).Dialogue, 2) : FString();
		if (Line.IsEmpty()
			|| VillagePrompts::LeaksCharacter(Line, ClaimIn.AllPlayerSaidText)
			|| VillagePrompts::Ungrounded(Line, Context).Num() > 0
			|| (bFirstMeeting && VillagePrompts::FirstMeetingMismatches(Line).Num() > 0)
			|| VillagePrompts::RoleMismatches(Line, ClaimIn.People, ClaimIn.SpeakerName).Num() > 0
			|| VillagePrompts::ClaimMismatches(ClaimIn, Line).Num() > 0)
		{
			Line = Plain; // never a made-up or out-of-character last word
		}
		if (UVillageDialogueSubsystem* Self = WeakThis.Get())
		{
			TArray<FVillageChatMessage>& H = Self->History.FindOrAdd(Id);
			H.Add({TEXT("assistant"), StoredReply(Line)});
			Self->RecordVariety(Id, false, true, Line);
		}
		UE_LOG(LogVillageLLM, Log, TEXT("[%s] goodbye: %s"), *Id, *Line);
		OnLine(Line);
	});
}
