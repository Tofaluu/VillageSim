#include "VillageQuests.h"
#include "VillageData.h"

#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageQuestsCore, Log, All);

namespace
{
	const FString QuestsTasksFile = TEXT("data/tasks.json");
	const FString QuestsItemsFile = TEXT("data/items.json");
	const FString QuestsGatherFile = TEXT("data/gather.json");
	const FString QuestsGoodsFile = TEXT("prompts/goods.json");

	void QuestsCoreReadStrings(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Field, TArray<FString>& Out)
	{
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		if (Obj.IsValid() && Obj->TryGetArrayField(Field, Arr))
		{
			for (const TSharedPtr<FJsonValue>& V : *Arr)
			{
				Out.Add(V->AsString());
			}
		}
	}

	void QuestsCoreReadItemMap(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Field, TArray<TPair<FString, int32>>& Out)
	{
		const TSharedPtr<FJsonObject>* M = nullptr;
		if (Obj.IsValid() && Obj->TryGetObjectField(Field, M))
		{
			for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*M)->Values)
			{
				Out.Add({P.Key, static_cast<int32>(P.Value->AsNumber())});
			}
		}
	}

	TSharedPtr<FJsonObject> QuestsCoreNeeds()
	{
		return VillageData::Obj(VillageData::Json(QuestsTasksFile), TEXT("needs"), QuestsTasksFile);
	}

	double QuestsCoreNeedNum(const TCHAR* K)
	{
		return VillageData::Num(QuestsCoreNeeds(), K, QuestsTasksFile);
	}

	TArray<TSharedPtr<FJsonValue>> QuestsCoreNeedsOf(const FString& Npc)
	{
		const TSharedPtr<FJsonObject> V = VillageData::Obj(QuestsCoreNeeds(), TEXT("villagers"), QuestsTasksFile);
		const TArray<TSharedPtr<FJsonValue>>* L = nullptr;
		return V.IsValid() && V->TryGetArrayField(Npc, L) ? *L : TArray<TSharedPtr<FJsonValue>>();
	}

	FString QuestsCoreFill(FString T, std::initializer_list<TPair<const TCHAR*, FString>> Values)
	{
		for (const TPair<const TCHAR*, FString>& V : Values)
		{
			T = T.Replace(*FString::Printf(TEXT("{%s}"), V.Key), *V.Value);
		}
		return T;
	}
}

void FVillageQuests::Tokenize(const FString& Line, TArray<FString>& Out)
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

FVillageQuests::FVillageQuests()
	: bExternalStock(false)
{
	LoadCatalogue();
	Load();
}

FVillageQuests::FVillageQuests(FStockAccess InStock)
	: Stock(MoveTemp(InStock))
	, bExternalStock(true)
{
	Load();
}

void FVillageQuests::LoadCatalogue()
{
	Catalogue.Empty();
	Aliases.Empty();
	NumberWords.Empty();
	GiftVerbs.Empty();
	GiftPhrases.Empty();
	RequestPhrases.Empty();
	PromiseWords.Empty();
	QuestionWords.Empty();
	OwnStock.Empty();

	const TSharedPtr<FJsonObject> Root = VillageData::Json(QuestsItemsFile);
	if (!Root.IsValid())
	{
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
	const TSharedPtr<FJsonObject>* Gift = nullptr;
	if (Root->TryGetObjectField(TEXT("gift"), Gift))
	{
		QuestsCoreReadStrings(*Gift, TEXT("verbs"), GiftVerbs);
		QuestsCoreReadStrings(*Gift, TEXT("phrases"), GiftPhrases);
		QuestsCoreReadStrings(*Gift, TEXT("request_phrases"), RequestPhrases);
		QuestsCoreReadStrings(*Gift, TEXT("promise_words"), PromiseWords);
		QuestsCoreReadStrings(*Gift, TEXT("question_words"), QuestionWords);
	}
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
			TMap<FString, int32>& Inv = OwnStock.FindOrAdd(Owner.Key);
			for (const TPair<FString, TSharedPtr<FJsonValue>>& It : O->Values)
			{
				Inv.Add(It.Key, static_cast<int32>(It.Value->AsNumber()));
			}
		}
	}
}

void FVillageQuests::Load()
{
	Tasks.Empty();
	Trade.Empty();
	Multipliers.Empty();
	IntentWords.Empty();
	IntentPhrases.Empty();
	PricePaysPhrases.Empty();
	Notes.Empty();
	ActionLines.Empty();

	const TSharedPtr<FJsonObject> Root = VillageData::Json(QuestsTasksFile);
	if (!Root.IsValid())
	{
		UE_LOG(LogVillageQuestsCore, Error, TEXT("data/tasks.json is missing or unreadable: no tasks or trade"));
		return;
	}

	const TArray<TSharedPtr<FJsonValue>>* Ts = nullptr;
	if (Root->TryGetArrayField(TEXT("tasks"), Ts))
	{
		for (const TSharedPtr<FJsonValue>& V : *Ts)
		{
			const TSharedPtr<FJsonObject> O = V->AsObject();
			if (!O.IsValid())
			{
				continue;
			}
			FTaskDef T;
			O->TryGetStringField(TEXT("id"), T.Id);
			O->TryGetStringField(TEXT("giver"), T.Giver);
			O->TryGetStringField(TEXT("title"), T.Title);
			O->TryGetStringField(TEXT("offer"), T.Offer);
			QuestsCoreReadItemMap(O, TEXT("requires"), T.Requires);
			QuestsCoreReadItemMap(O, TEXT("reward"), T.Reward);
			T.Trust = static_cast<int32>(O->GetNumberField(TEXT("trust")));
			T.MinTrust = static_cast<int32>(O->GetNumberField(TEXT("min_trust")));
			Tasks.Add(T);
		}
	}

	const TSharedPtr<FJsonObject>* Tr = nullptr;
	if (Root->TryGetObjectField(TEXT("trade"), Tr))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*Tr)->Values)
		{
			const TSharedPtr<FJsonObject> O = P.Value->AsObject();
			if (O.IsValid())
			{
				FTradeRules R;
				QuestsCoreReadStrings(O, TEXT("sells"), R.Sells);
				QuestsCoreReadStrings(O, TEXT("buys"), R.Buys);
				Trade.Add(P.Key, R);
			}
		}
	}

	const TSharedPtr<FJsonObject>* Pr = nullptr;
	if (Root->TryGetObjectField(TEXT("pricing"), Pr))
	{
		RefuseBelow = static_cast<int32>((*Pr)->GetNumberField(TEXT("refuse_below")));
		SellPercent = static_cast<int32>((*Pr)->GetNumberField(TEXT("sell_percent")));
		const TArray<TSharedPtr<FJsonValue>>* Ms = nullptr;
		if ((*Pr)->TryGetArrayField(TEXT("multipliers"), Ms))
		{
			for (const TSharedPtr<FJsonValue>& M : *Ms)
			{
				const TArray<TSharedPtr<FJsonValue>>& Pair = M->AsArray();
				if (Pair.Num() == 2)
				{
					Multipliers.Add({static_cast<int32>(Pair[0]->AsNumber()), static_cast<int32>(Pair[1]->AsNumber())});
				}
			}
		}
	}

	const TSharedPtr<FJsonObject>* In = nullptr;
	if (Root->TryGetObjectField(TEXT("intents"), In))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*In)->Values)
		{
			const TSharedPtr<FJsonObject> O = P.Value->AsObject();
			if (O.IsValid())
			{
				QuestsCoreReadStrings(O, TEXT("words"), IntentWords.FindOrAdd(P.Key));
				QuestsCoreReadStrings(O, TEXT("phrases"), IntentPhrases.FindOrAdd(P.Key));
				if (P.Key == TEXT("ask_price"))
				{
					QuestsCoreReadStrings(O, TEXT("pays_phrases"), PricePaysPhrases);
				}
			}
		}
	}

	const TSharedPtr<FJsonObject>* Nt = nullptr;
	if (Root->TryGetObjectField(TEXT("notes"), Nt))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*Nt)->Values)
		{
			Notes.Add(P.Key, P.Value->AsString());
		}
	}

	const TSharedPtr<FJsonObject>* Al = nullptr;
	if (Root->TryGetObjectField(TEXT("action_lines"), Al))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*Al)->Values)
		{
			FString Line;
			if (!P.Key.StartsWith(TEXT("_")) && P.Value->TryGetString(Line))
			{
				ActionLines.Add(P.Key, Line);
			}
		}
	}

	const TSharedPtr<FJsonObject>* Fa = nullptr;
	if (Root->TryGetObjectField(TEXT("facts"), Fa))
	{
		(*Fa)->TryGetStringField(TEXT("accepted"), FactAccepted);
		(*Fa)->TryGetStringField(TEXT("completed"), FactCompleted);
		(*Fa)->TryGetStringField(TEXT("delivered"), FactDelivered);
	}

	const TSharedPtr<FJsonObject>* Fi = nullptr;
	if (Root->TryGetObjectField(TEXT("fact_importance"), Fi))
	{
		ImportanceAccepted = static_cast<int32>((*Fi)->GetNumberField(TEXT("accepted")));
		ImportanceCompleted = static_cast<int32>((*Fi)->GetNumberField(TEXT("completed")));
		double Imp = ImportanceDelivered;
		(*Fi)->TryGetNumberField(TEXT("delivered"), Imp);
		ImportanceDelivered = static_cast<int32>(Imp);
	}
}

