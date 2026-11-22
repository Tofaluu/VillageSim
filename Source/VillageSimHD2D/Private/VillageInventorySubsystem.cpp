#include "VillageInventorySubsystem.h"

#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "VillageSave.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageInventory, Log, All);

namespace
{
	FString InventoryStatePath()
	{
		return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Village"), TEXT("world_state.json"));
	}

	UVillageInventorySubsystem* InvFor(UWorld* World)
	{
		UGameInstance* GI = World ? World->GetGameInstance() : nullptr;
		return GI ? GI->GetSubsystem<UVillageInventorySubsystem>() : nullptr;
	}

	FAutoConsoleCommandWithWorldAndArgs GInvCmd(TEXT("village.Inv"), TEXT("village.Inv [owner]: list an inventory (default player)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVillageInventorySubsystem* I = InvFor(World))
			{
				const FString Owner = Args.Num() > 0 ? Args[0] : TEXT("player");
				UE_LOG(LogVillageInventory, Log, TEXT("%s holds: %s"), *Owner, *I->Contents(Owner));
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GGiveCmd(TEXT("village.Give"), TEXT("village.Give <item> <qty> [owner]: cheat, add items"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UVillageInventorySubsystem* I = InvFor(World);
			if (I && Args.Num() >= 2 && I->HasItem(Args[0]))
			{
				I->Add(Args.Num() > 2 ? Args[2] : TEXT("player"), Args[0], FCString::Atoi(*Args[1]));
			}
		}));
}

void UVillageInventorySubsystem::Tokenize(const FString& Line, TArray<FString>& Out)
{
	FString Cur;
	for (const TCHAR C : Line.ToLower())
	{
		if ((C >= TEXT('a') && C <= TEXT('z')) || (C >= TEXT('0') && C <= TEXT('9')) || C == TEXT('\''))
		{
			Cur.AppendChar(C);
		}
		else if (!Cur.IsEmpty())
		{
			Out.Add(Cur);
			Cur.Reset();
		}
	}
	if (!Cur.IsEmpty())
	{
		Out.Add(Cur);
	}
}

int32 UVillageInventorySubsystem::ExplicitQuantity(const FString& Line, int32 Default) const
{
	TArray<FString> Toks;
	Tokenize(Line, Toks);
	for (const FString& T : Toks)
	{
		if (T.IsNumeric()) return FCString::Atoi(*T);
		if (T != TEXT("a") && T != TEXT("an"))
		{
			if (const int32* N = NumberWords.Find(T)) return *N;
		}
	}
	return Default;
}

void UVillageInventorySubsystem::LoadCatalogue()
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("data"), TEXT("items.json")))
		|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
	{
		UE_LOG(LogVillageInventory, Error, TEXT("data/items.json is missing or unreadable: there are no items"));
		return;
	}

	const TSharedPtr<FJsonObject>* Items = nullptr;
	if (Root->TryGetObjectField(TEXT("items"), Items))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*Items)->Values)
		{
			const TSharedPtr<FJsonObject> O = P.Value->AsObject();
			if (!O.IsValid())
			{
				continue;
			}
			FItemDef Def;
			O->TryGetStringField(TEXT("name"), Def.Name);
			Def.Value = static_cast<int32>(O->GetNumberField(TEXT("value")));
			Catalogue.Add(P.Key, Def);
			const TArray<TSharedPtr<FJsonValue>>* As = nullptr;
			if (O->TryGetArrayField(TEXT("aliases"), As))
			{
				for (const TSharedPtr<FJsonValue>& A : *As)
				{
					TArray<FString> Toks;
					Tokenize(A->AsString(), Toks);
					Aliases.Add({Toks, P.Key});
				}
			}
		}
		Aliases.StableSort([](const TPair<TArray<FString>, FString>& A, const TPair<TArray<FString>, FString>& B) { return A.Key.Num() > B.Key.Num(); });
	}

	const TSharedPtr<FJsonObject>* Nw = nullptr;
	if (Root->TryGetObjectField(TEXT("number_words"), Nw))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*Nw)->Values)
		{
			NumberWords.Add(P.Key, static_cast<int32>(P.Value->AsNumber()));
		}
	}

	auto ReadList = [](const TSharedPtr<FJsonObject>& Obj, const TCHAR* Field, TArray<FString>& Out)
	{
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		if (Obj->TryGetArrayField(Field, Arr))
		{
			for (const TSharedPtr<FJsonValue>& V : *Arr)
			{
				Out.Add(V->AsString());
			}
		}
	};
	const TSharedPtr<FJsonObject>* Gift = nullptr;
	if (Root->TryGetObjectField(TEXT("gift"), Gift))
	{
		ReadList(*Gift, TEXT("verbs"), GiftVerbs);
		ReadList(*Gift, TEXT("phrases"), GiftPhrases);
		ReadList(*Gift, TEXT("request_phrases"), RequestPhrases);
		ReadList(*Gift, TEXT("promise_words"), PromiseWords);
		ReadList(*Gift, TEXT("question_words"), QuestionWords);
		(*Gift)->TryGetStringField(TEXT("just_now_verified"), NoteVerified);
		(*Gift)->TryGetStringField(TEXT("just_now_unverified"), NoteUnverified);
		(*Gift)->TryGetStringField(TEXT("fact_verified"), FactVerified);
		FactImportance = static_cast<int32>((*Gift)->GetNumberField(TEXT("fact_importance")));
		ValueDivisor = FMath::Max(1, static_cast<int32>((*Gift)->GetNumberField(TEXT("value_divisor"))));
		MaxGiftTrust = static_cast<int32>((*Gift)->GetNumberField(TEXT("max_trust")));
	}

	// starting inventories (overridden by a saved world)
	const TSharedPtr<FJsonObject>* Start = nullptr;
	if (Root->TryGetObjectField(TEXT("start_inventory"), Start))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& Owner : (*Start)->Values)
		{
			const TSharedPtr<FJsonObject> O = Owner.Value->AsObject();
			if (!O.IsValid())
			{
				continue;
			}
			TMap<FString, int32>& Inv = Inventories.FindOrAdd(Owner.Key);
			for (const TPair<FString, TSharedPtr<FJsonValue>>& It : O->Values)
			{
				Inv.Add(It.Key, static_cast<int32>(It.Value->AsNumber()));
			}
		}
	}
}

void UVillageInventorySubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	LoadCatalogue();
	Load();
	UE_LOG(LogVillageInventory, Log, TEXT("%d items, %d aliases, %d inventories; player holds: %s"), Catalogue.Num(), Aliases.Num(), Inventories.Num(),
		*Contents(TEXT("player")));
}

int32 UVillageInventorySubsystem::Count(const FString& Owner, const FString& Item) const
{
	const TMap<FString, int32>* Inv = Inventories.Find(Owner);
	const int32* N = Inv ? Inv->Find(Item) : nullptr;
	return N ? *N : 0;
}

void UVillageInventorySubsystem::Add(const FString& Owner, const FString& Item, int32 Qty)
{
	TMap<FString, int32>& Inv = Inventories.FindOrAdd(Owner);
	const int32 NewCount = FMath::Max(0, Inv.FindOrAdd(Item) + Qty);
	if (NewCount == 0)
	{
		Inv.Remove(Item);
	}
	else
	{
		Inv[Item] = NewCount;
	}
	Save();
}

bool UVillageInventorySubsystem::Transfer(const FString& Src, const FString& Dst, const FString& Item, int32 Qty)
{
	if (Qty <= 0 || Count(Src, Item) < Qty)
	{
		return false;
	}
	Add(Src, Item, -Qty);
	Add(Dst, Item, Qty);
	UE_LOG(LogVillageInventory, Log, TEXT("%s -> %s: %s"), *Src, *Dst, *ItemName(Item, Qty));
	return true;
}

int32 UVillageInventorySubsystem::ItemValue(const FString& Item) const
{
	const FItemDef* D = Catalogue.Find(Item);
	return D ? D->Value : 0;
}

int32 UVillageInventorySubsystem::GiftTrust(int32 TotalValue) const
{
	return FMath::Clamp(TotalValue / ValueDivisor, 1, MaxGiftTrust);
}

