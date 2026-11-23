#include "VillageCapabilities.h"

#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "HAL/IConsoleManager.h"
#include "VillageData.h"
#include "VillageInventorySubsystem.h"
#include "VillageLife.h"
#include "VillageQuestSubsystem.h"
#include "VillageCharacter.h"
#include "EngineUtils.h"
#include "Internationalization/Regex.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageCapabilities, Log, All);

namespace
{
	const TCHAR* CapsFile = TEXT("data/capabilities.json");

	TSharedPtr<FJsonObject> Caps()
	{
		return VillageData::Obj(VillageData::Json(CapsFile), TEXT("capabilities"), CapsFile);
	}

	int32 Typo(const TCHAR* Key)
	{
		return static_cast<int32>(VillageData::Num(VillageData::Obj(VillageData::Json(CapsFile), TEXT("typo"), CapsFile), Key, CapsFile));
	}

	/** Place and item words of at least typo.min_len letters, sorted (the Python list is sorted the same way). */
	TArray<FString> Vocab(const UVillageInventorySubsystem* Inv)
	{
		const int32 MinLen = Typo(TEXT("min_len"));
		TArray<FString> Words = FVillageLife::PlaceWords();
		if (Inv)
		{
			for (const FString& W : Inv->AliasWords())
			{
				Words.AddUnique(W);
			}
		}
		Words.RemoveAll([MinLen](const FString& W) { return W.Len() < MinLen; });
		Words.Sort([](const FString& A, const FString& B) { return FCString::Strcmp(*A, *B) < 0; });
		return Words;
	}

	/** The villager a text names (a word of its name that is not a skip word, or a role word), or "". Mirrors _person_in. */
	FString PersonIn(const FString& Text, const TArray<VillageCapabilities::FPerson>& People)
	{
		TArray<FString> Toks;
		UVillageInventorySubsystem::Tokenize(Text, Toks);
		const TArray<FString> Skip = FVillageLife::SkipWords();
		for (const VillageCapabilities::FPerson& P : People)
		{
			TArray<FString> Words;
			UVillageInventorySubsystem::Tokenize(P.Name, Words);
			Words.RemoveAll([&Skip](const FString& W) { return Skip.Contains(W); });
			for (const FString& R : P.Roles)
			{
				Words.Add(R.ToLower());
			}
			for (const FString& W : Words)
			{
				if (Toks.Contains(W))
				{
					return P.Id;
				}
			}
		}
		return FString();
	}

	/** Typos of villagers' names or roles corrected (as Correct does for places and items). Mirrors _correct_people. */
	FString CorrectPeople(const FString& Text, const TArray<VillageCapabilities::FPerson>& People)
	{
		const int32 MinLen = Typo(TEXT("min_len"));
		TArray<FString> Words;
		for (const VillageCapabilities::FPerson& P : People)
		{
			TArray<FString> N;
			UVillageInventorySubsystem::Tokenize(P.Name, N);
			for (const FString& W : N)
			{
				Words.AddUnique(W);
			}
			for (const FString& R : P.Roles)
			{
				Words.AddUnique(R.ToLower());
			}
		}
		Words.RemoveAll([MinLen](const FString& W) { return W.Len() < MinLen; });
		Words.Sort([](const FString& A, const FString& B) { return FCString::Strcmp(*A, *B) < 0; });
		TArray<FString> Toks;
		UVillageInventorySubsystem::Tokenize(Text, Toks);
		for (FString& T : Toks)
		{
			if (T.Len() < MinLen || Words.Contains(T))
			{
				continue;
			}
			FString Best;
			int32 BestE = MAX_int32;
			for (const FString& W : Words)
			{
				if (VillageCapabilities::Near(T, W) && VillageCapabilities::Edits(T, W) < BestE)
				{
					Best = W;
					BestE = VillageCapabilities::Edits(T, W);
				}
			}
			T = Best.IsEmpty() ? T : Best;
		}
		return FString::Join(Toks, TEXT(" "));
	}

