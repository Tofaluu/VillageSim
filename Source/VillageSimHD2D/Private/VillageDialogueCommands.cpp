// UVillageDialogueSubsystem, part 4 of 4: console commands for tests and debugging (village.Say, village.Act, village.List, village.BgLoad).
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

// --- in-engine test hook ----------------------------------------------------------------------------------------------
// village.Say <entity> <line...>  runs the real conversation pipeline (judge, rules, reply, guard) against a placed NPC and
// logs the outcome as "[village.Say] ..." so tools/test_in_engine.py can check the C++ against the same expectations as
// tools/sim_npc.py. Only meaningful during PIE.

static FAutoConsoleCommandWithWorldAndArgs GSayCmd(TEXT("village.Say"), TEXT("village.Say <entity> <line...>: talk to an NPC without the UI"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() < 2)
		{
			return;
		}
		UVillageDialogueSubsystem* D = World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
		AVillageCharacter* Target = nullptr;
		for (TActorIterator<AVillageCharacter> It(World); It; ++It)
		{
			if (It->EntityID == Args[0])
			{
				Target = *It;
			}
		}
		if (!D || !Target)
		{
			UE_LOG(LogVillageLLM, Warning, TEXT("[village.Say] no NPC with entity '%s' in this world"), *Args[0]);
			return;
		}
		TArray<FString> Rest(Args);
		Rest.RemoveAt(0);
		const FString Line = FString::Join(Rest, TEXT(" "));
		D->RequestDialogue(Target, Line, [Id = Args[0], Line](const FVillageNPCResponse& R)
		{
			UE_LOG(LogVillageLLM, Log, TEXT("[village.Say] %s | %s | %s | %s"), *Id, *Line, *R.Emotion, *R.Dialogue);
		});
	}));

static FAutoConsoleCommandWithWorldAndArgs GBgLoadCmd(TEXT("village.BgLoad"), TEXT("village.BgLoad <n>: queue n background LLM requests (queue test)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UVillageDialogueSubsystem* D = World && World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
		if (D)
		{
			D->QueueBackgroundLoad(Args.Num() > 0 ? FCString::Atoi(*Args[0]) : 5);
		}
	}));

// village.Act <entity> <give|ask_work|accept|decline|buy|sell> [item qty]: press a dialogue button without the UI.
static FAutoConsoleCommandWithWorldAndArgs GActCmd(TEXT("village.Act"), TEXT("village.Act <entity> <kind> [item qty]: press a dialogue button"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() < 2)
		{
			return;
		}
		UVillageDialogueSubsystem* D = World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
		AVillageCharacter* Target = nullptr;
		for (TActorIterator<AVillageCharacter> It(World); It; ++It)
		{
			if (It->EntityID == Args[0])
			{
				Target = *It;
			}
		}
		if (!D || !Target)
		{
			UE_LOG(LogVillageLLM, Warning, TEXT("[village.Act] no NPC with entity '%s' in this world"), *Args[0]);
			return;
		}
		FVillagePlayerAction Action;
		Action.Kind = Args[1];
		if (Args.Num() >= 3)
		{
			Action.Items.Add({Args[2], Args.Num() >= 4 ? FMath::Max(1, FCString::Atoi(*Args[3])) : 1});
		}
		const FString Line = D->ActionLine(Action);
		D->RequestAction(Target, Action, [Id = Args[0], Kind = Args[1], Line](const FVillageNPCResponse& R)
		{
			UE_LOG(LogVillageLLM, Log, TEXT("[village.Act] %s | %s | %s | %s | %s"), *Id, *Kind, *Line, *R.Emotion, *R.Dialogue);
		});
	}));

// village.List <entity> <give|buy|sell>: what the dialogue's item lists would show.
static FAutoConsoleCommandWithWorldAndArgs GListCmd(TEXT("village.List"), TEXT("village.List <entity> <give|buy|sell>: log the rows behind a dialogue item list"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UGameInstance* GI = World ? World->GetGameInstance() : nullptr;
		UVillageQuestSubsystem* Q = GI ? GI->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
		const UVillageMemorySubsystem* Mem = GI ? GI->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
		if (!Q || !Mem || Args.Num() < 2)
		{
			return;
		}
		TArray<FString> Parts;
		for (const FVillageItemRow& Row : Q->ListItems(Args[0], Args[1], Mem->GetRelationship(Args[0], TEXT("player")).Trust))
		{
			Parts.Add(FString::Printf(TEXT("%s x%d"), *Row.Item, Row.Max));
		}
		UE_LOG(LogVillageLLM, Log, TEXT("[village.List] %s %s | %s"), *Args[0], *Args[1], Parts.Num() ? *FString::Join(Parts, TEXT(", ")) : TEXT("(nothing)"));
		UE_LOG(LogVillageLLM, Log, TEXT("[village.List] pending %s | %s"), *Args[0], *Q->PendingKind(Args[0]));
	}));

// T-050 (design §3, spec CV10): village.Brief <villager> logs "[village.Brief] <id> | <brief, lines joined by ' || '>"
static FAutoConsoleCommandWithWorldAndArgs GBriefCmd(TEXT("village.Brief"), TEXT("village.Brief <entity>: log the brief of what the villager knows right now (spec CV10)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() < 1)
		{
			return;
		}
		const UVillageDialogueSubsystem* D = World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
		AVillageCharacter* Target = nullptr;
		for (TActorIterator<AVillageCharacter> It(World); It; ++It)
		{
			if (!It->IsPlayerControlled() && It->EntityID == Args[0])
			{
				Target = *It;
				break;
			}
		}
		if (!D || !Target)
		{
			UE_LOG(LogVillageLLM, Warning, TEXT("[village.Brief] no NPC with entity '%s' in this world"), *Args[0]);
			return;
		}
		if (UVillageMemorySubsystem* Mem = World->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
		{
			Mem->CheckConversationTimeouts();
		}
		const FString Brief = D->BuildBrief(Target).TrimEnd().Replace(TEXT("\r\n"), TEXT("\n")).Replace(TEXT("\n"), TEXT(" || "));
		UE_LOG(LogVillageLLM, Log, TEXT("[village.Brief] %s | %s"), *Args[0], *Brief);
	}));
