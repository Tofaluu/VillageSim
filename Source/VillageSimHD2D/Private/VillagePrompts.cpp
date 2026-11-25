#include "VillagePrompts.h"
#include "VillageData.h"
#include "VillageCapabilities.h"

#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Internationalization/Regex.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillagePrompts, Log, All);

namespace
{
	struct FPromptData
	{
		FString Rules;
		FString AppraisalPrompt;
		FString AppraisalSchema;
		TSharedPtr<FJsonObject> AppraisalSchemaObj;
		TMap<FString, int32> TrustDelta;
		TMap<FString, FString> JustNow;
		TArray<FString> AppraisalActs;
		TArray<FString> AppraisalAddressees;
		TMap<FString, VillagePrompts::FAppraisalOutcome> AppraisalTable;
		VillagePrompts::FAppraisalOutcome AppraisalDefault;
		FString Today, NeverMet, MetBefore, RememberHeader, FactLine, NeighboursLine;
		TArray<TPair<int32, FString>> Periods; // ascending from-hour
		FString WhenJustNow, WhenToday, WhenYesterday, WhenDaysAgo;
		TSharedPtr<FRegexPattern> ApologyPattern;
		int32 ApologyBonus = 0;
		int32 WordTrustDailyCap = 2;
		FString ApologyJustNow;
		TArray<FRegexPattern> MetaPatterns;
		FString GuardRetryNote;
		TArray<FString> FallbackLines;
		TMap<FString, int32> NumberWords;
		TSet<FString> NameExempt;
		TSet<FString> CurrencyWords;
		TArray<FString> UnsureLines;
		TSharedPtr<FRegexPattern> JobOfferPattern, NegationPattern, ClauseBreakPattern;
		FString UngroundedNote;