	/** Spec A6: the villager a capability's phrases name in the line, or "". Mirrors _phrase_person. */
	FString PhrasePerson(const FString& Line, const TSharedPtr<FJsonObject>& C, const TArray<VillageCapabilities::FPerson>& People)
	{
		TArray<FString> Phrases, Pronouns;
		C->TryGetStringArrayField(TEXT("phrases"), Phrases);
		C->TryGetStringArrayField(TEXT("pronouns"), Pronouns);
		if (Phrases.Num() == 0)
		{
			return FString();
		}
		TArray<FString> Toks;
		UVillageInventorySubsystem::Tokenize(People.Num() ? CorrectPeople(Line, People) : Line.ToLower(), Toks);
		const TArray<FString> Skip = FVillageLife::SkipWords();
		for (const FString& Phrase : Phrases)
		{
			TArray<FString> P;
			Phrase.ParseIntoArrayWS(P);
			for (int32 i = 0; i < Toks.Num(); ++i)
			{
				int32 j = i;
				bool bOk = true;
				FString Who;
				for (const FString& W : P)
				{
					if (W == TEXT("{person}"))
					{
						while (j < Toks.Num() && Skip.Contains(Toks[j]))
						{
							++j;
						}
						Who = j < Toks.Num() ? PersonIn(Toks[j], People) : FString();
						if (Who.IsEmpty() && People.Num() == 1 && j + 1 < Toks.Num() && Toks[j] == TEXT("other")
							&& (Toks[j + 1] == TEXT("villager") || Toks[j + 1] == TEXT("person") || Toks[j + 1] == TEXT("one")))
						{
							Who = People[0].Id;
							++j;
						}
						bOk = !Who.IsEmpty();
					}
					else if (W == TEXT("{pronoun}"))
					{
						bOk = j < Toks.Num() && Pronouns.Contains(Toks[j]);
						Who = bOk ? PersonIn(FString::Join(Toks, TEXT(" ")), People) : FString();
						bOk = bOk && !Who.IsEmpty();
					}
					else
					{
						bOk = j < Toks.Num() && Toks[j] == W;
					}
					if (!bOk)
					{
						break;
					}
					++j;
				}
				if (bOk && !Who.IsEmpty())
				{
					return Who;
				}
			}
		}
		return FString();
	}

	TMap<FString, VillageCapabilities::FHandler>& Handlers()
	{
		static TMap<FString, VillageCapabilities::FHandler> H;
		return H;
	}

	/** The word a target names when it names nothing known: its last word that is not a skip word. */
	FString SaidOf(const FString& Target)
	{
		TArray<FString> Toks;
		UVillageInventorySubsystem::Tokenize(Target, Toks);
		const TArray<FString> Skip = FVillageLife::SkipWords();
		Toks.RemoveAll([&Skip](const FString& T) { return Skip.Contains(T); });
		return Toks.Num() > 0 ? Toks.Last() : FString();
	}
}

TArray<FString> VillageCapabilities::Enabled()
{
	TArray<FString> Out;
	const TSharedPtr<FJsonObject> C = Caps();
	if (!C.IsValid())
	{
		return Out;
	}
	for (const auto& P : C->Values)
	{
		bool bOn = true;
		P.Value->AsObject()->TryGetBoolField(TEXT("enabled"), bOn);
		if (bOn)
		{
			Out.Add(FString(P.Key));
		}
	}
	return Out;
}

FString VillageCapabilities::Menu(const FString& Name, const TSet<FString>& Excluded)
{
	const FString Line = VillageData::Str(VillageData::Json(CapsFile), TEXT("menu_line"), CapsFile, TEXT("{id} ({menu})"));
	TArray<FString> Parts;
	for (const FString& Id : Enabled())
	{
		if (Excluded.Contains(Id)) { continue; }
		const FString M = VillageData::Str(Caps()->GetObjectField(Id), TEXT("menu"), CapsFile);
		Parts.Add(Line.Replace(TEXT("{id}"), *Id).Replace(TEXT("{menu}"), *M));
	}
	return FString::Join(Parts, TEXT("; ")).Replace(TEXT("{name}"), *Name);
}

