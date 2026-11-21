#include "VillageClockSubsystem.h"

#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "VillageCommissionSubsystem.h"
#include "VillageDialogueSubsystem.h"
#include "VillageGatherSubsystem.h"
#include "VillageGossipSubsystem.h"
#include "VillageInventorySubsystem.h"
#include "VillageMemorySubsystem.h"
#include "VillageSave.h"
#include "VillageQuestSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageClock, Log, All);

namespace
{
	UVillageClockSubsystem* ClockFor(UWorld* World)
	{
		UGameInstance* GI = World ? World->GetGameInstance() : nullptr;
		return GI ? GI->GetSubsystem<UVillageClockSubsystem>() : nullptr;
	}

	FAutoConsoleCommandWithWorldAndArgs GNextDay(TEXT("village.NextDay"), TEXT("Skip to 06:00 of the next village day"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			if (UVillageClockSubsystem* C = ClockFor(World))
			{
				C->AdvanceToNextDay();
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GReset(TEXT("village.Reset"),
		TEXT("Start the village over: day 1 08:00, no memories, trust 0, no conversation history, starting inventories, no chores, no gossip told"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			UGameInstance* GI = World ? World->GetGameInstance() : nullptr;
			if (!GI)
			{
				return;
			}
			if (UVillageCommissionSubsystem* C = World->GetSubsystem<UVillageCommissionSubsystem>()) { C->ResetAll(); }
			if (UVillageMemorySubsystem* M = GI->GetSubsystem<UVillageMemorySubsystem>()) { M->ResetAll(); }
			if (UVillageInventorySubsystem* I = GI->GetSubsystem<UVillageInventorySubsystem>()) { I->ResetAll(); }
			if (UVillageQuestSubsystem* Q = GI->GetSubsystem<UVillageQuestSubsystem>()) { Q->ResetAll(); }
			if (UVillageDialogueSubsystem* D = GI->GetSubsystem<UVillageDialogueSubsystem>()) { D->ResetConversations(); }
			if (UVillageGossipSubsystem* G = World->GetSubsystem<UVillageGossipSubsystem>()) { G->ResetAll(); }
			if (UVillageGatherSubsystem* Ga = World->GetSubsystem<UVillageGatherSubsystem>()) { Ga->ResetAll(); }
			if (UVillageClockSubsystem* Clk = GI->GetSubsystem<UVillageClockSubsystem>()) { Clk->SetTime(1, 8.0f); } // last: publishes the time and saves
			UE_LOG(LogVillageClock, Log, TEXT("[village.Reset] the village starts over: day 1, 08:00"));
		}));

	FAutoConsoleCommandWithWorldAndArgs GSetHour(TEXT("village.SetHour"), TEXT("village.SetHour <0-24>: jump to an hour of the current day"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVillageClockSubsystem* C = ClockFor(World); C && Args.Num() > 0)
			{
				C->SetTime(C->GetDay(), FCString::Atof(*Args[0]));
			}
		}));
}

void UVillageClockSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Collection.InitializeDependency<UVillageMemorySubsystem>();
	Super::Initialize(Collection);

	const FString Env = FPlatformMisc::GetEnvironmentVariable(TEXT("VILLAGE_DAY_MINUTES"));
	const float DayMinutes = Env.IsEmpty() ? DefaultDayMinutes : FMath::Max(0.1f, FCString::Atof(*Env));
	HoursPerRealSecond = 24.0f / (DayMinutes * 60.0f);

	if (const UVillageMemorySubsystem* Mem = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
	{
		Day = Mem->GetDay();
		Hour = Mem->GetHour();
	}
	Publish(false);
	UE_LOG(LogVillageClock, Log, TEXT("village clock: day %d, %05.2f h, %.1f real min per day"), Day, Hour, DayMinutes);
}

void UVillageClockSubsystem::Deinitialize()
{
	Publish(true);
	VillageSave::Flush();
	Super::Deinitialize();
}

void UVillageClockSubsystem::Tick(float DeltaTime)
{
	VillageSave::Flush(); // everything the last frame changed, written as one set (spec W1)
	if (PauseCount > 0)
	{
		return; // a conversation is open: the day waits
	}
	const int32 OldDay = Day;
	Hour += DeltaTime * HoursPerRealSecond;
	while (Hour >= 24.0f)
	{
		Hour -= 24.0f;
		++Day;
	}
	SecondsSinceFlush += DeltaTime;
	const bool bNewDay = Day != OldDay;
	if (bNewDay)
	{
		UE_LOG(LogVillageClock, Log, TEXT("a new day begins: day %d"), Day);
	}
	Publish(bNewDay || SecondsSinceFlush > 60.0f);
}

void UVillageClockSubsystem::SetTime(int32 NewDay, float NewHour)
{
	Day = FMath::Max(1, NewDay);
	Hour = FMath::Max(0.0f, NewHour);
	while (Hour >= 24.0f)
	{
		Hour -= 24.0f;
		++Day;
	}
	UE_LOG(LogVillageClock, Log, TEXT("clock set: day %d, %05.2f h"), Day, Hour);
	Publish(true);
}

void UVillageClockSubsystem::Publish(bool bFlush)
{
	if (UVillageMemorySubsystem* Mem = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr)
	{
		Mem->SetTime(Day, Hour);
		if (bFlush)
		{
			Mem->Flush();
			SecondsSinceFlush = 0.0f;
		}
	}
}
