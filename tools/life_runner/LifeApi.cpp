#include "LifeApi.h"

#include "VillageData.h"

#include <charconv>
#include <stdexcept>
#include <vector>

namespace
{
	using FValue = TSharedPtr<FJsonValue>;
	using FArray = TArray<FValue>;
	using FObject = TSharedPtr<FJsonObject>;

	const TCHAR* NeedNames[] = {TEXT("energy"), TEXT("satiety"), TEXT("social")};
	const TCHAR* EmotionNames[] = {TEXT("joy"), TEXT("sadness"), TEXT("anger"), TEXT("fear"), TEXT("pride"), TEXT("gratitude"), TEXT("worry"), TEXT("hurt")};
	const TCHAR* RelationNames[] = {TEXT("affection"), TEXT("familiarity"), TEXT("fear")};
	const TSet<FString> NumericLogFields = {
		TEXT("desirability"), TEXT("hour"), TEXT("outcome"), TEXT("score"), TEXT("strength"), TEXT("threat")
	};

	void Require(bool Valid, const char* Message)
	{
		if (!Valid)
		{
			throw std::runtime_error(Message);
		}
	}

	FValue Null() { return MakeShared<FJsonValueNull>(); }
	FValue J(const FString& X) { return MakeShared<FJsonValueString>(X); }
	FValue J(const TCHAR* X) { return J(FString(X)); }
	FValue J(bool X) { return MakeShared<FJsonValueBoolean>(X); }
	FValue J(double X) { return MakeShared<FJsonValueNumber>(X); }
	FValue J(int32 X) { return J(static_cast<double>(X)); }
	FValue J(int64 X) { return J(static_cast<double>(X)); }
	FValue J(FArray X) { return MakeShared<FJsonValueArray>(MoveTemp(X)); }
	FValue J(const FObject& X) { return MakeShared<FJsonValueObject>(X); }

	FObject Obj(std::initializer_list<TPair<FString, FValue>> Fields)
	{
		FObject Result = MakeShared<FJsonObject>();
		for (const auto& Pair : Fields)
		{
			Result->SetField(Pair.Key, Pair.Value);
		}
		return Result;
	}

	FString String(const FValue& X)
	{
		Require(X && X->Type == EJson::String, "Expected a string");
		return X->AsString();
	}

	double Number(const FValue& X)
	{
		Require(X && X->Type == EJson::Number && FMath::IsFinite(X->AsNumber()), "Expected a finite number");
		return X->AsNumber();
	}

	int32 Integer(const FValue& X)
	{
		const double N = Number(X);
		Require(N >= MIN_int32 && N <= MAX_int32 && N == FMath::TruncToDouble(N), "Expected an int32");
		return static_cast<int32>(N);
	}

	bool Boolean(const FValue& X)
	{
		Require(X && X->Type == EJson::Boolean, "Expected a boolean");
		return X->AsBool();
	}

	FObject Object(const FValue& X)
	{
		Require(X && X->Type == EJson::Object && X->AsObject().IsValid(), "Expected an object");
		return X->AsObject();
	}

	FArray Array(const FValue& X)
	{
		Require(X && X->Type == EJson::Array, "Expected an array");
		return X->AsArray();
	}

	FString S(const FJsonObject& O, const TCHAR* Key, const TCHAR* Default = TEXT(""))
	{
		const FValue X = O.Values.FindRef(Key);
		return X ? String(X) : FString(Default);
	}

	int32 I(const FJsonObject& O, const TCHAR* Key, int32 Default)
	{
		const FValue X = O.Values.FindRef(Key);
		return X ? Integer(X) : Default;
	}

	TArray<FString> Strings(const FArray& Values)
	{
		TArray<FString> Result;
		for (const FValue& Value : Values)
		{
			Result.Add(String(Value));
		}
		return Result;
	}

	FValue Position(const double* XY)
	{
		return XY ? J(FArray{J(XY[0]), J(XY[1])}) : Null();
	}

	void Position(const FValue& X, double (&XY)[2])
	{
		const FArray Values = Array(X);
		Require(Values.Num() == 2, "Expected an [x, y] position");
		const double X0 = Number(Values[0]);
		const double X1 = Number(Values[1]);
		XY[0] = X0;
		XY[1] = X1;
	}

	template <typename SimType>
	decltype(auto) Villager(SimType& Sim, const FString& Name)
	{
		auto* V = Sim.V.Find(Name);
		Require(V != nullptr, "Unknown villager");
		return *V;
	}

	template <SIZE_T Count>
	FValue NumericFields(const TCHAR* const (&Names)[Count], const double* Values)
	{
		FObject Out = MakeShared<FJsonObject>();
		for (SIZE_T K = 0; K < Count; ++K)
		{
			Out->SetNumberField(Names[K], Values[K]);
		}
		return J(Out);
	}

	template <SIZE_T Count>
	int32 FieldIndex(const TCHAR* const (&Names)[Count], const FString& Name)
	{
		for (SIZE_T K = 0; K < Count; ++K)
		{
			if (Name == Names[K])
			{
				return static_cast<int32>(K);
			}
		}
		throw std::runtime_error("Unknown field key");
	}

	FValue Relation(const FVillageLife::FRel& R)
	{
		return J(Obj({{TEXT("affection"), J(R.Affection)}, {TEXT("familiarity"), J(R.Familiarity)}, {TEXT("fear"), J(R.Fear)}}));
	}

	FValue Sit(const FVillageLife::FSit& Result)
	{
		return J(Obj({{TEXT("score"), J(Result.Score)}, {TEXT("sit"), J(Result.bSit)}, {TEXT("why"), J(Result.Why)}}));
	}

	FValue Intention(const FVillageLife::FIntention& T)
	{
		return J(Obj({{TEXT("verb"), J(T.Verb)}, {TEXT("target"), J(T.Target)}, {TEXT("reason"), J(T.Reason)}, {TEXT("until"), J(T.Until)}}));
	}

	FValue Together(const FVillageLife::FTogether& T)
	{
		return J(Obj({{TEXT("kind"), J(T.Kind)}, {TEXT("place"), J(T.Place)}, {TEXT("state"), J(T.State)},
			{TEXT("pos"), Position(T.Pos)}, {TEXT("since"), J(T.Since)}, {TEXT("lost"), J(T.Lost)}, {TEXT("until"), J(T.Until)},
			{TEXT("away"), J(T.bAway)}, {TEXT("waited"), J(T.bWaited)}}));
	}

	FValue Last(const FString& Kind, const FString& Place, const FString& Why, bool bDone, int64 Minute)
	{
		return J(Obj({{TEXT("kind"), J(Kind)}, {TEXT("place"), J(Place)}, {TEXT("done"), J(bDone)}, {TEXT("why"), J(Why)}, {TEXT("minute"), J(Minute)}}));
	}

	FValue Now(const FVillageLife& Sim, const FString& Name)
	{
		const auto N = Sim.Now(Name);
		const auto& V = Villager(Sim, Name);
		return J(Obj({{TEXT("here"), J(N.Here)}, {TEXT("near"), J(N.Near)}, {TEXT("heading"), J(N.Heading)},
			{TEXT("doing"), J(N.Doing)}, {TEXT("other"), J(N.Other)},
			{TEXT("together"), N.bTogether ? J(Obj({{TEXT("kind"), J(N.TKind)}, {TEXT("place"), J(N.TPlace)},
				{TEXT("state"), J(N.TState)}, {TEXT("waiting"), J(N.bWaiting)}, {TEXT("eating"), J(N.bEating)}})) : Null()},
			{TEXT("last"), N.bLast ? Last(N.LastKind, N.LastPlace, N.LastWhy, N.bLastDone, V.TogetherLast.Minute) : Null()}}));
	}

	FValue Decision(const FVillageLife::FRequestResult& R)
	{
		FObject Out = Obj({{TEXT("kind"), J(R.Kind)}});
		if (!R.Kind.IsEmpty())
		{
			Out->SetStringField(TEXT("place"), R.Place);
			Out->SetStringField(TEXT("why"), R.Why);
			Out->SetStringField(TEXT("unknown"), R.Unknown);
			Out->SetBoolField(TEXT("accepted"), R.bAccepted);
		}
		return J(Out);
	}

	FVillageLife::FShare Share(const FVillageLife& Sim, const FString& Teller, const FString& Listener, const FJsonObject& Fact, bool bAsked)
	{
		Villager(Sim, Teller);
		return Sim.ShareChoice(Teller, Listener, I(Fact, TEXT("importance"), 0), I(Fact, TEXT("valence"), 0),
			S(Fact, TEXT("about"), TEXT("nothing")), I(Fact, TEXT("hops"), 0), bAsked);
	}

	using FCommission = FVillageCommissions;
	const TCHAR* CommissionStates[] = {TEXT("offered"), TEXT("accepted"), TEXT("delivered"), TEXT("paid"), TEXT("declined"), TEXT("expired"),
		TEXT("refused"), TEXT("astray")};
	const TCHAR* CommissionRelays[] = {TEXT("none"), TEXT("faithful"), TEXT("softened"), TEXT("embellished"), TEXT("twisted")};