FString VillageCapabilities::Note(const FString& Key)
{
	return VillageData::Str(VillageData::Obj(VillageData::Json(CapsFile), TEXT("notes"), CapsFile), Key, CapsFile);
}

int32 VillageCapabilities::Edits(const FString& A, const FString& B)
{
	const int32 N = A.Len(), M = B.Len();
	TArray<int32> D;
	D.SetNumZeroed((N + 1) * (M + 1));
	auto At = [&D, M](int32 i, int32 j) -> int32& { return D[i * (M + 1) + j]; };
	for (int32 i = 0; i <= N; ++i) At(i, 0) = i;
	for (int32 j = 0; j <= M; ++j) At(0, j) = j;
	for (int32 i = 1; i <= N; ++i)
	{
		for (int32 j = 1; j <= M; ++j)
		{
			const int32 C = A[i - 1] == B[j - 1] ? 0 : 1;
			At(i, j) = FMath::Min3(At(i - 1, j) + 1, At(i, j - 1) + 1, At(i - 1, j - 1) + C);
			if (i > 1 && j > 1 && A[i - 1] == B[j - 2] && A[i - 2] == B[j - 1])
			{
				At(i, j) = FMath::Min(At(i, j), At(i - 2, j - 2) + 1);
			}
		}
	}
	return At(N, M);
}

bool VillageCapabilities::Near(const FString& Word, const FString& Known)
{
	const int32 Limit = Known.Len() >= Typo(TEXT("two_from")) ? 2 : 1;
	return Word != Known && FMath::Abs(Word.Len() - Known.Len()) <= Limit && Edits(Word, Known) <= Limit;
}

FString VillageCapabilities::Correct(const FString& Text, const UVillageInventorySubsystem* Inv)
{
	const TArray<FString> V = Vocab(Inv);
	const int32 MinLen = Typo(TEXT("min_len"));
	TArray<FString> Toks;
	UVillageInventorySubsystem::Tokenize(Text, Toks);
	for (FString& T : Toks)
	{
		if (T.Len() < MinLen || V.Contains(T))
		{
			continue;
		}
		FString Best;
		int32 BestE = MAX_int32;
		for (const FString& W : V) // sorted: the first of the nearest wins, as Python's min over (edits, word)
		{
			if (Near(T, W))
			{
				const int32 E = Edits(T, W);
				if (E < BestE)
				{
					Best = W;
					BestE = E;
				}
			}
		}
		if (!Best.IsEmpty())
		{
			T = Best;
		}
	}
	return FString::Join(Toks, TEXT(" "));
}

namespace
{
	/** Spec K1: what a capability's {thing} phrases name: the phrase's words, then the rest of the line names a known item (first) or
	 *  place, typos corrected. Mirrors _phrase_thing. Returns false when no phrase matches or what follows names nothing known. */
	bool PhraseThing(const FString& Line, const TSharedPtr<FJsonObject>& C, const UVillageInventorySubsystem* Inv, TArray<TPair<FString, int32>>& OutItems, FString& OutPlace)
	{
		TArray<FString> Phrases;
		C->TryGetStringArrayField(TEXT("phrases"), Phrases);
		TArray<FString> Toks;
		UVillageInventorySubsystem::Tokenize(VillageCapabilities::Correct(Line, Inv), Toks);
		for (const FString& Phrase : Phrases)
		{
			TArray<FString> P;
			Phrase.ParseIntoArrayWS(P);
			if (P.Num() == 0 || P.Last() != TEXT("{thing}"))
			{
				continue;
			}
			P.Pop();
			for (int32 i = 0; i + P.Num() <= Toks.Num(); ++i)
			{
				bool bMatch = true;
				for (int32 k = 0; bMatch && k < P.Num(); ++k)
				{
					bMatch = Toks[i + k] == P[k];
				}
				if (!bMatch)
				{
					continue;
				}
				TArray<FString> RestToks;
				for (int32 k = i + P.Num(); k < Toks.Num(); ++k)
				{
					RestToks.Add(Toks[k]);
				}
				const FString Rest = FString::Join(RestToks, TEXT(" "));
				OutItems = Inv ? Inv->MentionedItems(Rest) : TArray<TPair<FString, int32>>();
				if (OutItems.Num() > 0)
				{
					return true;
				}
				OutPlace = FVillageLife::PlaceIn(Rest, false);
				if (!OutPlace.IsEmpty())
				{
					return true;
				}
			}
		}
		return false;
	}

