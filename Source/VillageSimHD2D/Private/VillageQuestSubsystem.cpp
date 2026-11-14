#include "VillageQuestSubsystem.h"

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

DEFINE_LOG_CATEGORY_STATIC(LogVillageQuest, Log, All);

namespace
{
	FString QuestStatePath()
	{
		return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Village"), TEXT("quests.json"));
	}

	FAutoConsoleCommandWithWorldAndArgs GQuestCmd(TEXT("village.Quests"), TEXT("List task states"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			UGameInstance* GI = World ? World->GetGameInstance() : nullptr;
			if (UVillageQuestSubsystem* Q = GI ? GI->GetSubsystem<UVillageQuestSubsystem>() : nullptr)
			{
				UE_LOG(LogVillageQuest, Log, TEXT("tasks: %s"), *Q->Summary());
			}
		}));

	void ReadStrings(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Field, TArray<FString>& Out)
	{
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		if (Obj->TryGetArrayField(Field, Arr))
		{
			for (const TSharedPtr<FJsonValue>& V : *Arr)
			{
				Out.Add(V->AsString());
			}
		}
	}

	void ReadItemMap(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Field, TArray<TPair<FString, int32>>& Out)
	{
		const TSharedPtr<FJsonObject>* M = nullptr;
		if (Obj->TryGetObjectField(Field, M))
		{
			for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*M)->Values)
			{
				Out.Add({P.Key, static_cast<int32>(P.Value->AsNumber())});
			}
		}
	}
}

UVillageInventorySubsystem* UVillageQuestSubsystem::Inv() const
{
	return GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageInventorySubsystem>() : nullptr;
}

void UVillageQuestSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Collection.InitializeDependency<UVillageInventorySubsystem>();
	Super::Initialize(Collection);
	Load();
	LoadState();
	UE_LOG(LogVillageQuest, Log, TEXT("%d tasks, %d traders; %s"), Tasks.Num(), Trade.Num(), *Summary());
}

void UVillageQuestSubsystem::Load()
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("data"), TEXT("tasks.json")))
		|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
	{
		UE_LOG(LogVillageQuest, Error, TEXT("data/tasks.json is missing or unreadable: no tasks or trade"));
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
			ReadItemMap(O, TEXT("requires"), T.Requires);
			ReadItemMap(O, TEXT("reward"), T.Reward);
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
				ReadStrings(O, TEXT("sells"), R.Sells);
				ReadStrings(O, TEXT("buys"), R.Buys);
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
				ReadStrings(O, TEXT("words"), IntentWords.FindOrAdd(P.Key));
				ReadStrings(O, TEXT("phrases"), IntentPhrases.FindOrAdd(P.Key));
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
	}
	const TSharedPtr<FJsonObject>* Fi = nullptr;
	if (Root->TryGetObjectField(TEXT("fact_importance"), Fi))
	{
		ImportanceAccepted = static_cast<int32>((*Fi)->GetNumberField(TEXT("accepted")));
		ImportanceCompleted = static_cast<int32>((*Fi)->GetNumberField(TEXT("completed")));
	}
}

FString UVillageQuestSubsystem::ActiveTaskLine() const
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

FString UVillageQuestSubsystem::Summary() const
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

void UVillageQuestSubsystem::Save() const
{
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	TSharedRef<FJsonObject> S = MakeShared<FJsonObject>();
	for (const TPair<FString, FString>& P : Status)
	{
		S->SetStringField(P.Key, P.Value);
	}
	Root->SetObjectField(TEXT("status"), S);
	FString Text;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Text));
	VillageSave::Stage(QuestStatePath(), Text); // written with the other files at the end of the frame (spec W1)
}

void UVillageQuestSubsystem::LoadState()
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *QuestStatePath()) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
	{
		return;
	}
	const TSharedPtr<FJsonObject>* S = nullptr;
	if (Root->TryGetObjectField(TEXT("status"), S))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*S)->Values)
		{
			Status.Add(P.Key, P.Value->AsString());
		}
	}
}