bool UVillageInventorySubsystem::IsGiftLine(const FString& Line) const
{
	TArray<FString> Toks;
	Tokenize(Line, Toks);
	const FString Padded = TEXT(" ") + FString::Join(Toks, TEXT(" ")) + TEXT(" ");

	// a question or an offer is never a handover, whatever verb it contains (spec S10)
	if (Line.TrimEnd().EndsWith(TEXT("?")) || (Toks.Num() > 0 && QuestionWords.Contains(Toks[0])))
	{
		return false;
	}
	for (const FString& P : RequestPhrases)
	{
		if (Padded.Contains(TEXT(" ") + P + TEXT(" ")))
		{
			return false; // asking the NPC for something
		}
	}
	for (const FString& W : PromiseWords)
	{
		if (Toks.Contains(W))
		{
			return false; // a promise or a plan: nothing changes hands until the player actually gives it
		}
	}
	for (const FString& V : GiftVerbs)
	{
		if (Toks.Contains(V))
		{
			return true;
		}
	}
	for (const FString& P : GiftPhrases)
	{
		if (Padded.Contains(TEXT(" ") + P + TEXT(" ")))
		{
			return true;
		}
	}
	return false;
}

TArray<TPair<FString, int32>> UVillageInventorySubsystem::MentionedItems(const FString& Line) const
{
	TArray<FString> Toks;
	Tokenize(Line, Toks);

	// items named in the line, longest alias first, each token used once
	TArray<bool> Used;
	Used.Init(false, Toks.Num());
	struct FFound { int32 Pos; FString Item; int32 Qty; };
	TArray<FFound> Found;
	for (const TPair<TArray<FString>, FString>& A : Aliases)
	{
		const int32 N = A.Key.Num();
		for (int32 i = 0; i + N <= Toks.Num(); ++i)
		{
			bool bMatch = true;
			for (int32 k = 0; k < N && bMatch; ++k)
			{
				bMatch = Toks[i + k] == A.Key[k] && !Used[i + k];
			}
			if (!bMatch)
			{
				continue;
			}
			for (int32 k = 0; k < N; ++k)
			{
				Used[i + k] = true;
			}
			int32 Qty = 1;
			for (int32 Back = 1; Back <= 2 && i - Back >= 0; ++Back)
			{
				const FString& T = Toks[i - Back];
				if (T.IsNumeric())
				{
					Qty = FCString::Atoi(*T);
					break;
				}
				if (const int32* NW = NumberWords.Find(T))
				{
					Qty = *NW;
					break;
				}
			}
			Found.Add({i, A.Value, Qty});
		}
	}
	Found.Sort([](const FFound& X, const FFound& Y) { return X.Pos < Y.Pos; });
	TArray<TPair<FString, int32>> Items;
	for (const FFound& F : Found)
	{
		bool bMerged = false;
		for (TPair<FString, int32>& It : Items)
		{
			if (It.Key == F.Item)
			{
				It.Value += F.Qty;
				bMerged = true;
			}
		}
		if (!bMerged)
		{
			Items.Add({F.Item, F.Qty});
		}
	}
	return Items;
}

FVillageGift UVillageInventorySubsystem::ParseGift(const FString& Line, const FString& Giver) const
{
	FVillageGift Result;
	if (!IsGiftLine(Line))
	{
		return Result;
	}
	return MakeGift(MentionedItems(Line), Giver);
}

FVillageGift UVillageInventorySubsystem::MakeGift(const TArray<TPair<FString, int32>>& Items, const FString& Giver) const
{
	FVillageGift Result;
	Result.Items = Items;
	if (Items.Num() == 0)
	{
		return Result;
	}
	Result.bVerified = true;
	for (const TPair<FString, int32>& It : Result.Items)
	{
		Result.bVerified &= It.Value > 0 && Count(Giver, It.Key) >= It.Value;
		Result.Value += ItemValue(It.Key) * It.Value;
	}
	return Result;
}

TArray<FString> UVillageInventorySubsystem::ItemsOf(const FString& Owner) const
{
	TArray<FString> Out;
	if (const TMap<FString, int32>* Inv = Inventories.Find(Owner))
	{
		for (const TPair<FString, int32>& P : *Inv)
		{
			if (P.Value > 0)
			{
				Out.Add(P.Key);
			}
		}
	}
	Out.Sort();
	return Out;
}