void FVillageQuests::ResetAll()
{
	Status.Empty();
	Progress.Empty();
	Pending.Empty();
	Tasks.RemoveAll([](const FTaskDef& T) { return T.bMade; });
	Used.Empty();
	MadeAcc.Empty();
	MadeInputs.Empty();
}

// ---------- stock access (delegates to UVillageInventorySubsystem in-game, or uses OwnStock headless) ----------
int32 FVillageQuests::StockCount(const FString& Owner, const FString& Item) const
{
	if (bExternalStock)
	{
		return Stock.Count ? Stock.Count(Owner, Item) : 0;
	}
	const TMap<FString, int32>* Inv = OwnStock.Find(Owner);
	const int32* N = Inv ? Inv->Find(Item) : nullptr;
	return N ? *N : 0;
}

void FVillageQuests::StockAdd(const FString& Owner, const FString& Item, int32 Delta)
{
	if (bExternalStock)
	{
		if (Stock.Add) { Stock.Add(Owner, Item, Delta); }
		return;
	}
	TMap<FString, int32>& Inv = OwnStock.FindOrAdd(Owner);
	const int32 NewCount = FMath::Max(0, Inv.FindOrAdd(Item) + Delta);
	if (NewCount == 0)
	{
		Inv.Remove(Item);
	}
	else
	{
		Inv[Item] = NewCount;
	}
}

bool FVillageQuests::StockTransfer(const FString& Src, const FString& Dst, const FString& Item, int32 Qty)
{
	if (bExternalStock)
	{
		return Stock.Transfer ? Stock.Transfer(Src, Dst, Item, Qty) : false;
	}
	if (Qty <= 0 || StockCount(Src, Item) < Qty)
	{
		return false;
	}
	StockAdd(Src, Item, -Qty);
	StockAdd(Dst, Item, Qty);
	return true;
}

int32 FVillageQuests::ItemValue(const FString& Item) const
{
	if (bExternalStock)
	{
		return Stock.ItemValue ? Stock.ItemValue(Item) : 1;
	}
	const FItemDef* D = Catalogue.Find(Item);
	return D ? D->Value : 0;
}

