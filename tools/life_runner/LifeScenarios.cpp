#include "LifeApi.h"

// Scripted parity fixtures matching village.LifeSim. All decisions go through FVillageLife.
void RunLifeScenario(FVillageLife& S, const FString& Scenario, int64 Minutes)
{
	if (Scenario == TEXT("values"))
	{
		struct FLine { int64 T; const TCHAR *Target, *Sentiment, *Act, *About, *Judgement; };
		const FLine Script[] = {
			{10 * 60, TEXT("elder"), TEXT("rude"), TEXT("insult"), TEXT("village"), TEXT("blames")},
			{10 * 60 + 30, TEXT("blacksmith"), TEXT("rude"), TEXT("insult"), TEXT("craft"), TEXT("blames")},
			{14 * 60, TEXT("elder"), TEXT("neutral"), TEXT("question"), TEXT("secrets"), TEXT("neither")},
			{14 * 60 + 30, TEXT("blacksmith"), TEXT("neutral"), TEXT("question"), TEXT("secrets"), TEXT("neither")},
			{15 * 60, TEXT("blacksmith"), TEXT("kind"), TEXT("compliment"), TEXT("craft"), TEXT("praises")},
			{16 * 60, TEXT("elder"), TEXT("kind"), TEXT("thanks"), TEXT("food"), TEXT("praises")},
			{17 * 60, TEXT("blacksmith"), TEXT("neutral"), TEXT("small_talk"), TEXT("nothing"), TEXT("neither")}};
		for (int64 k = 0; k < Minutes; ++k)
		{
			const int64 T = S.Minute % 1440;
			bool bLine = false;
			for (const FLine& L : Script)
			{
				if (L.T == T)
				{
					S.SetSource(TEXT("player"), S.V[L.Target].Pos);
					S.LineEvent(TEXT("player"), L.Target, L.Sentiment, L.Act, L.About, L.Judgement);
					bLine = true;
				}
			}
			if (!bLine && T == 20 * 60)
			{
				S.SetSource(TEXT("player"), nullptr);
			}
			S.Step();
		}
		return;
	}
	if (Scenario == TEXT("thoughts"))
	{
		const TArray<FString> Mems = {TEXT("The player threatened to burn my house down"), TEXT("The player gave me fresh bread"),
			TEXT("The player asked about the forest"), TEXT("The player called me a liar")};
		const TMap<FString, FString> Names = {{TEXT("elder"), TEXT("Elder Maren")}, {TEXT("blacksmith"), TEXT("Garrick")}};
		auto Plan = [](std::initializer_list<FVillageLife::FProposedBelief> B, const TCHAR* Verb, const TCHAR* Target, const TCHAR* Reason)
		{
			FVillageLife::FReflection R;
			R.Beliefs = TArray<FVillageLife::FProposedBelief>(B);
			R.Verb = Verb;
			R.Target = Target;
			R.Reason = Reason;
			return R;
		};
		const TArray<FVillageLife::FReflection> Plans = {
			Plan({{TEXT("dangerous"), 0.9, 1}, {TEXT("rude"), 0.7, 4}}, TEXT("warn"), TEXT("Garrick"), TEXT("he threatened me")),
			Plan({{TEXT("generous"), 0.8, 2}, {TEXT("wizard"), 1.0, 1}}, TEXT("seek_player"), TEXT(""), TEXT("to thank them for the bread")),
			Plan({{TEXT("kind"), 0.6, 9}, {TEXT("curious"), 0.5, 3}}, TEXT("avoid_player"), TEXT(""), TEXT("no reason")),
			Plan({}, TEXT("none"), TEXT(""), TEXT("")),
			Plan({{TEXT("rude"), 1.0, 4}}, TEXT("avoid_player"), TEXT(""), TEXT("he called me a liar")),
			Plan({{TEXT("dangerous"), 0.4, 1}}, TEXT("warn"), TEXT("the elder"), TEXT("to keep her safe"))};
		for (int64 k = 0; k < Minutes; ++k)
		{
			const int64 T = S.Minute % 1440;
			double XY[2];
			if (T == 9 * 60)
			{
				FVillageLife::PlacePos(TEXT("well"), XY[0], XY[1]);
				S.SetSource(TEXT("player"), XY);
			}
			else if (T == 13 * 60)
			{
				FVillageLife::PlacePos(TEXT("forge_anvil"), XY[0], XY[1]);
				S.SetSource(TEXT("player"), XY);
			}
			else if (T == 20 * 60)
			{
				S.SetSource(TEXT("player"), nullptr);
			}
			else if (T == 22 * 60 + 30)
			{
				for (int32 i = 0; i < S.Order.Num(); ++i)
				{
					S.ApplyReflection(S.Order[i], Plans[(S.Day() + i) % Plans.Num()], Mems, Names);
				}
			}
			S.Step();
		}
		return;
	}
	if (Scenario == TEXT("together"))
	{
		struct FAsk { int64 T; const TCHAR *Who, *Line; };
		const FAsk Script[] = {
			{10 * 60 + 30, TEXT("elder"), TEXT("Could you take me to the forge?")},
			{11 * 60 + 40, TEXT("blacksmith"), TEXT("Can you show me the way to the well?")},
			{12 * 60 + 10, TEXT("elder"), TEXT("Would you like to eat with me?")},
			{15 * 60, TEXT("elder"), TEXT("Wait here for me, I'll be right back.")},
			{16 * 60, TEXT("elder"), TEXT("Can you take me to the mill?")},
			{18 * 60 + 30, TEXT("blacksmith"), TEXT("Take me to the tavern")}};
		FString Follow;
		double Spot[2] = {0.0, 0.0};
		int64 AskedAt = -1;
		for (int64 k = 0; k < Minutes; ++k)
		{
			const int64 T = S.Minute % 1440;
			for (const FAsk& A : Script)
			{
				if (A.T == T)
				{
					const double* P = S.V[A.Who].Pos;
					Spot[0] = P[0] + 150.0;
					Spot[1] = P[1];
					S.SetSource(TEXT("player"), Spot);
					const FVillageLife::FRequestResult R = S.Request(A.Who, A.Line);
					Follow = R.bAccepted && R.Kind != TEXT("wait") ? FString(A.Who) : FString();
					AskedAt = R.bAccepted && R.Kind == TEXT("wait") ? T : -1;
				}
			}
			const double* PP = S.PosOf(TEXT("player"));
			if (AskedAt >= 0 && T == AskedAt + 2)
			{
				const double Away[2] = {Spot[0] + 2500.0, Spot[1]};
				S.SetSource(TEXT("player"), Away);
			}
			else if (AskedAt >= 0 && T == AskedAt + 20)
			{
				S.SetSource(TEXT("player"), Spot);
				AskedAt = -1;
			}
			else if (!Follow.IsEmpty() && PP)
			{
				const double* Vp = S.V[Follow].Pos;
				const double Dd = FMath::Sqrt(FMath::Square(Vp[0] - PP[0]) + FMath::Square(Vp[1] - PP[1]));
				if (Dd > 150.0)
				{
					const double Step = FMath::Min(Dd - 150.0, 90.0);
					const double Np[2] = {PP[0] + (Vp[0] - PP[0]) * Step / Dd, PP[1] + (Vp[1] - PP[1]) * Step / Dd};
					S.SetSource(TEXT("player"), Np);
				}
			}
			if (T == 20 * 60)
			{
				S.SetSource(TEXT("player"), nullptr);
				Follow.Reset();
				AskedAt = -1;
			}
			for (const FAsk& A : Script) // spec V14: what the game would tell a reply, at points after each request
			{
				if (T == A.T + 15 || T == A.T + 45 || T == A.T + 75)
				{
					S.EmitNow(A.Who);
				}
				if (T == A.T + 30) // spec G6 parity: whether it would pass these on to the other villager, as it feels now
				{
					struct FFact { int32 Imp, Val; const TCHAR* About; int32 Hops; };
					const FFact Facts[] = {{7, 0, TEXT("secrets"), 0}, {7, -12, TEXT("nothing"), 0}, {6, 4, TEXT("village"), 1}, {9, 8, TEXT("craft"), 0}};
					const FString Other = FString(A.Who) == TEXT("elder") ? TEXT("blacksmith") : TEXT("elder");
					for (int32 q = 0; q < 4; ++q)
					{
						const FVillageLife::FShare C = S.ShareChoice(A.Who, Other, Facts[q].Imp, Facts[q].Val, Facts[q].About, Facts[q].Hops);
						S.Emit(A.Who, TEXT("share"), {{TEXT("listener"), Other}, {TEXT("fact"), FString::Printf(TEXT("f%d"), q)}, {TEXT("score"), FString::Printf(TEXT("%.4f"), C.Score)},
							{TEXT("share"), C.bShare ? TEXT("yes") : TEXT("no")}, {TEXT("why"), C.Why}});
					}
				}
			}
			S.Step();
			if (!Follow.IsEmpty() && !S.V[Follow].bHasTogether)
			{
				Follow.Reset();
			}
		}
		return;
	}
	if (Scenario == TEXT("social"))
	{
		for (int64 i = 0; i < Minutes; ++i)
		{
			const int64 T = S.Minute % 1440;
			double XY[2];
			if (T == 9 * 60)
			{
				FVillageLife::PlacePos(TEXT("well"), XY[0], XY[1]);
				S.SetSource(TEXT("player"), XY);
				S.SetTopic(TEXT("elder"), 0.8, TEXT("news about the player"));
			}
			else if (T == 13 * 60)
			{
				FVillageLife::PlacePos(TEXT("forge_anvil"), XY[0], XY[1]);
				S.SetSource(TEXT("player"), XY);
				S.SetTopic(TEXT("blacksmith"), 0.6, TEXT("a deed of the player"));
			}
			else if (T == 20 * 60)
			{
				S.SetSource(TEXT("player"), nullptr);
			}
			S.Step();
			if (S.Minute % 60 == 0)
			{
				TArray<FString> Names = S.Order;
				Names.Sort([](const FString& L, const FString& R) { return L.Compare(R, ESearchCase::CaseSensitive) < 0; });
				for (const FString& N : Names)
				{
					FString Why;
					const bool bLeave = S.WantsToLeave(S.V[N], static_cast<int32>((S.Minute / 60) % 8), Why);
					S.Emit(N, TEXT("leave_check"), {{TEXT("leave"), bLeave ? TEXT("yes") : TEXT("no")}, {TEXT("why"), Why}});
				}
			}
		}
		return;
	}
}