	/** Resolves the capability's target into Out (place, items, person, said). Mirrors _target. */
	void ResolveTarget(VillageCapabilities::FResolved& Out, const FString& TType, const FString& Target, const FString& Line, const UVillageInventorySubsystem* Inv,
		const TArray<VillageCapabilities::FPerson>& People = TArray<VillageCapabilities::FPerson>())
	{
		if (TType == TEXT("thing")) // an item first, then a place (spec K1)
		{
			if (Inv)
			{
				Out.Items = Inv->MentionedItems(Target);
				Out.Items = Out.Items.Num() ? Out.Items : Inv->MentionedItems(Line);
				Out.Items = Out.Items.Num() ? Out.Items : Inv->MentionedItems(VillageCapabilities::Correct(Target, Inv));
				Out.Items = Out.Items.Num() ? Out.Items : Inv->MentionedItems(VillageCapabilities::Correct(Line, Inv));
			}
			if (Out.Items.Num() == 0)
			{
				Out.Place = FVillageLife::PlaceIn(Target, false);
				Out.Place = Out.Place.IsEmpty() ? FVillageLife::PlaceIn(VillageCapabilities::Correct(Target, Inv), false) : Out.Place;
				Out.Place = Out.Place.IsEmpty() ? FVillageLife::PlaceIn(Line, false) : Out.Place;
				Out.Place = Out.Place.IsEmpty() ? FVillageLife::PlaceIn(VillageCapabilities::Correct(Line, Inv), false) : Out.Place;
			}
			if (Out.Items.Num() == 0 && Out.Place.IsEmpty())
			{
				Out.Said = SaidOf(Target);
			}
		}
		else if (TType == TEXT("person"))
		{
			Out.Person = PersonIn(Target, People);
			Out.Person = Out.Person.IsEmpty() ? PersonIn(Line, People) : Out.Person;
			Out.Person = Out.Person.IsEmpty() ? PersonIn(CorrectPeople(Target, People), People) : Out.Person;
			Out.Person = Out.Person.IsEmpty() ? PersonIn(CorrectPeople(Line, People), People) : Out.Person;
			if (Out.Person.IsEmpty() && People.Num() == 1)
			{
				static const TCHAR* OnlyOther[] = {TEXT("other villager"), TEXT("other person"), TEXT("other one")};
				for (const TCHAR* Ph : OnlyOther)
				{
					if (Target.Contains(Ph, ESearchCase::IgnoreCase) || Line.Contains(Ph, ESearchCase::IgnoreCase))
					{
						Out.Person = People[0].Id;
						break;
					}
				}
			}
			if (Out.Person.IsEmpty())
			{
				Out.Said = SaidOf(Target);
			}
		}
		else if (TType == TEXT("place") || TType == TEXT("food_place"))
		{
			const bool bFood = TType == TEXT("food_place");
			Out.Place = FVillageLife::PlaceIn(Target, bFood);
			Out.Place = Out.Place.IsEmpty() ? FVillageLife::PlaceIn(Line, bFood) : Out.Place;
			Out.Place = Out.Place.IsEmpty() ? FVillageLife::PlaceIn(VillageCapabilities::Correct(Target, Inv), bFood) : Out.Place;
			Out.Place = Out.Place.IsEmpty() ? FVillageLife::PlaceIn(VillageCapabilities::Correct(Line, Inv), bFood) : Out.Place;
			if (Out.Place.IsEmpty() && TType == TEXT("place"))
			{
				Out.Said = SaidOf(Target);
			}
		}
		else if (TType == TEXT("item") && Inv)
		{
			Out.Items = Inv->MentionedItems(Line);
			Out.Items = Out.Items.Num() ? Out.Items : Inv->MentionedItems(Target);
			Out.Items = Out.Items.Num() ? Out.Items : Inv->MentionedItems(VillageCapabilities::Correct(Line, Inv));
			Out.Items = Out.Items.Num() ? Out.Items : Inv->MentionedItems(VillageCapabilities::Correct(Target, Inv));
			if (Out.Items.Num() == 0)
			{
				Out.Said = SaidOf(Target);
			}
		}
	}

}

