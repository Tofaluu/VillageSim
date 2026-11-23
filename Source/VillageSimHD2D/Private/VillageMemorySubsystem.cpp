#include "VillageMemorySubsystem.h"

#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Internationalization/Regex.h"
#include "Misc/FileHelper.h"
#include "VillageData.h"
#include "VillageDialogueSubsystem.h"
#include "VillageLifeSubsystem.h"
#include "VillageSave.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "VillagePrompts.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageMemory, Log, All);

namespace
{
	FAutoConsoleCommandWithWorldAndArgs GMemoryCmd(TEXT("village.Memory"), TEXT("village.Memory <npc>: log the memory section of the NPC's prompt (tests)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const UVillageMemorySubsystem* M = World && World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
			if (M && Args.Num() > 0)
			{
				UE_LOG(LogVillageMemory, Log, TEXT("[village.Memory] %s | %s"), *Args[0], *M->BuildPromptSection(Args[0], TEXT("player")).Replace(TEXT("\n"), TEXT(" || ")));
			}
		}));

	FString SavePath()
	{
		return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Village"), TEXT("npc_memory.json"));
	}
}

void UVillageMemorySubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Load();
}

FString UVillageMemorySubsystem::DispositionFor(int32 Trust)
{
	if (Trust <= -50) return TEXT("hostile");
	if (Trust <= -10) return TEXT("wary");
	if (Trust < 30) return TEXT("neutral");
	if (Trust < 70) return TEXT("friendly");
	return TEXT("allied");
}

void UVillageMemorySubsystem::AddFact(const FString& NpcId, const FString& Fact, int32 Importance, int32 Valence, int32 Hops, const FString& Source, const FString& Origin, const FString& About)
{
	const FString Clean = Fact.TrimStartAndEnd().Left(200);
	if (NpcId.IsEmpty() || Clean.IsEmpty())
	{
		return;
	}
	Importance = FMath::Clamp(Importance, 1, 10);
	TArray<FVillageMemoryFact>& Facts = Records.FindOrAdd(NpcId).Facts;

	bool bMerged = false;
	for (FVillageMemoryFact& F : Facts)
	{
		if (F.Fact.Equals(Clean, ESearchCase::IgnoreCase))
		{
			F.Importance = FMath::Max(F.Importance, Importance);
			if (FMath::Abs(Valence) > FMath::Abs(F.Valence))
			{
				F.Valence = Valence;
			}
			F.Hops = FMath::Min(F.Hops, Hops);
			if (F.About.IsEmpty())
			{
				F.About = About;
			}
			F.Day = CurrentDay;
			F.Hour = Hour;
			bMerged = true;
			break;
		}
	}
	if (!bMerged)
	{
		FVillageMemoryFact NewFact;
		NewFact.Day = CurrentDay;
		NewFact.Hour = Hour;
		NewFact.Fact = Clean;
		NewFact.Importance = Importance;
		NewFact.Valence = Valence;
		NewFact.Hops = Hops;
		NewFact.Source = Source;
		NewFact.Origin = Origin.IsEmpty() ? Clean : Origin;
		NewFact.About = About;
		Facts.Add(NewFact);
	}

	while (Facts.Num() > MaxFacts)
	{
		int32 Worst = 0;
		for (int32 i = 1; i < Facts.Num(); ++i)
		{
			// a promise not yet kept is never forgotten (spec A6); among the rest the least important, then the oldest goes
			if (!Facts[Worst].To.IsEmpty() || (Facts[i].To.IsEmpty() && (Facts[i].Importance < Facts[Worst].Importance
				|| (Facts[i].Importance == Facts[Worst].Importance && Facts[i].Day < Facts[Worst].Day))))
			{
				Worst = i;
			}
		}
		Facts.RemoveAt(Worst);
	}
	UE_LOG(LogVillageMemory, Log, TEXT("[%s] remembers (%d): %s"), *NpcId, Importance, *Clean);
	Save();
}

void UVillageMemorySubsystem::AddPromise(const FString& NpcId, const FString& Fact, const FString& To, const FString& Message, const FString& About)
{
	AddFact(NpcId, Fact, 9, 0, 0, FString(), FString(), About);
	if (FVillageNPCRecord* R = Records.Find(NpcId))
	{
		for (FVillageMemoryFact& F : R->Facts)
		{
			if (F.Fact.Equals(Fact.TrimStartAndEnd().Left(200), ESearchCase::IgnoreCase))
			{
				F.To = To;
				F.Message = Message;
			}
		}
	}
	Save();
}

