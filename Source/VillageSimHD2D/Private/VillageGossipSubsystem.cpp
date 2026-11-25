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
#include "VillageLifeSubsystem.h"
#include "VillageMemorySubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageGossip, Log, All);

// spec A6: the gossip system's capabilities (pass_message), registered by definition and handler alone
static struct FRegisterGossipHandler
{
	FRegisterGossipHandler()
	{
		VillageCapabilities::RegisterHandler(TEXT("gossip"), [](const VillageCapabilities::FHandlerArgs& A)
		{
			UVillageGossipSubsystem* G = A.World ? A.World->GetSubsystem<UVillageGossipSubsystem>() : nullptr;
			return G && A.Asked.Kind == TEXT("pass_message") ? G->PassMessage(A) : VillageCapabilities::FHandlerResult();
		});
	}
} GRegisterGossipHandler;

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
	BubbleSeconds = static_cast<float>(Root->GetNumberField(TEXT("bubble_seconds")));
	MinImportance = static_cast<int32>(Root->GetNumberField(TEXT("min_importance_to_share")));
	MaxHops = static_cast<int32>(Root->GetNumberField(TEXT("max_hops")));
	ImportanceDecay = static_cast<int32>(Root->GetNumberField(TEXT("importance_decay")));
	ShiftDivisor = FMath::Max(1, static_cast<int32>(Root->GetNumberField(TEXT("trust_shift_divisor"))));
	ShiftCap = static_cast<int32>(Root->GetNumberField(TEXT("trust_shift_cap")));
	Root->TryGetStringField(TEXT("heard_template"), HeardTemplate);
	Root->TryGetStringField(TEXT("fallback_line"), FallbackLine);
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
	// Meetings happen anywhere, as conversations (VillageTalkSubsystem, spec N1-N3) or, in time skipped through sleep, as the
	// life rules' meetings (MeetInSkippedTime, spec G8); both call MeetPair. There is no evening window and no fixed place.
}