VillageCapabilities::FResolved VillageCapabilities::Resolve(const FString& Request, const FString& Target, const FString& Line, bool bPending,
	const UVillageInventorySubsystem* Inv, const UVillageQuestSubsystem* Quests, const TArray<FPerson>& People)
{
	FResolved Out;
	const TArray<FString> On = Enabled();
	// 1. the life together requests in the words ('take me to the old well')
	FString Kind, Place, Said;
	if (FVillageLife::RecogniseRequest(Line, Kind, Place, Said))
	{
		for (const FString& Id : On)
		{
			const TSharedPtr<FJsonObject> C = Caps()->GetObjectField(Id);
			if (VillageData::Str(C, TEXT("handler"), CapsFile) != TEXT("life.") + Kind)
			{
				continue;
			}
			const FString TType = VillageData::Str(C, TEXT("target"), CapsFile);
			Out.Cap = Id;
			Out.Handler = TEXT("life.") + Kind;
			Out.Kind = Kind;
			Out.Place = Place;
			Out.Said = Said;
			Out.Source = TEXT("phrases");
			if (Place.IsEmpty() && TType == TEXT("food_place"))
			{
				ResolveTarget(Out, TType, Target, Line, Inv);
			}
			else if (Place.IsEmpty() && TType == TEXT("place"))
			{
				ResolveTarget(Out, TType, Target, Line, Inv); // no place after the phrase, or a word that may be a typo of one
				Out.Said = !Out.Place.IsEmpty() ? FString() : (!Said.IsEmpty() ? Said : Out.Said);
			}
			return Out;
		}
	}
	// 1b. a capability's own phrases naming a villager ('tell Garrick', 'let the smith know'; spec A6)
	for (const FString& Id : On)
	{
		const TSharedPtr<FJsonObject> C = Caps()->GetObjectField(Id);
		if (VillageData::Str(C, TEXT("target"), CapsFile) == TEXT("thing")) // 'where do i find charcoal', 'wheres teh tavren' (spec K1)
		{
			TArray<TPair<FString, int32>> Items;
			FString ThingPlace;
			if (PhraseThing(Line, C, Inv, Items, ThingPlace))
			{
				Out.Cap = Id;
				Out.Handler = VillageData::Str(C, TEXT("handler"), CapsFile);
				Out.Handler.Split(TEXT("."), nullptr, &Out.Kind);
				Out.Items = Items;
				Out.Place = ThingPlace;
				Out.Source = TEXT("phrases");
				return Out;
			}
			continue;
		}
		const FString Who = PhrasePerson(Line, C, People);
		if (!Who.IsEmpty())
		{
			Out.Cap = Id;
			Out.Handler = VillageData::Str(C, TEXT("handler"), CapsFile);
			Out.Handler.Split(TEXT("."), nullptr, &Out.Kind);
			Out.Person = Who;
			Out.Source = TEXT("phrases");
			return Out;
		}
	}
	// 2. the trade and job rules read the line as written, or with typos of known words corrected: they decide, as before
	if (Quests && Quests->ReadsIntent(Line))
	{
		Out.Source = TEXT("trade");
		return Out;
	}
	const FString Fixed = Correct(Line, Inv);
	if (Quests && Quests->ReadsIntent(Fixed))
	{
		Out.Source = TEXT("trade");
		Out.TradeLine = Fixed;
		return Out;
	}
	// 3. the judge's reading of an enabled capability (a waiting offer keeps its follow-ups with the trade rules, spec T15)
	const FString Req = Request.TrimStartAndEnd().ToLower();
	if (!On.Contains(Req))
	{
		return Out;
	}
	const TSharedPtr<FJsonObject> C = Caps()->GetObjectField(Req);
	const FString Handler = VillageData::Str(C, TEXT("handler"), CapsFile);
	FString System, K;
	Handler.Split(TEXT("."), &System, &K);
	if (bPending && System == TEXT("quests"))
	{
		return Out;
	}
	Out.Cap = Req;
	Out.Handler = Handler;
	Out.Kind = K;
	Out.Source = TEXT("judge");
	ResolveTarget(Out, VillageData::Str(C, TEXT("target"), CapsFile), Target, Line, Inv, People);
	return Out;
}

