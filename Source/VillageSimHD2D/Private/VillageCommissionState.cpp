#include "VillageCommissions.h"

#include "Dom/JsonObject.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

namespace
{
	const TCHAR* const LedgerStates[] = {TEXT("offered"), TEXT("accepted"), TEXT("delivered"), TEXT("paid"), TEXT("declined"), TEXT("expired"),
		TEXT("refused"), TEXT("astray")};
	const TCHAR* const LedgerRelays[] = {TEXT("none"), TEXT("faithful"), TEXT("softened"), TEXT("embellished"), TEXT("twisted")};

	template <typename Enum, SIZE_T Count>
	bool ReadLedgerEnum(const FJsonObject& Object, const TCHAR* Field, const TCHAR* const (&Names)[Count], Enum& Out)
	{
		FString Name;
		if (!Object.TryGetStringField(Field, Name)) { return false; }
		for (SIZE_T Index = 0; Index < Count; ++Index)
		{
			if (Name == Names[Index])
			{
				Out = static_cast<Enum>(Index);
				return true;
			}
		}
		return false;
	}

	TSharedRef<FJsonObject> WriteLedgerRecord(const FVillageCommissions::FRecord& Record)
	{
		TSharedRef<FJsonObject> Object = MakeShared<FJsonObject>();
		Object->SetNumberField(TEXT("id"), Record.Id);
		Object->SetNumberField(TEXT("reply_to"), Record.ReplyTo);
		Object->SetStringField(TEXT("from"), Record.From);
		Object->SetStringField(TEXT("to"), Record.To);
		Object->SetStringField(TEXT("text"), Record.Text);
		TSharedRef<FJsonObject> Gist = MakeShared<FJsonObject>();
		Gist->SetStringField(TEXT("intent"), Record.Gist.Intent);
		Gist->SetStringField(TEXT("about"), Record.Gist.About);
		Gist->SetStringField(TEXT("cause"), Record.Gist.Cause);
		if (!Record.Gist.Item.IsEmpty())
		{
			Gist->SetStringField(TEXT("item"), Record.Gist.Item);
			Gist->SetNumberField(TEXT("qty"), Record.Gist.Quantity);
		}
		Object->SetObjectField(TEXT("gist"), Gist);
		Object->SetNumberField(TEXT("valence"), Record.Valence);
		Object->SetNumberField(TEXT("sensitivity"), Record.Sensitivity);
		Object->SetNumberField(TEXT("fee"), Record.Fee);
		Object->SetStringField(TEXT("state"), LedgerStates[static_cast<int32>(Record.State)]);
		Object->SetNumberField(TEXT("expires"), Record.Expires);
		Object->SetBoolField(TEXT("missed_promise"), Record.bMissedPromise);
		Object->SetBoolField(TEXT("sender_knows"), Record.bSenderKnows);
		Object->SetBoolField(TEXT("receiver_knows"), Record.bReceiverKnows);
		if (Record.IsOrder())
		{
			Object->SetNumberField(TEXT("carried"), Record.Carried);
			Object->SetNumberField(TEXT("bill"), Record.Bill);
			Object->SetNumberField(TEXT("owed"), Record.Owed);
		}
		if (Record.Delivery.IsSet())
		{
			const auto& Delivery = Record.Delivery.GetValue();
			TSharedRef<FJsonObject> Heard = MakeShared<FJsonObject>();
			Heard->SetStringField(TEXT("relay"), LedgerRelays[static_cast<int32>(Delivery.Relay)]);
			Heard->SetStringField(TEXT("heard"), Delivery.Heard);
			Heard->SetStringField(TEXT("gist_text"), Delivery.GistText);
			Heard->SetStringField(TEXT("receiver_memory"), Delivery.ReceiverMemory);
			Heard->SetNumberField(TEXT("at"), Delivery.At);
			Heard->SetNumberField(TEXT("sender_affection_delta"), Delivery.SenderAffectionDelta);
			Heard->SetNumberField(TEXT("heard_valence"), Delivery.HeardValence);
			Object->SetObjectField(TEXT("delivery"), Heard);
		}
		return Object;
	}