TArray<TPair<int32, FString>> UVillageMemorySubsystem::PendingMessages(const FString& NpcId, const FString& To) const
{
	TArray<TPair<int32, FString>> Out;
	if (const FVillageNPCRecord* R = Records.Find(NpcId))
	{
		for (int32 i = 0; i < R->Facts.Num(); ++i)
		{
			if (!R->Facts[i].To.IsEmpty() && (To.IsEmpty() || R->Facts[i].To == To))
			{
				Out.Add({i, R->Facts[i].Message});
			}
		}
	}
	return Out;
}

void UVillageMemorySubsystem::MarkPassedOn(const FString& NpcId, int32 Index, const FString& Done)
{
	FVillageNPCRecord* R = Records.Find(NpcId);
	if (!R || !R->Facts.IsValidIndex(Index))
	{
		return;
	}
	FVillageMemoryFact& F = R->Facts[Index];
	F.To.Reset();
	F.Fact = Done.TrimStartAndEnd().Left(200);
	F.Importance = FMath::Min(F.Importance, 6);
	F.Day = CurrentDay;
	F.Hour = Hour;
	Save();
}

void UVillageMemorySubsystem::AddTrust(const FString& NpcId, const FString& TargetId, int32 Delta)
{
	if (NpcId.IsEmpty() || TargetId.IsEmpty())
	{
		return;
	}
	FVillageRelationship& Rel = Records.FindOrAdd(NpcId).Relationships.FindOrAdd(TargetId);
	Rel.Trust = FMath::Clamp(Rel.Trust + Delta, -100, 100);
	if (Delta != 0)
	{
		UE_LOG(LogVillageMemory, Log, TEXT("[%s] trust in %s %+d -> %d (%s)"), *NpcId, *TargetId, Delta, Rel.Trust, *DispositionFor(Rel.Trust));
	}
	Save();
}

int32 UVillageMemorySubsystem::AddWordTrust(const FString& NpcId, const FString& TargetId, int32 Delta, int32 DailyCap)
{
	if (Delta > 0)
	{
		FVillageRelationship& Rel = Records.FindOrAdd(NpcId).Relationships.FindOrAdd(TargetId);
		if (Rel.WordGainDay != CurrentDay)
		{
			Rel.WordGainDay = CurrentDay;
			Rel.WordGainToday = 0;
		}
		Delta = FMath::Clamp(DailyCap - Rel.WordGainToday, 0, Delta);
		Rel.WordGainToday += Delta;
	}
	AddTrust(NpcId, TargetId, Delta);
	return Delta;
}

bool UVillageMemorySubsystem::KnowsEvent(const FString& NpcId, const FString& OriginalFact) const
{
	if (const FVillageNPCRecord* R = Records.Find(NpcId))
	{
		for (const FVillageMemoryFact& F : R->Facts)
		{
			if (F.Origin.Equals(OriginalFact, ESearchCase::IgnoreCase) || F.Fact.Equals(OriginalFact, ESearchCase::IgnoreCase))
			{
				return true;
			}
		}
	}
	return false;
}

FString UVillageMemorySubsystem::DescribeNpc(const FString& NpcId) const
{
	FString Out = FString::Printf(TEXT("trust %d"), GetRelationship(NpcId, TEXT("player")).Trust);
	if (const FVillageNPCRecord* R = Records.Find(NpcId))
	{
		for (const FVillageMemoryFact& F : R->Facts)
		{
			Out += FString::Printf(TEXT(" ## (imp %d, val %+d, hops %d) %s"), F.Importance, F.Valence, F.Hops, *F.Fact);
		}
	}
	return Out;
}

FVillageRelationship UVillageMemorySubsystem::GetRelationship(const FString& NpcId, const FString& TargetId) const
{
	if (const FVillageNPCRecord* R = Records.Find(NpcId))
	{
		if (const FVillageRelationship* Rel = R->Relationships.Find(TargetId))
		{
			return *Rel;
		}
	}
	return FVillageRelationship();
}