TArray<VillageCapabilities::FPerson> VillageCapabilities::People(UWorld* World, const FString& Except)
{
	TArray<FPerson> Out;
	const TSharedPtr<FJsonObject> Vs = VillageData::Obj(VillageData::Json(TEXT("data/life.json")), TEXT("villagers"), TEXT("data/life.json"));
	for (TActorIterator<AVillageCharacter> It(World); World && It; ++It)
	{
		if (It->IsPlayerControlled() || It->EntityID.IsEmpty() || It->EntityID == Except)
		{
			continue;
		}
		FPerson P;
		P.Id = It->EntityID;
		P.Name = It->DisplayName;
		const TSharedPtr<FJsonObject>* V = nullptr;
		if (Vs.IsValid() && Vs->TryGetObjectField(It->EntityID, V))
		{
			(*V)->TryGetStringArrayField(TEXT("role_words"), P.Roles);
		}
		Out.Add(P);
	}
	Out.Sort([](const FPerson& A, const FPerson& B) { return A.Id < B.Id; });
	return Out;
}

void VillageCapabilities::RegisterHandler(const FString& System, FHandler Handler)
{
	Handlers().Add(System, MoveTemp(Handler));
}

VillageCapabilities::FHandlerResult VillageCapabilities::Dispatch(const FHandlerArgs& Args)
{
	FString System;
	Args.Asked.Handler.Split(TEXT("."), &System, nullptr);
	const FHandler* H = Handlers().Find(System);
	return H ? (*H)(Args) : FHandlerResult();
}

FString VillageCapabilities::AbilitiesLine()
{
	TArray<FString> Can;
	for (const FString& Id : Enabled())
	{
		Can.Add(VillageData::Str(Caps()->GetObjectField(Id), TEXT("can"), CapsFile));
	}
	return VillageData::Str(VillageData::Json(CapsFile), TEXT("abilities_line"), CapsFile).Replace(TEXT("{abilities}"), *FString::Join(Can, TEXT("; ")));
}

FString VillageCapabilities::CapOf(const FString& Handler)
{
	for (const FString& Id : Enabled())
	{
		if (VillageData::Str(Caps()->GetObjectField(Id), TEXT("handler"), CapsFile) == Handler)
		{
			return Id;
		}
	}
	return FString();
}

