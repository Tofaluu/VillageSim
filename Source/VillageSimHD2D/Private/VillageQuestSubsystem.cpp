#include "VillageQuestSubsystem.h"
#include "VillageData.h"
#include "VillagePrompts.h"
#include "VillageMemorySubsystem.h"
#include "VillageSave.h"

#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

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

	FAutoConsoleCommandWithWorldAndArgs GFarewellCmd(TEXT("village.Farewell"), TEXT("village.Farewell <text>: log whether the game takes the text as the player saying goodbye (tests, spec C6)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const UVillageQuestSubsystem* Q = World && World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
			const FString Text = FString::Join(Args, TEXT(" "));
			if (Q)
			{
				UE_LOG(LogVillageQuest, Log, TEXT("[village.Farewell] %s | %s"), Q->IsFarewell(Text) ? TEXT("yes") : TEXT("no"), *Text);
			}
		}));
}

UVillageInventorySubsystem* UVillageQuestSubsystem::Inv() const
{
	return GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageInventorySubsystem>() : nullptr;
}

void UVillageQuestSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Collection.InitializeDependency<UVillageInventorySubsystem>();
	Super::Initialize(Collection);

	FVillageQuests::FStockAccess Access;
	Access.Count = [this](const FString& Owner, const FString& Item)
	{
		const UVillageInventorySubsystem* I = Inv();
		return I ? I->Count(Owner, Item) : 0;
	};
	Access.Add = [this](const FString& Owner, const FString& Item, int32 Delta)
	{
		if (UVillageInventorySubsystem* I = Inv())
		{
			I->Add(Owner, Item, Delta);
		}
	};
	Access.Transfer = [this](const FString& Src, const FString& Dst, const FString& Item, int32 Qty)
	{
		UVillageInventorySubsystem* I = Inv();
		return I ? I->Transfer(Src, Dst, Item, Qty) : false;
	};
	Access.ItemValue = [this](const FString& Item)
	{
		const UVillageInventorySubsystem* I = Inv();
		return I ? I->ItemValue(Item) : 1;
	};
	Access.ItemName = [this](const FString& Item, int32 Qty)
	{
		const UVillageInventorySubsystem* I = Inv();
		return I ? I->ItemName(Item, Qty) : Item;
	};
	Access.Describe = [this](const TArray<TPair<FString, int32>>& Items)
	{
		const UVillageInventorySubsystem* I = Inv();
		return I ? I->Describe(Items) : FString();
	};
	Access.MentionedItems = [this](const FString& Line)
	{
		const UVillageInventorySubsystem* I = Inv();
		return I ? I->MentionedItems(Line) : TArray<TPair<FString, int32>>();
	};
	Access.IsGiftLine = [this](const FString& Line)
	{
		const UVillageInventorySubsystem* I = Inv();
		return I ? I->IsGiftLine(Line) : false;
	};
	Access.ExplicitQuantity = [this](const FString& Line, int32 Default)
	{
		const UVillageInventorySubsystem* I = Inv();
		return I ? I->ExplicitQuantity(Line, Default) : Default;
	};
	Access.ItemsOf = [this](const FString& Owner)
	{
		const UVillageInventorySubsystem* I = Inv();
		return I ? I->ItemsOf(Owner) : TArray<FString>();
	};
	Access.OnLog = [](const FString& Msg)
	{
		UE_LOG(LogVillageQuest, Log, TEXT("%s"), *Msg);
	};

	Core = MakeUnique<FVillageQuests>(MoveTemp(Access));
	LoadState();
	UE_LOG(LogVillageQuest, Log, TEXT("%d tasks, %d traders; %s"), Core->Tasks.Num(), Core->Trade.Num(), *Core->Summary());
}

void UVillageQuestSubsystem::ResetAll()
{
	if (Core)
	{
		Core->ResetAll();
		Save();
	}
}

void UVillageQuestSubsystem::Save() const
{
	if (Core)
	{
		VillageSave::Stage(QuestStatePath(), Core->SaveState()); // written with the other files at the end of the frame (spec W1)
	}
}