const TArray<FVillageMemoryFact>* UVillageMemorySubsystem::GetFacts(const FString& NpcId) const
{
	const FVillageNPCRecord* R = Records.Find(NpcId);
	return R ? &R->Facts : nullptr;
}

FString UVillageMemorySubsystem::BuildPromptSection(const FString& NpcId, const FString& TargetId) const
{
	const FVillageRelationship Rel = GetRelationship(NpcId, TargetId);
	const FVillageAcquaintance Acq = GetAcquaintance(NpcId, TargetId);
	FString Out = VillagePrompts::Today(CurrentDay, Hour);
	Out += Acq.Conversations <= 0
		? VillagePrompts::NeverMet()
		: VillagePrompts::MetBefore(VillagePrompts::When(Acq.LastMetDay > 0 ? Acq.LastMetDay : Rel.LastInteractionDay, CurrentDay, false), Rel.Trust, DispositionFor(Rel.Trust));

	if (const TArray<FVillageMemoryFact>* Facts = GetFacts(NpcId))
	{
		if (Facts->Num() > 0)
		{
			TArray<FVillageMemoryFact> Sorted = *Facts;
			Sorted.StableSort([](const FVillageMemoryFact& A, const FVillageMemoryFact& B)
			{
				return A.Importance != B.Importance ? A.Importance > B.Importance : A.Day > B.Day;
			});
			Out += VillagePrompts::RememberHeader();
			for (const FVillageMemoryFact& F : Sorted)
			{
				const double* Since = ConversationStart.Find(NpcId);
				const bool bNow = Since && F.Hour >= 0.0f && TimeKey(F.Day, F.Hour) >= *Since - 1e-3;
				Out += VillagePrompts::FactLine(VillagePrompts::When(F.Day, CurrentDay, bNow), F.Fact); // told by another villager: says by whom (spec G7)
			}
		}
	}
	return Out;
}

FString UVillageMemorySubsystem::BuildFactsOnlySection(const FString& NpcId) const
{
	FString Out;
	if (const TArray<FVillageMemoryFact>* Facts = GetFacts(NpcId))
	{
		if (Facts->Num() > 0)
		{
			TArray<FVillageMemoryFact> Sorted = *Facts;
			Sorted.StableSort([](const FVillageMemoryFact& A, const FVillageMemoryFact& B)
			{
				return A.Importance != B.Importance ? A.Importance > B.Importance : A.Day > B.Day;
			});
			Out += VillagePrompts::RememberHeader();
			for (const FVillageMemoryFact& F : Sorted)
			{
				const double* Since = ConversationStart.Find(NpcId);
				const bool bNow = Since && F.Hour >= 0.0f && TimeKey(F.Day, F.Hour) >= *Since - 1e-3;
				Out += VillagePrompts::FactLine(VillagePrompts::When(F.Day, CurrentDay, bNow), F.Fact);
			}
		}
	}
	return Out;
}

void UVillageMemorySubsystem::Flush() const
{
	Save();
	VillageSave::Flush();
}

