#include "VillageCommissions.h"

#include "VillageData.h"

namespace
{
	const FString CommissionFile = TEXT("data/commissions.json");
	const FString CommissionTasksFile = TEXT("data/tasks.json");
	const FString CommissionItemsFile = TEXT("data/items.json");
	using FCommissionObject = TSharedPtr<FJsonObject>;

	struct FCommissionRules
	{
		FCommissionObject Root = VillageData::Json(CommissionFile);

		FCommissionObject Obj(const FCommissionObject& Parent, const TCHAR* Key) const
		{
			return VillageData::Obj(Parent, Key, CommissionFile);
		}

		double Num(const FCommissionObject& Parent, const TCHAR* Key) const
		{
			return VillageData::Num(Parent, Key, CommissionFile);
		}

		FString Str(const FCommissionObject& Parent, const TCHAR* Key) const
		{
			return VillageData::Str(Parent, Key, CommissionFile);
		}

		double At(const TCHAR* Key, int32 Index) const
		{
			const TArray<TSharedPtr<FJsonValue>>* Values = nullptr;
			double Out = 0.0;
			if (!Root->TryGetArrayField(Key, Values) || !Values->IsValidIndex(Index) || !(*Values)[Index]->TryGetNumber(Out))
			{
				VillageData::Missing(CommissionFile, Key);
			}
			return Out;
		}

		FCommissionObject Intent(const FString& Name) const
		{
			return Obj(Obj(Root, TEXT("intents")), *Name);
		}
	};

	FString CommissionPair(const FString& A, const FString& B)
	{
		return A.Compare(B, ESearchCase::CaseSensitive) < 0 ? A + TEXT("|") + B : B + TEXT("|") + A;
	}

	double CommissionAffection(const FVillageLife::FVillager& Villager, const FString& Other)
	{
		const FVillageLife::FRel* Relation = Villager.FindRel(Other);
		return Relation ? Relation->Affection : 0.0;
	}

	bool CommissionIsPrivate(const FVillageLife::FVillager& From, const FString& About)
	{
		return !About.IsEmpty() && From.Guards.Contains(About);
	}

	FString CommissionFormat(const FString& Template, const FVillageCommissions::FRecord& Record)
	{
		FString Item = Record.Gist.Item;
		if (!Item.IsEmpty())
		{
			const auto Catalogue = VillageData::Obj(VillageData::Json(CommissionItemsFile), TEXT("items"), CommissionItemsFile);
			const TSharedPtr<FJsonObject>* Entry = nullptr;
			if (Catalogue->TryGetObjectField(Item, Entry)) { (*Entry)->TryGetStringField(TEXT("name"), Item); }
		}
		const FStringFormatNamedArguments Arguments = {
			{TEXT("from"), Record.From}, {TEXT("to"), Record.To}, {TEXT("about"), Record.Gist.About},
			{TEXT("cause"), Record.Gist.Cause}, {TEXT("gist"), Record.Text}, {TEXT("item"), Item},
			{TEXT("qty"), LexToString(Record.Gist.Quantity)},
			{TEXT("heard"), Record.Delivery.IsSet() ? Record.Delivery->Heard : FString()}
		};
		return FString::Format(*Template, Arguments);
	}

	double CommissionDistance(const FVillageLife::FVillager& From, const FVillageLife::FVillager& To)
	{
		// The headless core knows usual places in world cm. The map geometry comes from the life data.
		double X0 = From.Pos[0], Y0 = From.Pos[1], X1 = To.Pos[0], Y1 = To.Pos[1];
		if (!FVillageLife::PlacePos(From.Work, X0, Y0)) { FVillageLife::PlacePos(From.Home, X0, Y0); }
		if (!FVillageLife::PlacePos(To.Work, X1, Y1)) { FVillageLife::PlacePos(To.Home, X1, Y1); }
		return FVector2d::Distance(FVector2d(X0, Y0), FVector2d(X1, Y1));
	}

	int32 CommissionCoins(double Amount, int32 Available)
	{
		return FMath::RoundToInt(FMath::Clamp(Amount, 0.0, static_cast<double>(Available)));
	}
}

FVillageCommissions::FVillageCommissions(FVillageLife& InLife)
	: Life(InLife), StartMinute(InLife.Minute)
{
	World.Coins.Add(TEXT("player"), 0);
	World.Stock.Add(TEXT("player"));
	for (const FString& Villager : Life.Order)
	{
		World.Coins.Add(Villager, 0);
		World.Stock.Add(Villager);
	}
}

void FVillageCommissions::ReadMeetings()
{
	if (TalkCursor > Life.Log.Num()) { TalkCursor = 0; }
	while (TalkCursor < Life.Log.Num())
	{
		const FVillageLife::FLogEntry Event = Life.Log[TalkCursor++];
		if (Event.Kind == TEXT("talk"))
		{
			for (const auto& Field : Event.Fields)
			{
				if (Field.Key == TEXT("other") && Life.V.Contains(Event.Who) && Life.V.Contains(Field.Value))
				{
					int64& Last = World.LastMet.FindOrAdd(CommissionPair(Event.Who, Field.Value), StartMinute);
					Last = FMath::Max(Last, Event.Minute);
				}
			}
		}
		else if (Event.Kind == TEXT("fetch_arrived"))
		{
			FString Item, Supplier;
			for (const auto& Field : Event.Fields)
			{
				if (Field.Key == TEXT("item")) { Item = Field.Value; }
				else if (Field.Key == TEXT("supplier")) { Supplier = Field.Value; }
			}
			if (!Item.IsEmpty() && !Supplier.IsEmpty())
			{
				CompletedFetches.Add(CompleteFetch(Event.Who, Supplier, Item));
			}
		}
	}
}

