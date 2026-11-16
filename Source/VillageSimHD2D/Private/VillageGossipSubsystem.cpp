#include "VillageGossipSubsystem.h"

#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "VillageCharacter.h"
#include "VillageDialogueSubsystem.h"
#include "VillageMemorySubsystem.h"
#include "VillageScheduleComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageGossip, Log, All);

namespace
{
	FAutoConsoleCommandWithWorldAndArgs GFactsCmd(TEXT("village.Facts"), TEXT("village.Facts <npc>: log an NPC's trust and facts"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const UVillageMemorySubsystem* Mem = World && World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
			if (Mem && Args.Num() > 0)
			{
				UE_LOG(LogVillageGossip, Log, TEXT("[village.Facts] %s | %s"), *Args[0], *Mem->DescribeNpc(Args[0]));
			}
		}));
}

bool UVillageGossipSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld();
}

void UVillageGossipSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("data"), TEXT("gossip.json")))
		|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
	{
		UE_LOG(LogVillageGossip, Error, TEXT("data/gossip.json is missing or unreadable: no gossip"));
		return;
	}
	FromHour = static_cast<float>(Root->GetNumberField(TEXT("from_hour")));
	ToHour = static_cast<float>(Root->GetNumberField(TEXT("to_hour")));
	MaxDistance = static_cast<float>(Root->GetNumberField(TEXT("max_distance")));
	BubbleSeconds = static_cast<float>(Root->GetNumberField(TEXT("bubble_seconds")));
	MinImportance = static_cast<int32>(Root->GetNumberField(TEXT("min_importance_to_share")));
	MaxHops = static_cast<int32>(Root->GetNumberField(TEXT("max_hops")));
	ImportanceDecay = static_cast<int32>(Root->GetNumberField(TEXT("importance_decay")));
	ShiftDivisor = FMath::Max(1, static_cast<int32>(Root->GetNumberField(TEXT("trust_shift_divisor"))));
	ShiftCap = static_cast<int32>(Root->GetNumberField(TEXT("trust_shift_cap")));
	Root->TryGetStringField(TEXT("heard_template"), HeardTemplate);
	Root->TryGetStringField(TEXT("fallback_line"), FallbackLine);
	const TArray<TSharedPtr<FJsonValue>>* Ps = nullptr;
	if (Root->TryGetArrayField(TEXT("places"), Ps))
	{
		for (const TSharedPtr<FJsonValue>& V : *Ps)
		{
			Places.Add(V->AsString());
		}
	}
}

FString UVillageGossipSubsystem::ToThirdPerson(const FString& Fact, const FString& Name)
{
	TArray<FString> Words;
	Fact.ParseIntoArrayWS(Words);
	for (FString& W : Words)
	{
		FString Tail;
		while (W.Len() > 1 && !FChar::IsAlnum(W[W.Len() - 1]))
		{
			Tail = FString::Chr(W[W.Len() - 1]) + Tail;
			W.LeftChopInline(1);
		}
		const FString L = W.ToLower();
		if (L == TEXT("me") || L == TEXT("i") || L == TEXT("myself")) W = Name; // facts are the villager's own memory, first person (spec M7)
		else if (L == TEXT("my") || L == TEXT("mine")) W = Name + TEXT("'s");
		W += Tail;
	}
	return FString::Join(Words, TEXT(" "));
}

void UVillageGossipSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	// Meetings now happen anywhere, as conversations (VillageTalkSubsystem, spec N1-N3), which call MeetPair for the news.
	// This subsystem keeps the rules for moving news, and SimulateEvening for nights the player sleeps through.
	if (bTavernOnly == false)
	{
		return;
	}
	Accum += DeltaTime;
	if (Accum < 2.0f || Places.Num() == 0)
	{
		return;
	}
	Accum = 0.0f;
	UWorld* World = GetWorld();
	const UVillageMemorySubsystem* Mem = World && World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	if (!Mem || Mem->GetHour() < FromHour || Mem->GetHour() > ToHour)
	{
		return;
	}

	TArray<AVillageCharacter*> Ready;
	for (TActorIterator<AVillageCharacter> It(World); It; ++It)
	{
		const UVillageScheduleComponent* S = It->FindComponentByClass<UVillageScheduleComponent>();
		if (!It->IsPlayerControlled() && !It->EntityID.IsEmpty() && !It->bInConversation && S && S->IsAtDestination() && Places.Contains(S->GetCurrentPlace()))
		{
			Ready.Add(*It);
		}
	}
	for (int32 i = 0; i < Ready.Num(); ++i)
	{
		for (int32 j = i + 1; j < Ready.Num(); ++j)
		{
			AVillageCharacter* A = Ready[i];
			AVillageCharacter* B = Ready[j];
			if (FVector::Dist2D(A->GetActorLocation(), B->GetActorLocation()) <= MaxDistance)
			{
				MeetPair(A, B, Mem->GetDay(), true);
			}
		}
	}
}

int32 UVillageGossipSubsystem::MeetPair(AVillageCharacter* A, AVillageCharacter* B, int32 Day, bool bPhrase, TArray<TPair<AVillageCharacter*, FString>>* OutTold)
{
	// No once-a-day limit: villagers now talk whenever they meet (VillageTalkSubsystem), and the same news is never told twice
	// to the same listener anyway (KnowsEvent in Exchange, spec G2).
	FString CoreAB, CoreBA;
	const bool bAB = Exchange(A, B, bPhrase, &CoreAB);
	const bool bBA = Exchange(B, A, bPhrase, &CoreBA);
	if (OutTold)
	{
		if (bAB) { OutTold->Add({A, CoreAB}); }
		if (bBA) { OutTold->Add({B, CoreBA}); }
	}
	if (!bAB && !bBA)
	{
		UE_LOG(LogVillageGossip, Verbose, TEXT("%s and %s meet but have nothing new to tell each other"), *A->EntityID, *B->EntityID);
	}
	return (bAB ? 1 : 0) + (bBA ? 1 : 0);
}