void UVillageQuestSubsystem::LoadState()
{
	VillageSave::Recover(); // finish or discard a save a crash interrupted, before reading (spec W2)
	FString Text;
	if (Core && FFileHelper::LoadFileToString(Text, *QuestStatePath()))
	{
		Core->LoadState(Text);
	}
}

FVillageQuestResult UVillageQuestSubsystem::ToResult(const FVillageQuests::FResult& In)
{
	FVillageQuestResult Out;
	Out.Notes = In.Notes;
	Out.Event = In.Event;
	Out.bTrustOverride = In.bTrustOverride;
	Out.TrustDelta = In.TrustDelta;
	Out.Facts = In.Facts;
	Out.Price = In.Price;
	return Out;
}

FVillageQuests::FGiftInput UVillageQuestSubsystem::ToGift(const FVillageGift& In)
{
	FVillageQuests::FGiftInput Out;
	Out.Items = In.Items;
	Out.bVerified = In.bVerified;
	return Out;
}

void UVillageQuestSubsystem::Use(const FString& Npc, const FString& Activity, double Minutes)
{
	if (Core && Inv())
	{
		Core->Use(Npc, Activity, Minutes);
	}
}

void UVillageQuestSubsystem::Make(const FString& Npc, const FString& Activity, double Minutes)
{
	if (Core && Inv())
	{
		Core->Make(Npc, Activity, Minutes);
	}
}

FString UVillageQuestSubsystem::StockLine(const FString& Npc) const
{
	return Core ? Core->StockLine(Npc) : FString();
}

bool UVillageQuestSubsystem::Obtainable(const FString& Item, const FString& Npc) const
{
	return Core ? Core->Obtainable(Item, Npc) : false;
}

FVillageQuestResult UVillageQuestSubsystem::Handle(const FString& NpcId, const FString& Line, int32 Trust, const FVillageGift& Gift)
{
	if (!Core || !Inv())
	{
		return FVillageQuestResult();
	}
	const FVillageQuests::FResult R = Core->Handle(NpcId, Line, Trust, ToGift(Gift));
	if (R.bStateChanged)
	{
		Save();
	}
	return ToResult(R);
}

FVillageQuestResult UVillageQuestSubsystem::HandleAction(const FString& NpcId, const FString& Kind, int32 Trust, const FVillageGift& Gift, const TArray<TPair<FString, int32>>& Items)
{
	if (!Core || !Inv())
	{
		return FVillageQuestResult();
	}
	const FVillageQuests::FResult R = Core->HandleAction(NpcId, Kind, Trust, ToGift(Gift), Items);
	if (R.bStateChanged)
	{
		Save();
	}
	return ToResult(R);
}

FString UVillageQuestSubsystem::ActionLine(const FString& Kind, const TArray<TPair<FString, int32>>& Items) const
{
	return Core ? Core->ActionLine(Kind, Items) : Kind;
}

FString UVillageQuestSubsystem::PendingKind(const FString& NpcId) const
{
	return Core ? Core->PendingKind(NpcId) : FString();
}

bool UVillageQuestSubsystem::ReadsIntent(const FString& Line) const
{
	return Core && Inv() ? Core->ReadsIntent(Line) : false;
}

bool UVillageQuestSubsystem::HasActiveTask(const FString& NpcId) const
{
	return Core ? Core->ActiveTask(NpcId) != nullptr : false;
}

TArray<FString> UVillageQuestSubsystem::OfferOmissions(const FString& Reply, const FString& NpcId, const FString& Event) const
{
	return Core && Inv() ? Core->OfferOmissions(Reply, NpcId, Event) : TArray<FString>();
}

TArray<FVillageItemRow> UVillageQuestSubsystem::ListItems(const FString& NpcId, const FString& Mode, int32 Trust) const
{
	TArray<FVillageItemRow> Rows;
	if (!Core || !Inv())
	{
		return Rows;
	}
	for (const FVillageQuests::FItemRow& R : Core->ListItems(NpcId, Mode, Trust))
	{
		FVillageItemRow Row;
		Row.Item = R.Item;
		Row.Name = Core->ItemName(R.Item, 1);
		Row.Label = R.Label;
		Row.Max = R.Max;
		Row.bHasPrice = R.bHasPrice;
		Row.Price = R.Price;
		Rows.Add(Row);
	}
	return Rows;
}

