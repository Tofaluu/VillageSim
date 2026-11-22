#include "VillageQuestSubsystem.h"
#include "VillageData.h"
#include "VillagePrompts.h"
#include "VillageMemorySubsystem.h"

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

	FAutoConsoleCommandWithWorldAndArgs GGoodsCmd(TEXT("village.Goods"), TEXT("village.Goods <npc>: log what the NPC is told it trades (tests, spec T8/V9)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UGameInstance* GI = World ? World->GetGameInstance() : nullptr;
			const UVillageQuestSubsystem* Q = GI ? GI->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
			const UVillageMemorySubsystem* M = GI ? GI->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
			if (Q && M && Args.Num() > 0)
			{
				UE_LOG(LogVillageQuest, Log, TEXT("[village.Goods] %s | %s"), *Args[0], *Q->GoodsSection(Args[0], M->GetRelationship(Args[0], TEXT("player")).Trust).Replace(TEXT("\n"), TEXT(" || ")));
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GWorkCmd(TEXT("village.Work"), TEXT("village.Work <npc>: log the NPC's work section (tests, spec T12)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UGameInstance* GI = World ? World->GetGameInstance() : nullptr;
			const UVillageQuestSubsystem* Q = GI ? GI->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
			if (Q && Args.Num() > 0)
			{
				UE_LOG(LogVillageQuest, Log, TEXT("[village.Work] %s | %s"), *Args[0], *Q->WorkSection(Args[0]).TrimEnd().Replace(TEXT("\n"), TEXT(" ")));
			}
		}));

	FAutoConsoleCommand GJobOfferCmd(TEXT("village.JobOffer"), TEXT("village.JobOffer <text>: log whether the game reads the text as offering a job (tests, spec T12)"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			const FString Text = FString::Join(Args, TEXT(" "));
			UE_LOG(LogVillageQuest, Log, TEXT("[village.JobOffer] %s => %d"), *Text, VillagePrompts::JobOffer(Text) ? 1 : 0);
		}));

	TSharedPtr<FJsonObject> QuestGoodsJson() { return VillageData::Json(TEXT("prompts/goods.json")); } // spec X1: re-read when edited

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
				if (P.Key == TEXT("ask_price"))
				{
					ReadStrings(O, TEXT("pays_phrases"), PricePaysPhrases);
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
	TArray<TSharedPtr<FJsonValue>> Made; // spec J1: jobs made from shortages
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
		for (const TPair<const TCHAR*, const TArray<TPair<FString, int32>>*>& F : {TPair<const TCHAR*, const TArray<TPair<FString, int32>>*>(TEXT("requires"), &T.Requires),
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
	VillageSave::Stage(QuestStatePath(), Text); // written with the other files at the end of the frame (spec W1)
}

void UVillageQuestSubsystem::LoadState()
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	VillageSave::Recover(); // finish or discard a save a crash interrupted, before reading (spec W2)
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
	const TArray<TSharedPtr<FJsonValue>>* MadeList = nullptr;
	if (Root->TryGetArrayField(TEXT("made"), MadeList)) // spec J1
	{
		for (const TSharedPtr<FJsonValue>& V : *MadeList)
		{
			const TSharedPtr<FJsonObject> O = V->AsObject();
			FTaskDef T;
			O->TryGetStringField(TEXT("id"), T.Id);
			O->TryGetStringField(TEXT("giver"), T.Giver);
			O->TryGetStringField(TEXT("title"), T.Title);
			O->TryGetStringField(TEXT("offer"), T.Offer);
			ReadItemMap(O, TEXT("requires"), T.Requires);
			ReadItemMap(O, TEXT("reward"), T.Reward);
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
}

bool UVillageQuestSubsystem::IsFarewell(const FString& Line) const
{
	const FString File = TEXT("data/tasks.json"); // read through VillageData: an edit takes effect at once (spec X1)
	const TSharedPtr<FJsonObject> Spec = VillageData::Obj(VillageData::Obj(VillageData::Json(File), TEXT("intents"), File), TEXT("farewell"), File);
	TArray<FString> Words, Whole, End, TrailingRaw, Lead;
	Spec->TryGetStringArrayField(TEXT("lead"), Lead);
	Spec->TryGetStringArrayField(TEXT("words"), Words);
	Spec->TryGetStringArrayField(TEXT("clause_phrases"), Whole);
	Spec->TryGetStringArrayField(TEXT("clause_end_phrases"), End);
	Spec->TryGetStringArrayField(TEXT("trailing"), TrailingRaw);
	TArray<FString> Toks;
	UVillageInventorySubsystem::Tokenize(Line, Toks);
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
	// clauses: runs of text up to and including their punctuation (tools/village_quests.py: [^.!?,;:]+[.!?,;:]*)
	auto IsMark = [](TCHAR C) { return C == TEXT('.') || C == TEXT('!') || C == TEXT('?') || C == TEXT(',') || C == TEXT(';') || C == TEXT(':'); };
	int32 i = 0;
	while (i < Line.Len())
	{
		while (i < Line.Len() && IsMark(Line[i]))
		{
			++i;
		}
		const int32 Start = i;
		while (i < Line.Len() && !IsMark(Line[i]))
		{
			++i;
		}
		if (i == Start)
		{
			break;
		}
		const FString Clause = Line.Mid(Start, i - Start);
		bool bQuestion = false;
		while (i < Line.Len() && IsMark(Line[i]))
		{
			bQuestion = Line[i] == TEXT('?'); // the clause's last mark (rstrip().endswith('?'))
			++i;
		}
		TArray<FString> CT;
		UVillageInventorySubsystem::Tokenize(Clause, CT);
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
						// only lead-in words may stand before the phrase ("well I must be going"); anything else means it is
						// part of a sentence about something else ("found some on my way")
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
			if (Cut == 0)
			{
				break;
			}
			CT.SetNum(CT.Num() - Cut);
		}
	}
	return false;
}

static FAutoConsoleCommandWithWorldAndArgs GFarewellCmd(TEXT("village.Farewell"), TEXT("village.Farewell <text>: log whether the game takes the text as the player saying goodbye (tests, spec C6)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const UVillageQuestSubsystem* Q = World && World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
		const FString Text = FString::Join(Args, TEXT(" "));
		if (Q)
		{
			UE_LOG(LogVillageQuest, Log, TEXT("[village.Farewell] %s | %s"), Q->IsFarewell(Text) ? TEXT("yes") : TEXT("no"), *Text);
		}
	}));

FString UVillageQuestSubsystem::FarewellNote() const
{
	const FString File = TEXT("data/tasks.json");
	FString Note;
	VillageData::Obj(VillageData::Json(File), TEXT("notes"), File)->TryGetStringField(TEXT("farewell"), Note);
	return Note;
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
	return NeedJob(Npc); // spec J1: a real shortage the village can supply
}

namespace
{
	TSharedPtr<FJsonObject> Needs() { return VillageData::Obj(VillageData::Json(TEXT("data/tasks.json")), TEXT("needs"), TEXT("data/tasks.json")); }
	double NeedNum(const TCHAR* K) { return VillageData::Num(Needs(), K, TEXT("data/tasks.json")); }
	TArray<TSharedPtr<FJsonValue>> NeedsOf(const FString& Npc)
	{
		const TSharedPtr<FJsonObject> V = VillageData::Obj(Needs(), TEXT("villagers"), TEXT("data/tasks.json"));
		const TArray<TSharedPtr<FJsonValue>>* L = nullptr;
		return V.IsValid() && V->TryGetArrayField(Npc, L) ? *L : TArray<TSharedPtr<FJsonValue>>();
	}
	TArray<TSharedPtr<FJsonValue>> QuestMakesOf(const FString& Npc)
	{
		const TSharedPtr<FJsonObject> Root = VillageData::Json(TEXT("data/tasks.json"));
		const TSharedPtr<FJsonObject>* MakesObj = nullptr;
		const TSharedPtr<FJsonObject>* V = nullptr;
		const TArray<TSharedPtr<FJsonValue>>* L = nullptr;
		if (Root.IsValid() && Root->TryGetObjectField(TEXT("makes"), MakesObj) && (*MakesObj)->TryGetObjectField(TEXT("villagers"), V)
			&& (*V)->TryGetArrayField(Npc, L))
		{
			return *L;
		}
		return TArray<TSharedPtr<FJsonValue>>();
	}
	FString FillIn(FString T, std::initializer_list<TPair<const TCHAR*, FString>> Values)
	{
		for (const TPair<const TCHAR*, FString>& V : Values)
		{
			T = T.Replace(*FString::Printf(TEXT("{%s}"), V.Key), *V.Value);
		}
		return T;
	}
}

bool UVillageQuestSubsystem::Obtainable(const FString& Item, const FString& Npc) const
{
	const TSharedPtr<FJsonObject> G = VillageData::Json(TEXT("data/gather.json"));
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
	const UVillageInventorySubsystem* I = Inv();
	for (const TPair<FString, FTradeRules>& T : Trade)
	{
		if (T.Key != Npc && T.Value.Sells.Contains(Item) && I && I->Count(T.Key, Item) > 0)
		{
			return true;
		}
	}
	return false;
}

const UVillageQuestSubsystem::FTaskDef* UVillageQuestSubsystem::NeedJob(const FString& Npc) const
{
	const UVillageInventorySubsystem* I = Inv();
	if (!I)
	{
		return nullptr;
	}
	for (const TSharedPtr<FJsonValue>& V : NeedsOf(Npc))
	{
		const TSharedPtr<FJsonObject> N = V->AsObject();
		const FString Item = N->GetStringField(TEXT("item"));
		const int32 Keep = static_cast<int32>(N->GetNumberField(TEXT("keep")));
		const int32 Stock = I->Count(Npc, Item);
		const int32 Short = Keep - Stock;
		if (Short < static_cast<int32>(NeedNum(TEXT("min_short"))) || !Obtainable(Item, Npc))
		{
			continue;
		}
		const int32 Qty = FMath::Min(Short, static_cast<int32>(NeedNum(TEXT("max_qty"))));
		const int32 Bonus = static_cast<int32>(NeedNum(TEXT("bonus_percent")));
		const int32 Price = (BuyPrice(Item, Qty) * (100 + Bonus) + 99) / 100; // rounded up, as -(-a // b)
		const int32 Coins = FMath::Min(I->Count(Npc, TEXT("coin")), Price);
		if (Coins < 1)
		{
			continue;
		}
		int32 K = 0;
		for (const FTaskDef& T : Tasks)
		{
			K += T.bMade && T.Giver == Npc && T.Requires.ContainsByPredicate([&Item](const TPair<FString, int32>& R) { return R.Key == Item; }) ? 1 : 0;
		}
		const FString Items = I->Describe({{Item, Qty}});
		FTaskDef Job;
		Job.Id = FString::Printf(TEXT("need_%s_%s_%d"), *Npc, *Item, K + 1);
		Job.Giver = Npc;
		Job.Title = FillIn(VillageData::Str(Needs(), TEXT("title"), TEXT("data/tasks.json")), {{TEXT("items"), Items}});
		Job.Offer = FillIn(VillageData::Str(Needs(), TEXT("offer"), TEXT("data/tasks.json")),
			{{TEXT("item"), I->ItemName(Item, 1)}, {TEXT("stock"), FString::FromInt(Stock)}, {TEXT("keep"), FString::FromInt(Keep)}, {TEXT("items"), Items}});
		Job.Requires = {{Item, Qty}};
		Job.Reward = {{TEXT("coin"), Coins}};
		Job.Trust = static_cast<int32>(NeedNum(TEXT("trust")));
		Job.MinTrust = static_cast<int32>(NeedNum(TEXT("min_trust")));
		Job.bMade = true;
		Tasks.Add(Job);
		UE_LOG(LogVillageQuest, Log, TEXT("[need] %s is short of %s (%d of %d): job %s, reward %d coin"), *Npc, *Item, Stock, Keep, *Job.Id, Coins);
		return &Tasks.Last();
	}
	return nullptr;
}

void UVillageQuestSubsystem::Use(const FString& Npc, const FString& Activity, double Minutes)
{
	UVillageInventorySubsystem* I = Inv();
	if (!I)
	{
		return;
	}
	for (const TSharedPtr<FJsonValue>& V : NeedsOf(Npc))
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
			const int32 Take = FMath::Min(Whole, I->Count(Npc, Item));
			if (Take > 0)
			{
				I->Add(Npc, Item, -Take);
				UE_LOG(LogVillageQuest, Log, TEXT("[need] %s's %s used %d %s (%d left)"), *Npc, *Activity, Take, *Item, I->Count(Npc, Item));
			}
			U -= Whole;
		}
	}
}