const FVillageCommissions::FWorld& FVillageCommissions::Ledger()
{
	ReadMeetings();
	return World;
}

TArray<FVillageCommissions::FFetchResult> FVillageCommissions::DrainFetches()
{
	ReadMeetings();
	return MoveTemp(CompletedFetches);
}

void FVillageCommissions::UpdateWorld(const FWorld& State)
{
	ReadMeetings();
	for (const auto& Entry : State.Trust) { World.Trust.Add(Entry.Key, Entry.Value); }
	for (const auto& Entry : State.Coins) { World.Coins.Add(Entry.Key, FMath::Max(0, Entry.Value)); }
	for (const auto& Entry : State.Beliefs) { World.Beliefs.Add(Entry.Key, Entry.Value); }
	for (const auto& Entry : State.LastMet) { World.LastMet.Add(Entry.Key, Entry.Value); }
	for (const auto& Entry : State.Needs) { World.Needs.Add(Entry.Key, Entry.Value); }
	for (const auto& Entry : State.Sells) { World.Sells.Add(Entry.Key, Entry.Value); }
	for (const auto& Owner : State.Stock)
	{
		auto& Stock = World.Stock.FindOrAdd(Owner.Key);
		for (const auto& Item : Owner.Value) { Stock.Add(Item.Key, FMath::Max(0, Item.Value)); }
	}
}

bool FVillageCommissions::HasOffer(const FString& Villager) const
{
	return Records.ContainsByPredicate([&](const FRecord& R)
	{
		return R.From == Villager && R.State == EState::Offered && R.TimeIsOpen(Life.Minute)
			&& (!R.IsOrder() || StockOf(R.From, R.Gist.Item) < KeepOf(R.From, R.Gist.Item));
	});
}

bool FVillageCommissions::CanOffer(const FString& Villager, int32 Sensitivity) const
{
	const FCommissionRules Rules;
	if (World.Trust.FindRef(Villager) < Rules.At(TEXT("trust_for"), Sensitivity))
	{
		return false;
	}
	TArray<FString> Blocking;
	if (!Rules.Root->TryGetStringArrayField(TEXT("blocking_beliefs"), Blocking))
	{
		VillageData::Missing(CommissionFile, TEXT("blocking_beliefs"));
	}
	const auto* Beliefs = World.Beliefs.Find(Villager);
	const double Block = Rules.Num(Rules.Root, TEXT("belief_block"));
	for (const FString& Claim : Blocking)
	{
		const FVillageLife::FBelief* LifeBelief = Life.V[Villager].FindBelief(Claim);
		const double Strength = Beliefs ? Beliefs->FindRef(Claim) : (LifeBelief ? LifeBelief->Strength : 0.0);
		if (Strength > Block) { return false; }
	}
	return true;
}

int32 FVillageCommissions::AvailableCoins(const FString& Name) const
{
	int64 Available = World.Coins.FindRef(Name);
	for (const FRecord& Record : Records)
	{
		const bool bOpen = Record.TimeIsOpen(Life.Minute) && (Record.State == EState::Offered || Record.State == EState::Accepted);
		if (Record.From == Name && (bOpen || Record.State == EState::Delivered))
		{
			Available -= Record.Fee;
		}
	}
	return static_cast<int32>(FMath::Max<int64>(0, Available));
}

FVillageCommissions::FRecord FVillageCommissions::MakeRecord(const FVillageLife::FVillager& From,
	const FVillageLife::FVillager& To, const FGist& Gist, int32 Sensitivity) const
{
	const FCommissionRules Rules;
	const FCommissionObject Intent = Rules.Intent(Gist.Intent);
	FRecord Record;
	Record.From = From.Name;
	Record.To = To.Name;
	Record.Gist = Gist;
	Record.Sensitivity = Sensitivity;
	Record.Valence = Rules.Num(Intent, TEXT("valence"));
	const double StaleHours = Rules.Num(Intent, TEXT("stale_hours"));
	Record.Expires = StaleHours > 0.0 ? Life.Minute + FMath::RoundToInt64(60.0 * StaleHours) : 0;
	FString Template;
	if (Gist.Cause.IsEmpty() || !Intent->TryGetStringField(TEXT("with_cause"), Template))
	{
		Template = Rules.Str(Intent, TEXT("template"));
	}
	Record.Text = CommissionFormat(Template, Record);
	constexpr double CmPer100m = 10000.0;
	const double BaseFee = Rules.Num(Rules.Root, TEXT("fee_base"))
		+ Rules.Num(Rules.Root, TEXT("fee_per_100m")) * CommissionDistance(From, To) / CmPer100m;
	const double AffectionFactor = Rules.Num(Rules.Root, TEXT("fee_affection_base")) + CommissionAffection(From, TEXT("player"));
	Record.Fee = CommissionCoins(BaseFee * Rules.At(TEXT("sensitivity_mult"), Sensitivity) * AffectionFactor, AvailableCoins(From.Name));
	return Record;
}