FString UVillageQuestSubsystem::Summary() const
{
	return Core ? Core->Summary() : FString(TEXT("no task started"));
}

FString UVillageQuestSubsystem::ActiveTaskLine() const
{
	return Core ? Core->ActiveTaskLine() : FString();
}

FString UVillageQuestSubsystem::GoodsSection(const FString& Npc, int32 Trust) const
{
	return Core && Inv() ? Core->GoodsSection(Npc, Trust) : FString();
}

FString UVillageQuestSubsystem::WorkSection(const FString& Npc) const
{
	return Core ? Core->WorkSection(Npc) : FString();
}

FString UVillageQuestSubsystem::BriefJobLine(const FString& Npc) const
{
	if (!Core)
	{
		return FString();
	}
	const FString File = TEXT("prompts/brief.json");
	const TSharedPtr<FJsonObject> B = VillageData::Json(File);
	auto FillTask = [&](const FVillageQuests::FTaskDef& T, const TCHAR* Key) -> FString
	{
		const int32 Qty = T.Requires.Num() > 0 ? T.Requires[0].Value : 1;
		const FString Item = T.Requires.Num() > 0 ? Core->ItemName(T.Requires[0].Key, 1) : T.Title;
		const FString Reward = T.Reward.Num() > 0 ? FString::Printf(TEXT("%d coins"), T.Reward[0].Value) : FString(TEXT("0 coins"));
		if (B.IsValid())
		{
			const FString Tmpl = VillageData::Str(B, Key, File);
			if (!Tmpl.IsEmpty())
			{
				return Tmpl.Replace(TEXT("{qty}"), *FString::FromInt(Qty)).Replace(TEXT("{item}"), *Item)
					.Replace(TEXT("{reward}"), *Reward).Replace(TEXT("{when}"), TEXT("earlier"));
			}
		}
		return T.Offer;
	};
	if (const FVillageQuests::FTaskDef* Active = Core->ActiveTask(Npc))
	{
		return FillTask(*Active, TEXT("between_job_open"));
	}
	if (Core->PendingKind(Npc) == TEXT("task"))
	{
		if (const FVillageQuests::FTaskDef* T = Core->TaskFor(Npc))
		{
			return FillTask(*T, TEXT("between_job_offer"));
		}
	}
	return FString();
}

int32 UVillageQuestSubsystem::SellPrice(const FString& Item, int32 Qty, int32 Trust) const
{
	return Core ? Core->SellPrice(Item, Qty, Trust) : 1;
}

int32 UVillageQuestSubsystem::BuyPrice(const FString& Item, int32 Qty) const
{
	return Core ? Core->BuyPrice(Item, Qty) : 1;
}

bool UVillageQuestSubsystem::IsFarewell(const FString& Line) const
{
	return Core ? Core->IsFarewell(Line) : false;
}

FString UVillageQuestSubsystem::FarewellNote() const
{
	return Core ? Core->FarewellNote() : FString();
}

TArray<FString> UVillageQuestSubsystem::PriceMismatches(const FString& Reply, const FString& Npc, int32 Trust, const FString& JustNowNotes, const TArray<FString>& Asked) const
{
	TArray<FString> Out;
	const UVillageInventorySubsystem* I = Inv();
	if (!I || !Core)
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
			bAnswered |= !JustNowNotes.TrimStartAndEnd().IsEmpty() && Asked.Contains(Item);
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

TArray<FString> UVillageQuestSubsystem::JobMismatches(const FString& Reply, const FString& Npc, const FString& JustNowNotes) const
{
	// A job is real when the game offered it this turn (its text is in the notes), it waits for an answer, or it is under
	// way; a sentence offering work may then name only that job's items. Anything else is a made-up job (spec T12).
	TArray<FString> Out;
	if (!Core)
	{
		return Out;
	}
	TSet<FString> Allowed;
	FString JobNumbers; // spec T16: the real job's own numbers (quantities and reward), the only ones an offer may state
	bool bReal = false;
	const FVillageQuests::FPending* P = Core->Pending.Find(Npc);
	for (const FVillageQuests::FTaskDef& T : Core->Tasks)
	{
		const FString* S = Core->Status.Find(T.Id);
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