int32 UVillageGossipSubsystem::MeetPair(AVillageCharacter* A, AVillageCharacter* B, int32 Day, bool bPhrase, TArray<TPair<AVillageCharacter*, FString>>* OutTold)
{
	// No once-a-day limit: villagers now talk whenever they meet (VillageTalkSubsystem), and the same news is never told twice
	// to the same listener anyway (KnowsEvent in Exchange, spec G2).
	// promised messages first: a promise to the player is kept whenever they meet (spec A6)
	DeliverMessages(A, B);
	DeliverMessages(B, A);
	FString CoreAB, CoreBA;
	const bool bAB = Exchange(A, B, bPhrase, &CoreAB);
	const bool bBA = Exchange(B, A, bPhrase, &CoreBA);
	if (UVillageMemorySubsystem* Mem = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr)
	{
		Mem->ShareAcquaintance(A->EntityID, B->EntityID);
		Mem->ShareAcquaintance(B->EntityID, A->EntityID);
	}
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

VillageCapabilities::FHandlerResult UVillageGossipSubsystem::PassMessage(const VillageCapabilities::FHandlerArgs& Args)
{
	VillageCapabilities::FHandlerResult R;
	const VillageCapabilities::FResolved& Asked = Args.Asked;
	UVillageMemorySubsystem* Mem = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	const UVillageLifeSubsystem* Life = GetWorld()->GetSubsystem<UVillageLifeSubsystem>();
	if (Asked.Person.IsEmpty())
	{
		R.Note = VillageCapabilities::Note(TEXT("unknown_person")).Replace(TEXT("{said}"), *Asked.Said);
		return R;
	}
	if (Asked.Person == Args.NpcId)
	{
		R.Note = VillageCapabilities::Note(TEXT("message_self"));
		return R;
	}
	FString Who = Asked.Person;
	for (const VillageCapabilities::FPerson& P : VillageCapabilities::People(GetWorld(), FString()))
	{
		Who = P.Id == Asked.Person ? P.Name : Who;
	}
	if (!Mem || !Life)
	{
		return R;
	}
	const FString About = Args.About.IsEmpty() ? FString(TEXT("nothing")) : Args.About;
	const FVillageLife::FShare C = Life->ShareChoice(Args.NpcId, Asked.Person, 6, 0, About, 0, true);
	if (C.bShare)
	{
		Mem->AddPromise(Args.NpcId, FString::Printf(TEXT("I promised the player to tell %s: \"%s\""), *Who, *Args.Line.Left(140)), Asked.Person, Args.Line.Left(140), About);
		R.bAccepted = true;
		R.Note = VillageCapabilities::Note(TEXT("message_agreed")).Replace(TEXT("{who}"), *Who);
	}
	else
	{
		R.Note = VillageCapabilities::Note(TEXT("message_refused")).Replace(TEXT("{who}"), *Who).Replace(TEXT("{why}"), *C.Why);
	}
	UE_LOG(LogVillageGossip, Log, TEXT("[gossip] %s was asked to pass the player's words on to %s: %s (score %.2f, %s)"), *Args.NpcId, *Asked.Person,
		C.bShare ? TEXT("agreed") : TEXT("no"), C.Score, *C.Why);
	return R;
}

int32 UVillageGossipSubsystem::DeliverMessages(AVillageCharacter* Teller, AVillageCharacter* Listener)
{
	UVillageMemorySubsystem* Mem = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	if (!Mem || !Teller || !Listener)
	{
		return 0;
	}
	const TArray<TPair<int32, FString>> Pending = Mem->PendingMessages(Teller->EntityID, Listener->EntityID);
	for (const TPair<int32, FString>& P : Pending)
	{
		Mem->AddFact(Listener->EntityID, FString::Printf(TEXT("%s passed on a message from the player: \"%s\""), *Teller->DisplayName, *P.Value), 7, 0, 1,
			Teller->EntityID);
		Mem->MarkPassedOn(Teller->EntityID, P.Key, FString::Printf(TEXT("I passed the player's words on to %s: \"%s\""), *Listener->DisplayName, *P.Value));
		Mem->ShareAcquaintance(Teller->EntityID, Listener->EntityID);
		UE_LOG(LogVillageGossip, Log, TEXT("[gossip] %s passes on the player's message to %s: %s"), *Teller->EntityID, *Listener->EntityID, *P.Value);
	}
	return Pending.Num();
}

int32 UVillageGossipSubsystem::MeetInSkippedTime(const TArray<TTuple<int64, FString, FString>>& Meetings)
{
	TMap<FString, AVillageCharacter*> ById;
	for (TActorIterator<AVillageCharacter> It(GetWorld()); It; ++It)
	{
		if (!It->IsPlayerControlled() && !It->EntityID.IsEmpty())
		{
			ById.Add(It->EntityID, *It);
		}
	}
	int32 Moved = 0, Met = 0;
	for (const TTuple<int64, FString, FString>& M : Meetings)
	{
		AVillageCharacter** A = ById.Find(M.Get<1>());
		AVillageCharacter** B = ById.Find(M.Get<2>());
		if (A && B)
		{
			++Met;
			Moved += MeetPair(*A, *B, static_cast<int32>(M.Get<0>() / 1440) + 1, false);
		}
	}
	UE_LOG(LogVillageGossip, Log, TEXT("[gossip] skipped time: %d meeting(s) the villagers' lives made, %d piece(s) of news moved"), Met, Moved);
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

	// of what the listener does not know yet, the thing the teller most wants to tell, if it wants to tell it (spec G6: its
	// personality and feelings decide, FVillageLife::ShareChoice; tools/village_life.py pick_news)
	const UVillageLifeSubsystem* Life = GetWorld()->GetSubsystem<UVillageLifeSubsystem>();
	const bool bLives = Life && Life->Find(Speaker->EntityID);
	const FVillageMemoryFact* Pick = nullptr;
	FVillageLife::FShare Best;
	for (const FVillageMemoryFact& F : *Facts)
	{
		if (F.Importance < MinImportance || F.Hops >= MaxHops || Mem->KnowsEvent(Listener->EntityID, F.Origin))
		{
			continue;
		}
		FVillageLife::FShare C;
		if (bLives)
		{
			C = Life->ShareChoice(Speaker->EntityID, Listener->EntityID, F.Importance, F.Valence, F.About, F.Hops);
		}
		else
		{
			C.Score = F.Importance; // a villager without a life: the old rule, the most important thing
			C.bShare = true;
			C.Why = TEXT("most important");
		}
		if (!Pick || C.Score > Best.Score)
		{
			Pick = &F;
			Best = C;
		}
	}
	if (!Pick)
	{
		return false;
	}
	if (!Best.bShare)
	{
		UE_LOG(LogVillageGossip, Log, TEXT("[gossip] %s keeps to itself, with %s: %s (%s)"), *Speaker->EntityID, *Listener->EntityID, *Pick->Fact, *Best.Why);
		return false;
	}

	const FVillageMemoryFact Shared = *Pick; // copy: AddFact/AddRecord below may reallocate the listener's array, never the speaker's, but be safe
	const FString PlainBody = Shared.Kind == TEXT("legacy") ? Shared.Origin : Mem->RenderRecord(Speaker->EntityID, Shared, false);
	const FString Core = ToThirdPerson(PlainBody, Speaker->DisplayName);
	const FString Heard = HeardTemplate.Replace(TEXT("{speaker}"), *Speaker->DisplayName).Replace(TEXT("{fact}"), *Core);
	const int32 DecayedImp = FMath::Max(1, Shared.Importance - ImportanceDecay);
	if (Shared.Kind == TEXT("legacy"))
	{
		Mem->AddFact(Listener->EntityID, Heard, DecayedImp, Shared.Valence, Shared.Hops + 1, Speaker->EntityID, Shared.Origin, Shared.About);
	}
	else
	{
		Mem->AddRecord(Listener->EntityID, TEXT("heard"), Shared.Who, Shared.RecordTo,
			Shared.Event.IsEmpty() ? Shared.Quote : FString(), Shared.Event, Heard,
			DecayedImp, Shared.Valence, Shared.Hops + 1, Speaker->EntityID, Shared.Origin, Shared.About);
	}

	const int32 Shift = FMath::Clamp(Shared.Valence / ShiftDivisor, -ShiftCap, ShiftCap);
	if (Shift != 0)
	{
		Mem->AddTrust(Listener->EntityID, TEXT("player"), Shift);
	}
	UE_LOG(LogVillageGossip, Log, TEXT("[gossip] %s -> %s: %s (listener trust %+d; told because %s)"), *Speaker->EntityID, *Listener->EntityID, *Core, Shift, *Best.Why);
	if (OutCore)
	{
		// in the teller's own words, for an overheard conversation: first-hand news as they remember it, second-hand as they heard it; the model is told the player is "the traveller"
		const FString Raw = Shared.Kind == TEXT("legacy") ? (Shared.Hops == 0 ? Shared.Origin : Shared.Fact) : Mem->RenderRecord(Speaker->EntityID, Shared, false);
		*OutCore = Raw.Replace(TEXT("The player"), TEXT("The traveller")).Replace(TEXT("the player"), TEXT("the traveller"));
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