FVillageCommissions::FConsider FVillageCommissions::Consider(const FString& Villager)
{
	ReadMeetings();
	FConsider Result;
	const FVillageLife::FVillager* Sender = Life.V.Find(Villager);
	if (!Sender || HasOffer(Villager)) { return Result; }

	const FCommissionRules Rules;
	const FCommissionObject Sources = Rules.Obj(Rules.Root, TEXT("sources"));
	const FCommissionObject Feeling = Rules.Obj(Sources, TEXT("feeling"));
	const FCommissionObject Absence = Rules.Obj(Sources, TEXT("absence"));
	const FCommissionObject EmotionIntents = Rules.Obj(Feeling, TEXT("emotion_intents"));
	const double Loneliness = 1.0 - Sender->Needs[2] / 100.0;
	const double OutOfTouchMinutes = Rules.Num(Rules.Root, TEXT("out_of_touch_hours")) * 60.0;
	const double StrengthFloor = Rules.Num(Feeling, TEXT("min_strength"));
	double Best = 0.0;
	ConsiderOrders(*Sender, Result, Best);
	auto Score = [&](const FVillageLife::FVillager& To, FGist Gist, int32 Sensitivity, const TCHAR* Why, double Value)
	{
		Result.Scores.Add({TEXT("word"), To.Name, Why, Value});
		if (Value > Best && CanOffer(Villager, Sensitivity))
		{
			Best = Value;
			Result.Offer = MakeRecord(*Sender, To, Gist, Sensitivity);
		}
	};

	for (const FString& Name : Life.Order)
	{
		if (Name == Villager) { continue; }
		const FVillageLife::FVillager& To = Life.V[Name];
		double Pull = 0.0;
		bool bMeasuredPull = false;
		for (int32 Index = 0; Index < FVillageLife::FVillager::NumEmo; ++Index)
		{
			const double Strength = Sender->Emo[Index];
			const FString& Cause = Sender->EmoCause[Index];
			const FString& About = Sender->EmoAbout[Index];
			FString Intent;
			if (Strength < StrengthFloor || Sender->EmoSource[Index] != Name || Cause.Contains(TEXT("player"))
				|| About == TEXT("player") || !EmotionIntents->TryGetStringField(FVillageLife::EmotionName(Index), Intent))
			{
				continue;
			}
			if (!bMeasuredPull)
			{
				Pull = Life.SocialPull(*Sender, To);
				bMeasuredPull = true;
			}
			const bool bNegative = Rules.Num(Rules.Intent(Intent), TEXT("valence")) < 0.0;
			const double Timidity = bNegative ? (1.0 - Sender->Trait(TEXT("bravery"))) * Rules.Num(Feeling, TEXT("w_timid")) : 0.0;
			const double Busy = Sender->Activity == TEXT("work") ? Sender->Trait(TEXT("diligence")) * Rules.Num(Feeling, TEXT("w_busy")) : 0.0;
			Score(To, {Intent, About, Cause}, CommissionIsPrivate(*Sender, About) ? 2 : 1, TEXT("feeling"),
				Rules.Num(Feeling, TEXT("w_feel")) * Strength + Timidity + Busy - Pull);
		}
		const double Affection = CommissionAffection(*Sender, Name);
		const int64* LastMet = World.LastMet.Find(CommissionPair(Villager, Name));
		const double Apart = static_cast<double>(Life.Minute - (LastMet ? *LastMet : StartMinute));
		if (Apart >= OutOfTouchMinutes && Loneliness >= Rules.Num(Absence, TEXT("min_loneliness"))
			&& Affection > Rules.Num(Rules.Root, TEXT("min_affection")))
		{
			Score(To, {Rules.Str(Absence, TEXT("intent")), FString(), FString()}, 1, TEXT("absence"),
				Rules.Num(Absence, TEXT("w_lonely")) * Loneliness * Affection);
		}
	}
	return Result;
}

FVillageCommissions::FRecord FVillageCommissions::Add(FRecord Record)
{
	Record.Id = NextId++;
	return Records.Add_GetRef(MoveTemp(Record));
}

FVillageCommissions::FRecord* FVillageCommissions::Find(int32 Id)
{
	return Id > 0 && Records.IsValidIndex(Id - 1) ? &Records[Id - 1] : nullptr;
}

int32 FVillageCommissions::StockOf(const FString& Villager, const FString& Item) const
{
	const auto* Stock = World.Stock.Find(Villager);
	return Stock ? Stock->FindRef(Item) : 0;
}