	FValue CommissionRecord(const FCommission::FRecord& R)
	{
		FValue Delivery = Null();
		if (R.Delivery.IsSet())
		{
			const auto& D = R.Delivery.GetValue();
			Delivery = J(Obj({{TEXT("relay"), J(CommissionRelays[static_cast<int32>(D.Relay)])},
				{TEXT("heard"), J(D.Heard)}, {TEXT("gist_text"), J(D.GistText)}, {TEXT("at"), J(D.At)}}));
		}
		FObject Gist = Obj({{TEXT("intent"), J(R.Gist.Intent)}, {TEXT("about"), J(R.Gist.About)}, {TEXT("cause"), J(R.Gist.Cause)}});
		if (!R.Gist.Item.IsEmpty()) { Gist->SetStringField(TEXT("item"), R.Gist.Item); }
		if (R.IsOrder()) { Gist->SetNumberField(TEXT("qty"), R.Gist.Quantity); }
		FObject Record = Obj({{TEXT("id"), J(R.Id)}, {TEXT("kind"), J(R.IsOrder() ? TEXT("order") : (R.ReplyTo == 0 ? TEXT("word") : TEXT("reply")))},
			{TEXT("from"), J(R.From)}, {TEXT("to"), J(R.To)}, {TEXT("text"), J(R.Text)},
			{TEXT("gist"), J(Gist)},
			{TEXT("valence"), J(R.Valence)}, {TEXT("sensitivity"), J(R.Sensitivity)}, {TEXT("fee"), J(R.Fee)},
			{TEXT("state"), J(CommissionStates[static_cast<int32>(R.State)])}, {TEXT("expires"), J(R.Expires)},
			{TEXT("reply_to"), R.ReplyTo == 0 ? J(TEXT("")) : J(R.ReplyTo)}, {TEXT("delivery"), Delivery}});
		if (R.IsOrder())
		{
			const FObject Carried = MakeShared<FJsonObject>();
			if (R.Carried > 0) { Carried->SetNumberField(R.Gist.Item, R.Carried); }
			Record->SetObjectField(TEXT("carried"), Carried);
			Record->SetNumberField(TEXT("owed"), R.Owed);
		}
		return J(Record);
	}

	FValue CommissionRecord(const TOptional<FCommission::FRecord>& Record)
	{
		return Record.IsSet() ? CommissionRecord(Record.GetValue()) : Null();
	}

	TMap<FString, int32> CommissionQuantities(const FValue& Value)
	{
		TMap<FString, int32> Out;
		for (const auto& Entry : Object(Value)->Values) { Out.Add(FString(Entry.Key), Integer(Entry.Value)); }
		return Out;
	}

	FObject CommissionQuantities(const TMap<FString, int32>& Quantities)
	{
		FObject Out = MakeShared<FJsonObject>();
		for (const auto& Entry : Quantities) { Out->SetNumberField(Entry.Key, Entry.Value); }
		return Out;
	}

	FCommission::FWorld CommissionWorld(const FJsonObject& Request)
	{
		FCommission::FWorld World;
		if (const FValue Value = Request.Values.FindRef(TEXT("trust")))
		{
			for (const auto& Entry : Object(Value)->Values) { World.Trust.Add(FString(Entry.Key), Integer(Entry.Value)); }
		}
		if (const FValue Value = Request.Values.FindRef(TEXT("coins")))
		{
			for (const auto& Entry : Object(Value)->Values) { World.Coins.Add(FString(Entry.Key), Integer(Entry.Value)); }
		}
		if (const FValue Value = Request.Values.FindRef(TEXT("last_met")))
		{
			for (const auto& Entry : Object(Value)->Values) { World.LastMet.Add(FString(Entry.Key), Integer(Entry.Value)); }
		}
		if (const FValue Value = Request.Values.FindRef(TEXT("beliefs")))
		{
			for (const auto& Entry : Object(Value)->Values)
			{
				auto& Beliefs = World.Beliefs.FindOrAdd(FString(Entry.Key));
				for (const auto& Belief : Object(Entry.Value)->Values) { Beliefs.Add(FString(Belief.Key), Number(Belief.Value)); }
			}
		}
		if (const FValue Value = Request.Values.FindRef(TEXT("stock")))
		{
			for (const auto& Owner : Object(Value)->Values)
			{
				World.Stock.Add(FString(Owner.Key), CommissionQuantities(Owner.Value));
			}
		}
		if (const FValue Value = Request.Values.FindRef(TEXT("trade")))
		{
			for (const auto& Entry : Object(Value)->Values)
			{
				const FValue Sells = Object(Entry.Value)->Values.FindRef(TEXT("sells"));
				World.Sells.Add(FString(Entry.Key), Sells ? Strings(Array(Sells)) : TArray<FString>());
			}
		}
		if (const FValue Value = Request.Values.FindRef(TEXT("needs")))
		{
			for (const auto& Entry : Object(Value)->Values)
			{
				auto& Needs = World.Needs.FindOrAdd(FString(Entry.Key));
				for (const auto& Need : Array(Entry.Value))
				{
					const auto Data = Object(Need);
					Needs.Add(S(*Data, TEXT("item")), FMath::Max(0, I(*Data, TEXT("keep"), 0)));
				}
			}
		}
		return World;
	}

	FValue CommissionCommand(FCommission& Commissions, const FJsonObject& Request)
	{
		const FString Cmd = S(Request, TEXT("cmd"));
		const FString Name = S(Request, TEXT("villager"));
		if (Cmd == TEXT("world"))
		{
			Commissions.UpdateWorld(CommissionWorld(Request));
			return Null();
		}
		if (Cmd == TEXT("consider"))
		{
			const FCommission::FConsider Considered = Commissions.Consider(Name);
			FArray Scores;
			for (const auto& Score : Considered.Scores)
			{
				Scores.Add(J(Obj({{TEXT("source"), J(Score.Source)}, {TEXT("to"), J(Score.To)},
					{TEXT("score"), J(Score.Score)}, {TEXT("why"), J(Score.Why)}})));
			}
			return J(Obj({{TEXT("offer"), CommissionRecord(Considered.Offer)}, {TEXT("scores"), J(MoveTemp(Scores))}}));
		}
		if (Cmd == TEXT("offer")) { return CommissionRecord(Commissions.Offer(Name)); }
		if (Cmd == TEXT("ledger"))
		{
			const auto& Ledger = Commissions.Ledger();
			FObject Stock = MakeShared<FJsonObject>();
			for (const auto& Owner : Ledger.Stock) { Stock->SetObjectField(Owner.Key, CommissionQuantities(Owner.Value)); }
			return J(Obj({{TEXT("coins"), J(CommissionQuantities(Ledger.Coins))}, {TEXT("stock"), J(Stock)}}));
		}
		if (Cmd == TEXT("give"))
		{
			const auto Given = Commissions.Give(Name, CommissionQuantities(Request.Values.FindRef(TEXT("items"))));
			return J(Obj({{TEXT("cid"), J(Given.Commission)}, {TEXT("completed"), J(Given.bCompleted)},
				{TEXT("bill_paid"), J(Given.BillPaid)}, {TEXT("owed"), J(Given.Owed)}, {TEXT("astray"), J(Given.bAstray)}}));
		}
		if (Cmd == TEXT("accept") || Cmd == TEXT("decline"))
		{
			const auto Record = Commissions.Respond(I(Request, TEXT("cid"), 0), Cmd == TEXT("accept"));
			Require(Record.IsSet(), "Cannot respond to commission in its current state or with a full errand list");
			return CommissionRecord(Record);
		}
		if (Cmd == TEXT("deliver") || Cmd == TEXT("pass_on"))
		{
			const int32 Id = I(Request, TEXT("cid"), 0);
			TOptional<FCommission::FRelayResult> Delivered;
			if (Cmd == TEXT("pass_on"))
			{
				Delivered = Commissions.PassOn(Id);
			}
			else
			{
				const auto Relay = static_cast<FCommission::ERelay>(FieldIndex(CommissionRelays, S(Request, TEXT("relay"))));
				Delivered = Commissions.Deliver(Id, Relay, S(Request, TEXT("heard")), {S(Request, TEXT("sentiment")),
					S(Request, TEXT("act")), S(Request, TEXT("about")), S(Request, TEXT("judgement"))});
			}
			Require(Delivered.IsSet(), "Cannot deliver this commission");
			FObject Result = Obj({{TEXT("record"), CommissionRecord(Delivered->Record)},
				{TEXT("sender_affection_delta"), J(Delivered->SenderAffectionDelta)},
				{TEXT("player_affection_delta"), J(Delivered->PlayerAffectionDelta)}, {TEXT("player_trust_delta"), J(0)},
				{TEXT("tip"), J(Delivered->Tip)}, {TEXT("reply"), CommissionRecord(Delivered->Reply)}});
			if (Delivered->Supply.IsSet())
			{
				const auto& Supply = Delivered->Supply.GetValue();
				Result->SetObjectField(TEXT("supply"), Obj({{TEXT("sent"), J(Supply.Sent)}, {TEXT("bill"), J(Supply.Bill)},
					{TEXT("refused"), J(Supply.bRefused)}}));
			}
			return J(Result);
		}
		if (Cmd == TEXT("player_meets"))
		{
			const auto Payment = Commissions.PlayerMeets(Name);
			return J(Obj({{TEXT("paid"), J(Payment.Paid)}, {TEXT("tip_total"), J(Payment.TipTotal)}}));
		}
		if (Cmd == TEXT("meet"))
		{
			const FValue Force = Request.Values.FindRef(TEXT("force"));
			FArray Findings;
			for (const auto& F : Commissions.Meet(S(Request, TEXT("a")), S(Request, TEXT("b")), Force && Boolean(Force)))
			{
				Findings.Add(J(Obj({{TEXT("cid"), J(F.Commission)}, {TEXT("teller"), J(F.Teller)}, {TEXT("learner"), J(F.Learner)},
					{TEXT("told"), J(F.bTold)}, {TEXT("share"), J(Obj({{TEXT("score"), J(F.Share.Score)},
						{TEXT("share"), J(F.Share.bShare)}, {TEXT("why"), J(F.Share.Why)}}))},
					{TEXT("event_desirability"), J(F.Desirability)}, {TEXT("trust_delta"), J(F.TrustDelta)}, {TEXT("memory"), J(F.Memory)}})));
			}
			return J(MoveTemp(Findings));
		}
		FArray Rows;
		if (Cmd == TEXT("tick"))
		{
			for (int32 Id : Commissions.Tick()) { Rows.Add(J(Id)); }
		}
		else if (Cmd == TEXT("list"))
		{
			for (const auto& Record : Commissions.List()) { Rows.Add(CommissionRecord(Record)); }
		}
		else { throw std::runtime_error("Unknown commission command"); }
		return J(MoveTemp(Rows));
	}

