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
		TSharedPtr<FRegexPattern> PlayerAttributionPattern;
		FString VillageName;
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
				FString PlayerAttr;
				if (!G->TryGetStringField(TEXT("player_attribution"), PlayerAttr) || PlayerAttr.IsEmpty())
				{
					PlayerAttr = TEXT("\\b(?:you(?:\\s+(?:just|once|earlier|yourself|really|actually|even))?\\s+(?:said|asked|called|wrote|spoke|mentioned|claimed|told|mean|meant)|you(?:'re|\\s+are)\\s+(?:calling|saying|asking|talking\\s+about)|(?:what|why)\\s+(?:do|did)\\s+you\\s+mean\\s+by|what\\s+you\\s+call(?:ed)?|your\\s+(?:own\\s+)?words?)\\b");
				}
				PlayerAttributionPattern = MakeShared<FRegexPattern>(PlayerAttr, ERegexPatternFlags::CaseInsensitive);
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

			FRegexMatcher VM(FRegexPattern(TEXT("in\\s+([A-Za-z][A-Za-z'\\-]+)\\."), ERegexPatternFlags::CaseInsensitive), NeighboursLine);
			if (VM.FindNext())
			{
				VillageName = VM.GetCaptureGroup(1);
			}
			else if (const TSharedPtr<FJsonObject> BriefJson = LoadJson(Dir, TEXT("brief.json")))
			{
				FString NobodyElse;
				if (BriefJson->TryGetStringField(TEXT("nobody_else"), NobodyElse))
				{
					FRegexMatcher BM(FRegexPattern(TEXT("in\\s+([A-Za-z][A-Za-z'\\-]+)\\."), ERegexPatternFlags::CaseInsensitive), NobodyElse);
					if (BM.FindNext()) { VillageName = BM.GetCaptureGroup(1); }
				}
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

	namespace
	{
		FString SentenceForOffset(const FString& Text, int32 Start, int32& OutRelStart)
		{
			int32 Cur = 0;
			for (int32 i = 0; i < Text.Len(); ++i)
			{
				const TCHAR C = Text[i];
				if ((C == TEXT('.') || C == TEXT('!') || C == TEXT('?')) && (i + 1 >= Text.Len() || FChar::IsWhitespace(Text[i + 1])))
				{
					const int32 End = i + 1;
					if (Start < End)
					{
						OutRelStart = Start - Cur;
						return Text.Mid(Cur, End - Cur);
					}
					Cur = End;
				}
			}
			OutRelStart = Start - Cur;
			return Text.Mid(Cur);
		}

		bool IsInsideQuoteSpan(const FString& Sentence, int32 RelStart)
		{
			const FString Norm = Sentence
				.Replace(TEXT("\u2018"), TEXT("'")).Replace(TEXT("\u2019"), TEXT("'"))
				.Replace(TEXT("\u201C"), TEXT("\"")).Replace(TEXT("\u201D"), TEXT("\""));
			bool bSingle = false, bDouble = false;
			for (int32 i = 0; i < Norm.Len(); ++i)
			{
				if (i == RelStart && (bSingle || bDouble))
				{
					return true;
				}
				const TCHAR Ch = Norm[i];
				if (Ch == TEXT('"'))
				{
					bDouble = !bDouble;
				}
				else if (Ch == TEXT('\''))
				{
					const bool bPrevA = i > 0 && FChar::IsAlpha(Norm[i - 1]);
					const bool bNextA = i + 1 < Norm.Len() && FChar::IsAlpha(Norm[i + 1]);
					if (!(bPrevA && bNextA))
					{
						bSingle = !bSingle;
					}
				}
			}
			return false;
		}

		bool ContainsWholeWordCI(const FString& HaystackLower, const FString& WordLower)
		{
			if (WordLower.IsEmpty())
			{
				return false;
			}
			int32 From = 0;
			while (true)
			{
				const int32 At = HaystackLower.Find(WordLower, ESearchCase::CaseSensitive, ESearchDir::FromStart, From);
				if (At == INDEX_NONE)
				{
					return false;
				}
				const bool bLeftOk = At == 0 || !FChar::IsAlnum(HaystackLower[At - 1]);
				const int32 End = At + WordLower.Len();
				const bool bRightOk = End >= HaystackLower.Len() || !FChar::IsAlnum(HaystackLower[End]);
				if (bLeftOk && bRightOk)
				{
					return true;
				}
				From = At + 1;
			}
		}
	}

	bool LeaksCharacter(const FString& Dialogue, const FString& PlayerSaidContext)
	{
		const FPromptData& D = PromptData();
		const FString PlayerLower = PlayerSaidContext.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
		const bool bHasPlayerCtx = !PlayerLower.TrimStartAndEnd().IsEmpty();
		for (const FRegexPattern& P : D.MetaPatterns)
		{
			FRegexMatcher M(P, Dialogue);
			while (M.FindNext())
			{
				const int32 Start = M.GetMatchBeginning();
				const int32 End = M.GetMatchEnding();
				int32 RelStart = 0;
				const FString Sent = SentenceForOffset(Dialogue, Start, RelStart);
				bool bAttributed = false;
				if (IsInsideQuoteSpan(Sent, RelStart))
				{
					FRegexMatcher YouM(FRegexPattern(TEXT("\\b(?:you|your|you're|you've)\\b"), ERegexPatternFlags::CaseInsensitive),
						Sent.Replace(TEXT("\u2019"), TEXT("'")));
					bAttributed = YouM.FindNext();
				}
				if (!bAttributed && D.PlayerAttributionPattern.IsValid())
				{
					FRegexMatcher AttrM(*D.PlayerAttributionPattern, Sent.Left(RelStart).Replace(TEXT("\u2019"), TEXT("'")));
					bAttributed = AttrM.FindNext();
				}
				if (!bAttributed)
				{
					return true;
				}
				if (bHasPlayerCtx)
				{
					const FString MatchText = Dialogue.Mid(Start, End - Start).ToLower();
					TArray<FString> Words;
					FString Cur;
					for (const TCHAR Ch : MatchText)
					{
						if (FChar::IsAlpha(Ch)) { Cur.AppendChar(Ch); }
						else if (!Cur.IsEmpty()) { Words.Add(MoveTemp(Cur)); Cur.Reset(); }
					}
					if (!Cur.IsEmpty()) { Words.Add(MoveTemp(Cur)); }
					bool bAnyInPlayer = false;
					for (const FString& W : Words)
					{
						if (W.Len() >= 2 && ContainsWholeWordCI(PlayerLower, W))
						{
							bAnyInPlayer = true;
							break;
						}
					}
					if (!bAnyInPlayer)
					{
						return true;
					}
				}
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
		const FPromptData& D = PromptData();
		const FString VillageClause = D.VillageName.IsEmpty() ? FString() : (TEXT("|in\\s+") + D.VillageName.ToLower());
		const FString PastPat = TEXT("\\b(?:saw|seen|spoken(?:\\s+with)?)\\s+you\\s+(?:before|earlier|yesterday)\\b|\\bback\\s+(?:here|again") + VillageClause + TEXT(")\\b|\\byou\\s+(?:were|passed\\s+through|stopped\\s+by)\\b[^.!?]{0,25}\\b(?:yesterday|before|earlier)\\b|\\byou\\s+were\\s+just\\s+passing\\s+through\\b");
		for (const FString& Sent : Sentences(Text))
		{
			if (Sent.TrimStartAndEnd().EndsWith(TEXT("?")))
			{
				continue;
			}
			FRegexMatcher PM(FRegexPattern(PastPat, ERegexPatternFlags::CaseInsensitive), Sent.Replace(TEXT("\u2019"), TEXT("'")));
			while (PM.FindNext())
			{
				const FString Before = Sent.Left(PM.GetMatchBeginning());
				int32 Cut = 0;
				if (D.ClauseBreakPattern.IsValid())
				{
					FRegexMatcher C(*D.ClauseBreakPattern, Before);
					while (C.FindNext()) { Cut = C.GetMatchEnding(); }
				}
				bool bNeg = false;
				if (D.NegationPattern.IsValid())
				{
					FRegexMatcher NM(*D.NegationPattern, Before.Mid(Cut));
					bNeg = NM.FindNext();
				}
				if (!bNeg)
				{
					Out.AddUnique(FString::Printf(TEXT("acting as if you have met them before ('%s') when this is your first conversation with them"), *PM.GetCaptureGroup(0)));
				}
			}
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

	namespace
	{
		bool ClaimHasNegatedClause(const FPromptData& D, const FString& SentenceLower, int32 MatchStart)
		{
			const FString Before = SentenceLower.Left(MatchStart);
			int32 Cut = 0;
			if (D.ClauseBreakPattern.IsValid())
			{
				FRegexMatcher C(*D.ClauseBreakPattern, Before);
				while (C.FindNext()) { Cut = C.GetMatchEnding(); }
			}
			if (D.NegationPattern.IsValid())
			{
				FRegexMatcher N(*D.NegationPattern, Before.Mid(Cut));
				return N.FindNext();
			}
			return false;
		}

		FString EscapeRegexLit(const FString& S)
		{
			FString Out;
			static const FString Special = TEXT("\\.^$|?*+()[]{}");
			for (const TCHAR C : S)
			{
				if (Special.Contains(FString::Chr(C))) { Out.AppendChar(TEXT('\\')); }
				Out.AppendChar(C);
			}
			return Out;
		}

		FString ClaimJoinAlt(const TArray<FString>& Items)
		{
			TArray<FString> Parts;
			for (const FString& It : Items)
			{
				Parts.Add(EscapeRegexLit(It));
			}
			return FString::Join(Parts, TEXT("|"));
		}

		bool ClaimParseNumberToken(const FPromptData& D, const FString& Tok, int32& OutNum)
		{
			if (Tok.IsEmpty()) { return false; }
			if (Tok.IsNumeric())
			{
				OutNum = FCString::Atoi(*Tok.Left(9));
				return true;
			}
			if (const int32* Found = D.NumberWords.Find(Tok))
			{
				OutNum = *Found;
				return true;
			}
			return false;
		}
		TSet<FString> DataPlaceWords()
		{
			TSet<FString> Words;
			if (const TSharedPtr<FJsonObject> Life = VillageData::Json(TEXT("data/life.json")))
			{
				const TSharedPtr<FJsonObject>* Places = nullptr;
				if (Life->TryGetObjectField(TEXT("places"), Places) && Places->IsValid())
				{
					for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : (*Places)->Values)
					{
						const TSharedPtr<FJsonObject> PObj = Pair.Value.IsValid() ? Pair.Value->AsObject() : nullptr;
						if (!PObj.IsValid()) { continue; }
						TArray<FString> Names;
						PObj->TryGetStringArrayField(TEXT("names"), Names);
						for (const FString& N : Names)
						{
							FString Cur;
							for (const TCHAR C : N.ToLower().Replace(TEXT("\u2019"), TEXT("'")))
							{
								if (FChar::IsAlpha(C) || C == TEXT('\'')) { Cur.AppendChar(C); }
								else if (!Cur.IsEmpty()) { Words.Add(MoveTemp(Cur)); Cur.Reset(); }
							}
							if (!Cur.IsEmpty()) { Words.Add(MoveTemp(Cur)); }
						}
					}
				}
			}
			return Words;
		}
	}

	TArray<FString> ClaimMismatches(const FClaimCheckInput& In, const FString& Text)
	{
		TArray<FString> Out;
		if (Text.TrimStartAndEnd().IsEmpty())
		{
			return Out;
		}
		const FPromptData& D = PromptData();
		const FString BriefLow = In.Brief.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
		const FString PlayerAllLow = In.AllPlayerSaidText.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
		const FString CtxLow = BriefLow + TEXT(" ") + PlayerAllLow;
		const FString PlayerKnownLow = In.PlayerKnownName.TrimStartAndEnd().ToLower();

		// Load role vocabulary and articles/modifiers strictly from data (prompts/guard.json + data/life.json villagers).
		const TSharedPtr<FJsonObject> GuardJson = VillageData::Json(TEXT("prompts/guard.json"));
		TArray<FString> DataRoles, RoleArticles, RoleMods, WhereWords;
		if (GuardJson.IsValid())
		{
			GuardJson->TryGetStringArrayField(TEXT("role_words"), DataRoles);
			GuardJson->TryGetStringArrayField(TEXT("role_articles"), RoleArticles);
			GuardJson->TryGetStringArrayField(TEXT("role_modifiers"), RoleMods);
			GuardJson->TryGetStringArrayField(TEXT("where_words"), WhereWords);
		}
		if (const TSharedPtr<FJsonObject> Life = VillageData::Json(TEXT("data/life.json")))
		{
			const TSharedPtr<FJsonObject>* VillagersObj = nullptr;
			if (Life->TryGetObjectField(TEXT("villagers"), VillagersObj) && VillagersObj->IsValid())
			{
				for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : (*VillagersObj)->Values)
				{
					const TSharedPtr<FJsonObject> VO = Pair.Value.IsValid() ? Pair.Value->AsObject() : nullptr;
					if (!VO.IsValid()) { continue; }
					TArray<FString> VWords;
					VO->TryGetStringArrayField(TEXT("role_words"), VWords);
					DataRoles.Append(VWords);
					FString VRole;
					if (VO->TryGetStringField(TEXT("role"), VRole) && !VRole.IsEmpty())
					{
						FString LowRole = VRole.ToLower();
						if (LowRole.StartsWith(TEXT("the "))) { LowRole = LowRole.Mid(4); }
						else if (LowRole.StartsWith(TEXT("a "))) { LowRole = LowRole.Mid(2); }
						else if (LowRole.StartsWith(TEXT("an "))) { LowRole = LowRole.Mid(3); }
						if (!LowRole.IsEmpty()) { DataRoles.AddUnique(LowRole); }
					}
				}
			}
		}
		for (const FPersonRole& P : In.People)
		{
			DataRoles.Append(P.RoleWords);
		}
		const FString AllRoleAlt = RoleAlt(DataRoles);
		const FString ArtAlt = RoleArticles.Num() > 0 ? RoleAlt(RoleArticles) : TEXT("a|an|the|our|my|your");
		const FString ModAlt = RoleMods.Num() > 0 ? (TEXT("(?:(?:") + RoleAlt(RoleMods) + TEXT(")\\s+){0,2}")) : FString();

		// Speaker's own exclusive role words (not held by any other villager in People).
		TArray<FString> OwnExclusiveRoles;
		for (const FPersonRole& P : In.People)
		{
			if (P.Name.Equals(In.SpeakerName, ESearchCase::IgnoreCase))
			{
				for (const FString& RW : P.RoleWords)
				{
					bool bShared = false;
					for (const FPersonRole& Other : In.People)
					{
						if (!Other.Name.Equals(In.SpeakerName, ESearchCase::IgnoreCase) && Other.RoleWords.Contains(RW))
						{
							bShared = true;
							break;
						}
					}
					if (!bShared)
					{
						OwnExclusiveRoles.AddUnique(RW.ToLower());
					}
				}
			}
		}

		// Places in data/life.json count as grounded along with places in the brief.
		const TSet<FString> LifePlaceWords = DataPlaceWords();
		const FString PlaceNounPat = WhereWords.Num() > 0 ? WhereWords.Last() : FString();

		// Build item-alias regex + number regex once per reply if needed.
		FString ItemAlt;
		TMap<FString, FString> AliasToId;
		for (const TPair<FString, FString>& Pair : In.ItemAliases)
		{
			if (!Pair.Key.IsEmpty() && !Pair.Value.IsEmpty())
			{
				AliasToId.Add(Pair.Key, Pair.Value);
				ItemAlt += (ItemAlt.IsEmpty() ? TEXT("") : TEXT("|")) + EscapeRegexLit(Pair.Key);
			}
		}

		FString NumTokAlt = TEXT("\\d+");
		for (const TPair<FString, int32>& Pair : D.NumberWords)
		{
			NumTokAlt += TEXT("|") + EscapeRegexLit(Pair.Key);
		}

		const FString CurPlayerJoined = FString::Join(In.CurrentConvPlayerLines, TEXT(" ")).ToLower().Replace(TEXT("\u2019"), TEXT("'"));
		static const TSet<FString> QuoteStop = {
			TEXT("that"), TEXT("this"), TEXT("what"), TEXT("with"), TEXT("from"), TEXT("were"), TEXT("have"),
			TEXT("just"), TEXT("about"), TEXT("like"), TEXT("your"), TEXT("here"), TEXT("time"), TEXT("been")
		};

		for (const FString& RawSent : Sentences(Text))
		{
			const FString Sent = RawSent.TrimStartAndEnd();
			const FString SLow = Sent.ToLower().Replace(TEXT("\u2019"), TEXT("'"));

			// 1. Vocative direct address to an absent villager (names from data/world)
			for (const FString& AbsName : In.AbsentPeople)
			{
				if (AbsName.IsEmpty() || (!PlayerKnownLow.IsEmpty() && AbsName.Equals(PlayerKnownLow, ESearchCase::IgnoreCase)))
				{
					continue;
				}
				const FString Esc = EscapeRegexLit(AbsName);
				const FString LeadVoc = TEXT("(?:^|\\b(?:tell|ask|oh)\\s+)") + Esc + TEXT(",\\s+[^.!?]{0,30}\\b(?:could you|would you|can you|will you|do you)\\b");
				if (FRegexMatcher(FRegexPattern(LeadVoc, ERegexPatternFlags::CaseInsensitive), Sent).FindNext())
				{
					Out.AddUnique(FString::Printf(TEXT("speaking to %s as if they were here"), *AbsName));
				}
				const FString EndVoc = TEXT(",\\s*") + Esc + TEXT("\\s*[.!?]?$");
				if (FRegexMatcher(FRegexPattern(EndVoc, ERegexPatternFlags::CaseInsensitive), Sent).FindNext())
				{
					const FString RoleAppos = AllRoleAlt.IsEmpty() ? FString() : (TEXT("(?:") + AllRoleAlt + TEXT(")|"));
					const FString Appos = TEXT("(?:\\b(?:" ) + RoleAppos + TEXT("is|was|with|see|ask|tell|from|for|to|about|like|than|and)\\b|\\b(?:") + ArtAlt + TEXT(")\\s+(?:[a-z']+\\s+){0,2}[a-z']+)\\s*,\\s*") + Esc;
					if (!FRegexMatcher(FRegexPattern(Appos, ERegexPatternFlags::CaseInsensitive), Sent).FindNext())
					{
						Out.AddUnique(FString::Printf(TEXT("addressing %s as if they were in front of you"), *AbsName));
					}
				}
			}

			// 2. Player given a villager role (roles built from data) or 3rd-person own exclusive role
			if (!AllRoleAlt.IsEmpty())
			{
				const FString PlayerRolePat = TEXT("\\byou(?:'re|\\s+are)\\s+(?:") + ArtAlt + TEXT(")\\s+") + ModAlt + TEXT("(?:") + AllRoleAlt + TEXT(")\\b");
				if (FRegexMatcher(FRegexPattern(PlayerRolePat, ERegexPatternFlags::CaseInsensitive), SLow).FindNext())
				{
					Out.AddUnique(TEXT("calling the traveller a villager role they do not hold"));
				}
			}
			for (const FString& RW : OwnExclusiveRoles)
			{
				const FString OwnThird = TEXT("\\b(?:to|from|with|by)\\s+the\\s+(?:village\\s+)?") + EscapeRegexLit(RW) + TEXT("\\b");
				if (FRegexMatcher(FRegexPattern(OwnThird, ERegexPatternFlags::CaseInsensitive), SLow).FindNext())
				{
					Out.AddUnique(FString::Printf(TEXT("referring to another %s when none else lives here"), *RW));
				}
			}

			// 3. Unbriefed stock shortage / sold out / paired item-number count
			if (!ItemAlt.IsEmpty())
			{
				const FString ShortPat = TEXT("\\b(?:out\\s+of|short\\s+(?:on|of)|low\\s+on)\\s+(") + ItemAlt + TEXT(")\\b|\\b(") + ItemAlt + TEXT(")(?:'s|\\s+is|\\s+are)?\\s+(?:low|gone|out|short|scarce|in\\s+short\\s+supply)\\b");
				FRegexMatcher SM(FRegexPattern(ShortPat, ERegexPatternFlags::CaseInsensitive), SLow);
				while (SM.FindNext())
				{
					FString MatchedAlias = SM.GetCaptureGroup(1);
					if (MatchedAlias.IsEmpty()) { MatchedAlias = SM.GetCaptureGroup(2); }
					const FString* ItemId = AliasToId.Find(MatchedAlias);
					if (ItemId && !In.BriefOutOfStockItems.Contains(*ItemId))
					{
						Out.AddUnique(FString::Printf(TEXT("claiming you are out or short of %s (not in your brief)"), *MatchedAlias));
					}
				}

				const FString PairPat = TEXT("\\b(") + NumTokAlt + TEXT(")\\s+(") + ItemAlt + TEXT(")\\b");
				FRegexMatcher PM(FRegexPattern(PairPat, ERegexPatternFlags::CaseInsensitive), SLow);
				while (PM.FindNext())
				{
					const FString NumTok = PM.GetCaptureGroup(1);
					const FString ItemAlias = PM.GetCaptureGroup(2);
					int32 NumVal = 0;
					const FString* ItemId = AliasToId.Find(ItemAlias);
					if (ItemId && ClaimParseNumberToken(D, NumTok, NumVal))
					{
						const TSet<int32>* KnownSet = In.BriefItemNumbers.Find(*ItemId);
						const FString PlayerPair = NumTok + TEXT(" ") + ItemAlias;
						if ((!KnownSet || !KnownSet->Contains(NumVal)) && !CurPlayerJoined.Contains(PlayerPair))
						{
							Out.AddUnique(FString::Printf(TEXT("stating %d %s (your brief does not state that amount)"), NumVal, *ItemAlias));
						}
					}
				}
			}
			if (FRegexMatcher(FRegexPattern(TEXT("\\bsold\\s+out\\b|\\bsold\\s+the\\s+last\\b"), ERegexPatternFlags::CaseInsensitive), SLow).FindNext()
				&& !CtxLow.Contains(TEXT("sold out")) && !CtxLow.Contains(TEXT("sold the last")))
			{
				Out.AddUnique(TEXT("claiming stock was sold out (you only know you have none left)"));
			}
			if (FRegexMatcher(FRegexPattern(TEXT("\\b(?:i'm|i am|still|we're|we are)\\s+(?:short|running\\s+low)\\b"), ERegexPatternFlags::CaseInsensitive), SLow).FindNext()
				&& In.BriefOutOfStockItems.Num() == 0)
			{
				Out.AddUnique(TEXT("claiming to be short on stock (not in your brief)"));
			}

			// 4. Denied gossip: claiming another villager said/asked something when nobody has told you anything
			if (!In.bHasHeard && In.AbsentPeople.Num() > 0)
			{
				const FString WhoAlt = ClaimJoinAlt(In.AbsentPeople) + TEXT("|he|she");
				const FString GossipPat = TEXT("\\b(") + WhoAlt + TEXT(")\\b[^.!?]{0,25}\\b(?:said|told|asked|mentioned|was\\s+asking|(?:has|'s)\\s+been\\s+(?:saying|asking))\\b");
				FRegexMatcher GM(FRegexPattern(GossipPat, ERegexPatternFlags::CaseInsensitive), SLow);
				while (GM.FindNext())
				{
					const FString Span = SLow.Mid(GM.GetMatchBeginning(), GM.GetMatchEnding() - GM.GetMatchBeginning());
					const bool bSpanNeg = D.NegationPattern.IsValid() && FRegexMatcher(*D.NegationPattern, Span).FindNext();
					if (!bSpanNeg && !ClaimHasNegatedClause(D, SLow, GM.GetMatchBeginning()))
					{
						const FString Subj = GM.GetCaptureGroup(1);
						const bool bNamed = (Subj != TEXT("he") && Subj != TEXT("she"));
						bool bNamedInConv = bNamed;
						if (!bNamedInConv)
						{
							for (const FString& Abs : In.AbsentPeople)
							{
								if (SLow.Contains(Abs.ToLower()) || CurPlayerJoined.Contains(Abs.ToLower()))
								{
									bNamedInConv = true;
									break;
								}
							}
						}
						if (bNamedInConv)
						{
							Out.AddUnique(TEXT("claiming another villager told or asked you something when nobody has"));
						}
					}
				}
			}

			// 5. "told ... just now" vs told earlier
			if (FRegexMatcher(FRegexPattern(TEXT("\\byou(?:\\s+\\w+){0,2}\\s+(?:told|said|gave|mentioned)\\b[^.!?]{0,30}\\b(?:just\\s+now|in\\s+this\\s+conversation)\\b"), ERegexPatternFlags::CaseInsensitive), SLow).FindNext())
			{
				const bool bMentionsName = SLow.Contains(TEXT("name")) || (!PlayerKnownLow.IsEmpty() && ContainsWholeWordCI(SLow, PlayerKnownLow));
				if (bMentionsName && !BriefLow.Contains(TEXT("told you just now"))
					&& (PlayerKnownLow.IsEmpty() || !ContainsWholeWordCI(CurPlayerJoined, PlayerKnownLow)))
				{
					Out.AddUnique(TEXT("saying they told you just now when they told you earlier"));
				}
			}

			// 6. Quoted player speech accuracy
			if (FRegexMatcher(FRegexPattern(TEXT("\\b(?:you(?:\\s+\\w+){0,2}\\s+(?:said|asked|called|wrote|spoke|mentioned)|you\\s+speak\\s+of|was\\s+what\\s+you\\s+said)\\b"), ERegexPatternFlags::CaseInsensitive), SLow).FindNext())
			{
				const FString NormQ = Sent
					.Replace(TEXT("\u2018"), TEXT("'")).Replace(TEXT("\u2019"), TEXT("'"))
					.Replace(TEXT("\u201C"), TEXT("\"")).Replace(TEXT("\u201D"), TEXT("\""));
				FRegexMatcher QM(FRegexPattern(TEXT("(?<![A-Za-z])'([^']{2,80})'|\"([^\"]{2,80})\"")), NormQ);
				while (QM.FindNext())
				{
					FString QText = QM.GetCaptureGroup(1);
					if (QText.IsEmpty()) { QText = QM.GetCaptureGroup(2); }
					const FString QLow = QText.ToLower();
					FString Word;
					auto CheckWord = [&]()
					{
						if (Word.Len() >= 4 && !QuoteStop.Contains(Word) && !ContainsWholeWordCI(PlayerAllLow, Word))
						{
							Out.AddUnique(FString::Printf(TEXT("misquoting what the player said ('%s')"), *Word));
						}
						Word.Reset();
					};
					for (const TCHAR C : QLow)
					{
						if (FChar::IsAlpha(C)) { Word.AppendChar(C); }
						else { CheckWord(); }
					}
					CheckWord();
				}
			}

			// 7. Data-driven place nouns (where_words from guard.json): grounded only if in data/life.json places or in the brief
			if (!PlaceNounPat.IsEmpty())
			{
				const FString CuePlacePat = TEXT("\\b(?:the|a|an|this|that|these|those|in|at|to|from|by|near|into|across|beyond|through|over)\\s+(")
					+ PlaceNounPat.Replace(TEXT("\\b"), TEXT("")) + TEXT(")\\b");
				FRegexMatcher PlM(FRegexPattern(CuePlacePat, ERegexPatternFlags::CaseInsensitive), SLow);
				while (PlM.FindNext())
				{
					const FString PlaceWord = PlM.GetCaptureGroup(1).ToLower();
					if (!LifePlaceWords.Contains(PlaceWord) && !ContainsWholeWordCI(CtxLow, PlaceWord))
					{
						Out.AddUnique(FString::Printf(TEXT("mentioning '%s' (not in village places or your brief)"), *PlaceWord));
					}
				}
			}
		}
		return Out;
	}

	void PopulateBriefItemStats(const FString& Brief, const TArray<TPair<FString, FString>>& ItemAliases,
		TSet<FString>& OutOfStockItems, TMap<FString, TSet<int32>>& OutItemNumbers)
	{
		const FPromptData& D = PromptData();
		FString ItemAlt;
		TMap<FString, FString> AliasToId;
		for (const TPair<FString, FString>& Pair : ItemAliases)
		{
			if (!Pair.Key.IsEmpty() && !Pair.Value.IsEmpty())
			{
				AliasToId.Add(Pair.Key, Pair.Value);
				ItemAlt += (ItemAlt.IsEmpty() ? TEXT("") : TEXT("|")) + EscapeRegexLit(Pair.Key);
			}
		}
		if (ItemAlt.IsEmpty())
		{
			return;
		}
		FString NumTokAlt = TEXT("\\d+");
		for (const TPair<FString, int32>& Pair : D.NumberWords)
		{
			NumTokAlt += TEXT("|") + EscapeRegexLit(Pair.Key);
		}
		const FRegexPattern PairPat(TEXT("\\b(") + NumTokAlt + TEXT(")\\s+(") + ItemAlt + TEXT(")\\b"), ERegexPatternFlags::CaseInsensitive);
		const FRegexPattern OfferShortPat(TEXT("\\b(?:out\\s+of|short\\s+(?:on|of)|low\\s+on)\\s+(") + ItemAlt + TEXT(")\\b"), ERegexPatternFlags::CaseInsensitive);
		TArray<FString> Lines;
		Brief.ParseIntoArrayLines(Lines, true);
		for (const FString& RawLine : Lines)
		{
			const FString L = RawLine.ToLower().Replace(TEXT("\u2019"), TEXT("'"));
			if (L.Contains(TEXT("none left")))
			{
				for (const TPair<FString, FString>& Pair : ItemAliases)
				{
					if (ContainsWholeWordCI(L, Pair.Key))
					{
						OutOfStockItems.Add(Pair.Value);
						break;
					}
				}
			}
			FRegexMatcher SM(OfferShortPat, L);
			while (SM.FindNext())
			{
				if (const FString* ItemId = AliasToId.Find(SM.GetCaptureGroup(1)))
				{
					OutOfStockItems.Add(*ItemId);
				}
			}
			FRegexMatcher PM(PairPat, L);
			while (PM.FindNext())
			{
				int32 N = 0;
				if (const FString* ItemId = AliasToId.Find(PM.GetCaptureGroup(2)); ItemId && ClaimParseNumberToken(D, PM.GetCaptureGroup(1), N))
				{
					OutItemNumbers.FindOrAdd(*ItemId).Add(N);
				}
			}
		}
	}
}