int32 FVillageCommissions::KeepOf(const FString& Villager, const FString& Item) const
{
	if (const auto* Needs = World.Needs.Find(Villager)) { return Needs->FindRef(Item); }
	const auto Tasks = VillageData::Json(CommissionTasksFile);
	const auto Needs = VillageData::Obj(VillageData::Obj(Tasks, TEXT("needs"), CommissionTasksFile), TEXT("villagers"), CommissionTasksFile);
	const TArray<TSharedPtr<FJsonValue>>* Entries = nullptr;
	if (Needs->TryGetArrayField(Villager, Entries))
	{
		for (const auto& Value : *Entries)
		{
			const auto Need = Value->AsObject();
			if (VillageData::Str(Need, TEXT("item"), CommissionTasksFile) == Item)
			{
				return FMath::Max(0, FMath::RoundToInt(VillageData::Num(Need, TEXT("keep"), CommissionTasksFile)));
			}
		}
	}
	return 0;
}

void FVillageCommissions::ConsiderOrders(const FVillageLife::FVillager& Sender, FConsider& Result, double& Best) const
{
	const auto Tasks = VillageData::Json(CommissionTasksFile);
	const auto ConfigTrade = VillageData::Obj(Tasks, TEXT("trade"), CommissionTasksFile);
	const FCommissionRules Rules;
	const auto Orders = Rules.Obj(Rules.Root, TEXT("orders"));
	const int32 MaxQty = FMath::RoundToInt(Rules.Num(Orders, TEXT("max_qty")));
	if (MaxQty <= 0) { return; }
	for (const FString& Supplier : Life.Order)
	{
		const auto* Stock = World.Stock.Find(Supplier);
		if (Supplier == Sender.Name || !Stock || Stock->IsEmpty()) { continue; }
		TArray<FString> Sells;
		if (const auto* Override = World.Sells.Find(Supplier))
		{
			Sells = *Override;
		}
		else
		{
			const TSharedPtr<FJsonObject>* Trade = nullptr;
			if (ConfigTrade->TryGetObjectField(Supplier, Trade)) { (*Trade)->TryGetStringArrayField(TEXT("sells"), Sells); }
		}
		for (const FString& Item : Sells)
		{
			const int32 Keep = KeepOf(Sender.Name, Item);
			const int32 Short = Keep - StockOf(Sender.Name, Item);
			if (Short <= 0 || Stock->FindRef(Item) <= 0 || Life.FetchWins(Sender.Name, Item, Supplier) || Records.ContainsByPredicate([&](const FRecord& R)
			{
				return R.IsOrder() && R.From == Sender.Name && R.Gist.Item == Item && R.State == EState::Accepted;
			}))
			{
				continue;
			}
			const double Busy = Sender.Activity == TEXT("work") ? Rules.Num(Orders, TEXT("w_busy")) : 0.0;
			const double Dislike = FMath::Max(0.0, -CommissionAffection(Sender, Supplier));
			const double Score = Rules.Num(Orders, TEXT("w_short")) * Short / Keep * Sender.Trait(TEXT("diligence"))
				+ Busy - Rules.Num(Orders, TEXT("w_dislike")) * Dislike;
			Result.Scores.Add({TEXT("order"), Supplier, Item, Score});
			if (Score > Best && CanOffer(Sender.Name, 0))
			{
				Best = Score;
				const FGist Gist{TEXT("order"), FString(), FString(), Item, FMath::Min(Short, MaxQty)};
				Result.Offer = MakeRecord(Sender, Life.V[Supplier], Gist, 0);
			}
		}
	}
}

FVillageCommissions::FRelayResult::FSupply FVillageCommissions::DecideSupply(const FString& Buyer, const FString& Supplier,
	const FString& ItemName, int32 Quantity, const FString& Holder) const
{
	FRelayResult::FSupply Supply;
	if (Quantity <= 0 || !Life.V.Contains(Buyer) || !Life.V.Contains(Supplier))
	{
		return {0, 0, true};
	}
	const FCommissionRules Rules;
	const auto Orders = Rules.Obj(Rules.Root, TEXT("orders"));
	const double Affection = CommissionAffection(Life.V[Supplier], Buyer);
	const int32 Spare = StockOf(Supplier, ItemName) - KeepOf(Supplier, ItemName);
	const int32 HolderRoom = MAX_int32 - StockOf(Holder, ItemName);
	Supply.Sent = FMath::Clamp(Spare, 0, FMath::Min(Quantity, HolderRoom));
	if (Supply.Sent == 0 || Affection < Rules.Num(Orders, TEXT("refuse_below_affection")))
	{
		return {0, 0, true};
	}

	const auto Catalogue = VillageData::Obj(VillageData::Json(CommissionItemsFile), TEXT("items"), CommissionItemsFile);
	const auto Item = VillageData::Obj(Catalogue, *ItemName, CommissionItemsFile);
	const double Value = VillageData::Num(Item, TEXT("value"), CommissionItemsFile);
	const TArray<TSharedPtr<FJsonValue>>* Tiers = nullptr;
	double Percent = 100.0;
	if (Orders->TryGetArrayField(TEXT("price_by_affection"), Tiers))
	{
		for (const auto& Tier : *Tiers)
		{
			const auto& Fields = Tier->AsArray();
			if (Fields.Num() == 2 && Affection >= Fields[0]->AsNumber())
			{
				Percent = Fields[1]->AsNumber();
				break;
			}
		}
	}
	else { VillageData::Missing(CommissionFile, TEXT("price_by_affection")); }
	Supply.Bill = FMath::RoundToInt(FMath::Clamp(Value * Percent / 100.0 * Supply.Sent, 0.0, static_cast<double>(MAX_int32)));
	return Supply;
}