FString FVillageQuests::ItemName(const FString& Item, int32 Qty) const
{
	if (bExternalStock)
	{
		return Stock.ItemName ? Stock.ItemName(Item, Qty) : Item;
	}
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

FString FVillageQuests::Describe(const TArray<TPair<FString, int32>>& Items) const
{
	if (bExternalStock)
	{
		return Stock.Describe ? Stock.Describe(Items) : FString();
	}
	TArray<FString> Parts;
	for (const TPair<FString, int32>& It : Items)
	{
		Parts.Add(ItemName(It.Key, It.Value));
	}
	return FString::Join(Parts, TEXT(", "));
}

TArray<TPair<FString, int32>> FVillageQuests::MentionedItems(const FString& Line) const
{
	if (bExternalStock)
	{
		return Stock.MentionedItems ? Stock.MentionedItems(Line) : TArray<TPair<FString, int32>>();
	}
	TArray<FString> Toks;
	Tokenize(Line, Toks);
	TArray<bool> UsedTok;
	UsedTok.Init(false, Toks.Num());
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
				bMatch = Toks[i + k] == A.Key[k] && !UsedTok[i + k];
			}
			if (!bMatch)
			{
				continue;
			}
			for (int32 k = 0; k < N; ++k)
			{
				UsedTok[i + k] = true;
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

bool FVillageQuests::IsGiftLine(const FString& Line) const
{
	if (bExternalStock)
	{
		return Stock.IsGiftLine ? Stock.IsGiftLine(Line) : false;
	}
	TArray<FString> Toks;
	Tokenize(Line, Toks);
	const FString Padded = TEXT(" ") + FString::Join(Toks, TEXT(" ")) + TEXT(" ");
	if (Line.TrimEnd().EndsWith(TEXT("?")) || (Toks.Num() > 0 && QuestionWords.Contains(Toks[0])))
	{
		return false;
	}
	for (const FString& P : RequestPhrases)
	{
		if (Padded.Contains(TEXT(" ") + P + TEXT(" ")))
		{
			return false;
		}
	}
	for (const FString& W : PromiseWords)
	{
		if (Toks.Contains(W))
		{
			return false;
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

int32 FVillageQuests::ExplicitQuantity(const FString& Line, int32 Default) const
{
	if (bExternalStock)
	{
		return Stock.ExplicitQuantity ? Stock.ExplicitQuantity(Line, Default) : Default;
	}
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

TArray<FString> FVillageQuests::ItemsOf(const FString& Owner) const
{
	if (bExternalStock)
	{
		return Stock.ItemsOf ? Stock.ItemsOf(Owner) : TArray<FString>();
	}
	TArray<FString> Out;
	if (const TMap<FString, int32>* Inv = OwnStock.Find(Owner))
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

// ---------- save / load ----------
FString FVillageQuests::SaveState() const
{
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	TSharedRef<FJsonObject> S = MakeShared<FJsonObject>();
	for (const TPair<FString, FString>& P : Status)
	{
		S->SetStringField(P.Key, P.Value);
	}
	Root->SetObjectField(TEXT("status"), S);
	TSharedRef<FJsonObject> Pr = MakeShared<FJsonObject>();
	for (const TPair<FString, TMap<FString, int32>>& T : Progress)
	{
		TSharedRef<FJsonObject> Items = MakeShared<FJsonObject>();
		for (const TPair<FString, int32>& It : T.Value)
		{
			Items->SetNumberField(It.Key, It.Value);
		}
		Pr->SetObjectField(T.Key, Items);
	}
	Root->SetObjectField(TEXT("progress"), Pr);
	TArray<TSharedPtr<FJsonValue>> Made;
	for (const FTaskDef& T : Tasks)
	{
		if (!T.bMade)
		{
			continue;
		}
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("id"), T.Id);
		O->SetStringField(TEXT("giver"), T.Giver);
		O->SetStringField(TEXT("title"), T.Title);
		O->SetStringField(TEXT("offer"), T.Offer);
		for (const TPair<const TCHAR*, const TArray<TPair<FString, int32>>*>& F : {
			TPair<const TCHAR*, const TArray<TPair<FString, int32>>*>(TEXT("requires"), &T.Requires),
			TPair<const TCHAR*, const TArray<TPair<FString, int32>>*>(TEXT("reward"), &T.Reward)})
		{
			TSharedRef<FJsonObject> M = MakeShared<FJsonObject>();
			for (const TPair<FString, int32>& It : *F.Value)
			{
				M->SetNumberField(It.Key, It.Value);
			}
			O->SetObjectField(F.Key, M);
		}
		O->SetNumberField(TEXT("trust"), T.Trust);
		O->SetNumberField(TEXT("min_trust"), T.MinTrust);
		Made.Add(MakeShared<FJsonValueObject>(O));
	}
	Root->SetArrayField(TEXT("made"), Made);
	TSharedRef<FJsonObject> U = MakeShared<FJsonObject>();
	for (const TPair<FString, double>& P : Used)
	{
		U->SetNumberField(P.Key, P.Value);
	}
	Root->SetObjectField(TEXT("used"), U);
	TSharedRef<FJsonObject> MA = MakeShared<FJsonObject>();
	for (const TPair<FString, double>& P : MadeAcc)
	{
		MA->SetNumberField(P.Key, P.Value);
	}
	Root->SetObjectField(TEXT("made_acc"), MA);
	TSharedRef<FJsonObject> MI = MakeShared<FJsonObject>();
	for (const TPair<FString, double>& P : MadeInputs)
	{
		MI->SetNumberField(P.Key, P.Value);
	}
	Root->SetObjectField(TEXT("made_inputs"), MI);
	FString Text;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Text));
	return Text;
}

bool FVillageQuests::LoadState(const FString& Json)
{
	TSharedPtr<FJsonObject> Root;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Root) || !Root.IsValid())
	{
		return false;
	}
	const TSharedPtr<FJsonObject>* S = nullptr;
	if (Root->TryGetObjectField(TEXT("status"), S))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*S)->Values)
		{
			Status.Add(P.Key, P.Value->AsString());
		}
	}
	const TArray<TSharedPtr<FJsonValue>>* MadeList = nullptr;
	if (Root->TryGetArrayField(TEXT("made"), MadeList))
	{
		for (const TSharedPtr<FJsonValue>& V : *MadeList)
		{
			const TSharedPtr<FJsonObject> O = V->AsObject();
			FTaskDef T;
			O->TryGetStringField(TEXT("id"), T.Id);
			O->TryGetStringField(TEXT("giver"), T.Giver);
			O->TryGetStringField(TEXT("title"), T.Title);
			O->TryGetStringField(TEXT("offer"), T.Offer);
			QuestsCoreReadItemMap(O, TEXT("requires"), T.Requires);
			QuestsCoreReadItemMap(O, TEXT("reward"), T.Reward);
			T.Trust = static_cast<int32>(O->GetNumberField(TEXT("trust")));
			T.MinTrust = static_cast<int32>(O->GetNumberField(TEXT("min_trust")));
			T.bMade = true;
			if (!Tasks.ContainsByPredicate([&T](const FTaskDef& X) { return X.Id == T.Id; }))
			{
				Tasks.Add(T);
			}
		}
	}
	const TSharedPtr<FJsonObject>* UsedObj = nullptr;
	if (Root->TryGetObjectField(TEXT("used"), UsedObj))
	{
		for (const auto& P : (*UsedObj)->Values)
		{
			Used.Add(FString(P.Key), P.Value->AsNumber());
		}
	}
	const TSharedPtr<FJsonObject>* MadeAccObj = nullptr;
	if (Root->TryGetObjectField(TEXT("made_acc"), MadeAccObj))
	{
		for (const auto& P : (*MadeAccObj)->Values)
		{
			MadeAcc.Add(FString(P.Key), P.Value->AsNumber());
		}
	}
	const TSharedPtr<FJsonObject>* MadeInputsObj = nullptr;
	if (Root->TryGetObjectField(TEXT("made_inputs"), MadeInputsObj))
	{
		for (const auto& P : (*MadeInputsObj)->Values)
		{
			MadeInputs.Add(FString(P.Key), P.Value->AsNumber());
		}
	}
	const TSharedPtr<FJsonObject>* Pr = nullptr;
	if (Root->TryGetObjectField(TEXT("progress"), Pr))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& T : (*Pr)->Values)
		{
			TMap<FString, int32>& Items = Progress.FindOrAdd(T.Key);
			for (const TPair<FString, TSharedPtr<FJsonValue>>& It : T.Value->AsObject()->Values)
			{
				Items.Add(It.Key, static_cast<int32>(It.Value->AsNumber()));
			}
		}
	}
	return true;
}

// ---------- pricing ----------
int32 FVillageQuests::PercentFor(int32 Trust) const
{
	for (const TPair<int32, int32>& M : Multipliers)
	{
		if (Trust >= M.Key)
		{
			return M.Value;
		}
	}
	return Multipliers.Num() > 0 ? Multipliers.Last().Value : 100;
}

int32 FVillageQuests::SellPrice(const FString& Item, int32 Qty, int32 Trust) const
{
	return FMath::Max(1, (ItemValue(Item) * Qty * PercentFor(Trust) + 99) / 100);
}

int32 FVillageQuests::BuyPrice(const FString& Item, int32 Qty) const
{
	return FMath::Max(1, ItemValue(Item) * Qty * SellPercent / 100);
}

// ---------- needs, production, job offers ----------
bool FVillageQuests::Obtainable(const FString& Item, const FString& Npc) const
{
	const TSharedPtr<FJsonObject> G = VillageData::Json(QuestsGatherFile);
	const TArray<TSharedPtr<FJsonValue>>* Spots = nullptr;
	if (G.IsValid() && G->TryGetArrayField(TEXT("spots"), Spots))
	{
		for (const TSharedPtr<FJsonValue>& S : *Spots)
		{
			if (S->AsObject()->GetStringField(TEXT("item")) == Item)
			{
				return true;
			}
		}
	}
	for (const TPair<FString, FTradeRules>& T : Trade)
	{
		if (T.Key != Npc && T.Value.Sells.Contains(Item) && StockCount(T.Key, Item) > 0)
		{
			return true;
		}
	}
	return false;
}