	struct FArgs
	{
		const FArray& Values;
		FValue At(int32 Index) const { return Values.IsValidIndex(Index) ? Values[Index] : FValue(); }
		FString Str(int32 Index, const TCHAR* Default = TEXT("")) const { return At(Index) ? String(At(Index)) : FString(Default); }
		double Num(int32 Index, double Default = 0) const { return At(Index) ? Number(At(Index)) : Default; }
		int32 Int(int32 Index, int32 Default = 0) const { return At(Index) ? Integer(At(Index)) : Default; }
		bool Bool(int32 Index) const { return At(Index) && Boolean(At(Index)); }
		bool Has(int32 Index) const { const auto X = At(Index); return X && X->Type != EJson::Null; }
	};
}

TSharedRef<FJsonObject> FLifeApi::Handle(const TSharedPtr<FJsonObject>& Request)
{
	TSharedRef<FJsonObject> Response = MakeShared<FJsonObject>();
	Response->SetNumberField(TEXT("api"), 1);
	try
	{
		Require(Request.IsValid(), "Request must be a JSON object");
		Require(I(*Request, TEXT("api"), 0) == 1, "Unsupported API version, expected 1");
		const FString Op = S(*Request, TEXT("op"));
		FValue Result = Null();
		if (Op == TEXT("new"))
		{
			TArray<FString> Names;
			if (const FValue Value = Request->Values.FindRef(TEXT("villagers")); Value && Value->Type != EJson::Null)
			{
				const TArray<FString> Available = FVillageLife::AllVillagers(false);
				for (const FString& Name : Strings(Array(Value)))
				{
					Require(Available.Contains(Name) && !Names.Contains(Name), "Unknown or repeated villager");
					Names.Add(Name);
				}
			}
			const int32 Day = I(*Request, TEXT("start_day"), 1);
			Require(Day > 0 && Day <= 100000, "Start day is out of range");
			auto Sim = MakeUnique<FVillageLife>(I(*Request, TEXT("seed"), 1), Names, Day);
			auto Commissions = MakeUnique<FVillageCommissions>(*Sim);
			const FString Scenario = S(*Request, TEXT("scenario"));
			if (!Scenario.IsEmpty())
			{
				Require(Scenario == TEXT("social") || Scenario == TEXT("values") || Scenario == TEXT("thoughts")
					|| Scenario == TEXT("together"), "Unknown named scenario");
				Require(Names.IsEmpty(), "Named scenarios use the default villagers");
				const int32 Days = I(*Request, TEXT("days"), 1);
				Require(Days > 0 && Days <= 365, "Scenario days are out of range");
				RunLifeScenario(*Sim, Scenario, 1440LL * Days);
			}
			const int32 Id = NextId++;
			Sessions.Add(Id, FSession{MoveTemp(Sim), MoveTemp(Commissions)});
			Result = J(Id);
		}
		else if (Op == TEXT("fn"))
		{
			const FValue Args = Request->Values.FindRef(TEXT("args"));
			Result = Function(S(*Request, TEXT("name")), Args ? Array(Args) : FArray{});
		}
		else if (Op == TEXT("quest"))
		{
			Result = QuestCommand(*Request);
		}
		else if (Op != TEXT("ping"))
		{
			const int32 Id = I(*Request, TEXT("id"), 0);
			const auto* Found = Sessions.Find(Id);
			Require(Found != nullptr, "Unknown simulation id");
			FVillageLife& Sim = *Found->Life;
			if (Op == TEXT("free")) { Sessions.Remove(Id); }
			else if (Op == TEXT("commission")) { Result = CommissionCommand(*Found->Commissions, *Request); }
			else if (Op == TEXT("get")) { Result = Get(Sim, S(*Request, TEXT("villager")), S(*Request, TEXT("field"))); }
			else if (Op == TEXT("set")) { Set(Sim, *Request); }
			else if (Op == TEXT("run") || Op == TEXT("step")) { Result = Run(Sim, *Request, Op == TEXT("step")); }
			else if (Op == TEXT("canonical")) { Result = J(Sim.CanonicalLog()); }
			else if (Op == TEXT("call"))
			{
				const FValue Args = Request->Values.FindRef(TEXT("args"));
				Result = Call(Sim, S(*Request, TEXT("name")), Args ? Array(Args) : FArray{});
			}
			else if (Op == TEXT("log"))
			{
				const int32 Since = I(*Request, TEXT("since"), 0);
				Require(Since >= 0 && Since <= Sim.Log.Num(), "Log cursor is out of range");
				FArray Rows;
				for (int32 K = Since; K < Sim.Log.Num(); ++K)
				{
					const auto& Row = Sim.Log[K];
					FObject Fields = MakeShared<FJsonObject>();
					for (const auto& Pair : Row.Fields)
					{
						Fields->SetField(Pair.Key, NumericLogFields.Contains(Pair.Key) && Pair.Value.IsNumeric()
							? J(FCString::Atod(*Pair.Value)) : J(Pair.Value));
					}
					Rows.Add(J(FArray{J(Row.Minute), J(Row.Who), J(Row.Kind), J(Fields)}));
				}
				Result = J(Obj({{TEXT("cursor"), J(Sim.Log.Num())}, {TEXT("events"), J(MoveTemp(Rows))}}));
			}
			else { throw std::runtime_error("Unknown operation"); }
		}
		Response->SetField(TEXT("result"), Result);
	}
	catch (const std::exception& Error)
	{
		Response->SetStringField(TEXT("error"), UTF8_TO_TCHAR(Error.what()));
	}
	return Response;
}

FValue FLifeApi::Get(const FVillageLife& Sim, const FString& Name, const FString& Field)
{
	if (Name.IsEmpty())
	{
		if (Field == TEXT("minute")) { return J(Sim.Minute); }
		if (Field == TEXT("day")) { return J(Sim.Day()); }
		if (Field == TEXT("hour")) { return J(Sim.Hour()); }
		if (Field == TEXT("seed")) { return J(Sim.Seed); }
		if (Field == TEXT("villagers"))
		{
			FArray Names;
			for (const FString& N : Sim.Order) { Names.Add(J(N)); }
			return J(MoveTemp(Names));
		}
		if (Field == TEXT("sources"))
		{
			FObject Sources = MakeShared<FJsonObject>();
			for (const auto& Entry : Sim.Sources) { Sources->SetField(Entry.Key, Position(Entry.Value.GetData())); }
			return J(Sources);
		}
		throw std::runtime_error("Unknown simulation field");
	}
	const auto& V = Villager(Sim, Name);
	if (Field == TEXT("pos")) { return Position(V.Pos); }
	if (Field == TEXT("needs")) { return NumericFields(NeedNames, V.Needs); }
	if (Field == TEXT("needs_arr")) { return J(FArray{J(V.Needs[0]), J(V.Needs[1]), J(V.Needs[2])}); }
	if (Field == TEXT("emo")) { return NumericFields(EmotionNames, V.Emo); }
	if (Field == TEXT("rel"))
	{
		FObject Relations = MakeShared<FJsonObject>();
		for (const auto& Entry : V.Rel) { Relations->SetField(Entry.Key, Relation(Entry.Value)); }
		return J(Relations);
	}
	if (Field == TEXT("beliefs"))
	{
		FObject Beliefs = MakeShared<FJsonObject>();
		for (const auto& Entry : V.Beliefs)
		{
			const auto& B = Entry.Value;
			Beliefs->SetField(Entry.Key, J(Obj({{TEXT("strength"), J(B.Strength)}, {TEXT("evidence"), J(B.Evidence)}, {TEXT("day"), J(B.Day)}})));
		}
		return J(Beliefs);
	}
	if (Field == TEXT("intention")) { return V.bHasIntention ? Intention(V.Intention) : Null(); }
	if (Field == TEXT("together")) { return V.bHasTogether ? Together(V.Together) : Null(); }
	if (Field == TEXT("together_last"))
	{
		const auto& L = V.TogetherLast;
		return L.bHas ? Last(L.Kind, L.Place, L.Why, L.bDone, L.Minute) : Null();
	}
	if (Field == TEXT("night")) { return J(Sim.Night(V)); }
	if (Field == TEXT("sit")) { return Sit(Sim.SitScore(Name, V.Activity)); }
	if (Field == TEXT("activity")) { return J(V.Activity); }
	if (Field == TEXT("place")) { return J(V.Place); }
	if (Field == TEXT("home")) { return J(V.Home); }
	if (Field == TEXT("work")) { return J(V.Work); }
	if (Field == TEXT("asleep")) { return J(V.bAsleep); }
	if (Field == TEXT("indoors")) { return J(V.bIndoors); }
	if (Field == TEXT("eating")) { return J(V.bEating); }
	if (Field == TEXT("waiting")) { return J(V.bWaiting); }
	if (Field == TEXT("mood")) { return J(V.Mood); }
	if (Field == TEXT("mood_label")) { return J(V.MoodLabel); }
	if (Field == TEXT("mood_cause")) { return J(V.MoodCause); }
	if (Field == TEXT("target_agent")) { return J(V.TargetAgent); }
	if (Field == TEXT("reason")) { return J(V.Reason); }
	if (Field == TEXT("topic")) { return J(V.Topic); }
	if (Field == TEXT("topic_text")) { return J(V.TopicText); }
	if (Field == TEXT("approach_until")) { return J(V.ApproachUntil); }
	if (Field == TEXT("busy_until")) { return J(V.BusyUntil); }
	if (Field == TEXT("wake_today")) { return J(V.WakeToday); }
	if (Field == TEXT("bed_today")) { return J(V.BedToday); }
	if (Field == TEXT("talking_with")) { return J(V.TalkingWith); }
	if (Field == TEXT("traits") || Field == TEXT("values"))
	{
		FObject Result = MakeShared<FJsonObject>();
		for (const auto& Entry : Field == TEXT("traits") ? V.Traits : V.Values) { Result->SetNumberField(Entry.Key, Entry.Value); }
		return J(Result);
	}
	if (Field == TEXT("emo_source") || Field == TEXT("emo_cause") || Field == TEXT("emo_about"))
	{
		const FString* Values = Field == TEXT("emo_source") ? V.EmoSource : Field == TEXT("emo_cause") ? V.EmoCause : V.EmoAbout;
		FObject Result = MakeShared<FJsonObject>();
		for (int32 Key = 0; Key < FVillageLife::FVillager::NumEmo; ++Key) { Result->SetStringField(EmotionNames[Key], Values[Key]); }
		return J(Result);
	}
	throw std::runtime_error("Unknown villager field");
}