FVillageCommissions::FRelayResult::FSupply FVillageCommissions::DecideSupply(const FRecord& Record) const
{
	return DecideSupply(Record.From, Record.To, Record.Gist.Item, Record.Gist.Quantity, TEXT("player"));
}

FVillageCommissions::FFetchResult FVillageCommissions::CompleteFetch(const FString& Buyer, const FString& Supplier, const FString& Item)
{
	FFetchResult Result{Buyer, Supplier, Item, 0, 0, false};
	if (Buyer == Supplier || !Life.V.Contains(Buyer) || !Life.V.Contains(Supplier) || Item.IsEmpty())
	{
		return Result;
	}
	const FCommissionRules Rules;
	const auto Orders = Rules.Obj(Rules.Root, TEXT("orders"));
	const int32 MaxQty = FMath::RoundToInt(Rules.Num(Orders, TEXT("max_qty")));
	const int32 Short = KeepOf(Buyer, Item) - StockOf(Buyer, Item);
	const int32 Want = FMath::Min(Short, MaxQty);
	if (Want <= 0)
	{
		return Result;
	}
	FRelayResult::FSupply Supply = DecideSupply(Buyer, Supplier, Item, Want, Buyer);
	const int32 BuyerCoins = World.Coins.FindRef(Buyer);
	const int32 SupplierCoinRoom = MAX_int32 - World.Coins.FindRef(Supplier);
	while (!Supply.bRefused && Supply.Sent > 0 && (Supply.Bill > BuyerCoins || Supply.Bill > SupplierCoinRoom))
	{
		const int32 Less = Supply.Sent - 1;
		Supply = Less > 0 ? DecideSupply(Buyer, Supplier, Item, Less, Buyer) : FRelayResult::FSupply{0, 0, true};
	}
	if (Supply.bRefused || Supply.Sent <= 0)
	{
		Result.bRefused = true;
		const double Desirability = Rules.Num(Rules.Intent(TEXT("order_refused")), TEXT("valence"));
		Life.Event(Supplier, Buyer, Desirability, 0.0, TEXT("refused to sell ") + Item, TEXT("wealth"));
		return Result;
	}
	World.Stock.FindOrAdd(Supplier).FindOrAdd(Item) -= Supply.Sent;
	World.Stock.FindOrAdd(Buyer).FindOrAdd(Item) += Supply.Sent;
	World.Coins.FindOrAdd(Buyer) -= Supply.Bill;
	World.Coins.FindOrAdd(Supplier) += Supply.Bill;
	Result.Sent = Supply.Sent;
	Result.Bill = Supply.Bill;
	return Result;
}

void FVillageCommissions::SupplyOrder(FRecord& Record, FRelayResult& Result)
{
	const auto Supply = DecideSupply(Record);
	Result.Supply = Supply;
	if (Supply.bRefused)
	{
		Record.State = EState::Refused;
		const FGist Gist{TEXT("order_refused"), FString(), FString(), Record.Gist.Item};
		FRecord Reply = MakeRecord(Life.V[Record.To], Life.V[Record.From], Gist, 0);
		Reply.ReplyTo = Record.Id;
		Result.Record = Record;
		Result.Reply = Add(MoveTemp(Reply));
		return;
	}
	Record.State = EState::Accepted; // the goods are still in the player's hands
	Record.Bill = Supply.Bill;
	Record.Carried = Supply.Sent;
	World.Stock.FindOrAdd(Record.To).FindOrAdd(Record.Gist.Item) -= Supply.Sent;
	World.Stock.FindOrAdd(TEXT("player")).FindOrAdd(Record.Gist.Item) += Supply.Sent;
	Result.Record = Record;
}

FVillageCommissions::FGive FVillageCommissions::Give(const FString& Receiver, const TMap<FString, int32>& Items)
{
	FGive Result;
	if (!Life.V.Contains(Receiver)) { return Result; }
	const FString Player = TEXT("player");
	for (const auto& Item : Items)
	{
		const int32 Capacity = MAX_int32 - StockOf(Receiver, Item.Key);
		const int32 Quantity = FMath::Clamp(Item.Value, 0, FMath::Min(Capacity, StockOf(Player, Item.Key)));
		if (Quantity == 0) { continue; }
		World.Stock.FindOrAdd(Player).FindOrAdd(Item.Key) -= Quantity;
		World.Stock.FindOrAdd(Receiver).FindOrAdd(Item.Key) += Quantity;

		int32 Remaining = Quantity;
		for (FRecord& R : Records)
		{
			if (Remaining == 0) { break; }
			if (R.State != EState::Accepted || R.Carried == 0 || R.Gist.Item != Item.Key) { continue; }
			const int32 HandedOver = FMath::Min(Remaining, R.Carried);
			Remaining -= HandedOver;
			R.Carried -= HandedOver;
			Result.Commission = R.Id;
			if (Receiver != R.From)
			{
				R.State = EState::Astray;
				R.Carried = 0; // any remainder is ordinary stock now
				Result.bAstray = true;
			}
			else if (R.Carried == 0)
			{
				const int32 Room = MAX_int32 - World.Coins.FindRef(R.To);
				const int32 Paid = FMath::Min3(R.Bill, World.Coins.FindRef(R.From), Room);
				World.Coins.FindOrAdd(R.From) -= Paid;
				World.Coins.FindOrAdd(R.To) += Paid;
				R.Owed = R.Bill - Paid;
				R.State = EState::Delivered;
				Result.bCompleted = true;
				Result.BillPaid += Paid;
				Result.Owed += R.Owed;
			}
		}
	}
	return Result;
}