void UVillageMemorySubsystem::Save() const
{
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetNumberField(TEXT("day"), CurrentDay);
	Root->SetNumberField(TEXT("hour"), Hour);
	TSharedRef<FJsonObject> Npcs = MakeShared<FJsonObject>();
	for (const TPair<FString, FVillageNPCRecord>& P : Records)
	{
		TSharedRef<FJsonObject> N = MakeShared<FJsonObject>();
		TArray<TSharedPtr<FJsonValue>> Facts;
		for (const FVillageMemoryFact& F : P.Value.Facts)
		{
			TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
			O->SetNumberField(TEXT("day"), F.Day);
			O->SetNumberField(TEXT("hour"), F.Hour);
			O->SetStringField(TEXT("fact"), F.Fact);
			O->SetNumberField(TEXT("importance"), F.Importance);
			O->SetNumberField(TEXT("valence"), F.Valence);
			O->SetNumberField(TEXT("hops"), F.Hops);
			O->SetStringField(TEXT("source"), F.Source);
			O->SetStringField(TEXT("origin"), F.Origin);
			O->SetStringField(TEXT("about"), F.About);
			if (!F.To.IsEmpty())
			{
				O->SetStringField(TEXT("to"), F.To); // a promised message not yet passed on (spec A6)
				O->SetStringField(TEXT("message"), F.Message);
			}
			Facts.Add(MakeShared<FJsonValueObject>(O));
		}
		N->SetArrayField(TEXT("episodic_memory"), Facts);
		TSharedRef<FJsonObject> Rels = MakeShared<FJsonObject>();
		for (const TPair<FString, FVillageRelationship>& R : P.Value.Relationships)
		{
			TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
			O->SetNumberField(TEXT("trust"), R.Value.Trust);
			O->SetStringField(TEXT("disposition"), DispositionFor(R.Value.Trust));
			O->SetNumberField(TEXT("last_interaction_day"), R.Value.LastInteractionDay);
			O->SetNumberField(TEXT("word_gain_day"), R.Value.WordGainDay);
			O->SetNumberField(TEXT("word_gain_today"), R.Value.WordGainToday);
			Rels->SetObjectField(R.Key, O);
		}
		N->SetObjectField(TEXT("relationships"), Rels);
		TSharedRef<FJsonObject> Acqs = MakeShared<FJsonObject>();
		auto PutField = [](const FVillageAcquaintanceField& F) -> TSharedRef<FJsonObject>
		{
			TSharedRef<FJsonObject> FO = MakeShared<FJsonObject>();
			FO->SetStringField(TEXT("value"), F.Value);
			FO->SetStringField(TEXT("source"), F.Source);
			FO->SetNumberField(TEXT("day"), F.Day);
			FO->SetNumberField(TEXT("hour"), F.Hour);
			return FO;
		};
		for (const TPair<FString, FVillageAcquaintance>& A : P.Value.Acquaintances)
		{
			TSharedRef<FJsonObject> AO = MakeShared<FJsonObject>();
			AO->SetNumberField(TEXT("first_met_day"), A.Value.FirstMetDay);
			AO->SetNumberField(TEXT("last_met_day"), A.Value.LastMetDay);
			AO->SetNumberField(TEXT("conversations"), A.Value.Conversations);
			AO->SetObjectField(TEXT("name"), PutField(A.Value.Name));
			AO->SetObjectField(TEXT("origin"), PutField(A.Value.Origin));
			AO->SetObjectField(TEXT("purpose"), PutField(A.Value.Purpose));
			Acqs->SetObjectField(A.Key, AO);
		}
		N->SetObjectField(TEXT("acquaintances"), Acqs);
		N->SetNumberField(TEXT("last_spoke_with_player"), P.Value.LastSpoke);
		Npcs->SetObjectField(P.Key, N);
	}
	Root->SetObjectField(TEXT("npcs"), Npcs);

	FString Text;
	const TSharedRef<TJsonWriter<>> Writer = TJsonWriterFactory<>::Create(&Text);
	FJsonSerializer::Serialize(Root, Writer);
	VillageSave::Stage(SavePath(), Text); // written with the other files at the end of the frame (spec W1)
}

void UVillageMemorySubsystem::SetTime(int32 Day, float InHour)
{
	CurrentDay = FMath::Max(1, Day);
	Hour = FMath::Fmod(InHour, 24.0f);
	CheckConversationTimeouts();
}

void UVillageMemorySubsystem::CheckConversationTimeouts()
{
	const double Now = TimeKey(CurrentDay, Hour);
	TArray<FString> TimedOut;
	for (const TPair<FString, double>& P : LastConversationLine)
	{
		const double Limit = PendingConversationEnd.Contains(P.Key) ? 0.05 : 2.0;
		if (Now - P.Value >= Limit)
		{
			TimedOut.Add(P.Key);
		}
	}
	for (const FString& NpcId : TimedOut)
	{
		EndConversation(NpcId);
	}
}

void UVillageMemorySubsystem::BeginConversation(const FString& NpcId)
{
	for (const FString& PendingId : TArray<FString>(PendingConversationEnd.Array()))
	{
		EndConversation(PendingId);
	}
	CheckConversationTimeouts();
	const double Now = TimeKey(CurrentDay, Hour);
	if (!ConversationStart.Contains(NpcId))
	{
		ConversationStart.Add(NpcId, Now);
	}
	LastConversationLine.Add(NpcId, Now);
}