const FVillageQuests::FTaskDef* FVillageQuests::NeedJob(const FString& Npc) const
{
	for (const TSharedPtr<FJsonValue>& V : QuestsCoreNeedsOf(Npc))
	{
		const TSharedPtr<FJsonObject> N = V->AsObject();
		const FString Item = N->GetStringField(TEXT("item"));
		const int32 Keep = static_cast<int32>(N->GetNumberField(TEXT("keep")));
		const int32 StockNow = StockCount(Npc, Item);
		const int32 Short = Keep - StockNow;
		if (Short < static_cast<int32>(QuestsCoreNeedNum(TEXT("min_short"))) || !Obtainable(Item, Npc))
		{
			continue;
		}
		const int32 Qty = FMath::Min(Short, static_cast<int32>(QuestsCoreNeedNum(TEXT("max_qty"))));
		const int32 Bonus = static_cast<int32>(QuestsCoreNeedNum(TEXT("bonus_percent")));
		const int32 Price = (BuyPrice(Item, Qty) * (100 + Bonus) + 99) / 100;
		const int32 Coins = FMath::Min(StockCount(Npc, TEXT("coin")), Price);
		if (Coins < 1)
		{
			continue;
		}
		int32 K = 0;
		for (const FTaskDef& T : Tasks)
		{
			K += T.bMade && T.Giver == Npc && T.Requires.ContainsByPredicate([&Item](const TPair<FString, int32>& R) { return R.Key == Item; }) ? 1 : 0;
		}
		const FString Items = Describe({{Item, Qty}});
		FTaskDef Job;
		Job.Id = FString::Printf(TEXT("need_%s_%s_%d"), *Npc, *Item, K + 1);
		Job.Giver = Npc;
		Job.Title = QuestsCoreFill(VillageData::Str(QuestsCoreNeeds(), TEXT("title"), QuestsTasksFile), {{TEXT("items"), Items}});
		Job.Offer = QuestsCoreFill(VillageData::Str(QuestsCoreNeeds(), TEXT("offer"), QuestsTasksFile),
			{{TEXT("item"), ItemName(Item, 1)}, {TEXT("stock"), FString::FromInt(StockNow)}, {TEXT("keep"), FString::FromInt(Keep)}, {TEXT("items"), Items}});
		Job.Requires = {{Item, Qty}};
		Job.Reward = {{TEXT("coin"), Coins}};
		Job.Trust = static_cast<int32>(QuestsCoreNeedNum(TEXT("trust")));
		Job.MinTrust = static_cast<int32>(QuestsCoreNeedNum(TEXT("min_trust")));
		Job.bMade = true;
		Tasks.Add(Job);
		if (Stock.OnLog)
		{
			Stock.OnLog(FString::Printf(TEXT("[need] %s is short of %s (%d of %d): job %s, reward %d coin"), *Npc, *Item, StockNow, Keep, *Job.Id, Coins));
		}
		return &Tasks.Last();
	}
	return nullptr;
}

const FVillageQuests::FTaskDef* FVillageQuests::TaskFor(const FString& Npc) const
{
	for (const FTaskDef& T : Tasks)
	{
		if (T.Giver == Npc && !Status.Contains(T.Id))
		{
			return &T;
		}
	}
	return NeedJob(Npc);
}

const FVillageQuests::FTaskDef* FVillageQuests::ActiveTask(const FString& Npc) const
{
	for (const FTaskDef& T : Tasks)
	{
		if (T.Giver == Npc && Status.FindRef(T.Id) == TEXT("active"))
		{
			return &T;
		}
	}
	return nullptr;
}

TArray<TSharedPtr<FJsonValue>> FVillageQuests::MakesOf(const FString& Npc) const
{
	const TSharedPtr<FJsonObject>* V = nullptr;
	const TArray<TSharedPtr<FJsonValue>>* L = nullptr;
	if (MakesOverride.IsValid())
	{
		if (MakesOverride->TryGetObjectField(TEXT("villagers"), V) && (*V)->TryGetArrayField(Npc, L))
		{
			return *L;
		}
		return TArray<TSharedPtr<FJsonValue>>();
	}
	const TSharedPtr<FJsonObject> Root = VillageData::Json(QuestsTasksFile);
	const TSharedPtr<FJsonObject>* MakesObj = nullptr;
	if (Root.IsValid() && Root->TryGetObjectField(TEXT("makes"), MakesObj) && (*MakesObj)->TryGetObjectField(TEXT("villagers"), V)
		&& (*V)->TryGetArrayField(Npc, L))
	{
		return *L;
	}
	return TArray<TSharedPtr<FJsonValue>>();
}

TArray<TPair<FString, int32>> FVillageQuests::Use(const FString& Npc, const FString& Activity, double Minutes)
{
	TArray<TPair<FString, int32>> Changed;
	for (const TSharedPtr<FJsonValue>& V : QuestsCoreNeedsOf(Npc))
	{
		const TSharedPtr<FJsonObject> N = V->AsObject();
		if (N->GetStringField(TEXT("during")) != Activity)
		{
			continue;
		}
		const FString Item = N->GetStringField(TEXT("item"));
		double& U = Used.FindOrAdd(Npc + TEXT("|") + Item);
		U += N->GetNumberField(TEXT("per_hour")) * Minutes / 60.0;
		const int32 Whole = static_cast<int32>(U);
		if (Whole > 0)
		{
			const int32 Take = FMath::Min(Whole, StockCount(Npc, Item));
			if (Take > 0)
			{
				StockAdd(Npc, Item, -Take);
				const int32 Left = StockCount(Npc, Item);
				Changed.Add({Item, Left});
				if (Stock.OnLog)
				{
					Stock.OnLog(FString::Printf(TEXT("[need] %s's %s used %d %s (%d left)"), *Npc, *Activity, Take, *Item, Left));
				}
			}
			U -= Whole;
		}
	}
	return Changed;
}

TArray<TPair<FString, int32>> FVillageQuests::Make(const FString& Npc, const FString& Activity, double Minutes)
{
	TArray<TPair<FString, int32>> Changed;
	for (const TSharedPtr<FJsonValue>& V : MakesOf(Npc))
	{
		const TSharedPtr<FJsonObject> M = V->AsObject();
		if (!M.IsValid() || M->GetStringField(TEXT("during")) != Activity)
		{
			continue;
		}
		const FString Item = M->GetStringField(TEXT("item"));
		const int32 Max = static_cast<int32>(M->GetNumberField(TEXT("max")));
		const TSharedPtr<FJsonObject>* InputsPtr = nullptr;
		M->TryGetObjectField(TEXT("inputs"), InputsPtr);
		const FString Key = Npc + TEXT("|") + Item;
		auto CanMakeOne = [&]() -> bool
		{
			if (StockCount(Npc, Item) >= Max)
			{
				return false;
			}
			if (InputsPtr && (*InputsPtr).IsValid())
			{
				for (const TPair<FString, TSharedPtr<FJsonValue>>& Inp : (*InputsPtr)->Values)
				{
					const double Per = Inp.Value->AsNumber();
					if (Per > 0.0)
					{
						const double InpAccVal = MadeInputs.FindRef(Npc + TEXT("|") + Inp.Key);
						const int32 Need = static_cast<int32>(FMath::CeilToDouble(InpAccVal + Per - 1e-9));
						if (StockCount(Npc, Inp.Key) < Need)
						{
							return false;
						}
					}
				}
			}
			return true;
		};
		if (!CanMakeOne())
		{
			MadeAcc.Add(Key, 0.0);
			continue;
		}
		double& Acc = MadeAcc.FindOrAdd(Key);
		Acc += M->GetNumberField(TEXT("per_hour")) * Minutes / 60.0;
		const int32 Whole = static_cast<int32>(Acc);
		if (Whole > 0)
		{
			int32 MadeCount = 0;
			for (int32 Step = 0; Step < Whole && CanMakeOne(); ++Step)
			{
				if (InputsPtr && (*InputsPtr).IsValid())
				{
					for (const TPair<FString, TSharedPtr<FJsonValue>>& Inp : (*InputsPtr)->Values)
					{
						const double Per = Inp.Value->AsNumber();
						if (Per > 0.0)
						{
							double& InpAcc = MadeInputs.FindOrAdd(Npc + TEXT("|") + Inp.Key);
							InpAcc += Per;
							const int32 Take = static_cast<int32>(InpAcc + 1e-9);
							if (Take > 0)
							{
								StockAdd(Npc, Inp.Key, -Take);
								Changed.Add({Inp.Key, StockCount(Npc, Inp.Key)});
								InpAcc = FMath::Max(0.0, InpAcc - Take);
							}
						}
					}
				}
				StockAdd(Npc, Item, 1);
				++MadeCount;
			}
			if (MadeCount > 0)
			{
				const int32 NowCount = StockCount(Npc, Item);
				Changed.Add({Item, NowCount});
				if (Stock.OnLog)
				{
					Stock.OnLog(FString::Printf(TEXT("[make] %s's %s made %d %s (%d now)"), *Npc, *Activity, MadeCount, *Item, NowCount));
				}
			}
			if (MadeCount < Whole || !CanMakeOne())
			{
				Acc = 0.0;
			}
			else
			{
				Acc -= Whole;
			}
		}
	}
	return Changed;
}