TOptional<FVillageCommissions::FRecord> FVillageCommissions::Offer(const FString& Villager)
{
	Tick();
	FConsider Considered = Consider(Villager);
	if (!Considered.Offer.IsSet()) { return {}; }
	return Add(MoveTemp(Considered.Offer.GetValue()));
}

TOptional<FVillageCommissions::FRecord> FVillageCommissions::Respond(int32 Id, bool bAccept)
{
	Tick();
	FRecord* Record = Find(Id);
	if (!Record || Record->State != EState::Offered) { return {}; }
	const FCommissionRules Rules;
	if (bAccept)
	{
		int32 Accepted = 0;
		for (const FRecord& R : Records) { Accepted += R.State == EState::Accepted; }
		if (Accepted >= Rules.Num(Rules.Root, TEXT("max_open"))) { return {}; }
	}
	Record->State = bAccept ? EState::Accepted : EState::Declined;
	return *Record;
}

TArray<int32> FVillageCommissions::Tick()
{
	ReadMeetings();
	TArray<int32> Expired;
	for (FRecord& Record : Records)
	{
		const bool bNoShortage = Record.IsOrder() && Record.Carried == 0 && StockOf(Record.From, Record.Gist.Item) >= KeepOf(Record.From, Record.Gist.Item);
		if ((!Record.TimeIsOpen(Life.Minute) || bNoShortage) && (Record.State == EState::Offered || Record.State == EState::Accepted))
		{
			Record.bMissedPromise = Record.State == EState::Accepted;
			Record.State = EState::Expired;
			Expired.Add(Record.Id);
		}
	}
	return Expired;
}

TOptional<FVillageCommissions::FRecord> FVillageCommissions::MakeReply(const FRecord& Record, double Moved)
{
	const FVillageLife::FVillager& From = Life.V[Record.To];
	const FVillageLife::FVillager& To = Life.V[Record.From];
	if (HasOffer(From.Name)) { return {}; }

	const FCommissionRules Rules;
	const FCommissionObject Sources = Rules.Obj(Rules.Root, TEXT("sources"));
	const FCommissionObject Reply = Rules.Obj(Sources, TEXT("reply"));
	const FCommissionObject EmotionIntents = Rules.Obj(Rules.Obj(Sources, TEXT("feeling")), TEXT("emotion_intents"));
	const FDelivery& Delivery = Record.Delivery.GetValue();
	const double Chance = Rules.Num(Reply, TEXT("base")) + Rules.Num(Reply, TEXT("w_social")) * From.Trait(TEXT("sociability"))
		+ Rules.Num(Reply, TEXT("w_affection")) * CommissionAffection(From, To.Name) + Rules.Num(Reply, TEXT("w_moved")) * Moved
		+ Rules.Num(Rules.Intent(Record.Gist.Intent), TEXT("reply_wanted"));
	const double Draw = Life.Rnd({TEXT("commission reply"), From.Name, To.Name, LexToString(Life.Minute), LexToString(Record.Id)});
	if (Draw >= Chance) { return {}; }

	FGist Gist;
	Gist.Intent = Rules.Str(Reply, TEXT("acknowledge"));
	const double Change = Delivery.SenderAffectionDelta;
	if (FMath::Abs(Change) >= Rules.Num(Reply, TEXT("min_affection_change")))
	{
		Gist.Intent = Rules.Str(Reply, Change > 0.0 ? TEXT("positive") : TEXT("negative"));
	}
	double Strongest = 0.0;
	for (int32 Index = 0; Index < FVillageLife::FVillager::NumEmo; ++Index)
	{
		FString Intent;
		if (From.Emo[Index] <= Strongest || From.EmoSource[Index] != To.Name
			|| !EmotionIntents->TryGetStringField(FVillageLife::EmotionName(Index), Intent))
		{
			continue;
		}
		const double Reaction = Rules.Num(Rules.Intent(Intent), TEXT("valence"));
		if (Reaction * Change < 0.0) { continue; }
		Strongest = From.Emo[Index];
		Gist.Intent = Intent;
		Gist.About = From.EmoAbout[Index];
		Gist.Cause = From.EmoCause[Index];
	}
	if (Gist.About == TEXT("player") || Gist.Cause.Contains(TEXT("player")))
	{
		return {};
	}
	const int32 Sensitivity = CommissionIsPrivate(From, Gist.About) ? 2 : 1;
	if (!CanOffer(From.Name, Sensitivity)) { return {}; }
	FRecord Answer = MakeRecord(From, To, Gist, Sensitivity);
	Answer.ReplyTo = Record.Id;
	return Add(MoveTemp(Answer));
}