void FLifeApi::Set(FVillageLife& Sim, const FJsonObject& Request)
{
	const FString Name = S(Request, TEXT("villager"));
	const FString Field = S(Request, TEXT("field"));
	const FValue Value = Request.Values.FindRef(TEXT("value"));
	if (Name.IsEmpty() && Field == TEXT("minute"))
	{
		const int32 Minute = Integer(Value);
		Require(Minute >= 0, "Minute must be nonnegative");
		Sim.Minute = Minute;
		return;
	}
	auto& V = Villager(Sim, Name);
	if (Field == TEXT("pos")) { Position(Value, V.Pos); }
	else if (Field == TEXT("activity"))
	{
		const FString Activity = String(Value);
		const FString File = TEXT("data/life.json");
		const auto Activities = VillageData::Obj(VillageData::Json(File), TEXT("activities"), File);
		Require(Activities->HasTypedField<EJson::Object>(Activity), "Unknown life activity");
		V.Activity = Activity;
	}
	else if (Field == TEXT("place"))
	{
		const FString Place = String(Value);
		double XY[2];
		Require(Place.IsEmpty() || FVillageLife::PlacePos(Place, XY[0], XY[1]), "Unknown place");
		V.Place = Place;
	}
	else if (Field == TEXT("mood_label")) { V.MoodLabel = String(Value); }
	else if (Field == TEXT("mood_cause")) { V.MoodCause = String(Value); }
	else if (Field == TEXT("topic")) { V.Topic = Number(Value); }
	else if (Field == TEXT("topic_text")) { V.TopicText = String(Value); }
	else if (Field == TEXT("needs")) { V.Needs[FieldIndex(NeedNames, S(Request, TEXT("key")))] = Number(Value); }
	else if (Field == TEXT("emo")) { V.Emo[FieldIndex(EmotionNames, S(Request, TEXT("key")))] = Number(Value); }
	else if (Field == TEXT("traits") || Field == TEXT("values"))
	{
		(Field == TEXT("traits") ? V.Traits : V.Values).Add(S(Request, TEXT("key")), Number(Value));
	}
	else if (Field == TEXT("emo_source") || Field == TEXT("emo_cause") || Field == TEXT("emo_about"))
	{
		FString* Values = Field == TEXT("emo_source") ? V.EmoSource : Field == TEXT("emo_cause") ? V.EmoCause : V.EmoAbout;
		Values[FieldIndex(EmotionNames, S(Request, TEXT("key")))] = String(Value);
	}
	else if (Field == TEXT("rel"))
	{
		const int32 Key = FieldIndex(RelationNames, S(Request, TEXT("key")));
		const double NumberValue = Number(Value);
		auto& R = V.R(S(Request, TEXT("other")));
		double* Fields[] = {&R.Affection, &R.Familiarity, &R.Fear};
		*Fields[Key] = NumberValue;
	}
	else { throw std::runtime_error("Field cannot be set through the fixture API"); }
}

namespace
{
	void AppendInt64(std::string& Out, int64 Value)
	{
		char Buf[32];
		const auto Res = std::to_chars(Buf, Buf + sizeof(Buf), Value);
		Out.append(Buf, Res.ptr);
	}

	void AppendDouble(std::string& Out, double Value)
	{
		char Buf[32];
		const auto Res = std::to_chars(Buf, Buf + sizeof(Buf), Value);
		Out.append(Buf, Res.ptr);
	}

	void AppendJsonStr(std::string& Out, const FString& Text)
	{
		Out.push_back('"');
		const FTCHARToUTF8 Utf8(*Text);
		const char* Data = Utf8.Get();
		const int32 Len = Utf8.Length();
		for (int32 i = 0; i < Len; ++i)
		{
			const unsigned char C = static_cast<unsigned char>(Data[i]);
			if (C == '"') { Out.append("\\\""); }
			else if (C == '\\') { Out.append("\\\\"); }
			else if (C == '\n') { Out.append("\\n"); }
			else if (C == '\r') { Out.append("\\r"); }
			else if (C == '\t') { Out.append("\\t"); }
			else if (C < 0x20)
			{
				char Esc[8];
				snprintf(Esc, sizeof(Esc), "\\u%04x", C);
				Out.append(Esc);
			}
			else { Out.push_back(static_cast<char>(C)); }
		}
		Out.push_back('"');
	}

	enum class EObsField : uint8
	{
		Minute, Sources, VPos, VNeeds, VNeedsArr, VActivity, VPlace, VAsleep, VMoodLabel, VNight, VSit
	};

	bool ParseObsField(const FString& Name, EObsField& Out)
	{
		if (Name == TEXT("minute")) { Out = EObsField::Minute; return true; }
		if (Name == TEXT("sources")) { Out = EObsField::Sources; return true; }
		if (Name == TEXT("v.pos")) { Out = EObsField::VPos; return true; }
		if (Name == TEXT("v.needs")) { Out = EObsField::VNeeds; return true; }
		if (Name == TEXT("v.needs_arr")) { Out = EObsField::VNeedsArr; return true; }
		if (Name == TEXT("v.activity")) { Out = EObsField::VActivity; return true; }
		if (Name == TEXT("v.place")) { Out = EObsField::VPlace; return true; }
		if (Name == TEXT("v.asleep")) { Out = EObsField::VAsleep; return true; }
		if (Name == TEXT("v.mood_label")) { Out = EObsField::VMoodLabel; return true; }
		if (Name == TEXT("v.night")) { Out = EObsField::VNight; return true; }
		if (Name == TEXT("v.sit")) { Out = EObsField::VSit; return true; }
		return false;
	}
}