// ---------- prompt sections ----------
FString FVillageQuests::StockLine(const FString& Npc) const
{
	const TSharedPtr<FJsonObject> G = VillageData::Json(QuestsGoodsFile);
	auto Str = [&G](const TCHAR* K) { FString V; G->TryGetStringField(K, V); return V; };
	TArray<FString> Parts;
	for (const TSharedPtr<FJsonValue>& V : QuestsCoreNeedsOf(Npc))
	{
		const TSharedPtr<FJsonObject> N = V->AsObject();
		const FString Item = N->GetStringField(TEXT("item"));
		Parts.Add(QuestsCoreFill(Str(Obtainable(Item, Npc) ? TEXT("stock_item") : TEXT("stock_item_none")),
			{{TEXT("item"), ItemName(Item, 1)}, {TEXT("count"), FString::FromInt(StockCount(Npc, Item))},
			 {TEXT("keep"), FString::FromInt(static_cast<int32>(N->GetNumberField(TEXT("keep"))))}}));
	}
	return Parts.Num() ? Str(TEXT("stock_line")).Replace(TEXT("{stock}"), *FString::Join(Parts, TEXT("; "))) : FString();
}

FString FVillageQuests::WorkSection(const FString& Npc) const
{
	const TSharedPtr<FJsonObject> G = VillageData::Json(QuestsGoodsFile);
	auto Str = [&G](const TCHAR* K) { FString V; G->TryGetStringField(K, V); return V; };
	if (const FTaskDef* Active = ActiveTask(Npc))
	{
		return Str(TEXT("work_active")).Replace(TEXT("{offer}"), *Active->Offer) + StockLine(Npc);
	}
	if (const FPending* P = Pending.Find(Npc); P && P->Kind == TEXT("task"))
	{
		for (const FTaskDef& T : Tasks)
		{
			if (T.Id == P->TaskId)
			{
				return Str(TEXT("work_offered")).Replace(TEXT("{offer}"), *T.Offer) + StockLine(Npc);
			}
		}
	}
	return Str(TaskFor(Npc) ? TEXT("work_open") : TEXT("work_none")) + StockLine(Npc);
}

FString FVillageQuests::GoodsSection(const FString& Npc, int32 Trust) const
{
	const TSharedPtr<FJsonObject> G = VillageData::Json(QuestsGoodsFile);
	auto Str = [&G](const TCHAR* K) { FString V; G->TryGetStringField(K, V); return V; };
	const FTradeRules* Rules = Trade.Find(Npc);
	if (!Rules)
	{
		return Str(TEXT("none"));
	}
	if (Trust <= RefuseBelow)
	{
		return Str(TEXT("refuse"));
	}
	auto Plural = [this](const FString& Item) { FString P = ItemName(Item, 2); FString Rest; return P.Split(TEXT(" "), nullptr, &Rest) ? Rest : P; };
	auto Amount = [this](const FString& Item, int32 N) { return N == 1 ? TEXT("1 ") + ItemName(Item, 1) : ItemName(Item, N); };
	FString Out = Str(TEXT("header"));
	for (const FString& Item : Rules->Sells)
	{
		const int32 N = StockCount(Npc, Item);
		Out += N > 0
			? Str(TEXT("sells")).Replace(TEXT("{item}"), *Plural(Item)).Replace(TEXT("{price}"), *FString::FromInt(SellPrice(Item, 1, Trust))).Replace(TEXT("{stock}"), *Amount(Item, N))
			: Str(TEXT("sells_out")).Replace(TEXT("{item}"), *Plural(Item));
	}
	for (const FString& Item : Rules->Buys)
	{
		if (Item != TEXT("coin"))
		{
			Out += Str(TEXT("buys")).Replace(TEXT("{item}"), *Plural(Item)).Replace(TEXT("{price}"), *FString::FromInt(BuyPrice(Item, 1)));
		}
	}
	return Out + Str(TEXT("footer"));
}

TArray<FVillageQuests::FItemRow> FVillageQuests::ListItems(const FString& Npc, const FString& Mode, int32 Trust) const
{
	TArray<FItemRow> Rows;
	auto Add = [&](const FString& Item, int32 Max, const FString& Label, bool bHasPrice, int32 Price)
	{
		FItemRow R;
		R.Item = Item;
		R.Max = Max;
		R.Label = Label;
		R.bHasPrice = bHasPrice;
		R.Price = Price;
		Rows.Add(R);
	};
	if (Mode == TEXT("give"))
	{
		for (const FString& Item : ItemsOf(TEXT("player")))
		{
			const int32 N = StockCount(TEXT("player"), Item);
			Add(Item, N, FString::Printf(TEXT("%s  (you have %d)"), *ItemName(Item, 1), N), false, 0);
		}
		return Rows;
	}
	const FTradeRules* Rules = Trade.Find(Npc);
	if (!Rules || Trust <= RefuseBelow)
	{
		return Rows;
	}
	if (Mode == TEXT("buy"))
	{
		for (const FString& Item : Rules->Sells)
		{
			const int32 N = StockCount(Npc, Item);
			if (N > 0)
			{
				const int32 P = SellPrice(Item, 1, Trust);
				Add(Item, N, FString::Printf(TEXT("%s - %d coins each  (%d in stock)"), *ItemName(Item, 1), P, N), true, P);
			}
		}
	}
	else if (Mode == TEXT("sell"))
	{
		for (const FString& Item : Rules->Buys)
		{
			const int32 N = StockCount(TEXT("player"), Item);
			if (N > 0 && Item != TEXT("coin"))
			{
				const int32 P = BuyPrice(Item, 1);
				Add(Item, N, FString::Printf(TEXT("%s - %d coins each  (you have %d)"), *ItemName(Item, 1), P, N), true, P);
			}
		}
	}
	return Rows;
}

// ---------- intents & farewells ----------
bool FVillageQuests::Has(const FString& Line, const TCHAR* Intent) const
{
	TArray<FString> Toks;
	Tokenize(Line, Toks);
	const FString Padded = TEXT(" ") + FString::Join(Toks, TEXT(" ")) + TEXT(" ");
	if (const TArray<FString>* Ws = IntentWords.Find(Intent))
	{
		for (const FString& W : *Ws)
		{
			if (Toks.Contains(W))
			{
				return true;
			}
		}
	}
	if (const TArray<FString>* Ps = IntentPhrases.Find(Intent))
	{
		for (const FString& P : *Ps)
		{
			if (Padded.Contains(TEXT(" ") + P + TEXT(" ")))
			{
				return true;
			}
		}
	}
	return false;
}