TOptional<FVillageCommissions::FRelayResult> FVillageCommissions::Deliver(int32 Id, ERelay Relay, const FString& Heard, const FReading& Reading)
{
	Tick();
	FRecord* Record = Find(Id);
	if (!Record || Record->State != EState::Accepted || Record->Delivery.IsSet()) { return {}; }

	FRelayResult Result;
	Result.Record = *Record;
	if (Relay == ERelay::None) { return Result; }
	if (Heard.TrimStartAndEnd().IsEmpty()) { return {}; }

	const FCommissionRules Rules;
	const FCommissionObject FindOut = Rules.Obj(Rules.Root, TEXT("finding_out"));
	const FVillageLife::FVillager& Receiver = Life.V[Record->To];
	const double BeforeSender = CommissionAffection(Receiver, Record->From);
	const double BeforePlayer = CommissionAffection(Receiver, TEXT("player"));
	const double Share = Rules.Num(Rules.Root, TEXT("messenger_share"))
		* (Rules.Num(Rules.Root, TEXT("messenger_stability_base")) - Receiver.Trait(TEXT("stability")));
	const double Moved = Life.LineEvent(Record->From, Record->To, Reading.Sentiment, Reading.Act, Reading.About, Reading.Judgement, Share);
	Result.SenderAffectionDelta = CommissionAffection(Receiver, Record->From) - BeforeSender;
	Result.PlayerAffectionDelta = CommissionAffection(Receiver, TEXT("player")) - BeforePlayer;

	double Valence = 0.0, Threat = 0.0;
	FVillageLife::JudgeToEvent(Reading.Sentiment, Valence, Threat);
	Record->State = EState::Delivered;
	Record->Delivery = FDelivery{Relay, Heard, Record->Text, FString(), Life.Minute, Result.SenderAffectionDelta, Valence};
	Record->Delivery->ReceiverMemory = CommissionFormat(Rules.Str(FindOut, TEXT("received_memory")), *Record);
	if (Record->IsOrder())
	{
		SupplyOrder(*Record, Result);
		return Result;
	}

	const double TrustScale = FMath::Max(1.0, Rules.Num(Rules.Root, TEXT("trust_scale")));
	const double Trust = FMath::Clamp(World.Trust.FindRef(Record->To) / TrustScale, 0.0, 1.0);
	const int32 TipCapacity = FMath::Min(AvailableCoins(Record->To), MAX_int32 - World.Coins.FindRef(TEXT("player")));
	Result.Tip = CommissionCoins(Rules.Num(Rules.Root, TEXT("tip_base")) * Trust * FMath::Max(0.0, Valence), TipCapacity);
	if (Result.Tip > 0)
	{
		World.Coins.FindOrAdd(Record->To) -= Result.Tip;
		World.Coins.FindOrAdd(TEXT("player")) += Result.Tip;
		TipTotal += Result.Tip;
	}
	Result.Record = *Record;
	Result.Reply = MakeReply(Result.Record, Moved);
	return Result;
}

TOptional<FVillageCommissions::FRelayResult> FVillageCommissions::PassOn(int32 Id)
{
	const FRecord* Record = Find(Id);
	if (!Record) { return {}; }
	const FCommissionRules Rules;
	const FCommissionObject Intent = Rules.Intent(Record->Gist.Intent);
	const FReading Reading = {
		Rules.Str(Intent, TEXT("sentiment")), Rules.Str(Intent, TEXT("act")), Record->Gist.About, Rules.Str(Intent, TEXT("judgement"))
	};
	return Deliver(Id, ERelay::Faithful, Record->Text, Reading);
}

FVillageCommissions::FPayment FVillageCommissions::PlayerMeets(const FString& Villager)
{
	FPayment Payment;
	Payment.TipTotal = TipTotal;
	int32& Purse = World.Coins.FindOrAdd(Villager);
	for (FRecord& Record : Records)
	{
		if (Record.From != Villager || Record.State != EState::Delivered || Record.Fee > Purse
			|| Record.Fee > MAX_int32 - World.Coins.FindRef(TEXT("player")) - Payment.Paid)
		{
			continue;
		}
		Purse -= Record.Fee;
		Payment.Paid += Record.Fee;
		Record.State = EState::Paid;
	}
	if (Payment.Paid > 0) { World.Coins.FindOrAdd(TEXT("player")) += Payment.Paid; }
	return Payment;
}

