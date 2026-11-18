#include "VillageCapabilities.h"

#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "HAL/IConsoleManager.h"
#include "VillageData.h"
#include "VillageInventorySubsystem.h"
#include "VillageLife.h"
#include "VillageQuestSubsystem.h"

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

FString VillageCapabilities::Menu(const FString& Name)
{
	const FString Line = VillageData::Str(VillageData::Json(CapsFile), TEXT("menu_line"), CapsFile, TEXT("{id} ({menu})"));
	TArray<FString> Parts;
	for (const FString& Id : Enabled())
	{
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
	/** Resolves the capability's target into Out (place, items, said). Mirrors _target. */
	void ResolveTarget(VillageCapabilities::FResolved& Out, const FString& TType, const FString& Target, const FString& Line, const UVillageInventorySubsystem* Inv)
	{
		if (TType == TEXT("place") || TType == TEXT("food_place"))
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
	const UVillageInventorySubsystem* Inv, const UVillageQuestSubsystem* Quests)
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
	ResolveTarget(Out, VillageData::Str(C, TEXT("target"), CapsFile), Target, Line, Inv);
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
		const VillageCapabilities::FResolved R = VillageCapabilities::Resolve(P[0], P[1], P[2], P[3].TrimStartAndEnd() == TEXT("1"), Inv, Quests);
		TArray<FString> Items;
		for (const TPair<FString, int32>& I : R.Items)
		{
			Items.Add(FString::Printf(TEXT("%s:%d"), *I.Key, I.Value));
		}
		UE_LOG(LogVillageCapabilities, Log, TEXT("[village.ResolveRequest] %s => %s|%s|%s|%s|%s|%s"), *FString::Join(Args, TEXT(" ")), *R.Cap, *R.Place,
			*FString::Join(Items, TEXT(",")), *R.Said, *R.Source, *R.TradeLine);
	}));