bool FLifeApi::HandleObservedRun(const TSharedPtr<FJsonObject>& Request, std::string& OutJson)
{
	if (!Request.IsValid())
	{
		return false;
	}
	try
	{
		if (I(*Request, TEXT("api"), 0) != 1 || S(*Request, TEXT("op")) != TEXT("run"))
		{
			return false;
		}
		const FValue Observe = Request->Values.FindRef(TEXT("observe"));
		if (!Observe || Observe->Type != EJson::Array)
		{
			return false;
		}
		const TArray<FString> Fields = Strings(Array(Observe));
		if (Fields.IsEmpty())
		{
			return false;
		}
		TArray<EObsField> Kinds;
		Kinds.Reserve(Fields.Num());
		for (const FString& Field : Fields)
		{
			EObsField Kind;
			if (!ParseObsField(Field, Kind))
			{
				return false;
			}
			Kinds.Add(Kind);
		}
		const int32 Id = I(*Request, TEXT("id"), 0);
		const auto* Found = Sessions.Find(Id);
		if (!Found)
		{
			return false;
		}
		FVillageLife& Sim = *Found->Life;
		int64 Minutes = I(*Request, TEXT("minutes"), 0);
		if (Request->HasField(TEXT("day")))
		{
			const int32 Day = I(*Request, TEXT("day"), 0);
			const double Hour = Number(Request->Values.FindRef(TEXT("hour")));
			if (Day <= 0 || Day > 100000 || Hour < 0 || Hour > 24)
			{
				return false;
			}
			Minutes = FMath::Max<int64>(0, (Day - 1) * 1440LL + FMath::RoundToInt(Hour * 60) - Sim.Minute);
		}
		if (Minutes < 0 || Minutes > 365 * 1440)
		{
			return false;
		}
		TArray<const FVillageLife::FVillager*> Villagers;
		Villagers.Reserve(Sim.Order.Num());
		for (const FString& Name : Sim.Order)
		{
			Villagers.Add(&Villager(Sim, Name));
		}
		const int32 NumCols = Fields.Num();
		const int32 NumVil = Villagers.Num();
		std::vector<std::string> Cols(static_cast<size_t>(NumCols));
		for (int32 K = 0; K < NumCols; ++K)
		{
			Cols[K].reserve(static_cast<size_t>(Minutes) * 24);
		}
		for (int64 Tick = 0; Tick < Minutes; ++Tick)
		{
			Sim.Step();
			for (int32 K = 0; K < NumCols; ++K)
			{
				std::string& Buf = Cols[K];
				if (Tick > 0)
				{
					Buf.push_back(',');
				}
				switch (Kinds[K])
				{
				case EObsField::Minute:
					AppendInt64(Buf, Sim.Minute);
					break;
				case EObsField::Sources:
					Buf.push_back('{');
					for (int32 s = 0; s < Sim.Sources.Num(); ++s)
					{
						if (s > 0) { Buf.push_back(','); }
						AppendJsonStr(Buf, Sim.Sources[s].Key);
						Buf.append(":[");
						AppendDouble(Buf, Sim.Sources[s].Value[0]);
						Buf.push_back(',');
						AppendDouble(Buf, Sim.Sources[s].Value[1]);
						Buf.push_back(']');
					}
					Buf.push_back('}');
					break;
				case EObsField::VPos:
					Buf.push_back('[');
					for (int32 i = 0; i < NumVil; ++i)
					{
						if (i > 0) { Buf.push_back(','); }
						Buf.push_back('[');
						AppendDouble(Buf, Villagers[i]->Pos[0]);
						Buf.push_back(',');
						AppendDouble(Buf, Villagers[i]->Pos[1]);
						Buf.push_back(']');
					}
					Buf.push_back(']');
					break;
				case EObsField::VNeeds:
					Buf.push_back('[');
					for (int32 i = 0; i < NumVil; ++i)
					{
						if (i > 0) { Buf.push_back(','); }
						Buf.append("{\"energy\":");
						AppendDouble(Buf, Villagers[i]->Needs[0]);
						Buf.append(",\"satiety\":");
						AppendDouble(Buf, Villagers[i]->Needs[1]);
						Buf.append(",\"social\":");
						AppendDouble(Buf, Villagers[i]->Needs[2]);
						Buf.push_back('}');
					}
					Buf.push_back(']');
					break;
				case EObsField::VNeedsArr:
					Buf.push_back('[');
					for (int32 i = 0; i < NumVil; ++i)
					{
						if (i > 0) { Buf.push_back(','); }
						Buf.push_back('[');
						AppendDouble(Buf, Villagers[i]->Needs[0]);
						Buf.push_back(',');
						AppendDouble(Buf, Villagers[i]->Needs[1]);
						Buf.push_back(',');
						AppendDouble(Buf, Villagers[i]->Needs[2]);
						Buf.push_back(']');
					}
					Buf.push_back(']');
					break;
				case EObsField::VActivity:
					Buf.push_back('[');
					for (int32 i = 0; i < NumVil; ++i)
					{
						if (i > 0) { Buf.push_back(','); }
						AppendJsonStr(Buf, Villagers[i]->Activity);
					}
					Buf.push_back(']');
					break;
				case EObsField::VPlace:
					Buf.push_back('[');
					for (int32 i = 0; i < NumVil; ++i)
					{
						if (i > 0) { Buf.push_back(','); }
						AppendJsonStr(Buf, Villagers[i]->Place);
					}
					Buf.push_back(']');
					break;
				case EObsField::VAsleep:
					Buf.push_back('[');
					for (int32 i = 0; i < NumVil; ++i)
					{
						if (i > 0) { Buf.push_back(','); }
						Buf.append(Villagers[i]->bAsleep ? "true" : "false");
					}
					Buf.push_back(']');
					break;
				case EObsField::VMoodLabel:
					Buf.push_back('[');
					for (int32 i = 0; i < NumVil; ++i)
					{
						if (i > 0) { Buf.push_back(','); }
						AppendJsonStr(Buf, Villagers[i]->MoodLabel);
					}
					Buf.push_back(']');
					break;
				case EObsField::VNight:
					Buf.push_back('[');
					for (int32 i = 0; i < NumVil; ++i)
					{
						if (i > 0) { Buf.push_back(','); }
						Buf.append(Sim.Night(*Villagers[i]) ? "true" : "false");
					}
					Buf.push_back(']');
					break;
				case EObsField::VSit:
					Buf.push_back('[');
					for (int32 i = 0; i < NumVil; ++i)
					{
						if (i > 0) { Buf.push_back(','); }
						const FVillageLife::FSit S = Sim.SitScore(Villagers[i]->Name, Villagers[i]->Activity);
						Buf.append("{\"score\":");
						AppendDouble(Buf, S.Score);
						Buf.append(",\"sit\":");
						Buf.append(S.bSit ? "true" : "false");
						Buf.append(",\"why\":");
						AppendJsonStr(Buf, S.Why);
						Buf.push_back('}');
					}
					Buf.push_back(']');
					break;
				}
			}
		}
		size_t Total = 64;
		for (int32 K = 0; K < NumCols; ++K)
		{
			Total += Cols[K].size() + 32;
		}
		OutJson.clear();
		OutJson.reserve(Total);
		OutJson.append("{\"api\":1,\"result\":{\"minute\":");
		AppendInt64(OutJson, Sim.Minute);
		OutJson.append(",\"columns\":{");
		for (int32 K = 0; K < NumCols; ++K)
		{
			if (K > 0) { OutJson.push_back(','); }
			AppendJsonStr(OutJson, Fields[K]);
			OutJson.append(":[");
			OutJson.append(Cols[K]);
			OutJson.push_back(']');
		}
		OutJson.append("}}}");
		return true;
	}
	catch (...)
	{
		return false;
	}
}

FValue FLifeApi::Run(FVillageLife& Sim, const FJsonObject& Request, bool bStep)
{
	int64 Minutes = bStep ? 1 : I(Request, TEXT("minutes"), 0);
	if (Request.HasField(TEXT("day")) && !bStep)
	{
		const int32 Day = I(Request, TEXT("day"), 0);
		const double Hour = Number(Request.Values.FindRef(TEXT("hour")));
		Require(Day > 0 && Day <= 100000 && Hour >= 0 && Hour <= 24, "Invalid day or hour");
		Minutes = FMath::Max<int64>(0, (Day - 1) * 1440LL + FMath::RoundToInt(Hour * 60) - Sim.Minute);
	}
	Require(Minutes >= 0 && Minutes <= 365 * 1440, "Run duration is out of range");
	const FValue Observe = Request.Values.FindRef(TEXT("observe"));
	const TArray<FString> Fields = Observe ? Strings(Array(Observe)) : TArray<FString>{};
	FObject Columns = MakeShared<FJsonObject>();
	if (Fields.IsEmpty())
	{
		Sim.Run(Minutes);
	}
	else
	{
		TArray<FArray> Data;
		for (const FString& Field : Fields)
		{
			if (Field.StartsWith(TEXT("v.")))
			{
				for (const FString& Name : Sim.Order) { Get(Sim, Name, Field.Mid(2)); }
			}
			else { Get(Sim, FString(), Field); }
			Data.AddDefaulted_GetRef().Reserve(static_cast<int32>(Minutes));
		}
		for (int64 Tick = 0; Tick < Minutes; ++Tick)
		{
			Sim.Step();
			for (int32 K = 0; K < Fields.Num(); ++K)
			{
				const FString& Field = Fields[K];
				if (Field.StartsWith(TEXT("v.")))
				{
					const FString NameOfField = Field.Mid(2);
					FArray Values;
					for (const FString& Name : Sim.Order) { Values.Add(Get(Sim, Name, NameOfField)); }
					Data[K].Add(J(MoveTemp(Values)));
				}
				else { Data[K].Add(Get(Sim, FString(), Field)); }
			}
		}
		for (int32 K = 0; K < Fields.Num(); ++K) { Columns->SetField(Fields[K], J(MoveTemp(Data[K]))); }
	}
	return J(Obj({{TEXT("minute"), J(Sim.Minute)}, {TEXT("columns"), J(Columns)}}));
}