bool FVillageQuests::IsFarewell(const FString& Line) const
{
	const TSharedPtr<FJsonObject> Spec = VillageData::Obj(VillageData::Obj(VillageData::Json(QuestsTasksFile), TEXT("intents"), QuestsTasksFile), TEXT("farewell"), QuestsTasksFile);
	TArray<FString> Words, Whole, End, TrailingRaw, Lead;
	Spec->TryGetStringArrayField(TEXT("lead"), Lead);
	Spec->TryGetStringArrayField(TEXT("words"), Words);
	Spec->TryGetStringArrayField(TEXT("clause_phrases"), Whole);
	Spec->TryGetStringArrayField(TEXT("clause_end_phrases"), End);
	Spec->TryGetStringArrayField(TEXT("trailing"), TrailingRaw);
	TArray<FString> Toks;
	Tokenize(Line, Toks);
	for (const FString& T : Toks)
	{
		if (Words.Contains(T))
		{
			return true;
		}
	}
	TArray<TArray<FString>> Trailing;
	for (const FString& T : TrailingRaw)
	{
		TArray<FString> P;
		T.ParseIntoArrayWS(P);
		Trailing.Add(P);
	}
	auto IsMark = [](TCHAR C) { return C == TEXT('.') || C == TEXT('!') || C == TEXT('?') || C == TEXT(',') || C == TEXT(';') || C == TEXT(':'); };
	int32 i = 0;
	while (i < Line.Len())
	{
		while (i < Line.Len() && IsMark(Line[i])) { ++i; }
		const int32 Start = i;
		while (i < Line.Len() && !IsMark(Line[i])) { ++i; }
		if (i == Start) { break; }
		const FString Clause = Line.Mid(Start, i - Start);
		bool bQuestion = false;
		while (i < Line.Len() && IsMark(Line[i]))
		{
			bQuestion = Line[i] == TEXT('?');
			++i;
		}
		TArray<FString> CT;
		Tokenize(Clause, CT);
		while (CT.Num() > 0)
		{
			const FString S = FString::Join(CT, TEXT(" "));
			if (Whole.Contains(S))
			{
				return true;
			}
			if (!bQuestion)
			{
				for (const FString& P : End)
				{
					if (S == P)
					{
						return true;
					}
					if (S.EndsWith(TEXT(" ") + P))
					{
						TArray<FString> Before;
						S.LeftChop(P.Len()).ParseIntoArrayWS(Before);
						bool bLead = true;
						for (const FString& B : Before)
						{
							bLead = bLead && Lead.Contains(B);
						}
						if (bLead)
						{
							return true;
						}
					}
				}
			}
			int32 Cut = 0;
			for (const TArray<FString>& T : Trailing)
			{
				bool bMatch = CT.Num() > T.Num() && T.Num() > 0;
				for (int32 k = 0; bMatch && k < T.Num(); ++k)
				{
					bMatch = CT[CT.Num() - T.Num() + k] == T[k];
				}
				if (bMatch)
				{
					Cut = T.Num();
					break;
				}
			}
			if (Cut == 0) { break; }
			CT.SetNum(CT.Num() - Cut);
		}
	}
	return false;
}

FString FVillageQuests::FarewellNote() const
{
	FString Out;
	VillageData::Obj(VillageData::Json(QuestsTasksFile), TEXT("notes"), QuestsTasksFile)->TryGetStringField(TEXT("farewell"), Out);
	return Out;
}

FVillageQuests::FReadIntentResult FVillageQuests::ReadIntent(const FString& Line) const
{
	FReadIntentResult R;
	R.Items = MentionedItems(Line);
	R.bAskWork = Has(Line, TEXT("ask_work"));
	R.bSell = R.Items.Num() > 0 && Has(Line, TEXT("sell")) && !IsGiftLine(Line);
	TArray<FString> Toks;
	Tokenize(Line, Toks);
	const FString Padded = TEXT(" ") + FString::Join(Toks, TEXT(" ")) + TEXT(" ");
	bool bPays = false;
	for (const FString& P : PricePaysPhrases)
	{
		bPays |= Padded.Contains(TEXT(" ") + P + TEXT(" "));
	}
	R.bBuy = R.Items.Num() > 0 && Has(Line, TEXT("buy")) && !(bPays && Has(Line, TEXT("ask_price")) && !R.bSell);
	R.bAskPrice = R.Items.Num() > 0 && Has(Line, TEXT("ask_price")) && !R.bBuy && !R.bSell;
	return R;
}

bool FVillageQuests::ReadsIntent(const FString& Line) const
{
	const FReadIntentResult R = ReadIntent(Line);
	return R.bAskWork || R.bSell || R.bBuy || R.bAskPrice;
}

// ---------- conversation turns ----------
FString FVillageQuests::Note(const TCHAR* Key, std::initializer_list<TPair<const TCHAR*, FString>> Values) const
{
	FString T = Notes.FindRef(Key);
	for (const TPair<const TCHAR*, FString>& V : Values)
	{
		T.ReplaceInline(*FString::Printf(TEXT("{%s}"), V.Key), *V.Value);
	}
	return T;
}

FVillageQuests::FResult FVillageQuests::Handle(const FString& Npc, const FString& Line, int32 Trust, const FGiftInput& Gift)
{
	FIntent Intent;
	Intent.bDecline = Has(Line, TEXT("decline"));
	Intent.bAccept = Has(Line, TEXT("accept"));
	Intent.bAskWork = Has(Line, TEXT("ask_work"));
	Intent.Items = MentionedItems(Line);
	Intent.bSell = Intent.Items.Num() > 0 && Has(Line, TEXT("sell")) && !IsGiftLine(Line);
	Intent.bBuy = Intent.Items.Num() > 0 && Has(Line, TEXT("buy"));
	if (const FPending* P = Pending.Find(Npc); P && (P->Kind == TEXT("buy") || P->Kind == TEXT("sell")) && Has(Line, TEXT("buy")))
	{
		if (Intent.Items.Num() == 0)
		{
			Intent.Items.Add({P->Item, ExplicitQuantity(Line, P->Qty)});
			Intent.bBuy = P->Kind == TEXT("buy");
			Intent.bSell = P->Kind == TEXT("sell");
		}
		Intent.bAccept = Intent.Items.Num() == 1 && Intent.Items[0].Key == P->Item && Intent.Items[0].Value == P->Qty
			&& !Line.Contains(TEXT("?")) && !Has(Line, TEXT("ask_price"));
	}
	TArray<FString> Toks;
	Tokenize(Line, Toks);
	const FString Padded = TEXT(" ") + FString::Join(Toks, TEXT(" ")) + TEXT(" ");
	for (const FString& P : PricePaysPhrases)
	{
		Intent.bPricePays |= Padded.Contains(TEXT(" ") + P + TEXT(" "));
	}
	if (Intent.Items.Num() > 0 && Intent.bPricePays && Has(Line, TEXT("ask_price")) && !Intent.bSell)
	{
		Intent.bBuy = false;
	}
	Intent.bAskPrice = Intent.Items.Num() > 0 && Has(Line, TEXT("ask_price")) && !Intent.bBuy && !Intent.bSell;
	return Resolve(Npc, Trust, Gift, Intent);
}

FVillageQuests::FResult FVillageQuests::HandleAction(const FString& Npc, const FString& Kind, int32 Trust, const FGiftInput& Gift, const TArray<TPair<FString, int32>>& Items)
{
	FIntent Intent;
	Intent.bDecline = Kind == TEXT("decline");
	Intent.bAccept = Kind == TEXT("accept");
	Intent.bAskWork = Kind == TEXT("ask_work");
	Intent.bSell = Kind == TEXT("sell");
	Intent.bBuy = Kind == TEXT("buy");
	Intent.Items = Items;
	return Resolve(Npc, Trust, Gift, Intent);
}