void UVillageMemorySubsystem::EndConversation(const FString& NpcId)
{
	PendingConversationEnd.Remove(NpcId);
	const bool bActive = ConversationStart.Contains(NpcId) || LastConversationLine.Contains(NpcId);
	const double* Last = LastConversationLine.Find(NpcId);
	const double EndKey = Last ? *Last : TimeKey(CurrentDay, Hour);
	const int32 MetDay = FMath::Max(1, static_cast<int32>(FMath::FloorToDouble(EndKey / 24.0)));
	ConversationStart.Remove(NpcId);
	LastConversationLine.Remove(NpcId);
	if (bActive)
	{
		FVillageNPCRecord& Rec = Records.FindOrAdd(NpcId);
		FVillageAcquaintance& Acq = Rec.Acquaintances.FindOrAdd(TEXT("player"));
		if (Acq.FirstMetDay <= 0)
		{
			Acq.FirstMetDay = MetDay;
		}
		Acq.LastMetDay = MetDay;
		Acq.Conversations += 1;
		FVillageRelationship& Rel = Rec.Relationships.FindOrAdd(TEXT("player"));
		Rel.LastInteractionDay = MetDay;
		Rec.LastSpoke = EndKey;
		if (UGameInstance* GI = GetGameInstance())
		{
			if (UVillageDialogueSubsystem* D = GI->GetSubsystem<UVillageDialogueSubsystem>())
			{
				D->ClearHistory(NpcId);
			}
			if (UWorld* W = GI->GetWorld())
			{
				if (UVillageLifeSubsystem* Life = W->GetSubsystem<UVillageLifeSubsystem>())
				{
					Life->ConversationEnded(NpcId);
				}
			}
		}
		Save();
		return;
	}
	MarkSpokeWithPlayer(NpcId);
}