bool UVillageQuestSubsystem::Has(const FString& Line, const TCHAR* Intent) const
{
	TArray<FString> Toks;
	UVillageInventorySubsystem::Tokenize(Line, Toks);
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

FString UVillageQuestSubsystem::Note(const TCHAR* Key, std::initializer_list<TPair<const TCHAR*, FString>> Values) const
{
	FString T = Notes.FindRef(Key);
	for (const TPair<const TCHAR*, FString>& V : Values)
	{
		T.ReplaceInline(*FString::Printf(TEXT("{%s}"), V.Key), *V.Value);
	}
	return T;
}

int32 UVillageQuestSubsystem::PercentFor(int32 Trust) const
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

int32 UVillageQuestSubsystem::SellPrice(const FString& Item, int32 Qty, int32 Trust) const
{
	const UVillageInventorySubsystem* I = Inv();
	return FMath::Max(1, ((I ? I->ItemValue(Item) : 1) * Qty * PercentFor(Trust) + 99) / 100);
}

int32 UVillageQuestSubsystem::BuyPrice(const FString& Item, int32 Qty) const
{
	const UVillageInventorySubsystem* I = Inv();
	return FMath::Max(1, (I ? I->ItemValue(Item) : 1) * Qty * SellPercent / 100);
}

const UVillageQuestSubsystem::FTaskDef* UVillageQuestSubsystem::TaskFor(const FString& Npc) const
{
	for (const FTaskDef& T : Tasks)
	{
		if (T.Giver == Npc && !Status.Contains(T.Id))
		{
			return &T;
		}
	}
	return nullptr;
}

const UVillageQuestSubsystem::FTaskDef* UVillageQuestSubsystem::ActiveTask(const FString& Npc) const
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

FVillageQuestResult UVillageQuestSubsystem::Handle(const FString& Npc, const FString& Line, int32 Trust, const FVillageGift& Gift)
{
	// A typed line: work out what the player wants from keywords, then resolve it.
	FIntent Intent;
	Intent.bDecline = Has(Line, TEXT("decline"));
	Intent.bAccept = Has(Line, TEXT("accept"));
	Intent.bAskWork = Has(Line, TEXT("ask_work"));
	if (UVillageInventorySubsystem* I = Inv())
	{
		Intent.Items = I->MentionedItems(Line);
		Intent.bSell = Intent.Items.Num() > 0 && Has(Line, TEXT("sell")) && !I->IsGiftLine(Line);
		Intent.bBuy = Intent.Items.Num() > 0 && Has(Line, TEXT("buy"));
	}
	return Resolve(Npc, Trust, Gift, Intent);
}

FVillageQuestResult UVillageQuestSubsystem::HandleAction(const FString& Npc, const FString& Kind, int32 Trust, const FVillageGift& Gift, const TArray<TPair<FString, int32>>& Items)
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

FString UVillageQuestSubsystem::ActionLine(const FString& Kind, const TArray<TPair<FString, int32>>& Items) const
{
	FString Line = ActionLines.FindRef(Kind);
	if (Line.IsEmpty())
	{
		return Kind;
	}
	const UVillageInventorySubsystem* I = Inv();
	return Line.Replace(TEXT("{items}"), I ? *I->Describe(Items) : TEXT(""));
}

FString UVillageQuestSubsystem::PendingKind(const FString& Npc) const
{
	const FPending* P = Pending.Find(Npc);
	return P ? P->Kind : FString();
}

TArray<FVillageItemRow> UVillageQuestSubsystem::ListItems(const FString& Npc, const FString& Mode, int32 Trust) const
{
	TArray<FVillageItemRow> Rows;
	const UVillageInventorySubsystem* I = Inv();
	if (!I)
	{
		return Rows;
	}
	auto Add = [&](const FString& Item, int32 Max, const FString& Label)
	{
		FVillageItemRow R;
		R.Item = Item;
		R.Max = Max;
		R.Label = Label;
		Rows.Add(R);
	};
	if (Mode == TEXT("give"))
	{
		for (const FString& Item : I->ItemsOf(TEXT("player")))
		{
			const int32 N = I->Count(TEXT("player"), Item);
			Add(Item, N, FString::Printf(TEXT("%s  (you have %d)"), *I->ItemName(Item, 1), N));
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
			const int32 N = I->Count(Npc, Item);
			if (N > 0)
			{
				Add(Item, N, FString::Printf(TEXT("%s - %d coins each  (%d in stock)"), *I->ItemName(Item, 1), SellPrice(Item, 1, Trust), N));
			}
		}
	}
	else if (Mode == TEXT("sell"))
	{
		for (const FString& Item : Rules->Buys)
		{
			const int32 N = I->Count(TEXT("player"), Item);
			if (N > 0 && Item != TEXT("coin"))
			{
				Add(Item, N, FString::Printf(TEXT("%s - %d coins each  (you have %d)"), *I->ItemName(Item, 1), BuyPrice(Item, 1), N));
			}
		}
	}
	return Rows;
}

FVillageQuestResult UVillageQuestSubsystem::Resolve(const FString& Npc, int32 Trust, const FVillageGift& Gift, const FIntent& Intent)
{
	FVillageQuestResult Out;
	UVillageInventorySubsystem* I = Inv();
	if (!I)
	{
		return Out;
	}
	const bool bVerified = Gift.Items.Num() > 0 && Gift.bVerified;

	// 1. a verified handover that satisfies the active task completes it
	if (bVerified)
	{
		if (const FTaskDef* Task = ActiveTask(Npc))
		{
			bool bSatisfied = true;
			for (const TPair<FString, int32>& Req : Task->Requires)
			{
				int32 Given = 0;
				for (const TPair<FString, int32>& G : Gift.Items)
				{
					if (G.Key == Req.Key)
					{
						Given += G.Value;
					}
				}
				bSatisfied &= Given >= Req.Value;
			}
			if (bSatisfied)
			{
				Status.Add(Task->Id, TEXT("done"));
				TArray<TPair<FString, int32>> Paid;
				for (const TPair<FString, int32>& R : Task->Reward)
				{
					const int32 N = FMath::Min(R.Value, I->Count(Npc, R.Key));
					if (N > 0 && I->Transfer(Npc, TEXT("player"), R.Key, N))
					{
						Paid.Add({R.Key, N});
					}
				}
				Out.Notes = Note(TEXT("completed"), {{TEXT("items"), I->Describe(Gift.Items)}, {TEXT("reward"), Paid.Num() ? I->Describe(Paid) : FString(TEXT("nothing this time"))}});
				Out.bTrustOverride = true;
				Out.TrustDelta = Task->Trust;
				Out.Facts.Add({FactCompleted.Replace(TEXT("{title}"), *Task->Title), ImportanceCompleted});
				Out.Event = TEXT("completed");
				Pending.Remove(Npc);
				Save();
				return Out;
			}
		}
	}

	// 2. an answer to a pending offer or quote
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
		if (Intent.bAccept)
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
	return Out;
}

FVillageQuestResult UVillageQuestSubsystem::AskWork(const FString& Npc, int32 Trust)
{
	FVillageQuestResult Out;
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
		Out.Notes = Note(TEXT("offer"), {{TEXT("offer"), Task->Offer}, {TEXT("reward"), Inv()->Describe(Task->Reward)}});
		FPending P;
		P.Kind = TEXT("task");
		P.TaskId = Task->Id;
		Pending.Add(Npc, P);
		Out.Event = TEXT("offered");
	}
	return Out;
}