FValue FLifeApi::Call(FVillageLife& Sim, const FString& Method, const FArray& Args)
{
	const FArgs A{Args};
	if (Method == TEXT("weather")) { return J(Sim.Weather(A.Int(0, -1))); }
	const FString Name = A.Str(0);
	if (Method == TEXT("event"))
	{
		const FString Target = A.Str(1);
		Villager(Sim, Target);
		Sim.Event(Name, Target, A.Num(2), A.Num(3), A.Str(4));
	}
	else if (Method == TEXT("line_event"))
	{
		Villager(Sim, A.Str(1));
		return J(Sim.LineEvent(Name, A.Str(1), A.Str(2), A.Str(3), A.Str(4), A.Str(5)));
	}
	else if (Method == TEXT("set_source"))
	{
		double XY[2];
		if (A.Has(1)) { Position(A.At(1), XY); }
		Sim.SetSource(Name, A.Has(1) ? XY : nullptr);
	}
	else if (Method == TEXT("set_topic"))
	{
		Villager(Sim, Name);
		Sim.SetTopic(Name, A.Num(1), A.Str(2));
	}
	else if (Method == TEXT("set_shortage"))
	{
		Villager(Sim, Name);
		Sim.SetShortage(Name, A.Str(1), A.Num(2), A.Str(3));
	}
	else if (Method == TEXT("set_talking"))
	{
		Sim.SetTalking(Name, A.Str(1));
	}
	else if (Method == TEXT("spoke_with_player"))
	{
		Villager(Sim, Name);
		Sim.SpokeWithPlayer(Name);
	}
	else if (Method == TEXT("teleport"))
	{
		Position(A.At(1), Villager(Sim, Name).Pos);
	}
	else if (Method == TEXT("pos_of")) { return Position(Sim.PosOf(Name)); }
	else if (Method == TEXT("place_pos")) { return Function(Method, Args); }
	else if (Method == TEXT("now")) { return Now(Sim, Name); }
	else if (Method == TEXT("emit_now")) { Villager(Sim, Name); Sim.EmitNow(Name); }
	else if (Method == TEXT("compat")) { return J(Sim.Compat(Villager(Sim, Name), Villager(Sim, A.Str(1)))); }
	else if (Method == TEXT("night")) { return J(Sim.Night(Villager(Sim, Name))); }
	else if (Method == TEXT("sit_score")) { Villager(Sim, Name); return Sit(Sim.SitScore(Name, A.Str(1))); }
	else if (Method == TEXT("wants_to_leave"))
	{
		FString Why;
		const bool Leave = Sim.WantsToLeave(Villager(Sim, Name), A.Int(1), Why);
		return J(FArray{J(Leave), J(Why)});
	}
	else if (Method == TEXT("request"))
	{
		Villager(Sim, Name);
		return Decision(Sim.Request(Name, A.Str(1)));
	}
	else if (Method == TEXT("request_known"))
	{
		Villager(Sim, Name);
		const FString Place = A.Str(2);
		double XY[2];
		Require(Place.IsEmpty() || FVillageLife::PlacePos(Place, XY[0], XY[1]), "Unknown place");
		return Decision(Sim.RequestKnown(Name, A.Str(1), Place, A.Str(3)));
	}
	else if (Method == TEXT("share_choice"))
	{
		const auto C = Share(Sim, Name, A.Str(1), *Object(A.At(2)), A.Bool(3));
		return J(Obj({{TEXT("score"), J(C.Score)}, {TEXT("share"), J(C.bShare)}, {TEXT("why"), J(C.Why)}}));
	}
	else if (Method == TEXT("pick_news"))
	{
		const FString Listener = A.Str(1);
		FValue Best;
		FVillageLife::FShare Choice;
		for (const auto& Fact : Array(A.At(2)))
		{
			const auto Candidate = Share(Sim, Name, Listener, *Object(Fact), false);
			if (!Best || Candidate.Score > Choice.Score)
			{
				Best = Fact;
				Choice = Candidate;
			}
		}
		return J(FArray{Best && Choice.bShare ? Best : Null(), J(Best ? Choice.Why : FString(TEXT("nothing new")))});
	}
	else if (Method == TEXT("apply_reflection"))
	{
		Villager(Sim, Name);
		const FObject Raw = Object(A.At(1));
		const TArray<FString> Memories = Strings(Array(A.At(2)));
		TMap<FString, FString> Names;
		if (A.Has(3))
		{
			for (const TPair<FString, FValue>& Pair : Object(A.At(3))->Values) { Names.Add(Pair.Key, String(Pair.Value)); }
		}
		FVillageLife::FReflection Plan;
		if (const FValue Values = Raw->Values.FindRef(TEXT("beliefs")))
		{
			for (const auto& Value : Array(Values))
			{
				const FObject Belief = Object(Value);
				Plan.Beliefs.Add({S(*Belief, TEXT("claim")), Number(Belief->Values.FindRef(TEXT("strength"))), I(*Belief, TEXT("evidence"), 0)});
			}
		}
		if (const FValue Value = Raw->Values.FindRef(TEXT("intention")); Value && Value->Type != EJson::Null)
		{
			const FObject Int = Object(Value);
			Plan.Verb = S(*Int, TEXT("verb"));
			Plan.Target = S(*Int, TEXT("target"));
			Plan.Reason = S(*Int, TEXT("reason"));
		}
		Sim.ApplyReflection(Name, Plan, Memories, Names, A.Has(4) ? A.Int(4) : -1);
	}
	else if (Method == TEXT("relation")) { return Relation(Villager(Sim, Name).R(A.Str(1))); }
	else if (Method == TEXT("save_state")) { return J(Sim.SaveState()); }
	else if (Method == TEXT("load_state")) { return J(Sim.LoadState(Name)); }
	else { throw std::runtime_error("Unknown simulation method"); }
	return Null();
}

namespace
{
	FString FormatNow(const FJsonObject& N, const FJsonObject& Names)
	{
		const auto W = VillageData::Obj(VillageData::Json(TEXT("prompts/life.json")), TEXT("now"), TEXT("prompts/life.json"));
		const auto P = [](const FString& Place) { return FVillageLife::PlaceDisplay(Place); };
		const FString Here = S(N, TEXT("here")), Near = S(N, TEXT("near")), Heading = S(N, TEXT("heading"));
		const auto Where = W->GetObjectField(TEXT("where"));
		const TCHAR* Key = !Here.IsEmpty() ? TEXT("here") : !Heading.IsEmpty() ? (Near.IsEmpty() ? TEXT("heading") : TEXT("heading_near"))
			: (Near.IsEmpty() ? TEXT("out") : TEXT("near"));
		const FString WhereText = Where->GetStringField(Key).Replace(TEXT("{here}"), *P(Here))
			.Replace(TEXT("{heading}"), *P(Heading)).Replace(TEXT("{near}"), *P(Near));
		FString Doing, TogetherText, LastText;
		if (const auto Value = N.Values.FindRef(TEXT("together")); Value && Value->Type != EJson::Null)
		{
			const FObject T = Object(Value);
			const auto TW = W->GetObjectField(TEXT("together"));
			const FString Place = P(S(*T, TEXT("place")));
			if (S(*T, TEXT("state")) == TEXT("go"))
			{
				TogetherText = TW->GetStringField(TEXT("go")).Replace(TEXT("{place}"), *Place);
				if (Boolean(T->Values.FindRef(TEXT("waiting")))) { TogetherText += TW->GetStringField(TEXT("waiting")); }
			}
			else if (Boolean(T->Values.FindRef(TEXT("eating"))))
			{
				TogetherText = TW->GetStringField(TEXT("eating")).Replace(TEXT("{place}"), *Place);
			}
			else if (FVillageLife::TogetherText(S(*T, TEXT("kind")), TEXT("target")) == TEXT("here"))
			{
				TogetherText = TW->GetStringField(TEXT("wait"));
			}
			else { TogetherText = TW->GetStringField(TEXT("there")).Replace(TEXT("{place}"), *Place); }
		}
		else
		{
			const FString Activity = S(N, TEXT("doing"));
			if (Heading.IsEmpty() || Activity == TEXT("visit") || Activity == TEXT("confront") || Activity == TEXT("flee")
				|| Activity == TEXT("approach") || Activity == TEXT("talk") || Activity == TEXT("fetch"))
			{
				const FString Other = S(N, TEXT("other"));
				const FString Who = Other == TEXT("player") ? TEXT("the player") : S(Names, *Other, *Other);
				Doing = S(*W->GetObjectField(TEXT("doing")), *Activity).Replace(TEXT("{other}"), *Who);
			}
		}
		if (const auto Value = N.Values.FindRef(TEXT("last")); Value && Value->Type != EJson::Null)
		{
			const FObject L = Object(Value);
			const FString What = FVillageLife::TogetherText(S(*L, TEXT("kind")), TEXT("what"))
				.Replace(TEXT("{place}"), *P(S(*L, TEXT("place"))));
			const bool Done = Boolean(L->Values.FindRef(TEXT("done")));
			LastText = W->GetObjectField(TEXT("last"))->GetStringField(Done ? TEXT("done") : TEXT("cancelled"))
				.Replace(TEXT("{what}"), *What).Replace(TEXT("{why}"), *S(*L, TEXT("why")));
		}
		return W->GetStringField(TEXT("line")).Replace(TEXT("{where}"), *WhereText).Replace(TEXT("{doing}"), *Doing)
			.Replace(TEXT("{together}"), *TogetherText).Replace(TEXT("{last}"), *LastText);
	}
}