void UVillageMemorySubsystem::NoteConversationLine(const FString& NpcId, const FString& PlayerLine)
{
	if (NpcId.IsEmpty())
	{
		return;
	}
	for (const FString& PendingId : TArray<FString>(PendingConversationEnd.Array()))
	{
		EndConversation(PendingId);
	}
	CheckConversationTimeouts();
	const double Now = TimeKey(CurrentDay, Hour);
	if (!ConversationStart.Contains(NpcId))
	{
		ConversationStart.Add(NpcId, Now);
	}
	LastConversationLine.Add(NpcId, Now);

	static const TArray<FString> NotNames = {
		TEXT("here"), TEXT("back"), TEXT("new"), TEXT("looking"), TEXT("searching"), TEXT("seeking"), TEXT("trying"), TEXT("going"), TEXT("coming"),
		TEXT("asking"), TEXT("wondering"), TEXT("just"), TEXT("only"), TEXT("sorry"), TEXT("afraid"), TEXT("glad"), TEXT("pleased"), TEXT("happy"),
		TEXT("fine"), TEXT("good"), TEXT("well"), TEXT("ready"), TEXT("sure"), TEXT("done"), TEXT("finished"), TEXT("lost"), TEXT("tired"), TEXT("hungry"),
		TEXT("thirsty"), TEXT("from"), TEXT("not"), TEXT("your"), TEXT("still"), TEXT("also"), TEXT("very"), TEXT("quite"), TEXT("rather"), TEXT("about"),
		TEXT("learning")
	};
	FVillageAcquaintance& Acq = Records.FindOrAdd(NpcId).Acquaintances.FindOrAdd(TEXT("player"));
	bool bChanged = false;

	auto TryExtractName = [&](const FString& Pat, bool bCaseInsensitive) -> FString
	{
		FRegexMatcher M(FRegexPattern(Pat, bCaseInsensitive ? ERegexPatternFlags::CaseInsensitive : ERegexPatternFlags::None), PlayerLine);
		while (M.FindNext())
		{
			const FString Raw = M.GetCaptureGroup(1).TrimStartAndEnd();
			if (Raw.Len() >= 2 && !NotNames.Contains(Raw.ToLower()))
			{
				return Raw.Left(1).ToUpper() + Raw.Mid(1).ToLower();
			}
		}
		return FString();
	};
	FString FoundName = TryExtractName(TEXT("\\b(?:my name is|my name's|my names|you can call me|call me)\\s+([A-Za-z][a-z]{1,20})\\b"), true);
	if (FoundName.IsEmpty())
	{
		FoundName = TryExtractName(TEXT("\\b(?:I am|I'm|Im)\\s+([A-Z][a-z]{1,20})\\b"), false);
	}
	if (!FoundName.IsEmpty())
	{
		Acq.Name.Value = FoundName;
		Acq.Name.Source.Reset();
		Acq.Name.Day = CurrentDay;
		Acq.Name.Hour = Hour;
		bChanged = true;
	}

	static const FString PatOrigin = TEXT("\\b(?:i've come from|i have come from|i came from|i come from|i'm from|i am from|i hail from|travelled from|traveled from)\\s+([^.,;!?]+?)(?=\\s+(?:to\\s+(?:look|find|search|seek|ask|see|meet|get|buy|sell|work|help|visit|bring|fetch|deliver|stay|live)|looking\\s+for|searching\\s+for|because\\b|and\\s+i\\b)|[.,;!?]|$)");
	{
		FRegexMatcher M(FRegexPattern(PatOrigin, ERegexPatternFlags::CaseInsensitive), PlayerLine);
		if (M.FindNext())
		{
			const FString Val = M.GetCaptureGroup(1).TrimStartAndEnd();
			if (!Val.IsEmpty() && !Val.Contains(TEXT("?")))
			{
				Acq.Origin.Value = Val;
				Acq.Origin.Source.Reset();
				Acq.Origin.Day = CurrentDay;
				Acq.Origin.Hour = Hour;
				bChanged = true;
			}
		}
	}
	static const FString PatPurpose = TEXT("\\b(?:i've come|i have come|i came|i'm here|i am here|i'm|i am|im)\\b[^.?]*?\\b(?:to look for|looking for|to search for|searching for|to find|trying to find|seeking)\\s+([^.,;!?]+)");
	if (!PlayerLine.TrimEnd().EndsWith(TEXT("?")))
	{
		FRegexMatcher M(FRegexPattern(PatPurpose, ERegexPatternFlags::CaseInsensitive), PlayerLine);
		if (M.FindNext())
		{
			FString Val = M.GetCaptureGroup(1).TrimStartAndEnd();
			if (!Val.IsEmpty() && !Val.Contains(TEXT("?")))
			{
				Val.ReplaceInline(TEXT("my "), TEXT("their "), ESearchCase::IgnoreCase);
				Acq.Purpose.Value = TEXT("to look for ") + Val;
				Acq.Purpose.Source.Reset();
				Acq.Purpose.Day = CurrentDay;
				Acq.Purpose.Hour = Hour;
				bChanged = true;
			}
		}
	}
	if (bChanged)
	{
		Save();
	}
}

FVillageAcquaintance UVillageMemorySubsystem::GetAcquaintance(const FString& NpcId, const FString& TargetId) const
{
	if (const FVillageNPCRecord* R = Records.Find(NpcId))
	{
		if (const FVillageAcquaintance* A = R->Acquaintances.Find(TargetId))
		{
			return *A;
		}
		if (const FVillageRelationship* Rel = R->Relationships.Find(TargetId); Rel && Rel->LastInteractionDay > 0)
		{
			FVillageAcquaintance Derived;
			Derived.FirstMetDay = Rel->LastInteractionDay;
			Derived.LastMetDay = Rel->LastInteractionDay;
			Derived.Conversations = 1;
			return Derived;
		}
	}
	return FVillageAcquaintance();
}

FString UVillageMemorySubsystem::FieldWhen(const FString& NpcId, const FVillageAcquaintanceField& Field) const
{
	const double* Since = ConversationStart.Find(NpcId);
	const bool bNow = Since && Field.Hour >= 0.0f && TimeKey(Field.Day, Field.Hour) >= *Since - 1e-3;
	return VillagePrompts::When(Field.Day > 0 ? Field.Day : CurrentDay, CurrentDay, bNow);
}