FVillageQuestResult UVillageQuestSubsystem::Quote(const FString& Npc, int32 Trust, bool bBuy, const TArray<TPair<FString, int32>>& Items)
{
	FVillageQuestResult Out;
	UVillageInventorySubsystem* I = Inv();
	const FTradeRules* Rules = Trade.Find(Npc);
	if (!Rules || Trust <= RefuseBelow)
	{
		Out.Notes = Note(TEXT("refuse_trade"), {{TEXT("reason"), Rules ? FString(TEXT("you do not deal with someone you despise")) : FString(TEXT("you have nothing to trade"))}});
		Out.Event = TEXT("refused");
		return Out;
	}
	const FString Item = Items[0].Key; // one item type per deal keeps the quote clear
	const int32 Qty = Items[0].Value;
	const TArray<TPair<FString, int32>> One = {{Item, Qty}};
	FPending P;
	P.Item = Item;
	P.Qty = Qty;
	if (bBuy)
	{
		if (!Rules->Sells.Contains(Item) || I->Count(Npc, Item) < Qty)
		{
			Out.Notes = Note(TEXT("refuse_trade"), {{TEXT("reason"), FString::Printf(TEXT("you do not have %s to sell"), *I->Describe(One))}});
			Out.Event = TEXT("refused");
			return Out;
		}
		P.Kind = TEXT("buy");
		P.Price = SellPrice(Item, Qty, Trust);
		Out.Notes = Note(TEXT("quote_sell"), {{TEXT("items"), I->Describe(One)}, {TEXT("price"), FString::FromInt(P.Price)}});
	}
	else
	{
		if (!Rules->Buys.Contains(Item) || Item == TEXT("coin"))
		{
			Out.Notes = Note(TEXT("refuse_trade"), {{TEXT("reason"), FString(TEXT("you have no use for that"))}});
			Out.Event = TEXT("refused");
			return Out;
		}
		if (I->Count(TEXT("player"), Item) < Qty)
		{
			Out.Notes = Note(TEXT("trade_failed"), {{TEXT("reason"), FString::Printf(TEXT("the player does not have %s"), *I->Describe(One))}});
			Out.Event = TEXT("failed");
			return Out;
		}
		P.Kind = TEXT("sell");
		P.Price = BuyPrice(Item, Qty);
		Out.Notes = Note(TEXT("quote_buy"), {{TEXT("items"), I->Describe(One)}, {TEXT("price"), FString::FromInt(P.Price)}});
	}
	Pending.Add(Npc, P);
	Out.Price = P.Price;
	Out.Event = TEXT("quoted");
	return Out;
}