TArray<FString> VillageCapabilities::PromiseMismatches(const FString& Text, const TSet<FString>& Backed)
{
	TArray<FString> Out;
	const FString GuardFile = TEXT("prompts/guard.json");
	const TSharedPtr<FJsonObject> G = VillageData::Json(GuardFile);
	if (!G.IsValid())
	{
		return Out;
	}
	TArray<FString> Leads, Unbackable, Speech, Objects;
	G->TryGetStringArrayField(TEXT("promise_leads"), Leads);
	G->TryGetStringArrayField(TEXT("unbackable_verbs"), Unbackable);
	G->TryGetStringArrayField(TEXT("speech_verbs"), Speech);
	G->TryGetStringArrayField(TEXT("speech_objects"), Objects);
	const TSharedPtr<FJsonObject> C = Caps();
	const FString T = Text.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
	for (const FString& Lead : Leads)
	{
		FRegexMatcher M(FRegexPattern(Lead), T);
		while (M.FindNext())
		{
			const FString Verb = M.GetCaptureGroup(1), Obj = M.GetCaptureGroup(2);
			if (Speech.Contains(Verb) && Objects.Contains(Obj))
			{
				continue; // speaking to the player now
			}
			bool bOf = false, bAnyOn = false, bBacked = false;
			for (const auto& P : C->Values)
			{
				const TSharedPtr<FJsonObject> Cap = P.Value->AsObject();
				TArray<FString> Verbs;
				Cap->TryGetStringArrayField(TEXT("promise_verbs"), Verbs);
				if (!Verbs.Contains(Verb))
				{
					continue;
				}
				bool bOn = true;
				Cap->TryGetBoolField(TEXT("enabled"), bOn);
				bOf = true;
				bAnyOn |= bOn;
				bBacked |= bOn && Backed.Contains(FString(P.Key));
			}
			FString Key;
			if (bOf)
			{
				if (bBacked)
				{
					continue;
				}
				Key = bAnyOn ? TEXT("promise_note_uncommitted") : TEXT("promise_note_cannot");
			}
			else if (Unbackable.Contains(Verb))
			{
				Key = TEXT("promise_note_cannot");
			}
			else
			{
				continue;
			}
			Out.AddUnique(VillageData::Str(G, Key, GuardFile).Replace(TEXT("{verb}"), *Verb));
		}
	}
	return Out;
}

// spec A7 parity: village.ResolveRequest request|target|line|pending(0/1)  -> "[village.ResolveRequest] <args> => cap|place|items|said|source"
static FAutoConsoleCommandWithWorldAndArgs GResolveCmd(TEXT("village.ResolveRequest"), TEXT("village.ResolveRequest request|target|line|pending: what the game does with a judged request (tests, spec A7)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		TArray<FString> P;
		FString::Join(Args, TEXT(" ")).ParseIntoArray(P, TEXT("|"), false);
		if (P.Num() < 4)
		{
			return;
		}
		const UVillageInventorySubsystem* Inv = nullptr;
		for (TObjectIterator<UVillageInventorySubsystem> It; It; ++It)
		{
			Inv = *It;
		}
		const UVillageQuestSubsystem* Quests = nullptr;
		for (TObjectIterator<UVillageQuestSubsystem> It; It; ++It)
		{
			Quests = *It;
		}
		const FString Except = P.Num() > 4 ? P[4].TrimStartAndEnd() : FString(); // the villager being spoken to, left out of the people
		const VillageCapabilities::FResolved R = VillageCapabilities::Resolve(P[0], P[1], P[2], P[3].TrimStartAndEnd() == TEXT("1"), Inv, Quests,
			VillageCapabilities::People(World, Except));
		TArray<FString> Items;
		for (const TPair<FString, int32>& I : R.Items)
		{
			Items.Add(FString::Printf(TEXT("%s:%d"), *I.Key, I.Value));
		}
		UE_LOG(LogVillageCapabilities, Log, TEXT("[village.ResolveRequest] %s => %s|%s|%s|%s|%s|%s|%s"), *FString::Join(Args, TEXT(" ")), *R.Cap, *R.Place,
			*FString::Join(Items, TEXT(",")), *R.Said, *R.Source, *R.TradeLine, *R.Person);
	}));

// spec V12 parity: village.Promises backed,caps||text  -> "[village.Promises] <args> => note; note"
static FAutoConsoleCommandWithWorldAndArgs GPromisesCmd(TEXT("village.Promises"), TEXT("village.Promises backed,caps||text: the promise guard's verdict (tests, spec V12)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld*)
	{
		FString All = FString::Join(Args, TEXT(" ")), B, Text;
		if (!All.Split(TEXT("||"), &B, &Text))
		{
			return;
		}
		TArray<FString> Caps;
		B.ParseIntoArray(Caps, TEXT(","), true);
		TSet<FString> Backed;
		for (const FString& K : Caps)
		{
			Backed.Add(K.TrimStartAndEnd());
		}
		UE_LOG(LogVillageCapabilities, Log, TEXT("[village.Promises] %s => %s"), *All, *FString::Join(VillageCapabilities::PromiseMismatches(Text, Backed), TEXT("; ")));
	}));