bool UVillageMemorySubsystem::ShareAcquaintance(const FString& TellerId, const FString& ListenerId, const FString& TargetId)
{
	if (TellerId.IsEmpty() || ListenerId.IsEmpty() || TellerId == ListenerId)
	{
		return false;
	}
	const FVillageAcquaintance From = GetAcquaintance(TellerId, TargetId);
	if (!From.Name.IsKnown() && !From.Origin.IsKnown() && !From.Purpose.IsKnown())
	{
		return false;
	}
	FVillageAcquaintance& To = Records.FindOrAdd(ListenerId).Acquaintances.FindOrAdd(TargetId);
	bool bMoved = false;
	auto Pass = [&](const FVillageAcquaintanceField& Src, FVillageAcquaintanceField& Dst)
	{
		if (Src.IsKnown() && !Dst.IsKnown())
		{
			Dst.Value = Src.Value;
			Dst.Source = TellerId;
			Dst.Day = CurrentDay;
			Dst.Hour = Hour;
			bMoved = true;
		}
	};
	Pass(From.Name, To.Name);
	Pass(From.Origin, To.Origin);
	Pass(From.Purpose, To.Purpose);
	if (bMoved)
	{
		Save();
	}
	return bMoved;
}

void UVillageMemorySubsystem::MarkSpokeWithPlayer(const FString& NpcId)
{
	Records.FindOrAdd(NpcId).LastSpoke = TimeKey(CurrentDay, Hour);
	Save();
}

bool UVillageMemorySubsystem::NewsForPlayer(const FString& NpcId, int32 MinImportance, FString& OutFact, int32& OutImportance) const
{
	const FVillageNPCRecord* Rec = Records.Find(NpcId);
	if (!Rec)
	{
		return false;
	}
	const FVillageMemoryFact* Best = nullptr;
	for (const FVillageMemoryFact& F : Rec->Facts)
	{
		if (F.Hour < 0.0f || F.Importance < MinImportance || TimeKey(F.Day, F.Hour) <= Rec->LastSpoke)
		{
			continue;
		}
		if (!Best || F.Importance > Best->Importance || (F.Importance == Best->Importance && TimeKey(F.Day, F.Hour) > TimeKey(Best->Day, Best->Hour)))
		{
			Best = &F;
		}
	}
	if (!Best)
	{
		return false;
	}
	OutFact = Best->Fact;
	OutImportance = Best->Importance;
	return true;
}