	bool ReadLedgerRecord(const FJsonObject& Object, FVillageCommissions::FRecord& Record)
	{
		using EState = FVillageCommissions::EState;
		const TSharedPtr<FJsonObject>* Gist = nullptr;
		if (!Object.TryGetNumberField(TEXT("id"), Record.Id) || !Object.TryGetNumberField(TEXT("reply_to"), Record.ReplyTo)
			|| !Object.TryGetStringField(TEXT("from"), Record.From) || !Object.TryGetStringField(TEXT("to"), Record.To)
			|| !Object.TryGetStringField(TEXT("text"), Record.Text) || !Object.TryGetObjectField(TEXT("gist"), Gist)
			|| !(*Gist)->TryGetStringField(TEXT("intent"), Record.Gist.Intent)
			|| !(*Gist)->TryGetStringField(TEXT("about"), Record.Gist.About)
			|| !(*Gist)->TryGetStringField(TEXT("cause"), Record.Gist.Cause)
			|| !Object.TryGetNumberField(TEXT("valence"), Record.Valence)
			|| !Object.TryGetNumberField(TEXT("sensitivity"), Record.Sensitivity)
			|| !Object.TryGetNumberField(TEXT("fee"), Record.Fee) || !Object.TryGetNumberField(TEXT("expires"), Record.Expires)
			|| !ReadLedgerEnum(Object, TEXT("state"), LedgerStates, Record.State)
			|| !Object.TryGetBoolField(TEXT("missed_promise"), Record.bMissedPromise)
			|| !Object.TryGetBoolField(TEXT("sender_knows"), Record.bSenderKnows)
			|| !Object.TryGetBoolField(TEXT("receiver_knows"), Record.bReceiverKnows)
			|| Record.From.IsEmpty() || Record.To.IsEmpty() || Record.From == Record.To || Record.Fee < 0
			|| Record.Sensitivity < 0 || Record.Sensitivity > 2 || Record.Expires < 0)
		{
			return false;
		}

		(*Gist)->TryGetStringField(TEXT("item"), Record.Gist.Item);
		(*Gist)->TryGetNumberField(TEXT("qty"), Record.Gist.Quantity);
		if (Record.IsOrder() && (Record.Gist.Item.IsEmpty() || Record.Gist.Quantity <= 0
			|| !Object.TryGetNumberField(TEXT("carried"), Record.Carried) || Record.Carried < 0 || Record.Carried > Record.Gist.Quantity
			|| !Object.TryGetNumberField(TEXT("bill"), Record.Bill) || Record.Bill < 0
			|| !Object.TryGetNumberField(TEXT("owed"), Record.Owed) || Record.Owed < 0 || Record.Owed > Record.Bill))
		{
			return false;
		}
		const TSharedPtr<FJsonObject>* Heard = nullptr;
		const bool bDelivered = Record.State == EState::Delivered || Record.State == EState::Paid
			|| (Record.IsOrder() && (Record.Carried > 0 || Record.State == EState::Refused || Record.State == EState::Astray));
		if (!Object.TryGetObjectField(TEXT("delivery"), Heard))
		{
			return !bDelivered && !Object.HasField(TEXT("delivery"));
		}
		if (!bDelivered) { return false; }
		auto& Delivery = Record.Delivery.Emplace();
		return ReadLedgerEnum(**Heard, TEXT("relay"), LedgerRelays, Delivery.Relay)
			&& Delivery.Relay != FVillageCommissions::ERelay::None
			&& (*Heard)->TryGetStringField(TEXT("heard"), Delivery.Heard)
			&& (*Heard)->TryGetStringField(TEXT("gist_text"), Delivery.GistText)
			&& (*Heard)->TryGetStringField(TEXT("receiver_memory"), Delivery.ReceiverMemory)
			&& (*Heard)->TryGetNumberField(TEXT("at"), Delivery.At)
			&& (*Heard)->TryGetNumberField(TEXT("sender_affection_delta"), Delivery.SenderAffectionDelta)
			&& (*Heard)->TryGetNumberField(TEXT("heard_valence"), Delivery.HeardValence);
	}
}

FString FVillageCommissions::SaveState() const
{
	TSharedRef<FJsonObject> Object = MakeShared<FJsonObject>();
	Object->SetNumberField(TEXT("version"), 1);
	Object->SetNumberField(TEXT("start_minute"), StartMinute);
	Object->SetNumberField(TEXT("tip_total"), TipTotal);
	TSharedRef<FJsonObject> Meetings = MakeShared<FJsonObject>();
	for (const auto& Entry : World.LastMet) { Meetings->SetNumberField(Entry.Key, Entry.Value); }
	Object->SetObjectField(TEXT("last_met"), Meetings);
	TArray<TSharedPtr<FJsonValue>> Rows;
	Rows.Reserve(Records.Num());
	for (const FRecord& Record : Records) { Rows.Add(MakeShared<FJsonValueObject>(WriteLedgerRecord(Record))); }
	Object->SetArrayField(TEXT("records"), MoveTemp(Rows));
	FString Result;
	FJsonSerializer::Serialize(Object, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Result));
	return Result;
}

bool FVillageCommissions::LoadState(const FString& Json)
{
	TSharedPtr<FJsonObject> Object;
	const TSharedPtr<FJsonObject>* Meetings = nullptr;
	const TArray<TSharedPtr<FJsonValue>>* Rows = nullptr;
	int32 Version = 0, LoadedTips = 0;
	int64 LoadedStart = 0;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Object) || !Object.IsValid()
		|| !Object->TryGetNumberField(TEXT("version"), Version) || Version != 1
		|| !Object->TryGetNumberField(TEXT("start_minute"), LoadedStart) || LoadedStart < 0
		|| !Object->TryGetNumberField(TEXT("tip_total"), LoadedTips) || LoadedTips < 0
		|| !Object->TryGetObjectField(TEXT("last_met"), Meetings) || !Object->TryGetArrayField(TEXT("records"), Rows))
	{
		return false;
	}
	TMap<FString, int64> LoadedMeetings;
	for (const auto& Entry : (*Meetings)->Values)
	{
		int64 At = 0;
		if (!Entry.Value->TryGetNumber(At)) { return false; }
		LoadedMeetings.Add(FString(Entry.Key), At);
	}
	TArray<FRecord> Loaded;
	Loaded.Reserve(Rows->Num());
	for (const auto& Row : *Rows)
	{
		const TSharedPtr<FJsonObject>* Data = nullptr;
		FRecord Record;
		if (!Row->TryGetObject(Data) || !ReadLedgerRecord(**Data, Record) || Record.Id != Loaded.Num() + 1
			|| Record.ReplyTo < 0 || Record.ReplyTo >= Record.Id)
		{
			return false;
		}
		Loaded.Add(MoveTemp(Record));
	}
	Records = MoveTemp(Loaded);
	World.LastMet = MoveTemp(LoadedMeetings);
	StartMinute = LoadedStart;
	TipTotal = LoadedTips;
	NextId = Records.Num() + 1;
	TalkCursor = 0;
	return true;
}
