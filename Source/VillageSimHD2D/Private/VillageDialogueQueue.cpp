// UVillageDialogueSubsystem, part 2 of 4: the one LLM queue (player requests first, interrupting background work; spec Q1, Q2).
#include "VillageDialogueSubsystem.h"
#include "VillageDialogueLog.h"
#include "VillageData.h"

#include "Dom/JsonObject.h"
#include "EngineUtils.h"
#include "Containers/Ticker.h"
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

namespace
{
	bool GModelOff = false;
	FAutoConsoleCommand GModelOffCmd(TEXT("village.LLM"), TEXT("village.LLM <0|1>: switch the model off (every request fails, as when Ollama is down) or on (tests)"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			GModelOff = Args.Num() > 0 && Args[0] == TEXT("0");
			UE_LOG(LogVillageLLM, Log, TEXT("[village.LLM] model %s"), GModelOff ? TEXT("off") : TEXT("on"));
		}));
}

void UVillageDialogueSubsystem::Submit(const FVillageLLMRequest& Req, FVillageLLMCallback Callback)
{
	if (GModelOff)
	{
		TSharedRef<FVillageLLMCallback> Cb = MakeShared<FVillageLLMCallback>(MoveTemp(Callback));
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Cb](float)
		{
			(*Cb)(false, FString(), TEXT("model off (village.LLM 0)"));
			return false;
		}));
		return;
	}
	FQueued Q;
	Q.Req = Req;
	Q.Callback = MoveTemp(Callback);
	Q.Seq = NextSeq++;
	Q.EnqueuedAt = FPlatformTime::Seconds();
	if (Q.Req.Priority > 0)
	{
		Q.Req.TimeoutSeconds = FMath::Min(Q.Req.TimeoutSeconds, 12.0f); // background work must not stall the queue (spec Q2)
	}
	const int32 NewPriority = Q.Req.Priority;
	Queue.Add(MoveTemp(Q));
	// A player is waiting and the GPU is busy with background work: interrupt it; it goes back in the queue (spec Q2). Only the
	// player's own turn interrupts: a line the player is about to see (priority 1) goes first in the queue instead (spec RS1)
	if (bBusy && Active.IsValid() && NewPriority == 0 && NewPriority < Active->Req.Priority && !bInterrupting && Backend)
	{
		bInterrupting = true;
		UE_LOG(LogVillageLLM, Log, TEXT("llm: interrupting background request tag=%s for a player request"), *Active->Req.Tag);
		Backend->CancelActive();
		return; // the cancelled request's callback requeues it and pumps
	}
	Pump();
}

void UVillageDialogueSubsystem::Pump()
{
	if (bBusy || Queue.Num() == 0 || !Backend)
	{
		return;
	}
	int32 Best = 0;
	for (int32 i = 1; i < Queue.Num(); ++i)
	{
		if (Queue[i].Req.Priority < Queue[Best].Req.Priority || (Queue[i].Req.Priority == Queue[Best].Req.Priority && Queue[i].Seq < Queue[Best].Seq))
		{
			Best = i;
		}
	}
	TSharedPtr<FQueued> Item = MakeShared<FQueued>(MoveTemp(Queue[Best]));
	Queue.RemoveAt(Best);
	bBusy = true;
	Active = Item;

	const double Started = FPlatformTime::Seconds();
	const double Waited = Started - Item->EnqueuedAt;
	const int32 Priority = Item->Req.Priority;
	const FString Tag = Item->Req.Tag;
	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	Backend->Request(Item->Req, [WeakThis, Item, Started, Waited, Priority, Tag](bool bOk, const FString& Content, const FString& Error)
	{
		UVillageDialogueSubsystem* Self = WeakThis.Get();
		if (Self && Self->bInterrupting && !bOk)
		{
			// interrupted for a player request (spec Q2): not a failure, it runs again after the player's turn
			Self->bInterrupting = false;
			UE_LOG(LogVillageLLM, Log, TEXT("llm: background request tag=%s put back in the queue after %.0f ms"), *Tag, (FPlatformTime::Seconds() - Started) * 1000.0);
			Self->Queue.Add(MoveTemp(*Item));
			Self->Active.Reset();
			Self->bBusy = false;
			Self->Pump();
			return;
		}
		UE_LOG(LogVillageLLM, Log, TEXT("llm request done: tag=%s priority=%d waited=%.0f ms ran=%.0f ms ok=%d queued_behind=%d"), *Tag, Priority, Waited * 1000.0,
			(FPlatformTime::Seconds() - Started) * 1000.0, bOk ? 1 : 0, Self ? Self->Queue.Num() : 0);
		if (Self)
		{
			Self->bInterrupting = false; // the request finished before the interruption took effect
			Self->Active.Reset();
		}
		Item->Callback(bOk, Content, Error);
		if (UVillageDialogueSubsystem* Self2 = WeakThis.Get())
		{
			Self2->bBusy = false; // cleared after the callback so anything it enqueues competes by priority
			Self2->Pump();
		}
	});
}

void UVillageDialogueSubsystem::CancelPending(const FString& Tag)
{
	int32 Removed = 0;
	for (int32 i = Queue.Num() - 1; i >= 0; --i)
	{
		if (Queue[i].Req.Tag == Tag)
		{
			Queue.RemoveAt(i);
			++Removed;
		}
	}
	if (Removed > 0)
	{
		// the dropped turn never got an answer: do not leave its user line dangling in the working history
		TArray<FVillageChatMessage>& H = History.FindOrAdd(Tag);
		if (H.Num() > 0 && H.Last().Role == TEXT("user"))
		{
			H.Pop();
		}
		UE_LOG(LogVillageLLM, Log, TEXT("[%s] cancelled %d queued request(s)"), *Tag, Removed);
	}
}

void UVillageDialogueSubsystem::QueueBackgroundLoad(int32 Count)
{
	for (int32 i = 0; i < Count; ++i)
	{
		FVillageLLMRequest Req;
		Req.SystemPrompt = TEXT("You are a villager. Answer in one sentence.");
		Req.Messages.Add({TEXT("user"), FString::Printf(TEXT("Tell me a long, rambling story about the village, version %d."), i)});
		Req.Priority = 2;
		Req.Tag = TEXT("background");
		Req.MaxTokens = 200; // ~2 s each, so the queue is visibly busy
		Submit(Req, [](bool, const FString&, const FString&) {});
	}
}