FVillageQuests::FResult FVillageQuests::Resolve(const FString& Npc, int32 Trust, const FGiftInput& Gift, const FIntent& Intent)
{
	FResult Out;
	const bool bVerified = Gift.Items.Num() > 0 && Gift.bVerified;

	// 1. verified handover toward active task
	if (bVerified)
	{
		const FTaskDef* Task = ActiveTask(Npc);
		TArray<TPair<FString, int32>> Useful;
		auto Required = [Task](const FString& Item) -> int32
		{
			for (const TPair<FString, int32>& R : Task->Requires)
			{
				if (R.Key == Item) { return R.Value; }
			}
			return 0;
		};
		for (const TPair<FString, int32>& G : Gift.Items)
		{
			if (Task && Required(G.Key) > 0)
			{
				Useful.Add(G);
			}
		}
		if (Useful.Num() > 0)
		{
			TMap<FString, int32>& Prog = Progress.FindOrAdd(Task->Id);
			for (const TPair<FString, int32>& U : Useful)
			{
				Prog.FindOrAdd(U.Key) = FMath::Min(Required(U.Key), Prog.FindRef(U.Key) + U.Value);
			}
			TArray<TPair<FString, int32>> Left;
			for (const TPair<FString, int32>& Req : Task->Requires)
			{
				if (Prog.FindRef(Req.Key) < Req.Value)
				{
					Left.Add({Req.Key, Req.Value - Prog.FindRef(Req.Key)});
				}
			}
			if (Left.Num() > 0)
			{
				Out.Notes = Note(TEXT("delivered"), {{TEXT("items"), Describe(Useful)}, {TEXT("left"), Describe(Left)}});
				Out.bTrustOverride = true;
				Out.TrustDelta = 0;
				Out.Facts.Add({FactDelivered.Replace(TEXT("{title}"), *Task->Title).Replace(TEXT("{items}"), *Describe(Useful)), ImportanceDelivered});
				Out.Event = TEXT("delivered");
				Out.bStateChanged = true;
				Pending.Remove(Npc);
				return Out;
			}
			Progress.Remove(Task->Id);
			Status.Add(Task->Id, TEXT("done"));
			TArray<TPair<FString, int32>> Paid;
			for (const TPair<FString, int32>& R : Task->Reward)
			{
				const int32 N = FMath::Min(R.Value, StockCount(Npc, R.Key));
				if (N > 0 && StockTransfer(Npc, TEXT("player"), R.Key, N))
				{
					Paid.Add({R.Key, N});
				}
			}
			Out.Notes = Note(TEXT("completed"), {{TEXT("items"), Describe(Gift.Items)}, {TEXT("reward"), Paid.Num() ? Describe(Paid) : FString(TEXT("nothing this time"))}});
			Out.bTrustOverride = true;
			Out.TrustDelta = Task->Trust;
			Out.Facts.Add({FactCompleted.Replace(TEXT("{title}"), *Task->Title), ImportanceCompleted});
			Out.Event = TEXT("completed");
			Out.bStateChanged = true;
			Pending.Remove(Npc);
			return Out;
		}
	}

	// 2. answer to a pending offer or quote
	FPending Pend;
	const bool bHadPending = Pending.RemoveAndCopyValue(Npc, Pend);
	if (bHadPending && !bVerified)
	{
		if (Intent.bDecline)
		{
			Out.Notes = Notes.FindRef(TEXT("declined"));
			Out.Event = TEXT("declined");
			return Out;
		}
		if (Intent.bAccept && ((!Intent.bBuy && !Intent.bSell) || ((Pend.Kind == TEXT("buy") || Pend.Kind == TEXT("sell"))
			&& Intent.Items.Num() == 1 && Intent.Items[0].Key == Pend.Item && Intent.Items[0].Value == Pend.Qty)))
		{
			return Accept(Npc, Pend);
		}
	}

	// 3. new requests
	if (bVerified)
	{
		return Out;
	}
	if (Intent.bAskWork)
	{
		return AskWork(Npc, Trust);
	}
	if (Intent.Items.Num() > 0 && Intent.bSell)
	{
		return Quote(Npc, Trust, false, Intent.Items);
	}
	if (Intent.Items.Num() > 0 && Intent.bBuy)
	{
		return Quote(Npc, Trust, true, Intent.Items);
	}
	if (Intent.Items.Num() > 0 && Intent.bAskPrice)
	{
		return PriceAnswer(Npc, Trust, Intent.Items, Intent.bPricePays);
	}
	return Out;
}

FVillageQuests::FResult FVillageQuests::AskWork(const FString& Npc, int32 Trust)
{
	FResult Out;
	if (const FTaskDef* Active = ActiveTask(Npc))
	{
		Out.Notes = Note(TEXT("accepted"), {{TEXT("offer"), Active->Offer}});
		Out.Event = TEXT("reminded");
		return Out;
	}
	const FTaskDef* Task = TaskFor(Npc);
	if (!Task)
	{
		Out.Notes = Notes.FindRef(TEXT("no_work"));
		Out.Event = TEXT("no_work");
	}
	else if (Trust < Task->MinTrust)
	{
		Out.Notes = Notes.FindRef(TEXT("distrust"));
		Out.Event = TEXT("distrust");
	}
	else
	{
		Out.Notes = Note(TEXT("offer"), {{TEXT("offer"), Task->Offer}, {TEXT("reward"), Describe(Task->Reward)}});
		FPending P;
		P.Kind = TEXT("task");
		P.TaskId = Task->Id;
		Pending.Add(Npc, P);
		Out.Event = TEXT("offered");
	}
	return Out;
}

FVillageQuests::FResult FVillageQuests::Quote(const FString& Npc, int32 Trust, bool bBuy, const TArray<TPair<FString, int32>>& Items)
{
	FResult Out;
	const FTradeRules* Rules = Trade.Find(Npc);
	if (!Rules || Trust <= RefuseBelow)
	{
		Out.Notes = Note(TEXT("refuse_trade"), {{TEXT("reason"), Rules ? FString(TEXT("you do not deal with someone you despise")) : FString(TEXT("you have nothing to trade"))}});
		Out.Event = TEXT("refused");
		return Out;
	}
	const FString Item = Items[0].Key;
	const int32 Qty = bBuy && Items[0].Value > 0 ? FMath::Min(Items[0].Value, StockCount(Npc, Item)) : Items[0].Value;
	const TArray<TPair<FString, int32>> One = {{Item, Qty}};
	FPending P;
	P.Item = Item;
	P.Qty = Qty;
	if (bBuy)
	{
		if (!Rules->Sells.Contains(Item) || Qty <= 0)
		{
			Out.Notes = Note(TEXT("refuse_trade"), {{TEXT("reason"), FString::Printf(TEXT("you do not have %s to sell"), *Describe(One))}});
			Out.Event = TEXT("refused");
			return Out;
		}
		P.Kind = TEXT("buy");
		P.Price = SellPrice(Item, Qty, Trust);
		Out.Notes = Note(TEXT("quote_sell"), {{TEXT("items"), Describe(One)}, {TEXT("price"), FString::FromInt(P.Price)}});
	}
	else
	{
		if (!Rules->Buys.Contains(Item) || Item == TEXT("coin"))
		{
			Out.Notes = Note(TEXT("refuse_trade"), {{TEXT("reason"), FString(TEXT("you have no use for that"))}});
			Out.Event = TEXT("refused");
			return Out;
		}
		if (StockCount(TEXT("player"), Item) < Qty)
		{
			Out.Notes = Note(TEXT("trade_failed"), {{TEXT("reason"), FString::Printf(TEXT("the player does not have %s"), *Describe(One))}});
			Out.Event = TEXT("failed");
			return Out;
		}
		P.Kind = TEXT("sell");
		P.Price = BuyPrice(Item, Qty);
		Out.Notes = Note(TEXT("quote_buy"), {{TEXT("items"), Describe(One)}, {TEXT("price"), FString::FromInt(P.Price)}});
	}
	Pending.Add(Npc, P);
	Out.bHasPrice = true;
	Out.Price = P.Price;
	Out.Event = TEXT("quoted");
	return Out;
}