		FPromptData()
		{
			const FString Dir = TEXT("prompts");
			Rules = VillageData::Text(TEXT("prompts/npc_rules.txt"));
			Rules.TrimEndInline();
			if (Rules.IsEmpty())
			{
				UE_LOG(LogVillagePrompts, Error, TEXT("prompts/npc_rules.txt is missing or empty: NPCs will have no rules"));
			}

			if (TSharedPtr<FJsonObject> A = LoadJson(Dir, TEXT("appraisal.json")))
			{
				double WordTrustDailyCapD = 2.0;
				A->TryGetStringField(TEXT("prompt"), AppraisalPrompt);
				const TSharedPtr<FJsonObject>* Schema = nullptr;
				if (A->TryGetObjectField(TEXT("schema"), Schema))
				{
					AppraisalSchemaObj = *Schema;
					const TSharedRef<TJsonWriter<>> W = TJsonWriterFactory<>::Create(&AppraisalSchema);
					FJsonSerializer::Serialize((*Schema).ToSharedRef(), W);
				}
				const TSharedPtr<FJsonObject>* Deltas = nullptr;
				if (A->TryGetObjectField(TEXT("trust_delta"), Deltas))
				{
					for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*Deltas)->Values)
					{
						TrustDelta.Add(P.Key, static_cast<int32>(P.Value->AsNumber()));
					}
				}
				A->TryGetNumberField(TEXT("word_trust_daily_cap"), WordTrustDailyCapD);
				WordTrustDailyCap = static_cast<int32>(WordTrustDailyCapD);
				const TSharedPtr<FJsonObject>* Apology = nullptr;
				if (A->TryGetObjectField(TEXT("apology"), Apology))
				{
					FString Pattern;
					if ((*Apology)->TryGetStringField(TEXT("pattern"), Pattern))
					{
						ApologyPattern = MakeShared<FRegexPattern>(Pattern, ERegexPatternFlags::CaseInsensitive);
					}
					ApologyBonus = static_cast<int32>((*Apology)->GetNumberField(TEXT("bonus")));
					(*Apology)->TryGetStringField(TEXT("just_now"), ApologyJustNow);
				}
				const TSharedPtr<FJsonObject>* Just = nullptr;
				if (A->TryGetObjectField(TEXT("just_now"), Just))
				{
					for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*Just)->Values)
					{
						JustNow.Add(P.Key, P.Value->AsString());
					}
				}
			}
			if (AppraisalPrompt.IsEmpty() || AppraisalSchema.IsEmpty())
			{
				UE_LOG(LogVillagePrompts, Error, TEXT("prompts/appraisal.json is missing or incomplete: trust and memory will not work"));
			}

			if (TSharedPtr<FJsonObject> M = LoadJson(Dir, TEXT("memory_section.json")))
			{
				M->TryGetStringField(TEXT("today"), Today);
				M->TryGetStringField(TEXT("never_met"), NeverMet);
				M->TryGetStringField(TEXT("met_before"), MetBefore);
				M->TryGetStringField(TEXT("remember_header"), RememberHeader);
				M->TryGetStringField(TEXT("fact_line"), FactLine);
				M->TryGetStringField(TEXT("neighbours"), NeighboursLine);
				const TSharedPtr<FJsonObject>* W = nullptr;
				if (M->TryGetObjectField(TEXT("when"), W))
				{
					(*W)->TryGetStringField(TEXT("just_now"), WhenJustNow);
					(*W)->TryGetStringField(TEXT("today"), WhenToday);
					(*W)->TryGetStringField(TEXT("yesterday"), WhenYesterday);
					(*W)->TryGetStringField(TEXT("days_ago"), WhenDaysAgo);
				}
				const TArray<TSharedPtr<FJsonValue>>* Ps = nullptr;
				if (M->TryGetArrayField(TEXT("periods"), Ps))
				{
					for (const TSharedPtr<FJsonValue>& V : *Ps)
					{
						const TSharedPtr<FJsonObject> O = V->AsObject();
						FString Name;
						if (O.IsValid() && O->TryGetStringField(TEXT("name"), Name))
						{
							Periods.Add({static_cast<int32>(O->GetNumberField(TEXT("from_hour"))), Name});
						}
					}
					Periods.Sort([](const TPair<int32, FString>& A2, const TPair<int32, FString>& B2) { return A2.Key < B2.Key; });
				}
			}
			else
			{
				UE_LOG(LogVillagePrompts, Error, TEXT("prompts/memory_section.json is missing: NPCs will not see their memories"));
			}

			if (TSharedPtr<FJsonObject> G = LoadJson(Dir, TEXT("guard.json")))
			{
				G->TryGetStringField(TEXT("retry_note"), GuardRetryNote);
				G->TryGetStringField(TEXT("ungrounded_note"), UngroundedNote);
				TArray<FString> Exempt;
				G->TryGetStringArrayField(TEXT("name_exempt"), Exempt);
				NameExempt = TSet<FString>(Exempt);
				TArray<FString> Cur;
				G->TryGetStringArrayField(TEXT("currency_words"), Cur);
				CurrencyWords = TSet<FString>(Cur);
				G->TryGetStringArrayField(TEXT("unsure_lines"), UnsureLines);
				TArray<FString> Offers;
				G->TryGetStringArrayField(TEXT("job_offer_patterns"), Offers);
				FString Negation, Clause;
				G->TryGetStringField(TEXT("negation_pattern"), Negation);
				G->TryGetStringField(TEXT("clause_break_pattern"), Clause);
				if (Offers.Num() > 0 && !Negation.IsEmpty() && !Clause.IsEmpty())
				{
					FString Joined;
					for (const FString& O : Offers)
					{
						Joined += (Joined.IsEmpty() ? TEXT("") : TEXT("|")) + FString(TEXT("(?:")) + O + TEXT(")");
					}
					JobOfferPattern = MakeShared<FRegexPattern>(Joined, ERegexPatternFlags::CaseInsensitive);
					NegationPattern = MakeShared<FRegexPattern>(Negation, ERegexPatternFlags::CaseInsensitive);
					ClauseBreakPattern = MakeShared<FRegexPattern>(Clause, ERegexPatternFlags::CaseInsensitive);
				}
				else
				{
					UE_LOG(LogVillagePrompts, Error, TEXT("prompts/guard.json has no job_offer_patterns: made-up jobs are not caught (spec T12)"));
				}
				const TSharedPtr<FJsonObject>* NW = nullptr;
				if (G->TryGetObjectField(TEXT("number_words"), NW))
				{
					for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*NW)->Values)
					{
						NumberWords.Add(P.Key, static_cast<int32>(P.Value->AsNumber()));
					}
				}
				const TArray<TSharedPtr<FJsonValue>>* Pats = nullptr;
				if (G->TryGetArrayField(TEXT("meta_patterns"), Pats))
				{
					for (const TSharedPtr<FJsonValue>& V : *Pats)
					{
						MetaPatterns.Emplace(V->AsString(), ERegexPatternFlags::CaseInsensitive);
					}
				}
				const TArray<TSharedPtr<FJsonValue>>* Lines = nullptr;
				if (G->TryGetArrayField(TEXT("fallback_lines"), Lines))
				{
					for (const TSharedPtr<FJsonValue>& V : *Lines)
					{
						FallbackLines.Add(V->AsString());
					}
				}
			}
			if (MetaPatterns.Num() == 0 || FallbackLines.Num() == 0)
			{
				UE_LOG(LogVillagePrompts, Error, TEXT("prompts/guard.json is missing or incomplete: the out-of-character guard is OFF"));
			}

			const FString DataFile = TEXT("data/appraisal.json");
			if (const TSharedPtr<FJsonObject> DApp = VillageData::Json(DataFile))
			{
				auto ParseOutcome = [](const TSharedPtr<FJsonObject>& O, const VillagePrompts::FAppraisalOutcome& Base)
				{
					VillagePrompts::FAppraisalOutcome R = Base;
					if (!O.IsValid())
					{
						return R;
					}
					O->TryGetStringField(TEXT("sentiment"), R.Sentiment);
					double D = R.TrustDelta;
					if (O->TryGetNumberField(TEXT("trust_delta"), D))
					{
						R.TrustDelta = static_cast<int32>(D);
					}
					O->TryGetBoolField(TEXT("store"), R.bStore);
					double Imp = R.Importance;
					if (O->TryGetNumberField(TEXT("importance"), Imp))
					{
						R.Importance = static_cast<int32>(Imp);
					}
					O->TryGetStringField(TEXT("judgement"), R.Judgement);
					O->TryGetBoolField(TEXT("apology"), R.bApology);
					return R;
				};
				DApp->TryGetStringArrayField(TEXT("acts"), AppraisalActs);
				for (FString& S : AppraisalActs) { S = S.TrimStartAndEnd().ToLower(); }
				DApp->TryGetStringArrayField(TEXT("addressees"), AppraisalAddressees);
				for (FString& S : AppraisalAddressees) { S = S.TrimStartAndEnd().ToLower(); }
				const TSharedPtr<FJsonObject>* DefObj = nullptr;
				if (DApp->TryGetObjectField(TEXT("default"), DefObj))
				{
					AppraisalDefault = ParseOutcome(*DefObj, AppraisalDefault);
				}
				const TSharedPtr<FJsonObject>* TabObj = nullptr;
				if (DApp->TryGetObjectField(TEXT("table"), TabObj))
				{
					for (const TPair<FString, TSharedPtr<FJsonValue>>& ActPair : (*TabObj)->Values)
					{
						const TSharedPtr<FJsonObject> AddrMap = ActPair.Value.IsValid() ? ActPair.Value->AsObject() : nullptr;
						if (!AddrMap.IsValid())
						{
							continue;
						}
						for (const TPair<FString, TSharedPtr<FJsonValue>>& AddrPair : AddrMap->Values)
						{
							const FString K = ActPair.Key.ToLower() + TEXT("|") + AddrPair.Key.ToLower();
							AppraisalTable.Add(K, ParseOutcome(AddrPair.Value.IsValid() ? AddrPair.Value->AsObject() : nullptr, AppraisalDefault));
						}
					}
				}
			}
			if (AppraisalActs.Num() == 0 || AppraisalTable.Num() == 0)
			{
				UE_LOG(LogVillagePrompts, Error, TEXT("data/appraisal.json is missing or incomplete: appraisal outcome table is OFF"));
			}
		}

		static TSharedPtr<FJsonObject> LoadJson(const FString& Dir, const TCHAR* File)
		{
			const TSharedPtr<FJsonObject> O = VillageData::Json(Dir + TEXT("/") + File);
			return O.IsValid() && O->Values.Num() > 0 ? O : TSharedPtr<FJsonObject>();
		}
	};

	/** The prompt files, rebuilt when any of them changes (spec X1). Older builds stay alive: a caller may still hold one. */
	const FPromptData& PromptData()
	{
		static TArray<TUniquePtr<FPromptData>> Builds;
		static uint32 Built = 0;
		const uint32 Now = VillageData::Version(TEXT("prompts/npc_rules.txt")) + VillageData::Version(TEXT("prompts/appraisal.json"))
			+ VillageData::Version(TEXT("data/appraisal.json"))
			+ VillageData::Version(TEXT("prompts/memory_section.json")) + VillageData::Version(TEXT("prompts/guard.json"));
		if (Builds.Num() == 0 || Now != Built)
		{
			Built = Now;
			Builds.Add(MakeUnique<FPromptData>());
		}
		return *Builds.Last();
	}

	FString Fill(FString Template, std::initializer_list<TPair<const TCHAR*, FString>> Values)
	{
		for (const TPair<const TCHAR*, FString>& V : Values)
		{
			Template.ReplaceInline(*FString::Printf(TEXT("{%s}"), V.Key), *V.Value);
		}
		return Template;
	}
}

namespace VillagePrompts
{
	bool Validate()
	{
		const FPromptData& D = PromptData();
		const bool bOk = !D.Rules.IsEmpty() && !D.AppraisalPrompt.IsEmpty() && !D.AppraisalSchema.IsEmpty() && !D.Today.IsEmpty()
			&& !D.MetBefore.IsEmpty() && D.TrustDelta.Num() > 0 && D.Periods.Num() > 0 && D.MetaPatterns.Num() > 0 && D.FallbackLines.Num() > 0
			&& D.AppraisalActs.Num() > 0 && D.AppraisalAddressees.Num() > 0 && D.AppraisalTable.Num() > 0;
		UE_LOG(LogVillagePrompts, Log, TEXT("prompts %s: rules %d chars, appraisal %d chars, %d trust deltas, %d periods, guard %d patterns, sample: %s"),
			bOk ? TEXT("loaded") : TEXT("INCOMPLETE"), D.Rules.Len(), D.AppraisalPrompt.Len(), D.TrustDelta.Num(), D.Periods.Num(),
			D.MetaPatterns.Num(), *Today(3, 9.0f).Replace(TEXT("\n"), TEXT(" ")));
		UE_LOG(LogVillagePrompts, Log, TEXT("guard self-test: leak=%d, clean=%d (expect 1, 0)"),
			LeaksCharacter(TEXT("I am a language model.")) ? 1 : 0, LeaksCharacter(TEXT("Aye, game from the forest, as an old man I know.")) ? 1 : 0);
		return bOk;
	}