FValue FLifeApi::Function(const FString& Method, const FArray& Args)
{
	const FArgs A{Args};
	if (Method == TEXT("memory_importance")) { return J(FVillageLife::MemoryImportance(A.Int(0), A.Num(1))); }
	if (Method == TEXT("place_display")) { return J(FVillageLife::PlaceDisplay(A.Str(0))); }
	if (Method == TEXT("place_pos"))
	{
		double XY[2] = {};
		FVillageLife::PlacePos(A.Str(0), XY[0], XY[1]);
		return Position(XY);
	}
	if (Method == TEXT("places_here"))
	{
		double XY[2];
		Position(A.At(0), XY);
		FArray Here;
		for (const FString& Place : FVillageLife::PlacesHere(XY)) { Here.Add(J(Place)); }
		return J(MoveTemp(Here));
	}
	if (Method == TEXT("recognise_request"))
	{
		FString Kind, Place, Said;
		FVillageLife::RecogniseRequest(A.Str(0), Kind, Place, Said);
		return J(FArray{J(Kind), J(Place), J(Said)});
	}
	if (Method == TEXT("place_in")) { return J(FVillageLife::PlaceIn(A.Str(0), A.Bool(1))); }
	if (Method == TEXT("reflection_proposal"))
	{
		TArray<FString> Readings;
		for (const auto& Value : Array(A.At(0)))
		{
			Readings.Add(Value && Value->Type == EJson::Null ? FString() : String(Value));
		}
		const auto Memories = Strings(Array(A.At(1)));
		TArray<int32> Days;
		if (A.Has(3)) { for (const auto& Value : Array(A.At(3))) { Days.Add(Integer(Value)); } }
		FArray Beliefs;
		for (const auto& B : FVillageLife::ProposeFromReadings(Readings, Memories.Num(), Days, A.Has(4) ? A.Int(4) : -1))
		{
			Beliefs.Add(J(Obj({{TEXT("claim"), J(B.Claim)}, {TEXT("strength"), J(B.Strength)}, {TEXT("evidence"), J(B.Evidence)}})));
		}
		return J(Obj({{TEXT("beliefs"), J(MoveTemp(Beliefs))}, {TEXT("intention"), A.Has(2) ? J(Object(A.At(2))) : J(Obj({}))}}));
	}
	if (Method == TEXT("now_text")) { return J(FormatNow(*Object(A.At(0)), *Object(A.At(1)))); }
	throw std::runtime_error("Unknown stateless function");
}

namespace
{
	FValue QuestItemsToJson(const TArray<TPair<FString, int32>>& Items)
	{
		FArray Out;
		Out.Reserve(Items.Num());
		for (const auto& P : Items)
		{
			Out.Add(J(FArray{J(P.Key), J(P.Value)}));
		}
		return J(MoveTemp(Out));
	}

	TArray<TPair<FString, int32>> QuestItemsFromJson(const FValue& Val)
	{
		TArray<TPair<FString, int32>> Out;
		if (!Val || Val->Type == EJson::Null)
		{
			return Out;
		}
		for (const FValue& Row : Array(Val))
		{
			const FArray Pair = Array(Row);
			Require(Pair.Num() == 2, "Expected [item, qty] pair");
			Out.Add({String(Pair[0]), Integer(Pair[1])});
		}
		return Out;
	}

	FValue QuestTaskToJson(const FVillageQuests::FTaskDef* T)
	{
		if (!T)
		{
			return Null();
		}
		FObject Req = MakeShared<FJsonObject>();
		for (const auto& P : T->Requires) { Req->SetNumberField(P.Key, P.Value); }
		FObject Rew = MakeShared<FJsonObject>();
		for (const auto& P : T->Reward) { Rew->SetNumberField(P.Key, P.Value); }
		return J(Obj({
			{TEXT("id"), J(T->Id)},
			{TEXT("giver"), J(T->Giver)},
			{TEXT("title"), J(T->Title)},
			{TEXT("offer"), J(T->Offer)},
			{TEXT("requires"), J(Req)},
			{TEXT("reward"), J(Rew)},
			{TEXT("trust"), J(T->Trust)},
			{TEXT("min_trust"), J(T->MinTrust)}
		}));
	}

	FValue QuestMadeToJson(const FVillageQuests& Q)
	{
		FArray Out;
		for (const auto& T : Q.Tasks)
		{
			if (T.bMade)
			{
				Out.Add(QuestTaskToJson(&T));
			}
		}
		return J(MoveTemp(Out));
	}

	FValue QuestStateToJson(const FVillageQuests& Q)
	{
		FObject StockObj = MakeShared<FJsonObject>();
		for (const auto& Owner : Q.StandaloneStock())
		{
			FObject ItemsObj = MakeShared<FJsonObject>();
			for (const auto& It : Owner.Value)
			{
				if (It.Value > 0) { ItemsObj->SetNumberField(It.Key, It.Value); }
			}
			StockObj->SetObjectField(Owner.Key, ItemsObj);
		}
		FObject StatusObj = MakeShared<FJsonObject>();
		for (const auto& P : Q.Status) { StatusObj->SetStringField(P.Key, P.Value); }
		FObject ProgObj = MakeShared<FJsonObject>();
		for (const auto& T : Q.Progress)
		{
			FObject ItemsObj = MakeShared<FJsonObject>();
			for (const auto& It : T.Value) { ItemsObj->SetNumberField(It.Key, It.Value); }
			ProgObj->SetObjectField(T.Key, ItemsObj);
		}
		FObject PendObj = MakeShared<FJsonObject>();
		for (const auto& P : Q.Pending)
		{
			if (P.Value.Kind == TEXT("task"))
			{
				PendObj->SetField(P.Key, J(Obj({{TEXT("kind"), J(P.Value.Kind)}, {TEXT("id"), J(P.Value.TaskId)}})));
			}
			else
			{
				PendObj->SetField(P.Key, J(Obj({
					{TEXT("kind"), J(P.Value.Kind)},
					{TEXT("item"), J(P.Value.Item)},
					{TEXT("qty"), J(P.Value.Qty)},
					{TEXT("price"), J(P.Value.Price)}
				})));
			}
		}
		return J(Obj({
			{TEXT("stock"), J(StockObj)},
			{TEXT("status"), J(StatusObj)},
			{TEXT("progress"), J(ProgObj)},
			{TEXT("pending"), J(PendObj)},
			{TEXT("made"), QuestMadeToJson(Q)}
		}));
	}

	void SyncQuestFromJson(FVillageQuests& Q, const FJsonObject& Request)
	{
		if (const FValue Val = Request.Values.FindRef(TEXT("stock")); Val && Val->Type != EJson::Null)
		{
			auto& Stock = Q.StandaloneStock();
			Stock.Empty();
			for (const auto& Owner : Object(Val)->Values)
			{
				TMap<FString, int32>& Bag = Stock.FindOrAdd(FString(Owner.Key));
				for (const auto& It : Object(Owner.Value)->Values)
				{
					const int32 Count = Integer(It.Value);
					if (Count > 0) { Bag.Add(FString(It.Key), Count); }
				}
			}
		}
		if (const FValue Val = Request.Values.FindRef(TEXT("status")); Val && Val->Type != EJson::Null)
		{
			Q.Status.Empty();
			for (const auto& P : Object(Val)->Values) { Q.Status.Add(FString(P.Key), String(P.Value)); }
		}
		if (const FValue Val = Request.Values.FindRef(TEXT("progress")); Val && Val->Type != EJson::Null)
		{
			Q.Progress.Empty();
			for (const auto& T : Object(Val)->Values)
			{
				TMap<FString, int32>& Items = Q.Progress.FindOrAdd(FString(T.Key));
				for (const auto& It : Object(T.Value)->Values) { Items.Add(FString(It.Key), Integer(It.Value)); }
			}
		}
		if (const FValue Val = Request.Values.FindRef(TEXT("pending")); Val && Val->Type != EJson::Null)
		{
			Q.Pending.Empty();
			for (const auto& P : Object(Val)->Values)
			{
				const FObject O = Object(P.Value);
				FVillageQuests::FPending Pend;
				Pend.Kind = S(*O, TEXT("kind"));
				Pend.TaskId = S(*O, TEXT("id"));
				Pend.Item = S(*O, TEXT("item"));
				Pend.Qty = I(*O, TEXT("qty"), 0);
				Pend.Price = I(*O, TEXT("price"), 0);
				if (!Pend.Kind.IsEmpty()) { Q.Pending.Add(FString(P.Key), Pend); }
			}
		}
		if (const FValue Val = Request.Values.FindRef(TEXT("made")); Val && Val->Type != EJson::Null)
		{
			Q.Tasks.RemoveAll([](const FVillageQuests::FTaskDef& T) { return T.bMade; });
			for (const FValue& Item : Array(Val))
			{
				const FObject O = Object(Item);
				FVillageQuests::FTaskDef T;
				T.Id = S(*O, TEXT("id"));
				T.Giver = S(*O, TEXT("giver"));
				T.Title = S(*O, TEXT("title"));
				T.Offer = S(*O, TEXT("offer"));
				if (const FValue Req = O->Values.FindRef(TEXT("requires")); Req && Req->Type != EJson::Null)
				{
					for (const auto& P : Object(Req)->Values) { T.Requires.Add({FString(P.Key), Integer(P.Value)}); }
				}
				if (const FValue Rew = O->Values.FindRef(TEXT("reward")); Rew && Rew->Type != EJson::Null)
				{
					for (const auto& P : Object(Rew)->Values) { T.Reward.Add({FString(P.Key), Integer(P.Value)}); }
				}
				T.Trust = I(*O, TEXT("trust"), 0);
				T.MinTrust = I(*O, TEXT("min_trust"), 0);
				T.bMade = true;
				Q.Tasks.Add(T);
			}
		}
		if (Request.HasField(TEXT("makes_override")))
		{
			const FValue Val = Request.Values.FindRef(TEXT("makes_override"));
			if (!Val || Val->Type == EJson::Null)
			{
				Q.SetMakesOverride(nullptr);
			}
			else
			{
				Q.SetMakesOverride(Object(Val));
			}
		}
	}