void UVillageQuestSubsystem::Make(const FString& Npc, const FString& Activity, double Minutes)
{
	UVillageInventorySubsystem* I = Inv();
	if (!I)
	{
		return;
	}
	for (const TSharedPtr<FJsonValue>& V : QuestMakesOf(Npc))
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
			if (I->Count(Npc, Item) >= Max)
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
						if (I->Count(Npc, Inp.Key) < Need)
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
								I->Add(Npc, Inp.Key, -Take);
								InpAcc = FMath::Max(0.0, InpAcc - Take);
							}
						}
					}
				}
				I->Add(Npc, Item, 1);
				++MadeCount;
			}
			if (MadeCount > 0)
			{
				UE_LOG(LogVillageQuest, Log, TEXT("[make] %s's %s made %d %s (%d now)"), *Npc, *Activity, MadeCount, *Item, I->Count(Npc, Item));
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
}

FString UVillageQuestSubsystem::StockLine(const FString& Npc) const
{
	const TSharedPtr<FJsonObject>& G = QuestGoodsJson();
	auto Str = [&G](const TCHAR* K) { FString V; G->TryGetStringField(K, V); return V; };
	const UVillageInventorySubsystem* I = Inv();
	TArray<FString> Parts;
	for (const TSharedPtr<FJsonValue>& V : NeedsOf(Npc))
	{
		const TSharedPtr<FJsonObject> N = V->AsObject();
		const FString Item = N->GetStringField(TEXT("item"));
		Parts.Add(FillIn(Str(Obtainable(Item, Npc) ? TEXT("stock_item") : TEXT("stock_item_none")),
			{{TEXT("item"), I ? I->ItemName(Item, 1) : Item}, {TEXT("count"), FString::FromInt(I ? I->Count(Npc, Item) : 0)},
			 {TEXT("keep"), FString::FromInt(static_cast<int32>(N->GetNumberField(TEXT("keep"))))}}));
	}
	return Parts.Num() ? Str(TEXT("stock_line")).Replace(TEXT("{stock}"), *FString::Join(Parts, TEXT("; "))) : FString();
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

bool UVillageQuestSubsystem::ReadsIntent(const FString& Line) const
{
	if (Has(Line, TEXT("ask_work")))
	{
		return true;
	}
	const UVillageInventorySubsystem* I = Inv();
	if (!I || I->MentionedItems(Line).Num() == 0)
	{
		return false;
	}
	// with an item named: selling, buying, or a price question (whichever way it is meant, it is the trade rules' line)
	return (Has(Line, TEXT("sell")) && !I->IsGiftLine(Line)) || Has(Line, TEXT("buy")) || Has(Line, TEXT("ask_price"));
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
		if (const FPending* P = Pending.Find(Npc); P && (P->Kind == TEXT("buy") || P->Kind == TEXT("sell")) && Has(Line, TEXT("buy")))
		{
			if (Intent.Items.Num() == 0)
			{
				Intent.Items.Add({P->Item, I->ExplicitQuantity(Line, P->Qty)});
				Intent.bBuy = P->Kind == TEXT("buy");
				Intent.bSell = P->Kind == TEXT("sell");
			}
			Intent.bAccept = Intent.Items.Num() == 1 && Intent.Items[0].Key == P->Item && Intent.Items[0].Value == P->Qty
				&& !Line.Contains(TEXT("?")) && !Has(Line, TEXT("ask_price"));
		}
		TArray<FString> Toks;
		FString Cur;
		for (const TCHAR Ch : Line.ToLower())
		{
			if (FChar::IsAlnum(Ch) || Ch == TEXT('\''))
			{
				Cur.AppendChar(Ch);
			}
			else if (!Cur.IsEmpty())
			{
				Toks.Add(Cur);
				Cur.Reset();
			}
		}
		if (!Cur.IsEmpty())
		{
			Toks.Add(Cur);
		}
		const FString Padded = TEXT(" ") + FString::Join(Toks, TEXT(" ")) + TEXT(" ");
		for (const FString& P : PricePaysPhrases)
		{
			Intent.bPricePays |= Padded.Contains(TEXT(" ") + P + TEXT(" "));
		}
		if (Intent.Items.Num() > 0 && Intent.bPricePays && Has(Line, TEXT("ask_price")) && !Intent.bSell)
		{
			Intent.bBuy = false; // "how much would you give for X": what the NPC pays, not what it charges
		}
		Intent.bAskPrice = Intent.Items.Num() > 0 && Has(Line, TEXT("ask_price")) && !Intent.bBuy && !Intent.bSell;
	}
	return Resolve(Npc, Trust, Gift, Intent);
}