FVillageQuestResult UVillageQuestSubsystem::Accept(const FString& Npc, const FPending& Pend)
{
	FVillageQuestResult Out;
	UVillageInventorySubsystem* I = Inv();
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
				Save();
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
		if (I->Count(TEXT("player"), TEXT("coin")) < Pend.Price)
		{
			Fail(FString::Printf(TEXT("the player cannot afford %d coins"), Pend.Price));
		}
		else if (I->Count(Npc, Pend.Item) < Pend.Qty)
		{
			Fail(TEXT("you no longer have it"));
		}
		else
		{
			I->Transfer(TEXT("player"), Npc, TEXT("coin"), Pend.Price);
			I->Transfer(Npc, TEXT("player"), Pend.Item, Pend.Qty);
			Out.Notes = Note(TEXT("trade_done"), {{TEXT("summary"), FString::Printf(TEXT("you sold %s for %d coins"), *I->Describe(One), Pend.Price)}});
			Out.Event = TEXT("traded");
		}
	}
	else
	{
		if (I->Count(Npc, TEXT("coin")) < Pend.Price)
		{
			Fail(FString::Printf(TEXT("you cannot afford %d coins"), Pend.Price));
		}
		else if (I->Count(TEXT("player"), Pend.Item) < Pend.Qty)
		{
			Fail(TEXT("the player no longer has it"));
		}
		else
		{
			I->Transfer(Npc, TEXT("player"), TEXT("coin"), Pend.Price);
			I->Transfer(TEXT("player"), Npc, Pend.Item, Pend.Qty);
			Out.Notes = Note(TEXT("trade_done"), {{TEXT("summary"), FString::Printf(TEXT("you bought %s for %d coins"), *I->Describe(One), Pend.Price)}});
			Out.Event = TEXT("traded");
		}
	}
	return Out;
}