	bool LeaksCharacter(const FString& Dialogue)
	{
		for (const FRegexPattern& P : PromptData().MetaPatterns)
		{
			FRegexMatcher M(P, Dialogue);
			if (M.FindNext())
			{
				return true;
			}
		}
		return false;
	}

	FString GuardRetryNote() { return PromptData().GuardRetryNote; }

	static TSet<int32> NumbersIn(const FString& Text)
	{
		// digits (1,000 style allowed) and number words; "one" and "a" are not in the list: too common to be a claim
		TSet<int32> Out;
		const FString L = Text.ToLower();
		int32 i = 0;
		while (i < L.Len())
		{
			if (FChar::IsDigit(L[i]))
			{
				FString Digits;
				while (i < L.Len() && (FChar::IsDigit(L[i]) || (L[i] == TEXT(',') && i + 3 < L.Len() + 1 && i + 1 < L.Len() && FChar::IsDigit(L[i + 1]))))
				{
					if (L[i] != TEXT(','))
					{
						Digits.AppendChar(L[i]);
					}
					++i;
				}
				Out.Add(FCString::Atoi(*Digits.Left(9)));
			}
			else if (FChar::IsAlpha(L[i]))
			{
				FString Word;
				while (i < L.Len() && FChar::IsAlpha(L[i]))
				{
					Word.AppendChar(L[i++]);
				}
				if (const int32* N = PromptData().NumberWords.Find(Word))
				{
					Out.Add(*N);
				}
			}
			else
			{
				++i;
			}
		}
		return Out;
	}

	/** Capitalised words in the middle of a sentence: names of people, places, events (spec V8). */
	static TArray<FString> NamesIn(const FString& Text)
	{
		TArray<FString> Out;
		bool bSentenceStart = true;
		int32 i = 0;
		while (i < Text.Len())
		{
			const TCHAR Ch = Text[i];
			if (FChar::IsAlpha(Ch))
			{
				FString Word;
				while (i < Text.Len() && (FChar::IsAlpha(Text[i]) || Text[i] == TEXT('\'')))
				{
					Word.AppendChar(Text[i++]);
				}
				if (Word.EndsWith(TEXT("'s")))
				{
					Word.LeftChopInline(2); // Garrick's -> Garrick
				}
				Word.RemoveFromEnd(TEXT("'"));
				bool bName = !bSentenceStart && Word.Len() > 1 && FChar::IsUpper(Word[0]) && !Word.StartsWith(TEXT("I'")) && !Word.Contains(TEXT("'"))
					&& !PromptData().NameExempt.Contains(Word);
				for (int32 k = 1; bName && k < Word.Len(); ++k)
				{
					bName = !FChar::IsUpper(Word[k]);
				}
				if (bName)
				{
					Out.AddUnique(Word);
				}
				bSentenceStart = false;
				continue;
			}
			if (Ch == TEXT('.') || Ch == TEXT('!') || Ch == TEXT('?'))
			{
				bSentenceStart = true;
			}
			++i;
		}
		return Out;
	}

	TArray<int32> UngroundedNumbers(const FString& Reply, const FString& Context)
	{
		const TSet<int32> Given = NumbersIn(Context);
		TArray<int32> Out = NumbersIn(Reply).Difference(Given).Array();
		Out.Sort();
		return Out;
	}

	TArray<FString> UngroundedNames(const FString& Reply, const FString& Context)
	{
		const FString Lower = TEXT(" ") + Context.ToLower() + TEXT(" ");
		TArray<FString> Out;
		for (const FString& N : NamesIn(Reply))
		{
			// whole word, any case, anywhere in what the NPC was given
			bool bFound = false;
			int32 From = 0;
			const FString L = N.ToLower();
			while (!bFound)
			{
				const int32 At = Lower.Find(L, ESearchCase::CaseSensitive, ESearchDir::FromStart, From);
				if (At == INDEX_NONE)
				{
					break;
				}
				bFound = !FChar::IsAlpha(Lower[At - 1]) && (At + L.Len() >= Lower.Len() || !FChar::IsAlpha(Lower[At + L.Len()]));
				From = At + 1;
			}
			if (!bFound)
			{
				Out.Add(N);
			}
		}
		return Out;
	}

	TArray<FString> Ungrounded(const FString& Reply, const FString& Context)
	{
		TArray<FString> Out;
		for (const int32 N : UngroundedNumbers(Reply, Context))
		{
			Out.Add(FString::FromInt(N));
		}
		Out.Append(UngroundedNames(Reply, Context));
		return Out;
	}

	FString DropUngrounded(const FString& Reply, const FString& Context)
	{
		FString Out, Sentence;
		auto Flush = [&]()
		{
			if (!Sentence.TrimStartAndEnd().IsEmpty() && Ungrounded(Sentence, Context).Num() == 0)
			{
				Out += (Out.IsEmpty() ? TEXT("") : TEXT(" ")) + Sentence.TrimStartAndEnd();
			}
			Sentence.Reset();
		};
		for (int32 i = 0; i < Reply.Len(); ++i)
		{
			Sentence.AppendChar(Reply[i]);
			if ((Reply[i] == TEXT('.') || Reply[i] == TEXT('!') || Reply[i] == TEXT('?')) && (i + 1 >= Reply.Len() || FChar::IsWhitespace(Reply[i + 1])))
			{
				Flush();
			}
		}
		Flush();
		return Out;
	}

	TArray<FString> Sentences(const FString& Text)
	{
		TArray<FString> Out;
		FString Cur;
		for (int32 i = 0; i < Text.Len(); ++i)
		{
			Cur.AppendChar(Text[i]);
			if ((Text[i] == TEXT('.') || Text[i] == TEXT('!') || Text[i] == TEXT('?')) && (i + 1 >= Text.Len() || FChar::IsWhitespace(Text[i + 1])))
			{
				Out.Add(Cur.TrimStartAndEnd());
				Cur.Reset();
			}
		}
		if (!Cur.TrimStartAndEnd().IsEmpty())
		{
			Out.Add(Cur.TrimStartAndEnd());
		}
		return Out;
	}