FString UVillageInventorySubsystem::ItemName(const FString& Item, int32 Qty) const
{
	const FItemDef* D = Catalogue.Find(Item);
	const FString N = D ? D->Name : Item;
	if (Qty == 1)
	{
		return N;
	}
	FString Plural;
	if (N == TEXT("loaf of bread")) Plural = TEXT("loaves of bread");
	else if (N == TEXT("mug of ale")) Plural = TEXT("mugs of ale");
	else if (N == TEXT("sack of grain")) Plural = TEXT("sacks of grain");
	else if (N == TEXT("bundle of nails")) Plural = TEXT("bundles of nails");
	else if (N.EndsWith(TEXT("ore")) || N.EndsWith(TEXT("charcoal"))) Plural = N;
	else Plural = N + TEXT("s");
	return FString::Printf(TEXT("%d %s"), Qty, *Plural);
}

FString UVillageInventorySubsystem::Describe(const TArray<TPair<FString, int32>>& Items) const
{
	TArray<FString> Parts;
	for (const TPair<FString, int32>& It : Items)
	{
		Parts.Add(ItemName(It.Key, It.Value));
	}
	return FString::Join(Parts, TEXT(", "));
}

FString UVillageInventorySubsystem::GiftNote(bool bVerified, const TArray<TPair<FString, int32>>& Items) const
{
	return (bVerified ? NoteVerified : NoteUnverified).Replace(TEXT("{items}"), *Describe(Items));
}

FString UVillageInventorySubsystem::GiftFact(const TArray<TPair<FString, int32>>& Items) const
{
	return FactVerified.Replace(TEXT("{items}"), *Describe(Items));
}

FString UVillageInventorySubsystem::Contents(const FString& Owner) const
{
	const TMap<FString, int32>* Inv = Inventories.Find(Owner);
	if (!Inv || Inv->Num() == 0)
	{
		return TEXT("nothing");
	}
	TArray<FString> Parts;
	for (const TPair<FString, int32>& It : *Inv)
	{
		Parts.Add(It.Value == 1 ? TEXT("1 ") + ItemName(It.Key, 1) : ItemName(It.Key, It.Value)); // always show the count
	}
	Parts.Sort();
	return FString::Join(Parts, TEXT(", "));
}

void UVillageInventorySubsystem::Save() const
{
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	TSharedRef<FJsonObject> Invs = MakeShared<FJsonObject>();
	for (const TPair<FString, TMap<FString, int32>>& O : Inventories)
	{
		TSharedRef<FJsonObject> Items = MakeShared<FJsonObject>();
		for (const TPair<FString, int32>& It : O.Value)
		{
			Items->SetNumberField(It.Key, It.Value);
		}
		Invs->SetObjectField(O.Key, Items);
	}
	Root->SetObjectField(TEXT("inventories"), Invs);
	FString Text;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Text));
	VillageSave::Stage(InventoryStatePath(), Text); // written with the other files at the end of the frame (spec W1)
}

void UVillageInventorySubsystem::ResetAll()
{
	// LoadCatalogue appends to these, so start from empty; it also lays down the starting inventories
	Catalogue.Reset();
	Aliases.Reset();
	NumberWords.Reset();
	GiftVerbs.Reset();
	GiftPhrases.Reset();
	RequestPhrases.Reset();
	PromiseWords.Reset();
	QuestionWords.Reset();
	Inventories.Reset();
	LoadCatalogue();
	Save();
}

void UVillageInventorySubsystem::Load()
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	VillageSave::Recover(); // finish or discard a save a crash interrupted, before reading (spec W2)
	if (!FFileHelper::LoadFileToString(Text, *InventoryStatePath()) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
	{
		return;
	}
	const TSharedPtr<FJsonObject>* Invs = nullptr;
	if (!Root->TryGetObjectField(TEXT("inventories"), Invs))
	{
		return;
	}
	Inventories.Reset();
	for (const TPair<FString, TSharedPtr<FJsonValue>>& O : (*Invs)->Values)
	{
		const TSharedPtr<FJsonObject> Items = O.Value->AsObject();
		if (!Items.IsValid())
		{
			continue;
		}
		TMap<FString, int32>& Inv = Inventories.FindOrAdd(O.Key);
		for (const TPair<FString, TSharedPtr<FJsonValue>>& It : Items->Values)
		{
			Inv.Add(It.Key, static_cast<int32>(It.Value->AsNumber()));
		}
	}
}