int32 UVillageGossipSubsystem::SimulateEvening(int32 Day, float From)
{
	TArray<AVillageCharacter*> Npcs;
	for (TActorIterator<AVillageCharacter> It(GetWorld()); It; ++It)
	{
		if (!It->IsPlayerControlled() && !It->EntityID.IsEmpty())
		{
			Npcs.Add(*It);
		}
	}
	int32 Moved = 0;
	// step through the evening a quarter of an hour at a time; a pair meets when the schedules put both at gossip places
	for (float H = FMath::Max(From, FromHour); H <= ToHour; H += 0.25f)
	{
		TArray<AVillageCharacter*> There;
		for (AVillageCharacter* N : Npcs)
		{
			FString Place;
			FVector Pos;
			if (UVillageScheduleComponent::PlaceAtHour(N->EntityID, H, Place, Pos) && Places.Contains(Place))
			{
				There.Add(N);
			}
		}
		for (int32 i = 0; i < There.Num(); ++i)
		{
			for (int32 j = i + 1; j < There.Num(); ++j)
			{
				Moved += MeetPair(There[i], There[j], Day, false);
			}
		}
	}
	UE_LOG(LogVillageGossip, Log, TEXT("[gossip] the evening of day %d passed unwatched from %05.2f h: %d piece(s) of news moved"), Day, From, Moved);
	return Moved;
}

bool UVillageGossipSubsystem::Exchange(AVillageCharacter* Speaker, AVillageCharacter* Listener, bool bPhrase, FString* OutCore)
{
	UGameInstance* GI = GetWorld()->GetGameInstance();
	UVillageMemorySubsystem* Mem = GI ? GI->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	const TArray<FVillageMemoryFact>* Facts = Mem ? Mem->GetFacts(Speaker->EntityID) : nullptr;
	if (!Facts)
	{
		return false;
	}

	// the most important thing the listener does not know yet (ties: the more emotionally charged)
	const FVillageMemoryFact* Pick = nullptr;
	for (const FVillageMemoryFact& F : *Facts)
	{
		if (F.Importance < MinImportance || F.Hops >= MaxHops || Mem->KnowsEvent(Listener->EntityID, F.Origin))
		{
			continue;
		}
		if (!Pick || F.Importance > Pick->Importance || (F.Importance == Pick->Importance && FMath::Abs(F.Valence) > FMath::Abs(Pick->Valence)))
		{
			Pick = &F;
		}
	}
	if (!Pick)
	{
		return false;
	}

	const FVillageMemoryFact Shared = *Pick; // copy: AddFact below may reallocate the listener's array, never the speaker's, but be safe
	const FString Core = ToThirdPerson(Shared.Origin, Speaker->DisplayName);
	const FString Heard = HeardTemplate.Replace(TEXT("{speaker}"), *Speaker->DisplayName).Replace(TEXT("{fact}"), *Core);
	Mem->AddFact(Listener->EntityID, Heard, FMath::Max(1, Shared.Importance - ImportanceDecay), Shared.Valence, Shared.Hops + 1, Speaker->EntityID, Shared.Origin);

	const int32 Shift = FMath::Clamp(Shared.Valence / ShiftDivisor, -ShiftCap, ShiftCap);
	if (Shift != 0)
	{
		Mem->AddTrust(Listener->EntityID, TEXT("player"), Shift);
	}
	UE_LOG(LogVillageGossip, Log, TEXT("[gossip] %s -> %s: %s (listener trust %+d)"), *Speaker->EntityID, *Listener->EntityID, *Core, Shift);
	if (OutCore)
	{
		// in the teller's own words, for an overheard conversation: first-hand news as they remember it ("The player spat in
		// my well"), second-hand as they heard it; the model is told the player is "the traveller"
		*OutCore = (Shared.Hops == 0 ? Shared.Origin : Shared.Fact).Replace(TEXT("The player"), TEXT("The traveller")).Replace(TEXT("the player"), TEXT("the traveller"));
	}

	if (!bPhrase)
	{
		return true; // nobody is there to hear it (the player sleeps): the news moves, no line is phrased
	}
	// the overheard line, phrased by the model at background priority; a plain fallback if it fails
	const FString Fallback = FallbackLine.Replace(TEXT("{fact}"), *Core);
	TWeakObjectPtr<AVillageCharacter> WeakSpeaker(Speaker);
	const float Seconds = BubbleSeconds;
	if (UVillageDialogueSubsystem* D = GI->GetSubsystem<UVillageDialogueSubsystem>())
	{
		D->RequestGossipLine(Speaker, Listener->DisplayName, Core, [WeakSpeaker, Fallback, Seconds](const FString& Line)
		{
			if (AVillageCharacter* S = WeakSpeaker.Get())
			{
				S->ShowBubble(Line.IsEmpty() ? Fallback : Line, Seconds);
			}
		});
	}
	else
	{
		Speaker->ShowBubble(Fallback, Seconds);
	}
	return true;
}