	FVillageQuests::FGiftInput QuestGiftFromJson(const FValue& Val)
	{
		FVillageQuests::FGiftInput Out;
		if (!Val || Val->Type == EJson::Null)
		{
			return Out;
		}
		const FObject O = Object(Val);
		Out.Items = QuestItemsFromJson(O->Values.FindRef(TEXT("items")));
		const FValue Verified = O->Values.FindRef(TEXT("verified"));
		Out.bVerified = Verified && Boolean(Verified);
		return Out;
	}

	FValue QuestResultToJson(const FVillageQuests::FResult& R, const FVillageQuests& Q)
	{
		FArray Facts;
		for (const auto& F : R.Facts)
		{
			Facts.Add(J(FArray{J(F.Key), J(F.Value)}));
		}
		return J(Obj({
			{TEXT("notes"), J(R.Notes)},
			{TEXT("event"), J(R.Event)},
			{TEXT("trust_delta"), R.bTrustOverride ? J(R.TrustDelta) : Null()},
			{TEXT("facts"), J(MoveTemp(Facts))},
			{TEXT("price"), R.bHasPrice ? J(R.Price) : Null()},
			{TEXT("state"), QuestStateToJson(Q)}
		}));
	}
}

FValue FLifeApi::QuestCommand(const FJsonObject& Request)
{
	const FString Cmd = S(Request, TEXT("cmd"));

	// Stateless commands
	if (Cmd == TEXT("sell_price") || Cmd == TEXT("buy_price") || Cmd == TEXT("is_farewell")
		|| Cmd == TEXT("has") || Cmd == TEXT("reads") || Cmd == TEXT("read_intent") || Cmd == TEXT("action_line"))
	{
		if (!StatelessQuests)
		{
			StatelessQuests = MakeUnique<FVillageQuests>();
		}
		const FVillageQuests& Q = *StatelessQuests;
		if (Cmd == TEXT("sell_price")) { return J(Q.SellPrice(S(Request, TEXT("item")), I(Request, TEXT("qty"), 1), I(Request, TEXT("trust"), 0))); }
		if (Cmd == TEXT("buy_price")) { return J(Q.BuyPrice(S(Request, TEXT("item")), I(Request, TEXT("qty"), 1))); }
		if (Cmd == TEXT("is_farewell")) { return J(Q.IsFarewell(S(Request, TEXT("line")))); }
		if (Cmd == TEXT("has")) { return J(Q.Has(S(Request, TEXT("line")), *S(Request, TEXT("intent")))); }
		if (Cmd == TEXT("reads")) { return J(Q.ReadsIntent(S(Request, TEXT("line")))); }
		if (Cmd == TEXT("read_intent"))
		{
			const auto R = Q.ReadIntent(S(Request, TEXT("line")));
			return J(Obj({
				{TEXT("ask_work"), J(R.bAskWork)},
				{TEXT("sell"), J(R.bSell)},
				{TEXT("buy"), J(R.bBuy)},
				{TEXT("ask_price"), J(R.bAskPrice)},
				{TEXT("items"), QuestItemsToJson(R.Items)}
			}));
		}
		if (Cmd == TEXT("action_line"))
		{
			return J(Q.ActionLine(S(Request, TEXT("kind")), QuestItemsFromJson(Request.Values.FindRef(TEXT("items")))));
		}
	}

	if (Cmd == TEXT("new"))
	{
		auto Q = MakeUnique<FVillageQuests>();
		SyncQuestFromJson(*Q, Request);
		const int32 Qid = NextQuestId++;
		QuestSessions.Add(Qid, MoveTemp(Q));
		return J(Qid);
	}
	if (Cmd == TEXT("free"))
	{
		QuestSessions.Remove(I(Request, TEXT("qid"), 0));
		return Null();
	}

	const int32 Qid = I(Request, TEXT("qid"), 0);
	TUniquePtr<FVillageQuests>* Found = QuestSessions.Find(Qid);
	Require(Found != nullptr && Found->IsValid(), "Unknown quest session id");
	FVillageQuests& Q = **Found;

	if (Cmd == TEXT("sync"))
	{
		SyncQuestFromJson(Q, Request);
		return Null();
	}
	if (Cmd == TEXT("use"))
	{
		const auto Changes = Q.Use(S(Request, TEXT("npc")), S(Request, TEXT("activity")), Number(Request.Values.FindRef(TEXT("minutes"))));
		FObject Out = MakeShared<FJsonObject>();
		for (const auto& P : Changes) { Out->SetNumberField(P.Key, P.Value); }
		return J(Out);
	}
	if (Cmd == TEXT("make"))
	{
		const auto Changes = Q.Make(S(Request, TEXT("npc")), S(Request, TEXT("activity")), Number(Request.Values.FindRef(TEXT("minutes"))));
		FObject Out = MakeShared<FJsonObject>();
		for (const auto& P : Changes) { Out->SetNumberField(P.Key, P.Value); }
		return J(Out);
	}
	if (Cmd == TEXT("obtainable")) { return J(Q.Obtainable(S(Request, TEXT("item")), S(Request, TEXT("npc")))); }
	if (Cmd == TEXT("need_job"))
	{
		const auto* T = Q.NeedJob(S(Request, TEXT("npc")));
		return J(Obj({{TEXT("task"), QuestTaskToJson(T)}, {TEXT("made"), QuestMadeToJson(Q)}}));
	}
	if (Cmd == TEXT("task_for"))
	{
		const auto* T = Q.TaskFor(S(Request, TEXT("npc")));
		return J(Obj({{TEXT("task"), QuestTaskToJson(T)}, {TEXT("made"), QuestMadeToJson(Q)}}));
	}
	if (Cmd == TEXT("active_task")) { return QuestTaskToJson(Q.ActiveTask(S(Request, TEXT("npc")))); }
	if (Cmd == TEXT("stock_line")) { return J(Q.StockLine(S(Request, TEXT("npc")))); }
	if (Cmd == TEXT("work_section"))
	{
		const FString Text = Q.WorkSection(S(Request, TEXT("npc")));
		return J(Obj({{TEXT("text"), J(Text)}, {TEXT("made"), QuestMadeToJson(Q)}}));
	}
	if (Cmd == TEXT("goods_section")) { return J(Q.GoodsSection(S(Request, TEXT("npc")), I(Request, TEXT("trust"), 0))); }
	if (Cmd == TEXT("pending_kind")) { return J(Q.PendingKind(S(Request, TEXT("npc")))); }
	if (Cmd == TEXT("list_items"))
	{
		FArray Out;
		for (const auto& R : Q.ListItems(S(Request, TEXT("npc")), S(Request, TEXT("mode")), I(Request, TEXT("trust"), 0)))
		{
			Out.Add(J(FArray{J(R.Item), J(R.Max), R.bHasPrice ? J(R.Price) : Null()}));
		}
		return J(MoveTemp(Out));
	}
	if (Cmd == TEXT("offer_omissions"))
	{
		FArray Out;
		for (const FString& Note : Q.OfferOmissions(S(Request, TEXT("reply")), S(Request, TEXT("npc")), S(Request, TEXT("event"))))
		{
			Out.Add(J(Note));
		}
		return J(MoveTemp(Out));
	}
	if (Cmd == TEXT("handle"))
	{
		const auto R = Q.Handle(S(Request, TEXT("npc")), S(Request, TEXT("line")), I(Request, TEXT("trust"), 0),
			QuestGiftFromJson(Request.Values.FindRef(TEXT("gift"))));
		return QuestResultToJson(R, Q);
	}
	if (Cmd == TEXT("handle_action"))
	{
		const auto R = Q.HandleAction(S(Request, TEXT("npc")), S(Request, TEXT("kind")), I(Request, TEXT("trust"), 0),
			QuestGiftFromJson(Request.Values.FindRef(TEXT("gift"))), QuestItemsFromJson(Request.Values.FindRef(TEXT("items"))));
		return QuestResultToJson(R, Q);
	}
	if (Cmd == TEXT("resolve"))
	{
		const FObject IO = Object(Request.Values.FindRef(TEXT("intent")));
		FVillageQuests::FIntent Intent;
		auto B = [&IO](const TCHAR* K) { const FValue V = IO->Values.FindRef(K); return V && Boolean(V); };
		Intent.bDecline = B(TEXT("decline"));
		Intent.bAccept = B(TEXT("accept"));
		Intent.bAskWork = B(TEXT("ask_work"));
		Intent.bSell = B(TEXT("sell"));
		Intent.bBuy = B(TEXT("buy"));
		Intent.bAskPrice = B(TEXT("ask_price"));
		Intent.bPricePays = B(TEXT("price_pays"));
		Intent.Items = QuestItemsFromJson(IO->Values.FindRef(TEXT("items")));
		const auto R = Q.Resolve(S(Request, TEXT("npc")), I(Request, TEXT("trust"), 0),
			QuestGiftFromJson(Request.Values.FindRef(TEXT("gift"))), Intent);
		return QuestResultToJson(R, Q);
	}
	throw std::runtime_error("Unknown quest command");
}