FVillageQuestResult UVillageQuestSubsystem::PriceAnswer(const FString& Npc, int32 Trust, const TArray<TPair<FString, int32>>& Items, bool bPays)
{
	FVillageQuestResult Out;
	const UVillageInventorySubsystem* I = Inv();
	const FTradeRules* Rules = Trade.Find(Npc);
	if (!I)
	{
		return Out;
	}
	if (!Rules || Trust <= RefuseBelow)
	{
		const FString* Refuse = Notes.Find(TEXT("refuse_trade"));
		Out.Notes = Refuse ? Refuse->Replace(TEXT("{reason}"), Rules ? TEXT("you do not deal with someone you despise") : TEXT("you have nothing to trade")) : FString();
		Out.Event = TEXT("refused");
		return Out;
	}
	auto Note = [this](const TCHAR* Key) { const FString* N = Notes.Find(Key); return N ? *N : FString(); };
	for (const TPair<FString, int32>& It : Items)
	{
		FString Name = I->ItemName(It.Key, 2);
		FString Rest;
		if (Name.Split(TEXT(" "), nullptr, &Rest))
		{
			Name = Rest;
		}
		const bool bSells = Rules->Sells.Contains(It.Key);
		const bool bBuys = Rules->Buys.Contains(It.Key);
		const int32 Stock = I->Count(Npc, It.Key);
		if (bBuys && (bPays || !bSells))
		{
			Out.Notes += Note(TEXT("price_buys")).Replace(TEXT("{item}"), *Name).Replace(TEXT("{price}"), *FString::FromInt(BuyPrice(It.Key, 1)));
		}
		else if (bSells && Stock > 0)
		{
			Out.Notes += Note(TEXT("price_sells")).Replace(TEXT("{item}"), *Name).Replace(TEXT("{price}"), *FString::FromInt(SellPrice(It.Key, 1, Trust)))
				.Replace(TEXT("{stock}"), *(Stock == 1 ? TEXT("1 ") + I->ItemName(It.Key, 1) : I->ItemName(It.Key, Stock)));
		}
		else if (bSells)
		{
			Out.Notes += Note(TEXT("price_out")).Replace(TEXT("{item}"), *Name);
		}
		else
		{
			Out.Notes += Note(TEXT("price_none")).Replace(TEXT("{item}"), *Name);
		}
	}
	Out.Event = TEXT("priced");
	return Out;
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

TArray<FString> UVillageQuestSubsystem::PriceMismatches(const FString& Reply, const FString& Npc, int32 Trust, const FString& JustNowNotes, const TArray<FString>& Asked) const
{
	TArray<FString> Out;
	const UVillageInventorySubsystem* I = Inv();
	if (!I)
	{
		return Out;
	}
	const TArray<int32> FromNotes = VillagePrompts::UngroundedNumbers(JustNowNotes, FString()); // every number the notes state (all are "ungrounded" in an empty context)
	auto Plural = [I](const FString& Item) { FString P = I->ItemName(Item, 2); FString Rest; return P.Split(TEXT(" "), nullptr, &Rest) ? Rest : P; };
	for (const FString& Sentence : VillagePrompts::Sentences(Reply))
	{
		TArray<FString> Items;
		for (const TPair<FString, int32>& It : I->MentionedItems(Sentence))
		{
			if (It.Key != TEXT("coin"))
			{
				Items.AddUnique(It.Key);
			}
		}
		if (Items.Num() == 0)
		{
			Items = Asked; // an answer that names no item is about what the player asked (spec T11)
			Items.Remove(TEXT("coin"));
		}
		if (Items.Num() == 0)
		{
			continue;
		}
		bool bAnswered = false; // the game gave this turn's price for an item asked about: only that price counts
		for (const FString& Item : Items)
		{
			bAnswered |= !JustNowNotes.TrimStartAndEnd().IsEmpty() && Asked.Contains(Item); // the game answered about it this turn: only what it said counts
		}
		for (const int32 Amount : VillagePrompts::PriceClaims(Sentence))
		{
			if (FromNotes.Contains(Amount))
			{
				continue;
			}
			bool bOk = false;
			TArray<FString> Real;
			for (const FString& Item : Items)
			{
				bOk |= !(bAnswered && Asked.Contains(Item)) && (Amount == SellPrice(Item, 1, Trust) || Amount == BuyPrice(Item, 1));
				Real.Add(FString::Printf(TEXT("%s: sells at %d, buys at %d"), *Plural(Item), SellPrice(Item, 1, Trust), BuyPrice(Item, 1)));
			}
			if (!bOk)
			{
				Out.Add(FString::Printf(TEXT("%d coins for %s (the game's prices: %s)"), Amount, *FString::Join(Items, TEXT(" / ")), *FString::Join(Real, TEXT("; "))));
			}
		}
	}
	return Out;
}

FString UVillageQuestSubsystem::WorkSection(const FString& Npc) const
{
	const TSharedPtr<FJsonObject>& G = QuestGoodsJson();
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

TArray<FString> UVillageQuestSubsystem::OfferOmissions(const FString& Reply, const FString& Npc, const FString& Event) const
{
	TArray<FString> Out;
	const FPending* P = Pending.Find(Npc);
	const UVillageInventorySubsystem* I = Inv();
	if (Event != TEXT("offered") || !P || P->Kind != TEXT("task") || !I)
	{
		return Out;
	}
	for (const FTaskDef& T : Tasks)
	{
		if (T.Id != P->TaskId)
		{
			continue;
		}
		for (const TPair<FString, int32>& It : I->MentionedItems(Reply))
		{
			if (T.Requires.ContainsByPredicate([&It](const TPair<FString, int32>& R) { return R.Key == It.Key; }))
			{
				return Out;
			}
		}
		FString Note;
		QuestGoodsJson()->TryGetStringField(TEXT("offer_left_out"), Note);
		Out.Add(Note.Replace(TEXT("{offer}"), *T.Offer));
	}
	return Out;
}

TArray<FString> UVillageQuestSubsystem::JobMismatches(const FString& Reply, const FString& Npc, const FString& JustNowNotes) const
{
	// A job is real when the game offered it this turn (its text is in the notes), it waits for an answer, or it is under
	// way; a sentence offering work may then name only that job's items. Anything else is a made-up job (spec T12).
	TSet<FString> Allowed;
	FString JobNumbers; // spec T16: the real job's own numbers (quantities and reward), the only ones an offer may state
	bool bReal = false;
	const FPending* P = Pending.Find(Npc);
	for (const FTaskDef& T : Tasks)
	{
		const FString* S = Status.Find(T.Id);
		if (T.Giver == Npc && (JustNowNotes.Contains(T.Offer) || (S && *S == TEXT("active")) || (P && P->Kind == TEXT("task") && P->TaskId == T.Id)))
		{
			bReal = true;
			for (const TPair<FString, int32>& R : T.Requires)
			{
				Allowed.Add(R.Key);
				JobNumbers += FString::Printf(TEXT(" %d"), R.Value);
			}
			for (const TPair<FString, int32>& R : T.Reward)
			{
				JobNumbers += FString::Printf(TEXT(" %d"), R.Value);
			}
		}
	}
	TArray<FString> Out;
	const UVillageInventorySubsystem* I = Inv();
	for (const FString& Sentence : VillagePrompts::Sentences(Reply))
	{
		if (!VillagePrompts::JobOffer(Sentence))
		{
			continue;
		}
		bool bOnlyAllowed = true;
		if (I)
		{
			for (const TPair<FString, int32>& It : I->MentionedItems(Sentence))
			{
				bOnlyAllowed &= It.Key == TEXT("coin") || Allowed.Contains(It.Key);
			}
		}
		bOnlyAllowed &= VillagePrompts::UngroundedNumbers(Sentence, JobNumbers).Num() == 0; // only its numbers (spec T16)
		if (!(bReal && bOnlyAllowed))
		{
			Out.Add(FString::Printf(TEXT("a job you do not have: \"%s\""), *Sentence.Left(70)));
		}
	}
	return Out;
}

FString UVillageQuestSubsystem::GoodsSection(const FString& Npc, int32 Trust) const
{
	const TSharedPtr<FJsonObject>& G = QuestGoodsJson();
	auto Str = [&G](const TCHAR* K) { FString V; G->TryGetStringField(K, V); return V; };
	const UVillageInventorySubsystem* I = Inv();
	const FTradeRules* Rules = Trade.Find(Npc);
	if (!Rules || !I)
	{
		return Str(TEXT("none"));
	}
	if (Trust <= RefuseBelow)
	{
		return Str(TEXT("refuse"));
	}
	auto Plural = [I](const FString& Item) { FString P = I->ItemName(Item, 2); FString Rest; return P.Split(TEXT(" "), nullptr, &Rest) ? Rest : P; };
	auto Amount = [I](const FString& Item, int32 N) { return N == 1 ? TEXT("1 ") + I->ItemName(Item, 1) : I->ItemName(Item, N); };
	FString Out = Str(TEXT("header"));
	for (const FString& Item : Rules->Sells)
	{
		const int32 N = I->Count(Npc, Item);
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

	// 1. a verified handover of what the active task needs counts toward it; when all is in, the task completes (T1, T14)
	if (bVerified)
	{
		const FTaskDef* Task = ActiveTask(Npc);
		TArray<TPair<FString, int32>> Useful;
		auto Required = [Task](const FString& Item) -> int32
		{
			for (const TPair<FString, int32>& R : Task->Requires)
			{
				if (R.Key == Item)
				{
					return R.Value;
				}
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
				Out.Notes = Note(TEXT("delivered"), {{TEXT("items"), I->Describe(Useful)}, {TEXT("left"), I->Describe(Left)}});
				Out.bTrustOverride = true;
				Out.TrustDelta = 0; // the job's trust comes when it is done
				Out.Facts.Add({FactDelivered.Replace(TEXT("{title}"), *Task->Title).Replace(TEXT("{items}"), *I->Describe(Useful)), ImportanceDelivered});
				Out.Event = TEXT("delivered");
				Pending.Remove(Npc);
				Save();
				return Out;
			}
			{
				Progress.Remove(Task->Id);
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
	const int32 Qty = bBuy && Items[0].Value > 0 ? FMath::Min(Items[0].Value, I->Count(Npc, Item)) : Items[0].Value;
	const TArray<TPair<FString, int32>> One = {{Item, Qty}};
	FPending P;
	P.Item = Item;
	P.Qty = Qty;
	if (bBuy)
	{
		if (!Rules->Sells.Contains(Item) || Qty <= 0)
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