FVillageQuests::FResult FVillageQuests::PriceAnswer(const FString& Npc, int32 Trust, const TArray<TPair<FString, int32>>& Items, bool bPays)
{
	FResult Out;
	const FTradeRules* Rules = Trade.Find(Npc);
	if (!Rules || Trust <= RefuseBelow)
	{
		Out.Notes = Note(TEXT("refuse_trade"), {{TEXT("reason"), Rules ? FString(TEXT("you do not deal with someone you despise")) : FString(TEXT("you have nothing to trade"))}});
		Out.Event = TEXT("refused");
		return Out;
	}
	for (const TPair<FString, int32>& It : Items)
	{
		FString Name = ItemName(It.Key, 2);
		FString Rest;
		if (Name.Split(TEXT(" "), nullptr, &Rest))
		{
			Name = Rest;
		}
		const bool bSells = Rules->Sells.Contains(It.Key);
		const bool bBuys = Rules->Buys.Contains(It.Key);
		const int32 StockNow = StockCount(Npc, It.Key);
		if (bBuys && (bPays || !bSells))
		{
			Out.Notes += Note(TEXT("price_buys"), {{TEXT("item"), Name}, {TEXT("price"), FString::FromInt(BuyPrice(It.Key, 1))}});
		}
		else if (bSells && StockNow > 0)
		{
			Out.Notes += Note(TEXT("price_sells"), {{TEXT("item"), Name}, {TEXT("price"), FString::FromInt(SellPrice(It.Key, 1, Trust))},
				{TEXT("stock"), StockNow == 1 ? TEXT("1 ") + ItemName(It.Key, 1) : ItemName(It.Key, StockNow)}});
		}
		else if (bSells)
		{
			Out.Notes += Note(TEXT("price_out"), {{TEXT("item"), Name}});
		}
		else
		{
			Out.Notes += Note(TEXT("price_none"), {{TEXT("item"), Name}});
		}
	}
	Out.Event = TEXT("priced");
	return Out;
}

FVillageQuests::FResult FVillageQuests::Accept(const FString& Npc, const FPending& Pend)
{
	FResult Out;
	if (Pend.Kind == TEXT("task"))
	{
		for (const FTaskDef& T : Tasks)
		{
			if (T.Id == Pend.TaskId)
			{
				Status.Add(T.Id, TEXT("active"));
				Out.Notes = Note(TEXT("accepted"), {{TEXT("offer"), T.Offer}});
				Out.Facts.Add({FactAccepted.Replace(TEXT("{title}"), *T.Title), ImportanceAccepted});
				Out.Event = TEXT("accepted");
				Out.bStateChanged = true;
				break;
			}
		}
		return Out;
	}

	const TArray<TPair<FString, int32>> One = {{Pend.Item, Pend.Qty}};
	auto Fail = [&](const FString& Reason)
	{
		Out.Notes = Note(TEXT("trade_failed"), {{TEXT("reason"), Reason}});
		Out.Event = TEXT("failed");
	};
	if (Pend.Kind == TEXT("buy"))
	{
		if (StockCount(TEXT("player"), TEXT("coin")) < Pend.Price)
		{
			Fail(FString::Printf(TEXT("the player cannot afford %d coins"), Pend.Price));
		}
		else if (StockCount(Npc, Pend.Item) < Pend.Qty)
		{
			Fail(TEXT("you no longer have it"));
		}
		else
		{
			StockTransfer(TEXT("player"), Npc, TEXT("coin"), Pend.Price);
			StockTransfer(Npc, TEXT("player"), Pend.Item, Pend.Qty);
			Out.Notes = Note(TEXT("trade_done"), {{TEXT("summary"), FString::Printf(TEXT("you sold %s for %d coins"), *Describe(One), Pend.Price)}});
			Out.Event = TEXT("traded");
		}
	}
	else
	{
		if (StockCount(Npc, TEXT("coin")) < Pend.Price)
		{
			Fail(FString::Printf(TEXT("you cannot afford %d coins"), Pend.Price));
		}
		else if (StockCount(TEXT("player"), Pend.Item) < Pend.Qty)
		{
			Fail(TEXT("the player no longer has it"));
		}
		else
		{
			StockTransfer(Npc, TEXT("player"), TEXT("coin"), Pend.Price);
			StockTransfer(TEXT("player"), Npc, Pend.Item, Pend.Qty);
			Out.Notes = Note(TEXT("trade_done"), {{TEXT("summary"), FString::Printf(TEXT("you bought %s for %d coins"), *Describe(One), Pend.Price)}});
			Out.Event = TEXT("traded");
		}
	}
	return Out;
}

FString FVillageQuests::ActionLine(const FString& Kind, const TArray<TPair<FString, int32>>& Items) const
{
	FString Line = ActionLines.FindRef(Kind);
	if (Line.IsEmpty())
	{
		return Kind;
	}
	return Line.Replace(TEXT("{items}"), *Describe(Items));
}

FString FVillageQuests::PendingKind(const FString& Npc) const
{
	const FPending* P = Pending.Find(Npc);
	return P ? P->Kind : FString();
}

FString FVillageQuests::Summary() const
{
	if (Status.Num() == 0)
	{
		return TEXT("no task started");
	}
	TArray<FString> Parts;
	for (const TPair<FString, FString>& P : Status)
	{
		Parts.Add(P.Key + TEXT("=") + P.Value);
	}
	Parts.Sort();
	return FString::Join(Parts, TEXT(", "));
}

FString FVillageQuests::ActiveTaskLine() const
{
	for (const FTaskDef& T : Tasks)
	{
		if (Status.FindRef(T.Id) == TEXT("active"))
		{
			return FString::Printf(TEXT("%s (from %s)"), *T.Title, *T.Giver);
		}
	}
	return FString();
}

TArray<FString> FVillageQuests::OfferOmissions(const FString& Reply, const FString& Npc, const FString& Event) const
{
	TArray<FString> Out;
	const FPending* P = Pending.Find(Npc);
	if (Event != TEXT("offered") || !P || P->Kind != TEXT("task"))
	{
		return Out;
	}
	for (const FTaskDef& T : Tasks)
	{
		if (T.Id != P->TaskId)
		{
			continue;
		}
		for (const TPair<FString, int32>& It : MentionedItems(Reply))
		{
			if (T.Requires.ContainsByPredicate([&It](const TPair<FString, int32>& R) { return R.Key == It.Key; }))
			{
				return Out;
			}
		}
		FString NoteText;
		VillageData::Json(QuestsGoodsFile)->TryGetStringField(TEXT("offer_left_out"), NoteText);
		Out.Add(NoteText.Replace(TEXT("{offer}"), *T.Offer));
	}
	return Out;
}