void UVillageMemorySubsystem::Load()
{
	FString Text;
	VillageSave::Recover(); // finish or discard a save a crash interrupted, before reading (spec W2)
	if (!FFileHelper::LoadFileToString(Text, *SavePath()))
	{
		return;
	}
	TSharedPtr<FJsonObject> Root;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
	{
		UE_LOG(LogVillageMemory, Warning, TEXT("npc_memory.json is unreadable; starting with empty memory"));
		return;
	}
	CurrentDay = FMath::Max(1, static_cast<int32>(Root->GetNumberField(TEXT("day"))));
	double SavedHour = 0.0;
	if (Root->TryGetNumberField(TEXT("hour"), SavedHour))
	{
		Hour = static_cast<float>(FMath::Fmod(SavedHour, 24.0));
	}
	const TSharedPtr<FJsonObject>* Npcs = nullptr;
	if (!Root->TryGetObjectField(TEXT("npcs"), Npcs))
	{
		return;
	}
	for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*Npcs)->Values)
	{
		const TSharedPtr<FJsonObject> N = P.Value->AsObject();
		if (!N.IsValid())
		{
			continue;
		}
		FVillageNPCRecord& Rec = Records.FindOrAdd(P.Key);
		N->TryGetNumberField(TEXT("last_spoke_with_player"), Rec.LastSpoke);
		const TArray<TSharedPtr<FJsonValue>>* Facts = nullptr;
		if (N->TryGetArrayField(TEXT("episodic_memory"), Facts))
		{
			for (const TSharedPtr<FJsonValue>& V : *Facts)
			{
				const TSharedPtr<FJsonObject> O = V->AsObject();
				FVillageMemoryFact F;
				if (O.IsValid() && O->TryGetStringField(TEXT("fact"), F.Fact))
				{
					F.Day = static_cast<int32>(O->GetNumberField(TEXT("day")));
					double FH = -1.0;
					F.Hour = O->TryGetNumberField(TEXT("hour"), FH) ? static_cast<float>(FH) : -1.0f;
					F.Importance = static_cast<int32>(O->GetNumberField(TEXT("importance")));
					double Num = 0.0;
					if (O->TryGetNumberField(TEXT("valence"), Num)) F.Valence = static_cast<int32>(Num);
					if (O->TryGetNumberField(TEXT("hops"), Num)) F.Hops = static_cast<int32>(Num);
					O->TryGetStringField(TEXT("source"), F.Source);
					O->TryGetStringField(TEXT("origin"), F.Origin);
					O->TryGetStringField(TEXT("about"), F.About);
					O->TryGetStringField(TEXT("to"), F.To);
					O->TryGetStringField(TEXT("message"), F.Message);
					if (F.Origin.IsEmpty()) F.Origin = F.Fact;
					Rec.Facts.Add(F);
				}
			}
		}
		const TSharedPtr<FJsonObject>* Rels = nullptr;
		if (N->TryGetObjectField(TEXT("relationships"), Rels))
		{
			for (const TPair<FString, TSharedPtr<FJsonValue>>& R : (*Rels)->Values)
			{
				const TSharedPtr<FJsonObject> O = R.Value->AsObject();
				if (O.IsValid())
				{
					FVillageRelationship Rel;
					Rel.Trust = static_cast<int32>(O->GetNumberField(TEXT("trust")));
					Rel.LastInteractionDay = static_cast<int32>(O->GetNumberField(TEXT("last_interaction_day")));
					Rel.WordGainDay = static_cast<int32>(O->GetNumberField(TEXT("word_gain_day")));
					Rel.WordGainToday = static_cast<int32>(O->GetNumberField(TEXT("word_gain_today")));
					Rec.Relationships.Add(R.Key, Rel);
				}
			}
		}
		const TSharedPtr<FJsonObject>* Acqs = nullptr;
		if (N->TryGetObjectField(TEXT("acquaintances"), Acqs))
		{
			auto ReadField = [](const TSharedPtr<FJsonObject>& O, const TCHAR* Key, FVillageAcquaintanceField& Out)
			{
				const TSharedPtr<FJsonObject>* FO = nullptr;
				if (O.IsValid() && O->TryGetObjectField(Key, FO) && FO && (*FO).IsValid())
				{
					(*FO)->TryGetStringField(TEXT("value"), Out.Value);
					(*FO)->TryGetStringField(TEXT("source"), Out.Source);
					double D = 0.0, H = -1.0;
					if ((*FO)->TryGetNumberField(TEXT("day"), D)) Out.Day = static_cast<int32>(D);
					if ((*FO)->TryGetNumberField(TEXT("hour"), H)) Out.Hour = static_cast<float>(H);
				}
			};
			for (const TPair<FString, TSharedPtr<FJsonValue>>& A : (*Acqs)->Values)
			{
				const TSharedPtr<FJsonObject> AO = A.Value->AsObject();
				if (AO.IsValid())
				{
					FVillageAcquaintance Acq;
					double Num = 0.0;
					if (AO->TryGetNumberField(TEXT("first_met_day"), Num)) Acq.FirstMetDay = static_cast<int32>(Num);
					if (AO->TryGetNumberField(TEXT("last_met_day"), Num)) Acq.LastMetDay = static_cast<int32>(Num);
					if (AO->TryGetNumberField(TEXT("conversations"), Num)) Acq.Conversations = static_cast<int32>(Num);
					ReadField(AO, TEXT("name"), Acq.Name);
					ReadField(AO, TEXT("origin"), Acq.Origin);
					ReadField(AO, TEXT("purpose"), Acq.Purpose);
					Rec.Acquaintances.Add(A.Key, Acq);
				}
			}
		}
		for (const TPair<FString, FVillageRelationship>& R : Rec.Relationships)
		{
			if (!Rec.Acquaintances.Contains(R.Key) && R.Value.LastInteractionDay > 0)
			{
				FVillageAcquaintance Derived;
				Derived.FirstMetDay = R.Value.LastInteractionDay;
				Derived.LastMetDay = R.Value.LastInteractionDay;
				Derived.Conversations = 1;
				Rec.Acquaintances.Add(R.Key, Derived);
			}
		}
	}
	UE_LOG(LogVillageMemory, Log, TEXT("loaded NPC memory for %d NPCs (day %d)"), Records.Num(), CurrentDay);
}