	TArray<int32> PriceClaims(const FString& Sentence)
	{
		TArray<FString> Toks;
		FString Cur;
		for (const TCHAR Ch : Sentence.ToLower())
		{
			if (FChar::IsAlnum(Ch))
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
		TArray<int32> Out;
		for (int32 i = 0; i + 1 < Toks.Num(); ++i)
		{
			if (!PromptData().CurrencyWords.Contains(Toks[i + 1]))
			{
				continue;
			}
			const FString& T = Toks[i];
			if (T.IsNumeric())
			{
				Out.Add(FCString::Atoi(*T));
			}
			else if (const int32* N = PromptData().NumberWords.Find(T))
			{
				Out.Add(*N);
			}
			else if (T == TEXT("one")) // not "a"/"an": "not a penny less" is no price
			{
				Out.Add(1);
			}
		}
		return Out;
	}

	bool JobOffer(const FString& Sentence)
	{
		const FPromptData& D = PromptData();
		if (!D.JobOfferPattern.IsValid())
		{
			return false;
		}
		FRegexMatcher M(*D.JobOfferPattern, Sentence);
		while (M.FindNext())
		{
			// the clause the match is in: a negation earlier in it ("I've no job for ye") makes it a refusal, not an offer
			FString Before = Sentence.Left(M.GetMatchBeginning());
			FRegexMatcher C(*D.ClauseBreakPattern, Before);
			int32 Cut = 0;
			while (C.FindNext())
			{
				Cut = C.GetMatchEnding();
			}
			FRegexMatcher N(*D.NegationPattern, Before.Mid(Cut));
			if (!N.FindNext())
			{
				return true;
			}
		}
		return false;
	}

	FString UnsureLine(int32 Seed)
	{
		const TArray<FString>& L = PromptData().UnsureLines;
		return L.Num() > 0 ? L[FMath::Abs(Seed) % L.Num()] : FallbackLine(Seed);
	}

	FString UngroundedNote(const TArray<FString>& Made)
	{
		return PromptData().UngroundedNote.Replace(TEXT("{numbers}"), *FString::Join(Made, TEXT(", ")));
	}

	FString FallbackLine(int32 Seed)
	{
		const TArray<FString>& L = PromptData().FallbackLines;
		return L.Num() > 0 ? L[FMath::Abs(Seed) % L.Num()] : FString(TEXT("..."));
	}

	FString Rules(const FString& NpcName) { return Fill(PromptData().Rules, {{TEXT("name"), NpcName}}); }
	// the menu of what the player may ask (spec A7), with the villager's name already in it
	FString AppraisalPrompt(const FString& NpcName, const TSet<FString>& Excluded)
	{
		return Fill(PromptData().AppraisalPrompt, {{TEXT("requests"), VillageCapabilities::Menu(NpcName, Excluded)}, {TEXT("name"), NpcName}});
	}
	FString AppraisalSchema(const TSet<FString>& Excluded)
	{
		const TSharedPtr<FJsonObject> Src = PromptData().AppraisalSchemaObj;
		const TSharedPtr<FJsonObject>* Props = nullptr;
		if (!Src.IsValid() || !Src->TryGetObjectField(TEXT("properties"), Props) || !(*Props)->HasField(TEXT("request")))
		{
			return PromptData().AppraisalSchema;
		}
		// a copy with the request field limited to none + the enabled capabilities (read now: data/capabilities.json may change)
		FString Text;
		FJsonSerializer::Serialize(Src.ToSharedRef(), TJsonWriterFactory<>::Create(&Text));
		TSharedPtr<FJsonObject> S;
		FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), S);
		TArray<TSharedPtr<FJsonValue>> Enum = {MakeShared<FJsonValueString>(TEXT("none"))};
		for (const FString& Id : VillageCapabilities::Enabled())
		{
			if (!Excluded.Contains(Id)) { Enum.Add(MakeShared<FJsonValueString>(Id)); }
		}
		const TSharedPtr<FJsonObject> Req = MakeShared<FJsonObject>();
		Req->SetStringField(TEXT("type"), TEXT("string"));
		Req->SetArrayField(TEXT("enum"), Enum);
		S->GetObjectField(TEXT("properties"))->SetObjectField(TEXT("request"), Req);
		FString Out;
		FJsonSerializer::Serialize(S.ToSharedRef(), TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Out));
		return Out;
	}

	int32 SentimentDelta(const FString& Sentiment)
	{
		const int32* D = PromptData().TrustDelta.Find(Sentiment);
		return D ? *D : 0;
	}

	int32 WordTrustDailyCap() { return PromptData().WordTrustDailyCap; }

	int32 ApologyBonus(const FString& PlayerLine, int32 CurrentTrust, bool& bOutApologised)
	{
		bOutApologised = false;
		if (CurrentTrust < 0 && PromptData().ApologyPattern.IsValid())
		{
			FRegexMatcher M(*PromptData().ApologyPattern, PlayerLine);
			if (M.FindNext())
			{
				bOutApologised = true;
				return FMath::Min(PromptData().ApologyBonus, -CurrentTrust); // repairs a grudge, never creates goodwill
			}
		}
		return 0;
	}

	FString JustNow(const FString& Sentiment, bool bApologised)
	{
		const FString* S = PromptData().JustNow.Find(Sentiment);
		return (S ? *S : FString()) + (bApologised ? PromptData().ApologyJustNow : FString());
	}

	FString PeriodName(float Hour)
	{
		FString Name = PromptData().Periods.Num() > 0 ? PromptData().Periods.Last().Value : FString(); // before the first entry = wraps from the last
		for (const TPair<int32, FString>& P : PromptData().Periods)
		{
			if (Hour >= P.Key)
			{
				Name = P.Value;
			}
		}
		return Name;
	}

	FString Today(int32 Day, float Hour)
	{
		return Fill(PromptData().Today, {{TEXT("day"), FString::FromInt(Day)}, {TEXT("period"), PeriodName(Hour)}});
	}

	FString NeverMet() { return PromptData().NeverMet; }

	FString Neighbours(const FString& Names) { return Names.IsEmpty() ? FString() : Fill(PromptData().NeighboursLine, {{TEXT("names"), Names}}); }

	FPersonRole PersonRole(const FString& EntityId, const FString& DisplayName)
	{
		FPersonRole P;
		P.Name = DisplayName;
		const TSharedPtr<FJsonObject> Root = VillageData::Json(TEXT("data/life.json"));
		const TSharedPtr<FJsonObject>* Vs = nullptr;
		const TSharedPtr<FJsonObject>* V = nullptr;
		if (Root.IsValid() && Root->TryGetObjectField(TEXT("villagers"), Vs) && (*Vs)->TryGetObjectField(EntityId, V))
		{
			(*V)->TryGetStringField(TEXT("role"), P.Role);
			(*V)->TryGetStringArrayField(TEXT("role_words"), P.RoleWords);
		}
		return P;
	}

	FString PersonLabel(const FString& Name, const FString& Role) { return Role.IsEmpty() ? Name : FString::Printf(TEXT("%s (%s)"), *Name, *Role); }

	namespace
	{
		/** tools/village_prompts.py _alt: an alternation, longest first; a space matches any run of white space. */
		FString RoleAlt(TArray<FString> Words)
		{
			TArray<FString> Unique;
			for (const FString& W : Words)
			{
				Unique.AddUnique(W);
			}
			Unique.StableSort([](const FString& A, const FString& B) { return A.Len() > B.Len(); });
			TArray<FString> Out;
			for (const FString& W : Unique)
			{
				FString E;
				for (const TCHAR C : W)
				{
					if (C == TEXT(' '))
					{
						E += TEXT("\\s+");
					}
					else if (FCString::Strchr(TEXT(".^$*+?()[]{}|\\"), C))
					{
						E.AppendChar(TEXT('\\'));
						E.AppendChar(C);
					}
					else
					{
						E.AppendChar(C);
					}
				}
				Out.Add(E);
			}
			return FString::Join(Out, TEXT("|"));
		}
	}

	TArray<FString> WrongPlaces(const FString& Text, const TSet<FString>& Here, const TArray<TPair<FString, FString>>& Forms)
	{
		TArray<FString> Out;
		TArray<FString> Leads;
		VillageData::Json(TEXT("prompts/guard.json"))->TryGetStringArrayField(TEXT("place_claims"), Leads);
		TMap<FString, FString> PlaceOf; // the first place to use a name wins (file order)
		TArray<FString> Keys;
		for (const TPair<FString, FString>& F : Forms)
		{
			if (!PlaceOf.Contains(F.Key))
			{
				PlaceOf.Add(F.Key, F.Value);
				Keys.Add(F.Key);
			}
		}
		if (Keys.Num() == 0)
		{
			return Out;
		}
		const FString T = Text.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
		const FString Name = TEXT("(") + RoleAlt(Keys) + TEXT(")(?![\\w'])");
		for (const FString& Lead : Leads)
		{
			FRegexMatcher M(FRegexPattern(Lead + TEXT("(?:the\\s+)?") + Name), T);
			while (M.FindNext())
			{
				TArray<FString> W;
				M.GetCaptureGroup(1).ParseIntoArrayWS(W);
				const FString* Place = PlaceOf.Find(FString::Join(W, TEXT(" ")));
				if (Place && !Here.Contains(*Place) && !Out.Contains(*Place))
				{
					Out.Add(*Place);
				}
			}
		}
		return Out;
	}

	TArray<FString> RoleMismatches(const FString& Text, const TArray<FPersonRole>& People, const FString& Speaker)
	{
		const FString File = TEXT("prompts/guard.json");
		const TSharedPtr<FJsonObject> G = VillageData::Json(File);
		TArray<FString> Roles, Articles, Mods;
		G->TryGetStringArrayField(TEXT("role_words"), Roles);
		G->TryGetStringArrayField(TEXT("role_articles"), Articles);
		G->TryGetStringArrayField(TEXT("role_modifiers"), Mods);
		TMap<FString, FString> Forms; // how a person may be named (lower case) -> display name
		TMap<FString, TArray<FString>> Own;
		TMap<FString, FString> RoleOf;
		for (const FPersonRole& P : People)
		{
			Roles.Append(P.RoleWords);
			Forms.Add(P.Name.ToLower(), P.Name);
			TArray<FString> Parts;
			P.Name.ParseIntoArrayWS(Parts);
			for (const FString& Part : Parts)
			{
				if (!PromptData().NameExempt.Contains(Part))
				{
					Forms.Add(Part.ToLower(), P.Name);
				}
			}
			Own.Add(P.Name, P.RoleWords);
			RoleOf.Add(P.Name, P.Role);
		}
		TArray<FString> Out;
		if (Forms.Num() == 0)
		{
			return Out;
		}
		TArray<FString> FormKeys;
		Forms.GetKeys(FormKeys);
		const FString T = Text.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
		const FString Name = TEXT("(") + RoleAlt(FormKeys) + TEXT(")"), Role = TEXT("(") + RoleAlt(Roles) + TEXT(")");
		const FString Art = TEXT("(?:(?:") + RoleAlt(Articles) + TEXT(")\\s+)?");
		const FString Mod = TEXT("(?:(?:") + RoleAlt(Mods) + TEXT(")\\s+){0,2}");
		const FString End = TEXT("(?![\\w'])(?!\\s+(?:") + RoleAlt(FormKeys) + TEXT(")\\b)");
		struct FPat { FString P; int32 GName, GRole; };
		const TArray<FPat> Pats = {
			{TEXT("\\b") + Name + TEXT("\\s*,\\s*") + Art + Mod + Role + End, 1, 2},
			{TEXT("\\b") + Name + TEXT("(?:\\s+(?:is|was|remains)\\s+|'s\\s+(?=(?:") + RoleAlt(Articles) + TEXT(")\\s))") + Art + Mod + Role + End, 1, 2},
			{TEXT("\\b") + Name + TEXT("\\s+the\\s+") + Mod + Role + End, 1, 2},
			{TEXT("\\b(?:") + RoleAlt(Articles) + TEXT(")\\s+") + Mod + Role + TEXT("\\s*,?\\s+") + Name + TEXT("\\b"), 2, 1}};
		TArray<TPair<FString, FString>> Found;
		auto Norm = [](const FString& S) { TArray<FString> W; S.ParseIntoArrayWS(W); return FString::Join(W, TEXT(" ")); };
		for (const FPat& P : Pats)
		{
			FRegexMatcher M(FRegexPattern(P.P), T);
			while (M.FindNext())
			{
				const FString Who = Forms.FindRef(M.GetCaptureGroup(P.GName));
				const FString R = Norm(M.GetCaptureGroup(P.GRole));
				const TArray<FString>* Mine = Own.Find(Who);
				if (!(Mine && Mine->Contains(R)) && !Found.Contains(TPair<FString, FString>(Who, R)))
				{
					Found.Add(TPair<FString, FString>(Who, R));
				}
			}
		}
		if (const TArray<FString>* Mine = Own.Find(Speaker))
		{
			FRegexMatcher M(FRegexPattern(TEXT("\\bi(?:'m|\\s+am|\\s+was)\\s+") + Art + Mod + Role + End), T);
			while (M.FindNext())
			{
				const FString R = Norm(M.GetCaptureGroup(1));
				if (!Mine->Contains(R) && !Found.Contains(TPair<FString, FString>(Speaker, R)))
				{
					Found.Add(TPair<FString, FString>(Speaker, R));
				}
			}
		}
		for (const TPair<FString, FString>& F : Found)
		{
			const FString* Real = RoleOf.Find(F.Key);
			Out.Add(FString::Printf(TEXT("%s as the %s (%s is %s)"), *F.Key, *F.Value, *F.Key, Real ? **Real : TEXT("someone else")));
		}
		return Out;
	}

	FString When(int32 FactDay, int32 Day, bool bThisConversation)
	{
		const auto& D = PromptData();
		if (bThisConversation)
		{
			return D.WhenJustNow;
		}
		const int32 Ago = FMath::Max(0, Day - FactDay);
		if (Ago == 0)
		{
			return D.WhenToday;
		}
		if (Ago == 1)
		{
			return D.WhenYesterday;
		}
		return Fill(D.WhenDaysAgo, {{TEXT("n"), FString::FromInt(Ago)}});
	}

	FString MetBefore(const FString& LastWhen, int32 Trust, const FString& Disposition)
	{
		return Fill(PromptData().MetBefore, {{TEXT("last_when"), LastWhen}, {TEXT("trust"), FString::FromInt(Trust)}, {TEXT("disposition"), Disposition}});
	}

	FString RememberHeader() { return PromptData().RememberHeader; }

	TPair<FString, FString> HeardParts(const FString& Fact)
	{
		FString Template;
		VillageData::Json(TEXT("data/gossip.json"))->TryGetStringField(TEXT("heard_template"), Template);
		FString Pre, Rest, Mid, Ignore;
		if (Template.Split(TEXT("{speaker}"), &Pre, &Rest) && Rest.Split(TEXT("{fact}"), &Mid, &Ignore) && Fact.StartsWith(Pre, ESearchCase::CaseSensitive))
		{
			FString Teller, Body;
			if (Fact.Mid(Pre.Len()).Split(Mid, &Teller, &Body, ESearchCase::CaseSensitive))
			{
				return TPair<FString, FString>(Teller, Body);
			}
		}
		return TPair<FString, FString>(FString(), Fact);
	}

	namespace
	{
		TSet<FString> KeyWords(const FString& Text, const TArray<FString>& Stop)
		{
			// tools/village_prompts.py _key_words: [a-z']+ of 4 letters or more, not in told_stop
			TSet<FString> Out;
			const FString T = Text.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
			FString W;
			auto Flush = [&]() { if (W.Len() >= 4 && !Stop.Contains(W)) { Out.Add(W); } W.Reset(); };
			for (const TCHAR C : T)
			{
				if ((C >= TEXT('a') && C <= TEXT('z')) || C == TEXT('\''))
				{
					W.AppendChar(C);
				}
				else
				{
					Flush();
				}
			}
			Flush();
			return Out;
		}
	}

	TArray<FString> PlayerMentions(const FString& Text)
	{
		const FString File = TEXT("prompts/guard.json");
		const TSharedPtr<FJsonObject> G = VillageData::Json(File);
		TArray<FString> Out, Words;
		if (!G.IsValid() || !G->TryGetStringArrayField(TEXT("player_words"), Words))
		{
			return Out;
		}
		const FString T = Text.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
		for (const FString& W : Words)
		{
			FRegexMatcher M(FRegexPattern(W), T);
			if (M.FindNext())
			{
				Out.Add(VillageData::Str(G, TEXT("player_note"), File));
				break;
			}
		}
		return Out;
	}

	TArray<FString> WhereMismatches(const FString& Text, const FString& Known)
	{
		const FString File = TEXT("prompts/guard.json");
		const TSharedPtr<FJsonObject> G = VillageData::Json(File);
		TArray<FString> Out, Words;
		if (!G.IsValid() || !G->TryGetStringArrayField(TEXT("where_words"), Words))
		{
			return Out;
		}
		const FString T = Text.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
		const FString K = Known.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
		const FString NoteT = VillageData::Str(G, TEXT("where_note"), File);
		for (const FString& W : Words)
		{
			FRegexMatcher M(FRegexPattern(W), T);
			while (M.FindNext())
			{
				const FString Word = M.GetCaptureGroup(0);
				if (!K.Contains(Word))
				{
					Out.AddUnique(NoteT.Replace(TEXT("{word}"), *Word));
				}
			}
		}
		return Out;
	}

	FString RescueNote()
	{
		return VillageData::Str(VillageData::Json(TEXT("prompts/guard.json")), TEXT("rescue_note"), TEXT("prompts/guard.json"));
	}

	TArray<FString> ToldByMismatches(const FString& Text, const TArray<FString>& Facts)
	{
		TArray<FString> Out;
		const TSharedPtr<FJsonObject> G = VillageData::Json(TEXT("prompts/guard.json"));
		TArray<FString> Claims, Stop;
		G->TryGetStringArrayField(TEXT("told_claims"), Claims);
		G->TryGetStringArrayField(TEXT("told_stop"), Stop);
		const int32 MinShared = static_cast<int32>(G->GetNumberField(TEXT("told_min_shared")));
		// sentences: split after . ! ? followed by whitespace (re.split(r"(?<=[.!?])\s+", text))
		TArray<FString> Sentences;
		FString Cur;
		for (int32 i = 0; i < Text.Len(); ++i)
		{
			Cur.AppendChar(Text[i]);
			if ((Text[i] == TEXT('.') || Text[i] == TEXT('!') || Text[i] == TEXT('?')) && i + 1 < Text.Len() && FChar::IsWhitespace(Text[i + 1]))
			{
				Sentences.Add(Cur);
				Cur.Reset();
				while (i + 1 < Text.Len() && FChar::IsWhitespace(Text[i + 1]))
				{
					++i;
				}
			}
		}
		Sentences.Add(Cur);
		for (const FString& Sentence : Sentences)
		{
			const FString S = Sentence.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
			bool bClaim = false;
			for (const FString& C : Claims)
			{
				FRegexMatcher M(FRegexPattern(C), S);
				bClaim = bClaim || M.FindNext();
			}
			if (!bClaim)
			{
				continue;
			}
			const TSet<FString> Words = KeyWords(S, Stop);
			FString BestTeller;
			int32 BestN = 0;
			bool bAny = false;
			for (const FString& F : Facts)
			{
				const TPair<FString, FString> P = HeardParts(F);
				const int32 N = Words.Intersect(KeyWords(P.Value, Stop)).Num();
				if (N > BestN)
				{
					BestN = N;
					BestTeller = P.Key;
					bAny = true;
				}
			}
			if (bAny && !BestTeller.IsEmpty() && BestN >= MinShared)
			{
				const FString Note = FString::Printf(TEXT("the player telling you that (%s told you)"), *BestTeller);
				Out.AddUnique(Note);
			}
		}
		return Out;
	}

	FString FactLine(const FString& When, const FString& Fact)
	{
		const TPair<FString, FString> Heard = HeardParts(Fact);
		if (!Heard.Key.IsEmpty())
		{
			FString Line;
			VillageData::Json(TEXT("prompts/memory_section.json"))->TryGetStringField(TEXT("heard_line"), Line);
			return Fill(Line, {{TEXT("when"), When}, {TEXT("teller"), Heard.Key}, {TEXT("fact"), Heard.Value}});
		}
		return Fill(PromptData().FactLine, {{TEXT("when"), When}, {TEXT("fact"), Fact}});
	}

	void JudgeCounts(const FString& Act, FString& InOutSentiment, FString& InOutJudgement)
	{
		const FString File = TEXT("prompts/appraisal.json");
		const TSharedPtr<FJsonObject> C = VillageData::Obj(VillageData::Json(File), TEXT("consistency"), File);
		TArray<FString> Hostile, Benign;
		C->TryGetStringArrayField(TEXT("hostile"), Hostile);
		C->TryGetStringArrayField(TEXT("benign_acts"), Benign);
		const bool bHostile = Hostile.Contains(InOutSentiment);
		if (bHostile && InOutJudgement == TEXT("praises"))
		{
			InOutJudgement = TEXT("neither"); // sarcasm: hostile, and its praise is not counted
			return;
		}
		if (Benign.Contains(Act) && (InOutSentiment == TEXT("rude") || (bHostile && InOutJudgement == TEXT("neither"))))
		{
			InOutSentiment = VillageData::Str(C, TEXT("neutral"), File, TEXT("neutral")); // rudeness lies in insulting, accusing, threatening, mocking
			InOutJudgement = TEXT("neither");
		}
	}

	bool HasApologyWords(const FString& PlayerLine)
	{
		const FPromptData& D = PromptData();
		if (!D.ApologyPattern.IsValid())
		{
			return false;
		}
		FRegexMatcher M(*D.ApologyPattern, PlayerLine);
		return M.FindNext();
	}

	int32 ApologyAmount()
	{
		return PromptData().ApologyBonus;
	}

	FAppraisalOutcome ResolveAppraisal(const FString& NpcName, const FString& PlayerLine,
		const FString& RawAct, const FString& RawAddressee, const FString& RawTellsField, const FString& RawTellsValue)
	{
		const FPromptData& D = PromptData();
		const FString Trimmed = PlayerLine.TrimStartAndEnd();
		const bool bQuestionMark = Trimmed.EndsWith(TEXT("?"));
		const FString LowerLine = Trimmed.ToLower();

		FString Act = RawAct.TrimStartAndEnd().ToLower();
		if (!D.AppraisalActs.Contains(Act))
		{
			Act = bQuestionMark ? TEXT("question") : TEXT("smalltalk");
		}
		FString Addressee = RawAddressee.TrimStartAndEnd().ToLower();
		if (!D.AppraisalAddressees.Contains(Addressee))
		{
			Addressee = TEXT("self");
		}
		// Unsure or self-contradicting readings become question or smalltalk (CONVERSATION.md §7).
		if (bQuestionMark && (Act == TEXT("smalltalk") || Act == TEXT("answer")))
		{
			Act = TEXT("question");
		}
		else if (bQuestionMark && Act == TEXT("apology")
			&& !LowerLine.Contains(TEXT("sorry")) && !LowerLine.Contains(TEXT("forgive")) && !LowerLine.Contains(TEXT("pardon")))
		{
			Act = TEXT("question");
		}

		const FString Key = Act + TEXT("|") + Addressee;
		const FString SelfKey = Act + TEXT("|self");
		FAppraisalOutcome Out = D.AppraisalDefault;
		if (const FAppraisalOutcome* Found = D.AppraisalTable.Find(Key))
		{
			Out = *Found;
		}
		else if (const FAppraisalOutcome* SelfFound = D.AppraisalTable.Find(SelfKey))
		{
			Out = *SelfFound;
		}
		Out.Act = Act;
		Out.Addressee = Addressee;

		const FString TF = RawTellsField.TrimStartAndEnd().ToLower();
		const FString TV = RawTellsValue.TrimStartAndEnd();
		const FString TVLower = TV.ToLower();
		const bool bBadVal = TV.IsEmpty() || TV.Contains(TEXT("?")) || TVLower == TEXT("none") || TVLower == TEXT("unknown")
			|| TVLower == TEXT("nothing") || TVLower == TEXT("traveller") || TVLower == TEXT("traveler")
			|| (!NpcName.IsEmpty() && TVLower == NpcName.TrimStartAndEnd().ToLower());
		auto ContentWords = [](const FString& Text)
		{
			TArray<FString> Words;
			FString Word;
			auto Finish = [&]()
			{
				if (!Word.IsEmpty() && Word != TEXT("a") && Word != TEXT("an") && Word != TEXT("the")
					&& Word != TEXT("of") && Word != TEXT("from")) { Words.Add(Word); }
				Word.Reset();
			};
			for (TCHAR Ch : Text.ToLower())
			{
				if (FChar::IsAlnum(Ch)) { Word.AppendChar(Ch); }
				else { Finish(); }
			}
			Finish();
			return Words;
		};
		const TArray<FString> LineWords = ContentWords(PlayerLine);
		const TArray<FString> ValueWords = ContentWords(TV);
		bool bGrounded = !ValueWords.IsEmpty();
		for (const FString& Word : ValueWords) { if (!LineWords.Contains(Word)) { bGrounded = false; break; } }
		if ((TF == TEXT("name") || TF == TEXT("origin") || TF == TEXT("purpose")) && !bBadVal
			&& Act != TEXT("question") && Act != TEXT("request") && bGrounded)
		{
			Out.TellsField = TF;
			Out.TellsValue = TV;
		}
		else
		{
			Out.TellsField = TEXT("none");
			Out.TellsValue.Reset();
		}
		return Out;
	}

	TArray<FString> FirstMeetingMismatches(const FString& Text)
	{
		TArray<FString> Out;
		static const FString Pat = TEXT("\\b(again|back to|come back|came back|welcome back|good to see you|nice to see you|met (you )?(earlier|before|yesterday)|remember you|last time|as before)\\b");
		FRegexMatcher M(FRegexPattern(Pat, ERegexPatternFlags::CaseInsensitive), Text);
		while (M.FindNext())
		{
			const FString Word = M.GetCaptureGroup(0);
			Out.AddUnique(FString::Printf(TEXT("acting as if you have met them before ('%s') when this is your first conversation with them"), *Word));
		}
		return Out;
	}

	FString ScrubFirstMeeting(const FString& Text)
	{
		FString Out = Text;
		Out.ReplaceInline(TEXT("Good to see you again"), TEXT("Good to meet you"), ESearchCase::IgnoreCase);
		Out.ReplaceInline(TEXT("Nice to see you again"), TEXT("Nice to meet you"), ESearchCase::IgnoreCase);
		Out.ReplaceInline(TEXT("Good to see you"), TEXT("Good to meet you"), ESearchCase::IgnoreCase);
		Out.ReplaceInline(TEXT("Nice to see you"), TEXT("Nice to meet you"), ESearchCase::IgnoreCase);
		Out.ReplaceInline(TEXT("Welcome back"), TEXT("Welcome"), ESearchCase::IgnoreCase);
		Out.ReplaceInline(TEXT(" back to "), TEXT(" to "), ESearchCase::IgnoreCase);
		Out.ReplaceInline(TEXT(" again,"), TEXT(","), ESearchCase::IgnoreCase);
		Out.ReplaceInline(TEXT(" again."), TEXT("."), ESearchCase::IgnoreCase);
		Out.ReplaceInline(TEXT(" again!"), TEXT("!"), ESearchCase::IgnoreCase);
		Out.ReplaceInline(TEXT(" again?"), TEXT("?"), ESearchCase::IgnoreCase);
		Out.ReplaceInline(TEXT(" again "), TEXT(" "), ESearchCase::IgnoreCase);
		return Out;
	}

	namespace
	{
		FString EnsureEndPunctuation(const FString& Text)
		{
			const FString S = Text.TrimStartAndEnd();
			if (S.IsEmpty())
			{
				return S;
			}
			const TCHAR Last = S[S.Len() - 1];
			return (Last == TEXT('.') || Last == TEXT('!') || Last == TEXT('?')) ? S : (S + TEXT("."));
		}

		TArray<FString> NormalizedAlphaWords(const FString& Text)
		{
			TArray<FString> Words;
			const FString L = Text.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
			FString Cur;
			for (const TCHAR C : L)
			{
				if ((C >= TEXT('a') && C <= TEXT('z')) || C == TEXT('\''))
				{
					Cur.AppendChar(C);
				}
				else if (!Cur.IsEmpty())
				{
					Words.Add(MoveTemp(Cur));
					Cur.Reset();
				}
			}
			if (!Cur.IsEmpty())
			{
				Words.Add(MoveTemp(Cur));
			}
			return Words;
		}

		FString NormalizedFirstSentence(const FString& Text)
		{
			const TArray<FString> Sents = Sentences(Text.TrimStartAndEnd());
			const FString First = Sents.Num() > 0 ? Sents[0] : Text.TrimStartAndEnd();
			TArray<FString> WS;
			First.ParseIntoArrayWS(WS);
			return FString::Join(WS, TEXT(" ")).ToLower().Replace(TEXT("\u2019"), TEXT("'"));
		}
	}

	FString VoiceBlock(const FString& EntityId, bool bFirstConversation, bool bWantsQuestion, const TSet<FString>& KnownAcqFields,
		TArray<int32>& InOutSampleIndices, int32& InOutPartingIndex, FString& InOutCuriousKey)
	{
		const TSharedPtr<FJsonObject> Root = VillageData::Json(TEXT("data/voices.json"));
		const TSharedPtr<FJsonObject>* V = nullptr;
		if (!Root.IsValid() || !Root->TryGetObjectField(EntityId, V) || !V->IsValid())
		{
			return FString();
		}
		TArray<FString> Out;

		TArray<FString> Samples;
		(*V)->TryGetStringArrayField(TEXT("samples"), Samples);
		if (Samples.Num() > 0)
		{
			if (InOutSampleIndices.Num() == 0)
			{
				TArray<int32> Order;
				Order.Reserve(Samples.Num());
				for (int32 i = 0; i < Samples.Num(); ++i)
				{
					Order.Add(i);
				}
				for (int32 i = 0; i < Order.Num() - 1; ++i)
				{
					const int32 j = FMath::RandRange(i, Order.Num() - 1);
					Order.Swap(i, j);
				}
				const int32 Take = FMath::Min(3, Order.Num());
				for (int32 i = 0; i < Take; ++i)
				{
					InOutSampleIndices.Add(Order[i]);
				}
			}
			FString Intro;
			Root->TryGetStringField(TEXT("voice_intro"), Intro);
			if (!Intro.IsEmpty())
			{
				Out.Add(Intro);
			}
			for (const int32 Idx : InOutSampleIndices)
			{
				if (Samples.IsValidIndex(Idx))
				{
					Out.Add(TEXT("- ") + Samples[Idx]);
				}
			}
		}

		FString Greeting, Parting, Strange;
		if ((*V)->TryGetStringField(TEXT("greeting"), Greeting) && !Greeting.TrimStartAndEnd().IsEmpty())
		{
			Out.Add(TEXT("Greeting manner: ") + EnsureEndPunctuation(Greeting));
		}
		if ((*V)->TryGetStringField(TEXT("parting"), Parting) && !Parting.TrimStartAndEnd().IsEmpty())
		{
			Out.Add(TEXT("Parting manner: ") + EnsureEndPunctuation(Parting));
		}
		TArray<FString> PartingSamples;
		(*V)->TryGetStringArrayField(TEXT("parting_samples"), PartingSamples);
		if (PartingSamples.Num() > 0)
		{
			if (!PartingSamples.IsValidIndex(InOutPartingIndex))
			{
				InOutPartingIndex = FMath::RandRange(0, PartingSamples.Num() - 1);
			}
			Out.Add(TEXT("Parting example (never repeat word for word): ") + PartingSamples[InOutPartingIndex]);
		}
		if ((*V)->TryGetStringField(TEXT("strange_talk"), Strange) && !Strange.TrimStartAndEnd().IsEmpty())
		{
			Out.Add(EnsureEndPunctuation(Strange));
		}

		if (bFirstConversation && bWantsQuestion)
		{
			const TSharedPtr<FJsonObject>* Curious = nullptr;
			if ((*V)->TryGetObjectField(TEXT("curious_about"), Curious) && Curious->IsValid())
			{
				TArray<FString> Candidates;
				for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : (*Curious)->Values)
				{
					if (!KnownAcqFields.Contains(Pair.Key))
					{
						Candidates.Add(Pair.Key);
					}
				}
				if (Candidates.Num() == 0)
				{
					InOutCuriousKey.Reset();
				}
				else
				{
					if (InOutCuriousKey.IsEmpty() || !Candidates.Contains(InOutCuriousKey))
					{
						InOutCuriousKey = Candidates[FMath::RandRange(0, Candidates.Num() - 1)];
					}
					FString Topic;
					if ((*Curious)->TryGetStringField(InOutCuriousKey, Topic) && !Topic.TrimStartAndEnd().IsEmpty())
					{
						Out.Add(TEXT("You would like to know: ") + EnsureEndPunctuation(Topic));
					}
				}
			}
		}

		return FString::Join(Out, TEXT("\n"));
	}

	FString UnsureLineFor(const FString& EntityId, int32 Seed)
	{
		const TSharedPtr<FJsonObject> Root = VillageData::Json(TEXT("data/voices.json"));
		const TSharedPtr<FJsonObject>* V = nullptr;
		TArray<FString> Lines;
		if (Root.IsValid() && Root->TryGetObjectField(EntityId, V) && V->IsValid() && (*V)->TryGetStringArrayField(TEXT("unsure"), Lines) && Lines.Num() > 0)
		{
			return Lines[FMath::Abs(Seed) % Lines.Num()];
		}
		return UnsureLine(Seed);
	}

	FString RepeatMismatch(const FString& Reply, const TArray<FString>& Recent)
	{
		if (Reply.TrimStartAndEnd().IsEmpty() || Recent.Num() == 0)
		{
			return FString();
		}
		const FString CurFirst = NormalizedFirstSentence(Reply);
		const TArray<FString> Words = NormalizedAlphaWords(Reply);
		TArray<FString> CurGrams;
		for (int32 i = 0; i + 3 < Words.Num(); ++i)
		{
			CurGrams.Add(Words[i] + TEXT(" ") + Words[i + 1] + TEXT(" ") + Words[i + 2] + TEXT(" ") + Words[i + 3]);
		}
		for (const FString& Prev : Recent)
		{
			if (!CurFirst.IsEmpty() && CurFirst == NormalizedFirstSentence(Prev))
			{
				return CurFirst;
			}
			if (CurGrams.Num() > 0)
			{
				const TArray<FString> PrevWords = NormalizedAlphaWords(Prev);
				TSet<FString> PrevGrams;
				for (int32 i = 0; i + 3 < PrevWords.Num(); ++i)
				{
					PrevGrams.Add(PrevWords[i] + TEXT(" ") + PrevWords[i + 1] + TEXT(" ") + PrevWords[i + 2] + TEXT(" ") + PrevWords[i + 3]);
				}
				for (const FString& G : CurGrams)
				{
					if (PrevGrams.Contains(G))
					{
						return G;
					}
				}
			}
		}
		return FString();
	}

	FString RepeatNote(const FString& Phrase)
	{
		FString T;
		const TSharedPtr<FJsonObject> G = VillageData::Json(TEXT("prompts/guard.json"));
		if (G.IsValid())
		{
			G->TryGetStringField(TEXT("repeat_note"), T);
		}
		if (T.IsEmpty())
		{
			T = TEXT("Your previous reply repeated phrasing you used recently ({phrase}). Say something fresh in different words.");
		}
		return T.Replace(TEXT("{phrase}"), *Phrase);
	}
}
