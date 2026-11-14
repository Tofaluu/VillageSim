#include "VillagePrompts.h"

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
		TMap<FString, int32> TrustDelta;
		TMap<FString, FString> JustNow;
		FString Today, NeverMet, MetBefore, RememberHeader, FactLine;
		TArray<TPair<int32, FString>> Periods; // ascending from-hour
		FString WhenJustNow, WhenToday, WhenYesterday, WhenDaysAgo;
		float JustNowHours = 1.0f;
		TSharedPtr<FRegexPattern> ApologyPattern;
		int32 ApologyBonus = 0;
		int32 WordTrustDailyCap = 2;
		FString ApologyJustNow;
		TArray<FRegexPattern> MetaPatterns;
		FString GuardRetryNote;
		TArray<FString> FallbackLines;

		FPromptData()
		{
			const FString Dir = FPaths::Combine(FPaths::ProjectDir(), TEXT("prompts"));
			FFileHelper::LoadFileToString(Rules, *FPaths::Combine(Dir, TEXT("npc_rules.txt")));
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
				const TSharedPtr<FJsonObject>* W = nullptr;
				if (M->TryGetObjectField(TEXT("when"), W))
				{
					(*W)->TryGetStringField(TEXT("just_now"), WhenJustNow);
					(*W)->TryGetStringField(TEXT("today"), WhenToday);
					(*W)->TryGetStringField(TEXT("yesterday"), WhenYesterday);
					(*W)->TryGetStringField(TEXT("days_ago"), WhenDaysAgo);
					double JH = 1.0;
					if ((*W)->TryGetNumberField(TEXT("just_now_hours"), JH))
					{
						JustNowHours = static_cast<float>(JH);
					}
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
		}

		static TSharedPtr<FJsonObject> LoadJson(const FString& Dir, const TCHAR* File)
		{
			FString Text;
			TSharedPtr<FJsonObject> Obj;
			if (FFileHelper::LoadFileToString(Text, *FPaths::Combine(Dir, File)))
			{
				FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Obj);
			}
			return Obj;
		}
	};

	const FPromptData& PromptData()
	{
		static const FPromptData D;
		return D;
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
			&& !D.MetBefore.IsEmpty() && D.TrustDelta.Num() > 0 && D.Periods.Num() > 0 && D.MetaPatterns.Num() > 0 && D.FallbackLines.Num() > 0;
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

	FString FallbackLine(int32 Seed)
	{
		const TArray<FString>& L = PromptData().FallbackLines;
		return L.Num() > 0 ? L[FMath::Abs(Seed) % L.Num()] : FString(TEXT("..."));
	}

	FString Rules(const FString& NpcName) { return Fill(PromptData().Rules, {{TEXT("name"), NpcName}}); }
	FString AppraisalPrompt(const FString& NpcName) { return Fill(PromptData().AppraisalPrompt, {{TEXT("name"), NpcName}}); }
	const FString& AppraisalSchema() { return PromptData().AppraisalSchema; }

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

	FString When(int32 FactDay, float FactHour, int32 Day, float Hour)
	{
		const auto& D = PromptData();
		const int32 Ago = FMath::Max(0, Day - FactDay);
		if (Ago == 0)
		{
			return (FactHour >= 0.0f && Hour - FactHour <= D.JustNowHours) ? D.WhenJustNow : D.WhenToday;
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

	FString FactLine(const FString& When, const FString& Fact)
	{
		return Fill(PromptData().FactLine, {{TEXT("when"), When}, {TEXT("fact"), Fact}});
	}
}