void FVillageCommissions::Reveal(FRecord& Record, FFinding& Finding)
{
	const FCommissionRules Rules;
	const FCommissionObject Config = Rules.Obj(Rules.Root, TEXT("finding_out"));
	const FString HonestyTopic = TEXT("honesty");
	if (Finding.Learner == Record.To)
	{
		Record.bReceiverKnows = true;
		Finding.Memory = CommissionFormat(Rules.Str(Config, TEXT("original_memory")), Record);
		Finding.Desirability = Record.Valence - Record.Delivery->HeardValence;
		Life.Event(Record.From, Record.To, Finding.Desirability, 0.0, Finding.Memory, Record.Gist.About);
		return;
	}

	Record.bSenderKnows = true;
	const FVillageLife::FVillager& Sender = Life.V[Record.From];
	const double Honesty = Sender.Values.FindRef(HonestyTopic);
	const TCHAR* Memory = TEXT("twisted_memory");
	if (!Record.Delivery.IsSet() || Record.State == EState::Astray)
	{
		Memory = Record.State == EState::Astray ? TEXT("astray_memory") : TEXT("expired_memory");
		Finding.Desirability = -Rules.Num(Config, TEXT("broken_promise")) - Record.Sensitivity * Rules.Num(Config, TEXT("broken_per_sensitivity"));
	}
	else
	{
		switch (Record.Delivery->Relay)
		{
		case ERelay::Faithful:
			Memory = TEXT("faithful_memory");
			Finding.Desirability = Rules.Num(Config, TEXT("faithful")) * Honesty;
			break;
		case ERelay::Softened:
		case ERelay::Embellished:
		{
			const double Direction = Record.Delivery->Relay == ERelay::Softened ? 1.0 : -1.0;
			const double Preference = Record.Valence < 0.0 ? 1.0 - 2.0 * Sender.Trait(TEXT("temper")) : 2.0 * Sender.Trait(TEXT("temper")) - 1.0;
			Finding.Desirability = Rules.Num(Config, TEXT("tone_change")) * Direction * Preference * FMath::Abs(Record.Valence);
			break;
		}
		case ERelay::Twisted:
			Finding.Desirability = -Rules.Num(Config, TEXT("distortion")) * (Honesty + FMath::Abs(Record.Delivery->SenderAffectionDelta));
			break;
		case ERelay::None:
			return;
		}
	}
	Finding.Memory = CommissionFormat(Rules.Str(Config, Memory), Record);
	Life.Event(TEXT("player"), Finding.Learner, Finding.Desirability, 0.0, Finding.Memory, HonestyTopic);
	const int32 Change = FMath::RoundToInt(Rules.Num(Config, TEXT("trust_per_desirability")) * Finding.Desirability);
	const int32 Limit = FMath::Max(1, FMath::RoundToInt(Rules.Num(Rules.Root, TEXT("trust_scale"))));
	int32& Trust = World.Trust.FindOrAdd(Finding.Learner);
	const int32 NewTrust = static_cast<int32>(FMath::Clamp<int64>(static_cast<int64>(Trust) + Change, -Limit, Limit));
	Finding.TrustDelta = NewTrust - Trust;
	Trust = NewTrust;
}

TArray<FVillageCommissions::FFinding> FVillageCommissions::Meet(const FString& A, const FString& B, bool bForce)
{
	TArray<FFinding> Findings;
	if (A == B || !Life.V.Contains(A) || !Life.V.Contains(B)) { return Findings; }
	Tick();
	World.LastMet.Add(CommissionPair(A, B), Life.Minute);

	const FCommissionRules Rules;
	const FCommissionObject Config = Rules.Obj(Rules.Root, TEXT("finding_out"));
	TMap<FString, FFinding> BestByTeller;
	auto ConsiderTelling = [&](const FRecord& Record, const FString& Teller, const FString& Learner)
	{
		FFinding Finding;
		Finding.Commission = Record.Id;
		Finding.Teller = Teller;
		Finding.Learner = Learner;
		const int32 Importance = FMath::Clamp(FMath::RoundToInt(Rules.Num(Config, TEXT("share_importance"))
			+ Record.Sensitivity * Rules.Num(Config, TEXT("share_per_sensitivity"))), 0, 10);
		const double Valence = Record.Delivery.IsSet() ? Record.Delivery->HeardValence : -Rules.Num(Config, TEXT("broken_promise"));
		Finding.Share = Life.ShareChoice(Teller, Learner, Importance,
			FMath::RoundToInt(Valence * Rules.Num(Config, TEXT("share_valence_scale"))), Record.Gist.About, 0);
		if (bForce)
		{
			Findings.Add(MoveTemp(Finding));
		}
		else
		{
			const FFinding* Best = BestByTeller.Find(Teller);
			if (!Best || Finding.Share.Score > Best->Share.Score)
			{
				BestByTeller.Add(Teller, MoveTemp(Finding));
			}
		}
	};

	for (const FRecord& Record : Records)
	{
		if (!((Record.From == A && Record.To == B) || (Record.From == B && Record.To == A))) { continue; }
		if (!Record.bSenderKnows && (Record.Delivery.IsSet() || Record.bMissedPromise))
		{
			ConsiderTelling(Record, Record.To, Record.From);
		}
		if (!Record.bReceiverKnows && Record.Delivery.IsSet() && Record.Delivery->Relay != ERelay::Faithful)
		{
			ConsiderTelling(Record, Record.From, Record.To);
		}
	}
	if (FFinding* FromA = BestByTeller.Find(A)) { Findings.Add(MoveTemp(*FromA)); }
	if (FFinding* FromB = BestByTeller.Find(B)) { Findings.Add(MoveTemp(*FromB)); }
	for (FFinding& Finding : Findings)
	{
		Finding.bTold = bForce || Finding.Share.bShare;
		if (Finding.bTold) { Reveal(*Find(Finding.Commission), Finding); }
	}
	return Findings;
}
