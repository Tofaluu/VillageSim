#include "VillageLife.h"
#include "VillageData.h"

#include "Dom/JsonObject.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "Policies/CondensedJsonPrintPolicy.h"

#include <cmath>

DEFINE_LOG_CATEGORY_STATIC(LogVillageLife, Log, All);

// Port of tools/village_life.py. Keep the two in step: tools/test_in_engine.py LG1 runs both with the same seed and
// requires the same log, line for line. Order of iteration and of floating-point operations follows the Python.
namespace
{
	const TCHAR* GNeedNames[3] = {TEXT("energy"), TEXT("satiety"), TEXT("social")};
	const TCHAR* GEmoNames[8] = {TEXT("joy"), TEXT("sadness"), TEXT("anger"), TEXT("fear"), TEXT("pride"), TEXT("gratitude"), TEXT("worry"), TEXT("hurt")};
	int32 EmoIndex(const FString& Name)
	{
		for (int32 i = 0; i < 8; ++i)
		{
			if (Name == GEmoNames[i])
			{
				return i;
			}
		}
		return INDEX_NONE;
	}
	constexpr double WalkCmPerMin = 120.0;
	constexpr double NearPlaceCm = 300.0;

	const FString LifeFile = TEXT("data/life.json");

	/** Lower-case words of letters, digits and apostrophes: tools/village_life.py _TOKEN (and the game's intent tokens). */
	void LifeTokens(const FString& Line, TArray<FString>& Out)
	{
		FString Cur;
		for (const TCHAR C : Line.ToLower())
		{
			if ((C >= TEXT('a') && C <= TEXT('z')) || (C >= TEXT('0') && C <= TEXT('9')) || C == TEXT('\''))
			{
				Cur.AppendChar(C);
			}
			else if (!Cur.IsEmpty())
			{
				Out.Add(Cur);
				Cur.Reset();
			}
		}
		if (!Cur.IsEmpty())
		{
			Out.Add(Cur);
		}
	}

	struct FLifeData
	{
		TSharedPtr<FJsonObject> Root;
		TArray<FString> PlaceOrder;
		TMap<FString, TArray<double>> PlaceXY;
		TMap<FString, TArray<FString>> PlaceKinds;
		TArray<FString> VillagerOrder;
		TArray<TPair<TArray<FString>, FString>> PlaceNames; // (name tokens, place), longest first, file order otherwise (spec A5)
		TMap<FString, FString> PlaceShown;                  // place -> its first name

		FLifeData()
		{
			Root = VillageData::Json(LifeFile);
			if (!Root.IsValid() || !Root->HasField(TEXT("places")) || !Root->HasField(TEXT("villagers")))
			{
				UE_LOG(LogVillageLife, Error, TEXT("data/life.json is missing or unreadable: villagers have no lives"));
				Root.Reset();
				return;
			}
			for (const TPair<FString, TSharedPtr<FJsonValue>>& P : Root->GetObjectField(TEXT("places"))->Values)
			{
				const TSharedPtr<FJsonObject> O = P.Value->AsObject();
				PlaceOrder.Add(P.Key);
				PlaceXY.Add(P.Key, {O->GetNumberField(TEXT("x")), O->GetNumberField(TEXT("y"))});
				TArray<FString> K;
				O->TryGetStringArrayField(TEXT("kinds"), K);
				PlaceKinds.Add(P.Key, K);
				TArray<FString> Names;
				O->TryGetStringArrayField(TEXT("names"), Names);
				for (const FString& N : Names)
				{
					TArray<FString> Toks;
					LifeTokens(N, Toks);
					PlaceNames.Add(TPair<TArray<FString>, FString>(Toks, P.Key));
				}
				if (Names.Num() > 0)
				{
					PlaceShown.Add(P.Key, Names[0]);
				}
			}
			PlaceNames.StableSort([](const TPair<TArray<FString>, FString>& A, const TPair<TArray<FString>, FString>& B) { return A.Key.Num() > B.Key.Num(); });
			for (const TPair<FString, TSharedPtr<FJsonValue>>& P : Root->GetObjectField(TEXT("villagers"))->Values)
			{
				VillagerOrder.Add(P.Key);
			}
		}

		// checked reads (spec X1): a key the rules need that data/life.json lacks is reported once, by file and key
		TSharedPtr<FJsonObject> Obj(const TCHAR* A) const { return VillageData::Obj(Root, A, LifeFile); }
		double Num(const TCHAR* A, const TCHAR* B) const { return VillageData::Num(Obj(A), B, LifeFile); }
		double Num(const TCHAR* A, const TCHAR* B, const TCHAR* C) const { return VillageData::Num(VillageData::Obj(Obj(A), B, LifeFile), C, LifeFile); }
		bool Has(const TCHAR* A, const TCHAR* B, const TCHAR* C) const
		{
			const TSharedPtr<FJsonObject>* O = nullptr;
			return Obj(A)->TryGetObjectField(B, O) && (*O)->HasField(C);
		}
	};

	/** data/life.json, rebuilt when the file changes (spec X1). An older build stays alive: a caller may still hold it. */
	const FLifeData& Data()
	{
		static TArray<TUniquePtr<FLifeData>> Builds;
		static uint32 Built = 0;
		const uint32 Now = VillageData::Version(LifeFile);
		if (Builds.Num() == 0 || Now != Built)
		{
			Built = Now;
			Builds.Add(MakeUnique<FLifeData>());
		}
		return *Builds.Last();
	}

	double Clamp(double V, double Lo, double Hi) { return V < Lo ? Lo : (V > Hi ? Hi : V); }

	double Dist(const double* A, const double* B)
	{
		const double Dx = A[0] - B[0], Dy = A[1] - B[1];
		return std::sqrt(Dx * Dx + Dy * Dy);
	}

	/** Python's a % b for floats (the result takes the sign of b). */
	double PyMod(double A, double B)
	{
		const double R = std::fmod(A, B);
		return (R != 0.0 && ((R < 0.0) != (B < 0.0))) ? R + B : R;
	}

	bool InWindow(double H, double A, double B)
	{
		A = PyMod(A, 24.0);
		B = PyMod(B, 24.0);
		return A <= B ? (A <= H && H < B) : (H >= A || H < B);
	}

	/** FNV-1a 64 + SplitMix64 finaliser, top 53 bits: tools/village_life.py hash01, bit for bit. */
	double Hash01(const FString& Text)
	{
		const FTCHARToUTF8 Utf8(*Text);
		uint64 H = 0xCBF29CE484222325ull;
		for (int32 i = 0; i < Utf8.Length(); ++i)
		{
			H = (H ^ static_cast<uint8>(Utf8.Get()[i])) * 0x100000001B3ull;
		}
		H = H + 0x9E3779B97F4A7C15ull;
		H = (H ^ (H >> 30)) * 0xBF58476D1CE4E5B9ull;
		H = (H ^ (H >> 27)) * 0x94D049BB133111EBull;
		H ^= H >> 31;
		return static_cast<double>(H >> 11) / 9007199254740992.0;
	}

	/** Python round(x, 2): both round the exact binary value to the nearest, ties to even. */
	double Round2(double X) { return FCString::Atod(*FString::Printf(TEXT("%.2f"), X)); }
	FString F(double X) { return FString::Printf(TEXT("%.4f"), X); }
	FString I(int64 X) { return FString::Printf(TEXT("%lld"), X); }

	/** Exact doubles in JSON: the 64 bits as hex (a decimal print can round, and one rounded bit breaks parity, spec LG7). */
	FString Bits(double X)
	{
		uint64 U;
		FMemory::Memcpy(&U, &X, sizeof(U));
		return FString::Printf(TEXT("%016llx"), U);
	}
	double FromBits(const FString& H)
	{
		const uint64 U = FCString::Strtoui64(*H, nullptr, 16);
		double X;
		FMemory::Memcpy(&X, &U, sizeof(X));
		return X;
	}

	// village.LifeSim <seed> <days> <out file>: run the core headless and write its canonical log (spec LG1)
	// village.LifeSim <seed> <days> split=<minutes> <out file>: the same, but saved after <minutes> and continued from the
	// saved state in a new sim (spec LG7): the log must not change
	// spec PO2 parity: village.SitScore <who> <activity> <energy> <mood>  -> "[village.SitScore] who activity energy mood => score|sit|why"
	FAutoConsoleCommand GSitScoreCmd(TEXT("village.SitScore"), TEXT("village.SitScore <who> <activity> <energy> <mood>: the sit rule for that state (tests, spec PO2)"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			if (Args.Num() < 4)
			{
				return;
			}
			FVillageLife S(1);
			FVillageLife::FVillager* Vil = S.V.Find(Args[0]);
			if (!Vil)
			{
				UE_LOG(LogVillageLife, Warning, TEXT("[village.SitScore] no villager %s"), *Args[0]);
				return;
			}
			Vil->Needs[0] = FCString::Atod(*Args[2]);
			Vil->MoodLabel = Args[3];
			const FVillageLife::FSit R = S.SitScore(Args[0], Args[1]);
			UE_LOG(LogVillageLife, Log, TEXT("[village.SitScore] %s %s %s %s => %.4f|%s|%s"), *Args[0], *Args[1], *Args[2], *Args[3], R.Score,
				R.bSit ? TEXT("yes") : TEXT("no"), *R.Why);
		}));

	FAutoConsoleCommand GLifeSimCmd(TEXT("village.LifeSim"), TEXT("village.LifeSim <seed> <days> <out file>: run the life rules headless and write the log (tests, spec LG1)"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			if (Args.Num() < 3)
			{
				return;
			}
			TArray<FString> PathParts(Args);
			PathParts.RemoveAt(0, 2); // the path may contain spaces ("Unreal Projects")
			int64 Split = -1;
			if (PathParts.Num() > 1 && PathParts[0].StartsWith(TEXT("split=")))
			{
				Split = FCString::Atoi64(*PathParts[0].RightChop(6));
				PathParts.RemoveAt(0);
			}
			if (PathParts.Num() > 1 && PathParts[0] == TEXT("scenario=values"))
			{
				PathParts.RemoveAt(0);
				FVillageLife S(FCString::Atoi(*Args[0]));
				struct FLine { int64 T; const TCHAR *Target, *Sentiment, *Act, *About, *Judgement; };
				const FLine Script[] = {
					{10 * 60, TEXT("elder"), TEXT("rude"), TEXT("insult"), TEXT("village"), TEXT("blames")},
					{10 * 60 + 30, TEXT("blacksmith"), TEXT("rude"), TEXT("insult"), TEXT("craft"), TEXT("blames")},
					{14 * 60, TEXT("elder"), TEXT("neutral"), TEXT("question"), TEXT("secrets"), TEXT("neither")},
					{14 * 60 + 30, TEXT("blacksmith"), TEXT("neutral"), TEXT("question"), TEXT("secrets"), TEXT("neither")},
					{15 * 60, TEXT("blacksmith"), TEXT("kind"), TEXT("compliment"), TEXT("craft"), TEXT("praises")},
					{16 * 60, TEXT("elder"), TEXT("kind"), TEXT("thanks"), TEXT("food"), TEXT("praises")},
					{17 * 60, TEXT("blacksmith"), TEXT("neutral"), TEXT("small_talk"), TEXT("nothing"), TEXT("neither")}};
				const int64 Minutes = static_cast<int64>(FCString::Atoi(*Args[1])) * 1440;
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
				const FString Path = FString::Join(PathParts, TEXT(" "));
				FFileHelper::SaveStringToFile(S.CanonicalLog(), *Path, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
				UE_LOG(LogVillageLife, Log, TEXT("[village.LifeSim] values scenario, seed %s, %s days: %d entries -> %s"), *Args[0], *Args[1], S.Log.Num(), *Path);
				return;
			}
			if (PathParts.Num() > 1 && PathParts[0] == TEXT("scenario=thoughts"))
			{
				// tools/village_life.py thoughts_scenario, step for step (spec TH2/TH3 parity)
				PathParts.RemoveAt(0);
				FVillageLife S(FCString::Atoi(*Args[0]));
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
				const int64 Minutes = static_cast<int64>(FCString::Atoi(*Args[1])) * 1440;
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
				const FString Path = FString::Join(PathParts, TEXT(" "));
				FFileHelper::SaveStringToFile(S.CanonicalLog(), *Path, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
				UE_LOG(LogVillageLife, Log, TEXT("[village.LifeSim] thoughts scenario, seed %s, %s days: %d entries -> %s"), *Args[0], *Args[1], S.Log.Num(), *Path);
				return;
			}
			if (PathParts.Num() > 1 && PathParts[0] == TEXT("scenario=together"))
			{
				// tools/village_life.py together_scenario, step for step (spec A5 parity)
				PathParts.RemoveAt(0);
				FVillageLife S(FCString::Atoi(*Args[0]));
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
				const int64 Minutes = static_cast<int64>(FCString::Atoi(*Args[1])) * 1440;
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
						const double Dd = Dist(Vp, PP);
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
								S.Emit(A.Who, TEXT("share"), {{TEXT("listener"), Other}, {TEXT("fact"), FString::Printf(TEXT("f%d"), q)}, {TEXT("score"), F(C.Score)},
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
				const FString Path = FString::Join(PathParts, TEXT(" "));
				FFileHelper::SaveStringToFile(S.CanonicalLog(), *Path, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
				UE_LOG(LogVillageLife, Log, TEXT("[village.LifeSim] together scenario, seed %s, %s days: %d entries -> %s"), *Args[0], *Args[1], S.Log.Num(), *Path);
				return;
			}
			if (PathParts.Num() > 1 && PathParts[0] == TEXT("scenario=social"))
			{
				// tools/village_life.py social_scenario, step for step (spec C1/C3 parity)
				PathParts.RemoveAt(0);
				FVillageLife S(FCString::Atoi(*Args[0]));
				const int64 Minutes = static_cast<int64>(FCString::Atoi(*Args[1])) * 1440;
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
				const FString Path = FString::Join(PathParts, TEXT(" "));
				FFileHelper::SaveStringToFile(S.CanonicalLog(), *Path, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
				UE_LOG(LogVillageLife, Log, TEXT("[village.LifeSim] social scenario, seed %s, %s days: %d entries -> %s"), *Args[0], *Args[1], S.Log.Num(), *Path);
				return;
			}
			const int64 Total = static_cast<int64>(FCString::Atoi(*Args[1])) * 1440;
			FVillageLife Sim(FCString::Atoi(*Args[0]));
			if (Split >= 0)
			{
				FVillageLife First(FCString::Atoi(*Args[0]));
				First.Run(Split);
				const bool bLoaded = Sim.LoadState(First.SaveState());
				Sim.Log = First.Log;
				Sim.Run(Total - Split);
				UE_LOG(LogVillageLife, Log, TEXT("[village.LifeSim] split at minute %lld, state %s"), Split, bLoaded ? TEXT("restored") : TEXT("NOT restored"));
			}
			else
			{
				Sim.Run(Total);
			}
			const FString Path = FString::Join(PathParts, TEXT(" "));
			FFileHelper::SaveStringToFile(Sim.CanonicalLog(), *Path, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
			UE_LOG(LogVillageLife, Log, TEXT("[village.LifeSim] seed %s, %s days: %d entries -> %s"), *Args[0], *Args[1], Sim.Log.Num(), *Path);
		}));
}

// ---------------------------------------------------------------------------------------------------------------------
FVillageLife::FRel& FVillageLife::FVillager::R(const FString& Other)
{
	for (TPair<FString, FRel>& P : Rel)
	{
		if (P.Key == Other)
		{
			return P.Value;
		}
	}
	return Rel.Add_GetRef(TPair<FString, FRel>(Other, FRel())).Value;
}

const FVillageLife::FRel* FVillageLife::FVillager::FindRel(const FString& Other) const
{
	for (const TPair<FString, FRel>& P : Rel)
	{
		if (P.Key == Other)
		{
			return &P.Value;
		}
	}
	return nullptr;
}

bool FVillageLife::DataLoaded() { return Data().Root.IsValid(); }

TArray<FString> FVillageLife::AllVillagers(bool bInGameOnly)
{
	TArray<FString> Out;
	if (!DataLoaded())
	{
		return Out;
	}
	for (const FString& N : Data().VillagerOrder)
	{
		bool bInGame = true;
		Data().Obj(TEXT("villagers"))->GetObjectField(N)->TryGetBoolField(TEXT("in_game"), bInGame);
		if (bInGame || !bInGameOnly)
		{
			Out.Add(N);
		}
	}
	return Out;
}

bool FVillageLife::PlacePos(const FString& Place, double& X, double& Y)
{
	const TArray<double>* P = DataLoaded() ? Data().PlaceXY.Find(Place) : nullptr;
	if (!P)
	{
		return false;
	}
	X = (*P)[0];
	Y = (*P)[1];
	return true;
}

double FVillageLife::MoodSpeed(const FString& Mood)
{
	double S = 1.0;
	if (DataLoaded())
	{
		Data().Obj(TEXT("mood_effects"))->GetObjectField(TEXT("speed"))->TryGetNumberField(Mood, S);
	}
	return S;
}

bool FVillageLife::JudgeToEvent(const FString& Sentiment, double& Desirability, double& Threat)
{
	const TSharedPtr<FJsonObject>* O = nullptr;
	if (!DataLoaded() || !Data().Obj(TEXT("judge_to_event"))->TryGetObjectField(Sentiment, O))
	{
		return false;
	}
	Desirability = (*O)->GetNumberField(TEXT("desirability"));
	Threat = (*O)->GetNumberField(TEXT("threat"));
	return true;
}

const TCHAR* FVillageLife::EmotionName(int32 Index)
{
	return GEmoNames[Index];
}

FVillageLife::FVillageLife(int32 InSeed, const TArray<FString>& Names, int32 FirstDay)
	: Seed(InSeed)
{
	if (!DataLoaded())
	{
		return;
	}
	Order = Names.Num() > 0 ? Names : AllVillagers(false);
	const TSharedPtr<FJsonObject>& Vs = Data().Obj(TEXT("villagers"));
	for (const FString& N : Order)
	{
		const TSharedPtr<FJsonObject> D = Vs->GetObjectField(N);
		FVillager Vil;
		Vil.Name = N;
		Vil.Home = D->GetStringField(TEXT("home"));
		Vil.Work = D->GetStringField(TEXT("work"));
		for (const TPair<FString, TSharedPtr<FJsonValue>>& T : D->GetObjectField(TEXT("traits"))->Values)
		{
			Vil.Traits.Add(T.Key, T.Value->AsNumber());
		}
		D->TryGetStringArrayField(TEXT("interests"), Vil.Interests);
		const TSharedPtr<FJsonObject>* ValuesObj = nullptr;
		if (D->TryGetObjectField(TEXT("values"), ValuesObj))
		{
			for (const TPair<FString, TSharedPtr<FJsonValue>>& T : (*ValuesObj)->Values)
			{
				Vil.Values.Add(T.Key, T.Value->AsNumber());
			}
		}
		D->TryGetStringArrayField(TEXT("guards"), Vil.Guards);
		Vil.Wake = D->GetNumberField(TEXT("wake"));
		Vil.Bed = D->GetNumberField(TEXT("bed"));
		const TArray<TSharedPtr<FJsonValue>>* WH = nullptr;
		if (D->TryGetArrayField(TEXT("work_hours"), WH) && WH->Num() == 2)
		{
			Vil.bHasWork = true;
			Vil.WorkFrom = (*WH)[0]->AsNumber();
			Vil.WorkTo = (*WH)[1]->AsNumber();
		}
		const TArray<double>& P = Data().PlaceXY[Vil.Home];
		Vil.Pos[0] = P[0];
		Vil.Pos[1] = P[1];
		for (int32 n = 0; n < 3; ++n)
		{
			Vil.Needs[n] = Data().Num(TEXT("needs"), GNeedNames[n], TEXT("start"));
		}
		Vil.Place = Vil.Home;
		Vil.WakeToday = Vil.Wake;
		Vil.BedToday = Vil.Bed;
		V.Add(N, Vil);
	}
	Minute = static_cast<int64>(FirstDay - 1) * 1440 + 4 * 60;
	for (const FString& N : Order)
	{
		StartDay(V[N]);
	}
}

double FVillageLife::Rnd(const TArray<FString>& Keys) const
{
	return Hash01(FString::FromInt(Seed) + TEXT("|") + FString::Join(Keys, TEXT("|")));
}

void FVillageLife::Emit(const FString& Who, const FString& Kind, const TArray<TPair<FString, FString>>& Fields)
{
	FLogEntry E;
	E.Minute = Minute;
	E.Who = Who;
	E.Kind = Kind;
	E.Fields = Fields;
	Log.Add(MoveTemp(E));
}

const double* FVillageLife::PosOf(const FString& Name) const
{
	if (const FVillager* Vil = V.Find(Name))
	{
		return Vil->Pos;
	}
	for (const TPair<FString, TArray<double>>& S : Sources)
	{
		if (S.Key == Name)
		{
			return S.Value.GetData();
		}
	}
	return nullptr;
}

void FVillageLife::SetSource(const FString& Name, const double* XY)
{
	for (int32 i = 0; i < Sources.Num(); ++i)
	{
		if (Sources[i].Key == Name)
		{
			if (XY)
			{
				Sources[i].Value.SetNum(2);
				Sources[i].Value[0] = XY[0];
				Sources[i].Value[1] = XY[1];
			}
			else
			{
				Sources.RemoveAt(i);
			}
			return;
		}
	}
	if (XY)
	{
		TArray<double> P;
		P.Add(XY[0]);
		P.Add(XY[1]);
		Sources.Add(TPair<FString, TArray<double>>(Name, P));
	}
}

// ---------- the day ----------
void FVillageLife::StartDay(FVillager& Vil)
{
	const FLifeData& D = Data();
	const int32 Dd = Day();
	Vil.WakeToday = Vil.Wake + D.Num(TEXT("day"), TEXT("wake_jitter_minutes")) / 60.0 * (Rnd({TEXT("wake"), Vil.Name, I(Dd)}) * 2 - 1);
	Vil.BedToday = Vil.Bed + D.Num(TEXT("day"), TEXT("bed_jitter_minutes")) / 60.0 * (Rnd({TEXT("bed"), Vil.Name, I(Dd)}) * 2 - 1);
	const double Roll = (Rnd({TEXT("mood"), Vil.Name, I(Dd)}) * 2 - 1) * D.Num(TEXT("day"), TEXT("mood_roll")) * (1.3 - Vil.Trait(TEXT("stability")));
	Vil.DayBase = D.Num(TEXT("day"), TEXT("mood_carry")) * Vil.DayBase + Roll;
	Vil.SleepAdj = 0.0;
	for (int32 i = 0; i < Vil.Beliefs.Num();) // a belief not supported again last night fades (spec TH2)
	{
		FBelief& B = Vil.Beliefs[i].Value;
		if (B.Day < Day() - 1)
		{
			B.Strength = FMath::Max(0.0, B.Strength - Data().Num(TEXT("thoughts"), TEXT("fade")));
			if (B.Strength <= 0.0)
			{
				Vil.Beliefs.RemoveAt(i);
				continue;
			}
		}
		++i;
	}
	const FString W = Weather();
	const double WMood = D.Obj(TEXT("weather"))->GetObjectField(TEXT("kinds"))->GetObjectField(W)->GetNumberField(TEXT("mood")) * (1.3 - Vil.Trait(TEXT("stability")));
	Vil.DayMood = Vil.DayBase + WMood;
	if (FMath::Abs(WMood) >= FMath::Abs(Roll) && FMath::Abs(WMood) > 0.08)
	{
		Vil.DayCause = (WMood > 0 ? TEXT("enjoying the ") : TEXT("dreary ")) + D.Obj(TEXT("weather"))->GetObjectField(TEXT("kinds"))->GetObjectField(W)->GetStringField(TEXT("noun"));
	}
	else
	{
		Vil.DayCause = Roll > 0.12 ? TEXT("a good start to the day") : (Roll < -0.12 ? TEXT("a bad start to the day") : TEXT(""));
	}
}

// ---------- thoughts (stage D1, spec TH1-TH3) ----------
namespace
{
	const FString ReflectFile = TEXT("prompts/reflect.json");
	bool KnownClaim(const FString& C)
	{
		TArray<FString> Claims;
		VillageData::Json(ReflectFile)->TryGetStringArrayField(TEXT("claims"), Claims);
		return Claims.Contains(C);
	}
	/** Python's a // b for integers (rounds toward minus infinity). */
	int64 FloorDiv(int64 A, int64 B) { return A >= 0 ? A / B : -((-A + B - 1) / B); }
}

const FVillageLife::FBelief* FVillageLife::FVillager::FindBelief(const FString& Claim) const
{
	for (const TPair<FString, FBelief>& B : Beliefs)
	{
		if (B.Key == Claim)
		{
			return &B.Value;
		}
	}
	return nullptr;
}

namespace
{
	FVillageLife::FBelief& SetBelief(TArray<TPair<FString, FVillageLife::FBelief>>& Beliefs, const FString& Claim)
	{
		for (TPair<FString, FVillageLife::FBelief>& B : Beliefs)
		{
			if (B.Key == Claim)
			{
				return B.Value; // an existing key keeps its place, as in a Python dict
			}
		}
		return Beliefs.Add_GetRef(TPair<FString, FVillageLife::FBelief>(Claim, FVillageLife::FBelief())).Value;
	}
}

void FVillageLife::ApplyReflection(const FString& Name, const FReflection& R, const TArray<FString>& Memories, const TMap<FString, FString>& Names, int64 At)
{
	FVillager* VilP = V.Find(Name);
	if (!VilP || !DataLoaded())
	{
		return;
	}
	FVillager& Vil = *VilP;
	const FLifeData& D = Data();
	const TSharedPtr<FJsonObject> Th = D.Obj(TEXT("thoughts"));
	const int64 Night = FloorDiv((At < 0 ? Minute : At) - 4 * 60, 1440) + 1; // days start at 04:00
	for (int32 i = 0; i < FMath::Min(4, R.Beliefs.Num()); ++i)
	{
		const FProposedBelief& B = R.Beliefs[i];
		if (!KnownClaim(B.Claim) || B.Evidence < 1 || B.Evidence > Memories.Num())
		{
			continue;
		}
		const double Want = Clamp(B.Strength, 0.0, 1.0);
		const FBelief* Old = Vil.FindBelief(B.Claim);
		const double Cur = Old ? Old->Strength : 0.0;
		const double New = Cur + VillageData::Num(Th, TEXT("max_move"), LifeFile) * (Want - Cur);
		if (New < VillageData::Num(Th, TEXT("min_strength"), LifeFile)) // argued down to nothing (spec TH8)
		{
			const int32 Idx = Vil.Beliefs.IndexOfByPredicate([&B](const TPair<FString, FBelief>& P) { return P.Key == B.Claim; });
			if (Idx != INDEX_NONE)
			{
				Vil.Beliefs.RemoveAt(Idx);
				Emit(Name, TEXT("belief_dropped"), {{TEXT("claim"), B.Claim}});
			}
			continue;
		}
		FBelief& Nb = SetBelief(Vil.Beliefs, B.Claim);
		Nb.Strength = New;
		Nb.Evidence = Memories[B.Evidence - 1];
		Nb.Day = static_cast<int32>(Night);
		Emit(Name, TEXT("belief"), {{TEXT("claim"), B.Claim}, {TEXT("strength"), F(New)}, {TEXT("evidence"), Nb.Evidence}});
	}
	const FString Target = VillagerNamed(R.Target, Names);
	const TSharedPtr<FJsonObject>* ItSpec = nullptr;
	if (VillageData::Obj(Th, TEXT("intentions"), LifeFile)->TryGetObjectField(R.Verb, ItSpec)
		&& PlanFits(Vil, (*ItSpec)->HasField(TEXT("requires")) ? (*ItSpec)->GetStringField(TEXT("requires")) : FString(TEXT("any")))
		&& (R.Verb != TEXT("warn") || (!Target.IsEmpty() && V.Contains(Target) && Target != Name)))
	{
		Vil.bHasIntention = true;
		Vil.Intention.Verb = R.Verb;
		Vil.Intention.Target = R.Verb == TEXT("warn") ? Target : FString();
		Vil.Intention.Reason = R.Reason.Left(120);
		Vil.Intention.Until = Night * 1440 + 4 * 60 + 1440; // through the next day, to 04:00 after it
		Emit(Name, TEXT("intention"), {{TEXT("verb"), Vil.Intention.Verb}, {TEXT("target"), Vil.Intention.Target}, {TEXT("reason"), Vil.Intention.Reason}});
	}
	else
	{
		Vil.bHasIntention = false;
	}
}

TArray<FVillageLife::FProposedBelief> FVillageLife::ProposeFromReadings(const TArray<FString>& Readings, int32 NumMemories, const TArray<int32>& MemDays, int32 Night)
{
	TArray<FProposedBelief> Out;
	if (!DataLoaded())
	{
		return Out;
	}
	const TSharedPtr<FJsonObject> Th = Data().Obj(TEXT("thoughts"));
	const TArray<TSharedPtr<FJsonValue>>& Pm = Th->GetArrayField(TEXT("per_memory"));
	const double First = Pm[0]->AsNumber(), More = Pm[1]->AsNumber();
	const double HalfLife = Th->GetNumberField(TEXT("memory_half_life_days"));
	const double Oppose = Th->GetNumberField(TEXT("oppose"));
	TArray<FString> Against, For;
	Th->GetObjectField(TEXT("sides"))->TryGetStringArrayField(TEXT("against"), Against);
	Th->GetObjectField(TEXT("sides"))->TryGetStringArrayField(TEXT("for"), For);
	struct FSeen { int32 Num; double W; };
	TArray<TPair<FString, TArray<FSeen>>> Seen;
	for (int32 i = 0; i < FMath::Min(Readings.Num(), NumMemories); ++i)
	{
		if (!KnownClaim(Readings[i]))
		{
			continue;
		}
		const double W = (MemDays.Num() <= i || Night < 0) ? 1.0 : std::pow(0.5, FMath::Max(0, Night - MemDays[i]) / HalfLife);
		TPair<FString, TArray<FSeen>>* S = Seen.FindByPredicate([&](const TPair<FString, TArray<FSeen>>& P) { return P.Key == Readings[i]; });
		if (!S)
		{
			S = &Seen.Add_GetRef(TPair<FString, TArray<FSeen>>(Readings[i], TArray<FSeen>()));
		}
		S->Value.Add({i + 1, W});
	}
	double TotalAgainst = 0.0, TotalFor = 0.0;
	for (const TPair<FString, TArray<FSeen>>& S : Seen)
	{
		for (const FSeen& X : S.Value)
		{
			if (Against.Contains(S.Key)) { TotalAgainst += X.W; }
			else if (For.Contains(S.Key)) { TotalFor += X.W; }
		}
	}
	for (const TPair<FString, TArray<FSeen>>& S : Seen)
	{
		int32 Bi = 0;
		for (int32 j = 1; j < S.Value.Num(); ++j)
		{
			if (S.Value[j].W > S.Value[Bi].W)
			{
				Bi = j;
			}
		}
		double Rest = 0.0;
		for (int32 j = 0; j < S.Value.Num(); ++j)
		{
			if (j != Bi)
			{
				Rest += S.Value[j].W;
			}
		}
		double Str = First * S.Value[Bi].W + More * Rest;
		if (Against.Contains(S.Key)) { Str -= Oppose * TotalFor; }
		else if (For.Contains(S.Key)) { Str -= Oppose * TotalAgainst; }
		Out.Add({S.Key, FMath::Min(1.0, FMath::Max(0.0, Str)), S.Value[Bi].Num});
	}
	return Out;
}

const FVillageLife::FIntention* FVillageLife::CurIntention(const FVillager& Vil) const
{
	return Vil.bHasIntention && Minute < Vil.Intention.Until ? &Vil.Intention : nullptr;
}

FString FVillageLife::VillagerNamed(const FString& Said, const TMap<FString, FString>& Names) const
{
	FString K = Said.TrimStartAndEnd().ToLower();
	if (K.StartsWith(TEXT("the ")))
	{
		K = K.RightChop(4);
	}
	if (K.IsEmpty())
	{
		return FString();
	}
	for (const FString& Id : Order)
	{
		const FString* N = Names.Find(Id);
		if (K == Id || (N && K == N->ToLower()))
		{
			return Id;
		}
	}
	return FString();
}

bool FVillageLife::PlanFits(const FVillager& Vil, const FString& Requires) const
{
	const TSharedPtr<FJsonObject> Eff = Data().Obj(TEXT("thoughts"))->GetObjectField(TEXT("effects"));
	auto Has = [&Eff](const FString& C, const TCHAR* K)
	{
		const TSharedPtr<FJsonObject>* E = nullptr;
		return Eff->TryGetObjectField(C, E) && (*E)->HasField(K);
	};
	if (Requires == TEXT("against"))
	{
		for (const TPair<FString, FBelief>& B : Vil.Beliefs)
		{
			if (Has(B.Key, TEXT("fear_floor")) || Has(B.Key, TEXT("affection_ceiling")))
			{
				return true;
			}
		}
		return false;
	}
	if (Requires == TEXT("unafraid"))
	{
		for (const TPair<FString, FBelief>& B : Vil.Beliefs)
		{
			if (Has(B.Key, TEXT("fear_floor")))
			{
				return false;
			}
		}
		return true;
	}
	return Vil.Beliefs.Num() > 0;
}

void FVillageLife::BeliefEffects(FVillager& Vil)
{
	if (Vil.Beliefs.Num() == 0)
	{
		return;
	}
	const TSharedPtr<FJsonObject> Th = Data().Obj(TEXT("thoughts"));
	const TSharedPtr<FJsonObject> Eff = Th->GetObjectField(TEXT("effects"));
	double FearFloor = 0.0, AffFloor = 0.0, AffCeil = 0.0;
	bool bAffFloor = false, bAffCeil = false;
	for (const TPair<FString, FBelief>& B : Vil.Beliefs)
	{
		const TSharedPtr<FJsonObject>* E = nullptr;
		if (!Eff->TryGetObjectField(B.Key, E))
		{
			continue;
		}
		double X = 0.0;
		if ((*E)->TryGetNumberField(TEXT("fear_floor"), X))
		{
			FearFloor = FMath::Max(FearFloor, X * B.Value.Strength);
		}
		if ((*E)->TryGetNumberField(TEXT("affection_floor"), X))
		{
			AffFloor = bAffFloor ? FMath::Max(AffFloor, X * B.Value.Strength) : X * B.Value.Strength;
			bAffFloor = true;
		}
		if ((*E)->TryGetNumberField(TEXT("affection_ceiling"), X))
		{
			AffCeil = bAffCeil ? FMath::Min(AffCeil, X * B.Value.Strength) : X * B.Value.Strength;
			bAffCeil = true;
		}
	}
	if (FearFloor <= 0.0 && !bAffFloor && !bAffCeil)
	{
		return;
	}
	FRel& R = Vil.R(TEXT("player"));
	if (R.Fear < FearFloor)
	{
		R.Fear = FearFloor;
	}
	if (bAffFloor && R.Affection < AffFloor)
	{
		R.Affection = AffFloor;
	}
	if (bAffCeil && R.Affection > AffCeil)
	{
		R.Affection = AffCeil;
	}
}

double FVillageLife::PlanFear(const FVillager& Vil, const FString& Other) const
{
	// spec TH3/TH7: a plan to keep away counts as fear of the player only while shyness outweighs resolve (personality and mood)
	const FIntention* It = Other == TEXT("player") ? CurIntention(Vil) : nullptr;
	if (!It)
	{
		return 0.0;
	}
	const TSharedPtr<FJsonObject> Th = Data().Obj(TEXT("thoughts"));
	double Keep = 0.0;
	if (!Th->GetObjectField(TEXT("intentions"))->GetObjectField(It->Verb)->TryGetNumberField(TEXT("keep_away_fear"), Keep))
	{
		return 0.0;
	}
	const TSharedPtr<FJsonObject> Rs = Th->GetObjectField(TEXT("resolve"));
	const TSharedPtr<FJsonObject> Sh = Th->GetObjectField(TEXT("shyness"));
	const double Resolve = Rs->GetNumberField(TEXT("bravery")) * Vil.Trait(TEXT("bravery")) + Rs->GetNumberField(TEXT("temper_anger")) * Vil.Trait(TEXT("temper")) * Vil.Emo[2];
	const double Shy = Sh->GetNumberField(TEXT("timidity")) * (1.0 - Vil.Trait(TEXT("bravery"))) + Sh->GetNumberField(TEXT("fear")) * Vil.Emo[3];
	return Shy > Resolve ? Keep : 0.0;
}

void FVillageLife::Warn(FVillager& Teller, FVillager& Listener, const FIntention& It)
{
	Emit(Teller.Name, TEXT("warns"), {{TEXT("target"), Listener.Name}, {TEXT("reason"), It.Reason}});
	const double K = Data().Num(TEXT("thoughts"), TEXT("warn_strength"));
	for (const TPair<FString, FBelief>& B : Teller.Beliefs)
	{
		const double S = B.Value.Strength * K;
		const FBelief* Has = Listener.FindBelief(B.Key);
		if (S > (Has ? Has->Strength : 0.0))
		{
			const FString Ev = Teller.Name + TEXT(" told me: ") + B.Value.Evidence;
			FBelief& Nb = SetBelief(Listener.Beliefs, B.Key);
			Nb.Strength = S;
			Nb.Evidence = Ev;
			Nb.Day = Day();
			Emit(Listener.Name, TEXT("belief"), {{TEXT("claim"), B.Key}, {TEXT("strength"), F(S)}, {TEXT("evidence"), Ev}});
		}
	}
}

FString FVillageLife::Weather(int32 ForDay) const
{
	const int32 Dd = ForDay < 0 ? Day() : ForDay;
	double X = Rnd({TEXT("weather"), I(Dd)});
	FString Name;
	for (const TPair<FString, TSharedPtr<FJsonValue>>& K : Data().Obj(TEXT("weather"))->GetObjectField(TEXT("kinds"))->Values)
	{
		Name = K.Key;
		X -= K.Value->AsObject()->GetNumberField(TEXT("odds"));
		if (X < 0)
		{
			return Name;
		}
	}
	return Name;
}

void FVillageLife::OnWake(FVillager& Vil)
{
	if (Vil.Needs[0] < Data().Num(TEXT("day"), TEXT("poor_sleep_energy")))
	{
		Vil.SleepAdj = -0.25;
		Vil.DayMood += Vil.SleepAdj;
		Vil.DayCause = TEXT("a poor night's sleep");
	}
	Emit(Vil.Name, TEXT("wake"), {{TEXT("hour"), F(Round2(Hour()))}});
}

// ---------- events and appraisal ----------
void FVillageLife::Event(const FString& Source, const FString& Target, double Desirability, double Threat, const FString& What, const FString& About)
{
	const FLifeData& D = Data();
	const double* TPos = PosOf(Target);
	double TP[2] = {0.0, 0.0};
	const bool bHasT = TPos != nullptr;
	if (bHasT)
	{
		TP[0] = TPos[0];
		TP[1] = TPos[1];
	}
	Emit(Target, TEXT("event"), {{TEXT("source"), Source}, {TEXT("what"), What}, {TEXT("desirability"), F(Desirability)}, {TEXT("threat"), F(Threat)}});
	for (const FString& N : Order)
	{
		FVillager& Vil = V[N];
		if (Vil.Name == Source)
		{
			continue;
		}
		double K = 0.0;
		if (Vil.Name == Target)
		{
			K = 1.0;
		}
		else if (bHasT && !Vil.bAsleep && Dist(Vil.Pos, TP) <= D.Num(TEXT("appraisal"), TEXT("witness_radius")))
		{
			K = D.Num(TEXT("appraisal"), TEXT("witness_scale"));
		}
		else
		{
			continue;
		}
		Appraise(Vil, Source, Desirability * K, Threat * K, FString(), About);
	}
}

void FVillageLife::Appraise(FVillager& Vil, const FString& Source, double Desirability, double Threat, const FString& Cause, const FString& About)
{
	const FLifeData& D = Data();
	auto A = [&D](const TCHAR* K) { return D.Num(TEXT("appraisal"), K); };
	if (Desirability > 0)
	{
		Feel(Vil, 0, Desirability * A(TEXT("joy_per_desirability")), !Source.IsEmpty() ? Source : (!Cause.IsEmpty() ? Cause : FString(TEXT("something good"))), FString(), About);
		if (!Source.IsEmpty())
		{
			Affect(Vil, Source, Desirability * A(TEXT("affection_per_desirability")));
			const double Relief = Desirability * A(TEXT("relief_per_desirability")); // spec TH8: kindness from someone reassures
			if (Vil.EmoSource[3] == Source)
			{
				Vil.Emo[3] = FMath::Max(0.0, Vil.Emo[3] - Relief);
			}
			if (FRel* R = const_cast<FRel*>(Vil.FindRel(Source)))
			{
				R->Fear = FMath::Max(0.0, R->Fear - Relief);
			}
		}
	}
	else if (Desirability < 0)
	{
		const double Loss = -Desirability;
		if (!Source.IsEmpty())
		{
			Feel(Vil, 2, Loss * (A(TEXT("anger_base")) + A(TEXT("anger_per_temper")) * Vil.Trait(TEXT("temper"))), Source, FString(), About);
			Affect(Vil, Source, -Loss * A(TEXT("affection_per_desirability")));
		}
		else
		{
			Feel(Vil, 1, Loss * A(TEXT("sadness_per_loss")), !Cause.IsEmpty() ? Cause : FString(TEXT("something bad")), FString(), About);
		}
	}
	if (Threat > 0)
	{
		const double Timid = 1.2 - Vil.Trait(TEXT("bravery"));
		Feel(Vil, 3, Threat * A(TEXT("fear_per_threat")) * Timid, !Source.IsEmpty() ? Source : FString(TEXT("danger")), FString(), About);
		if (!Source.IsEmpty())
		{
			Feel(Vil, 2, Threat * A(TEXT("anger_per_threat_bravery")) * Vil.Trait(TEXT("bravery")), Source, FString(), About); // fight or flight
			FRel& R = Vil.R(Source);
			R.Fear = Clamp(R.Fear + Threat * A(TEXT("relationship_fear_per_threat")) * Timid, 0.0, 1.0);
		}
	}
	Vil.bForceDecide = true;
}

void FVillageLife::Feel(FVillager& Vil, int32 Emo, double Amount, const FString& Source, const FString& Cause, const FString& About)
{
	Vil.Emo[Emo] = Clamp(Vil.Emo[Emo] + Amount, 0.0, 1.0);
	Vil.EmoSource[Emo] = Source;
	Vil.EmoCause[Emo] = Cause;
	if (Amount > 0.0)
	{
		Vil.EmoAbout[Emo] = About;
	}
}

int32 FVillageLife::MemoryImportance(int32 Judged, double Moved)
{
	if (!DataLoaded())
	{
		return Judged;
	}
	const double Per = Data().Obj(TEXT("appraisal_rules"))->GetNumberField(TEXT("importance_per_stir"));
	return FMath::Min(10, FMath::Max(Judged, static_cast<int32>(Per * Moved + 0.5)));
}

double FVillageLife::LineEvent(const FString& Source, const FString& Target, const FString& Sentiment, const FString& Act, const FString& About, const FString& Judgement,
	double MessengerShare)
{
	FVillager* VilP = V.Find(Target);
	if (!VilP || !DataLoaded())
	{
		return 0.0;
	}
	const bool bVillagerLine = V.Contains(Source);
	const FRel* BeforeRelation = VilP->FindRel(Source);
	const double BeforeAffection = BeforeRelation ? BeforeRelation->Affection : 0.0;
	double Before[FVillager::NumEmo];
	for (int32 k = 0; k < FVillager::NumEmo; ++k)
	{
		Before[k] = VilP->Emo[k];
	}
	const FLifeData& D = Data();
	Emit(Target, TEXT("line"), {{TEXT("source"), Source}, {TEXT("act"), Act}, {TEXT("about"), About}, {TEXT("judgement"), Judgement}});
	double Des = 0.0, Thr = 0.0;
	if (JudgeToEvent(Sentiment, Des, Thr) && (Des != 0.0 || Thr != 0.0))
	{
		Event(Source, Target, Des, Thr, Act + TEXT(" ") + About, About);
	}
	FVillager& Vil = V[Target];
	const TSharedPtr<FJsonObject>& AR = D.Obj(TEXT("appraisal_rules"));
	const double* CareP = Vil.Values.Find(About);
	const double Care = CareP ? *CareP : 0.0;
	FString ActWord = Act, AboutWord = About;
	AR->GetObjectField(TEXT("act_words"))->TryGetStringField(Act, ActWord);
	AR->GetObjectField(TEXT("about_words"))->TryGetStringField(About, AboutWord);
	const FString Who = Source == TEXT("player") ? TEXT("the ") + Source : Source;
	const FString Cause = Who + TEXT(" ") + ActWord + TEXT(" ") + AboutWord;
	for (const TSharedPtr<FJsonValue>& RV : AR->GetArrayField(TEXT("rules")))
	{
		const TSharedPtr<FJsonObject> R = RV->AsObject();
		TArray<FString> Acts;
		R->TryGetStringArrayField(TEXT("acts"), Acts);
		FString Judge;
		double MinCare = 0.0;
		R->TryGetNumberField(TEXT("min_care"), MinCare);
		if (!Acts.Contains(Act) || (R->TryGetStringField(TEXT("judgement"), Judge) && Judgement != Judge) || Care < MinCare)
		{
			continue;
		}
		TArray<FString> Sentiments;
		if (R->TryGetStringArrayField(TEXT("sentiments"), Sentiments) && !Sentiments.Contains(Sentiment))
		{
			continue; // spec F8: a deed is thanked only if it did the villager good
		}
		bool bGuarded = false;
		if (R->TryGetBoolField(TEXT("guarded"), bGuarded) && bGuarded && !Vil.Guards.Contains(About))
		{
			continue;
		}
		double Amount = R->GetNumberField(TEXT("base")) + R->GetNumberField(TEXT("per_care")) * Care;
		FString Trait;
		if (R->TryGetStringField(TEXT("trait"), Trait))
		{
			Amount *= Vil.Trait(*Trait);
		}
		if (R->TryGetStringField(TEXT("trait_inverse"), Trait))
		{
			Amount *= 1.0 - Vil.Trait(*Trait);
		}
		const int32 E = EmoIndex(R->GetStringField(TEXT("feel")));
		if (Amount > 0.0 && E != INDEX_NONE)
		{
			Feel(Vil, E, Amount, Source, Cause, About);
		}
		double Aff = 0.0;
		R->TryGetNumberField(TEXT("affection"), Aff);
		double PerCare = 0.0;
		if (bVillagerLine && R->TryGetNumberField(TEXT("villager_affection_per_care"), PerCare))
		{
			Aff += PerCare * Care;
		}
		if (Aff != 0.0)
		{
			Affect(Vil, Source, Aff);
		}
	}
	if (bVillagerLine && MessengerShare > 0.0)
	{
		const FRel* AfterRelation = Vil.FindRel(Source);
		const double Change = (AfterRelation ? AfterRelation->Affection : 0.0) - BeforeAffection;
		if (Change != 0.0)
		{
			FRel& Messenger = Vil.R(TEXT("player"));
			Messenger.Affection = Clamp(Messenger.Affection + MessengerShare * Change, -1.0, 1.0);
		}
	}
	Vil.bForceDecide = true;
	double Moved = 0.0;
	for (int32 k = 0; k < FVillager::NumEmo; ++k)
	{
		Moved += FMath::Max<double>(0.0, Vil.Emo[k] - Before[k]);
	}
	return Moved;
}

void FVillageLife::Affect(FVillager& Vil, const FString& Other, double Amount)
{
	FRel& R = Vil.R(Other);
	R.Affection = Clamp(R.Affection + Amount * (1.0 - FMath::Abs(R.Affection)), -1.0, 1.0);
}

// ---------- mood ----------
void FVillageLife::UpdateMood(FVillager& Vil)
{
	const FLifeData& D = Data();
	auto M = [&D](const TCHAR* K) { return D.Num(TEXT("moods"), K); };
	const double* E = Vil.Emo;
	static const double Floors[3] = {40.0, 40.0, 20.0};
	double Stress = -1e300;
	for (int32 n = 0; n < 3; ++n)
	{
		Stress = FMath::Max(Stress, Clamp(1.0 - Vil.Needs[n] / Floors[n], 0.0, 1.0));
	}
	Vil.Mood = Clamp(Vil.DayMood + 0.6 * (E[0] - E[1]) - 0.4 * E[2] - 0.4 * E[3] - 0.3 * Stress
		+ 0.3 * (E[4] + E[5]) - 0.3 * (E[6] + E[7]), -1.0, 1.0);
	auto Why = [&Vil](int32 Emo, const FString& Default) { return Default + (Vil.EmoCause[Emo].IsEmpty() ? FString() : TEXT(" (") + Vil.EmoCause[Emo] + TEXT(")")); };
	auto CauseOr = [&Vil](int32 Emo, const FString& Default) { return Vil.EmoCause[Emo].IsEmpty() ? Default : Vil.EmoCause[Emo]; };
	FString Label, Cause;
	if (E[3] >= M(TEXT("scared_fear")))
	{
		Label = TEXT("scared");
		Cause = Why(3, TEXT("afraid of ") + Vil.EmoSource[3]);
	}
	else if (E[2] >= M(TEXT("irritable_anger")))
	{
		Label = TEXT("irritable");
		Cause = Why(2, TEXT("angry at ") + Vil.EmoSource[2]);
	}
	else if (E[7] >= M(TEXT("hurt_hurt")))
	{
		Label = TEXT("hurt");
		Cause = CauseOr(7, TEXT("hurt by ") + Vil.EmoSource[7]);
	}
	else if (E[6] >= M(TEXT("uneasy_worry")))
	{
		Label = TEXT("uneasy");
		Cause = CauseOr(6, TEXT("uneasy"));
	}
	else if (Vil.Needs[0] <= M(TEXT("tired_energy")))
	{
		Label = TEXT("tired");
		Cause = TEXT("low on energy");
	}
	else if (E[1] >= M(TEXT("sad_sadness")) || Vil.Mood <= M(TEXT("sad_mood")))
	{
		Label = TEXT("sad");
		Cause = E[1] >= M(TEXT("sad_sadness")) ? TEXT("sad about ") + Vil.EmoSource[1] : LowCause(Vil, Stress, Floors);
	}
	else if (E[5] >= M(TEXT("grateful_gratitude")))
	{
		Label = TEXT("grateful");
		Cause = CauseOr(5, TEXT("grateful to ") + Vil.EmoSource[5]);
	}
	else if (E[4] >= M(TEXT("proud_pride")))
	{
		Label = TEXT("proud");
		Cause = CauseOr(4, TEXT("proud"));
	}
	else if (Vil.Mood >= M(TEXT("cheerful_mood")))
	{
		Label = TEXT("cheerful");
		Cause = E[0] > 0.15 ? TEXT("happy about ") + Vil.EmoSource[0] : (!Vil.DayCause.IsEmpty() ? Vil.DayCause : FString(TEXT("a good day")));
	}
	else
	{
		Label = TEXT("content");
	}
	if (Label != Vil.MoodLabel)
	{
		Emit(Vil.Name, TEXT("mood"), {{TEXT("mood"), Label}, {TEXT("cause"), Cause}});
	}
	Vil.MoodLabel = Label;
	Vil.MoodCause = Cause;
}

FString FVillageLife::LowCause(const FVillager& Vil, double Stress, const double* Floors) const
{
	if (Stress > 0.3)
	{
		int32 Worst = 0;
		for (int32 n = 1; n < 3; ++n)
		{
			if (Vil.Needs[n] / Floors[n] < Vil.Needs[Worst] / Floors[Worst])
			{
				Worst = n;
			}
		}
		static const TCHAR* Names[3] = {TEXT("exhausted"), TEXT("hungry"), TEXT("lonely")};
		return Names[Worst];
	}
	return !Vil.DayCause.IsEmpty() ? Vil.DayCause : FString(TEXT("a bad day"));
}

// ---------- utility ----------
bool FVillageLife::Night(const FVillager& Vil) const { return InWindow(Hour(), Vil.BedToday, Vil.WakeToday); }

double FVillageLife::PlacePenalty(const FVillager& Vil, const FString& Place) const
{
	const FLifeData& D = Data();
	const double W = D.Num(TEXT("utility"), TEXT("place_dislike_penalty"));
	const double Tol = D.Num(TEXT("utility"), TEXT("dislike_tolerance"));
	const double* PP = D.PlaceXY[Place].GetData();
	double Pen = 0.0;
	TArray<FString> Others = Order;
	for (const TPair<FString, TArray<double>>& S : Sources)
	{
		Others.Add(S.Key);
	}
	for (const FString& Other : Others)
	{
		const FRel* R = Vil.FindRel(Other);
		if (Other == Vil.Name || !R)
		{
			continue;
		}
		const double* OP = PosOf(Other);
		const FVillager* OV = V.Find(Other);
		if (!OP || (OV && OV->bAsleep))
		{
			continue;
		}
		if (Dist(OP, PP) <= NearPlaceCm)
		{
			Pen += W * (FMath::Max(R->Fear, PlanFear(Vil, Other)) + FMath::Max(0.0, -R->Affection - Tol));
		}
	}
	return Pen;
}

double FVillageLife::CompanyAt(const FVillager& Vil, const FString& Place) const
{
	const double W = Data().Num(TEXT("utility"), TEXT("company_pull"));
	const double* PP = Data().PlaceXY[Place].GetData();
	double Pull = 0.0;
	TArray<FString> Others = Order;
	for (const TPair<FString, TArray<double>>& S : Sources)
	{
		Others.Add(S.Key);
	}
	for (const FString& Other : Others)
	{
		if (Other == Vil.Name)
		{
			continue;
		}
		const double* OP = PosOf(Other);
		const FVillager* OV = V.Find(Other);
		if (!OP || (OV && OV->bAsleep) || Dist(OP, PP) > NearPlaceCm)
		{
			continue;
		}
		const FRel* R = Vil.FindRel(Other);
		const double Aff = R ? R->Affection : 0.0;
		Pull += W * (1.0 + Aff);
	}
	return FMath::Min(Pull, 2.5 * W);
}

bool FVillageLife::BestPlace(const FVillager& Vil, const FString& Activity, double& OutScore, FString& OutPlace) const
{
	const FLifeData& D = Data();
	const TSharedPtr<FJsonObject> Spec = D.Obj(TEXT("activities"))->GetObjectField(Activity);
	TArray<FString> Kinds;
	Spec->TryGetStringArrayField(TEXT("kinds"), Kinds);
	bool bOwn = false;
	Spec->TryGetBoolField(TEXT("own"), bOwn);
	bool bFound = false;
	for (const FString& Name : D.PlaceOrder)
	{
		const TArray<FString>& PK = D.PlaceKinds[Name];
		bool bOk = false;
		for (const FString& K : Kinds)
		{
			bOk |= PK.Contains(K);
		}
		if (Activity == TEXT("eat") && Name == Vil.Home)
		{
			bOk = true;
		}
		if (bOwn && Name != Vil.Home && Name != Vil.Work)
		{
			bOk = false;
		}
		if ((Activity == TEXT("sleep") || Activity == TEXT("flee")) && Name != Vil.Home)
		{
			bOk = false;
		}
		if (Activity == TEXT("work") && Name != Vil.Work)
		{
			bOk = false;
		}
		if (!bOk)
		{
			continue;
		}
		const double* P = D.PlaceXY[Name].GetData();
		double Score = -D.Num(TEXT("utility"), TEXT("distance_cost_per_m")) * Dist(Vil.Pos, P) / 100.0 - PlacePenalty(Vil, Name);
		if (Activity == TEXT("socialise") || Activity == TEXT("idle"))
		{
			Score += CompanyAt(Vil, Name);
		}
		if (Name == Vil.Place && Activity == Vil.Activity)
		{
			Score += 0.05;
		}
		if (!bFound || Score > OutScore)
		{
			bFound = true;
			OutScore = Score;
			OutPlace = Name;
		}
	}
	return bFound;
}

FString FVillageLife::ThreatNearby(const FVillager& Vil, int32 Emo, double Radius) const
{
	const FString& Src = Vil.EmoSource[Emo];
	const double* P = Src.IsEmpty() ? nullptr : PosOf(Src);
	if (!P || Dist(Vil.Pos, P) > Radius)
	{
		return FString();
	}
	return Src;
}

TArray<FVillageLife::FOption> FVillageLife::Options(const FVillager& Vil) const
{
	const FLifeData& D = Data();
	auto U = [&D](const TCHAR* A, const TCHAR* B) { return D.Num(TEXT("utility"), A, B); };
	const double* N = Vil.Needs;
	const double* E = Vil.Emo;
	const double H = Hour();
	const double Tired = std::pow(1.0 - N[0] / 100.0, 2);
	const double Hungry = std::pow(1.0 - N[1] / 100.0, 1.5);
	const double Lonely = 1.0 - N[2] / 100.0;
	const double NightV = Night(Vil) ? 1.0 : 0.0;
	TArray<FOption> Opts;

	const bool bOnShift = Vil.bHasWork && InWindow(H, Vil.WorkFrom, Vil.WorkTo);
	const double Duty = bOnShift ? 1.0 - U(TEXT("work"), TEXT("leisure_discount")) * Vil.Trait(TEXT("diligence")) : 1.0;

	auto Add = [&](const FString& Activity, double Score, const FString& Reason, const FString& Target)
	{
		if (Activity == TEXT("socialise") || Activity == TEXT("idle") || Activity == TEXT("visit") || Activity == TEXT("approach"))
		{
			Score *= Duty;
		}
		if (Activity == TEXT("visit") || Activity == TEXT("confront") || Activity == TEXT("approach"))
		{
			Opts.Add({Score, Activity, FString(), Target, Reason});
			return;
		}
		double BS = 0.0;
		FString BP;
		if (!BestPlace(Vil, Activity, BS, BP))
		{
			return;
		}
		Opts.Add({Score + FMath::Min(0.0, BS), Activity, BP, Target, Reason});
	};

	const bool bExhausted = N[0] < U(TEXT("sleep"), TEXT("nap_below"));
	if (NightV > 0.0 || bExhausted || (Vil.Activity == TEXT("sleep") && N[0] < U(TEXT("sleep"), TEXT("nap_until"))))
	{
		const double ST = U(TEXT("sleep"), TEXT("tired")) * Tired, SN = U(TEXT("sleep"), TEXT("night")) * NightV;
		Add(TEXT("sleep"), ST + SN + (bExhausted && NightV == 0.0 ? U(TEXT("sleep"), TEXT("exhausted")) : 0.0), SN >= ST ? TEXT("night") : TEXT("exhausted"), FString());
	}
	double Mealtime = 0.0;
	for (const TSharedPtr<FJsonValue>& W : D.Obj(TEXT("utility"))->GetObjectField(TEXT("eat"))->GetArrayField(TEXT("meal_hours")))
	{
		const TArray<TSharedPtr<FJsonValue>>& AB = W->AsArray();
		if (AB[0]->AsNumber() <= H && H < AB[1]->AsNumber())
		{
			Mealtime = 1.0;
			break;
		}
	}
	if (N[1] < U(TEXT("eat"), TEXT("full")))
	{
		Add(TEXT("eat"), U(TEXT("eat"), TEXT("hungry")) * Hungry + U(TEXT("eat"), TEXT("mealtime")) * Mealtime, Mealtime == 0.0 ? TEXT("hungry") : TEXT("mealtime"), FString());
	}
	if (bOnShift)
	{
		Add(TEXT("work"), U(TEXT("work"), TEXT("duty")) * Vil.Trait(TEXT("diligence")) - U(TEXT("work"), TEXT("sadness_penalty")) * E[1] - U(TEXT("work"), TEXT("tired_penalty")) * Tired, TEXT("work hours"), FString());
	}
	const TArray<TSharedPtr<FJsonValue>>& Ev = D.Obj(TEXT("utility"))->GetObjectField(TEXT("socialise"))->GetArrayField(TEXT("evening_hours"));
	const double Evening = (Ev[0]->AsNumber() <= H && H < Ev[1]->AsNumber() && !bOnShift) ? 1.0 : 0.0;
	Add(TEXT("socialise"), U(TEXT("socialise"), TEXT("lonely")) * std::pow(Lonely, 1.5) * Vil.Trait(TEXT("sociability")) + U(TEXT("socialise"), TEXT("evening")) * Evening * Vil.Trait(TEXT("sociability")),
		Evening == 0.0 ? TEXT("lonely") : TEXT("evening company"), FString());
	FString BestFriend;
	double BestAff = U(TEXT("visit"), TEXT("min_affection"));
	for (const TPair<FString, FRel>& P : Vil.Rel)
	{
		const FVillager* O = V.Find(P.Key);
		if (O && !O->bAsleep && P.Value.Affection > BestAff)
		{
			BestFriend = P.Key;
			BestAff = P.Value.Affection;
		}
	}
	if (!BestFriend.IsEmpty())
	{
		Add(TEXT("visit"), U(TEXT("visit"), TEXT("lonely_friend")) * Lonely * BestAff, TEXT("misses ") + BestFriend, BestFriend);
	}
	FString Src = ThreatNearby(Vil, 3, U(TEXT("flee"), TEXT("danger_radius")));
	if (!Src.IsEmpty() && E[3] >= U(TEXT("flee"), TEXT("min"))) // real fear, as confronting needs real anger
	{
		Add(TEXT("flee"), U(TEXT("flee"), TEXT("afraid")) * E[3], TEXT("afraid of ") + Src, Src);
	}
	Src = ThreatNearby(Vil, 2, U(TEXT("confront"), TEXT("danger_radius")));
	if (!Src.IsEmpty() && E[2] >= U(TEXT("confront"), TEXT("min")))
	{
		Opts.Add({U(TEXT("confront"), TEXT("angry")) * E[2] * (0.5 + Vil.Trait(TEXT("temper"))), TEXT("confront"), FString(), Src, TEXT("angry at ") + Src});
	}
	// speak first (spec C1): something to tell the player, or fondness for them, while they are near and not feared
	const FIntention* It = CurIntention(Vil);
	if (const double* PP = PosOf(TEXT("player")); PP && Minute >= Vil.ApproachUntil && !Vil.bAsleep)
	{
		const FRel* R = Vil.FindRel(TEXT("player"));
		const double Fond = R ? R->Affection : 0.0;
		const double FearP = FMath::Max(R ? R->Fear : 0.0, PlanFear(Vil, TEXT("player")));
		const bool bSeek = It && It->Verb == TEXT("seek_player");
		if (FearP <= U(TEXT("approach"), TEXT("max_fear")) && Dist(Vil.Pos, PP) <= U(TEXT("approach"), TEXT("radius")))
		{
			// fondness pulls like a friend's company does (as visiting a friend: the lonelier, the stronger)
			const double S = U(TEXT("approach"), TEXT("topic")) * Vil.Topic
				+ (Fond >= U(TEXT("approach"), TEXT("min_fondness")) ? (U(TEXT("approach"), TEXT("fondness")) + U(TEXT("visit"), TEXT("lonely_friend")) * Lonely) * Fond : 0.0)
				+ (bSeek ? VillageData::Num(VillageData::Obj(VillageData::Obj(D.Obj(TEXT("thoughts")), TEXT("intentions"), LifeFile), TEXT("seek_player"), LifeFile), TEXT("approach_bonus"), LifeFile) : 0.0);
			if (S > 0)
			{
				Add(TEXT("approach"), S, Vil.Topic > 0 ? TEXT("has something to tell the player") : (bSeek ? TEXT("wants to see the player") : TEXT("fond of the player")), TEXT("player"));
			}
		}
	}
	// tomorrow's plan, decided last night (spec TH3): go and warn someone about the player
	if (It && It->Verb == TEXT("warn"))
	{
		const FVillager* T = V.Find(It->Target);
		if (T && !T->bAsleep)
		{
			Add(TEXT("visit"), VillageData::Num(VillageData::Obj(VillageData::Obj(D.Obj(TEXT("thoughts")), TEXT("intentions"), LifeFile), TEXT("warn"), LifeFile), TEXT("visit_bonus"), LifeFile),
				TEXT("means to warn ") + It->Target + TEXT(" about the player"), It->Target);
		}
	}
	Add(TEXT("idle"), U(TEXT("idle"), TEXT("base")), TEXT("nothing to do"), FString());
	// a promise to the player (spec A5): worth what helping is worth now, plus having given one's word
	if (Vil.bHasTogether)
	{
		FString Unused;
		const double HelpNow = Help(Vil, Vil.Together.Kind, Vil.Together.Pos, Unused);
		Opts.Add({HelpNow + D.Num(TEXT("together"), TEXT("promise_bonus")), Vil.Together.Kind, Vil.Together.Place, TEXT("player"), TEXT("promised the player")});
	}
	return Opts;
}

double FVillageLife::SocialPull(const FVillager& Sender, const FVillager& Receiver) const
{
	double Pull = 0.0;
	for (const FOption& Option : Options(Sender))
	{
		if (Option.Target == Receiver.Name && Option.Activity == TEXT("visit"))
		{
			Pull = FMath::Max(Pull, Option.Score);
		}
	}
	const int32 Anger = EmoIndex(TEXT("anger"));
	const FLifeData& D = Data();
	if (Sender.EmoSource[Anger] == Receiver.Name && Sender.Emo[Anger] >= D.Num(TEXT("utility"), TEXT("confront"), TEXT("min")))
	{
		// Sending competes with going over to confront someone, even if they are currently out of reach.
		const double Confront = D.Num(TEXT("utility"), TEXT("confront"), TEXT("angry")) * Sender.Emo[Anger]
			* (0.5 + Sender.Trait(TEXT("temper"))) * Sender.Trait(TEXT("bravery"));
		Pull = FMath::Max(Pull, Confront);
	}
	return Pull;
}

bool FVillageLife::WantsToLeave(const FVillager& Vil, int32 Turns, FString& OutWhy) const
{
	const FLifeData& D = Data();
	auto C = [&D](const TCHAR* K) { return D.Num(TEXT("conversation"), K); };
	const FRel* R = Vil.FindRel(TEXT("player"));
	const double Aff = R ? R->Affection : 0.0;
	const double Lonely = 1.0 - Vil.Needs[2] / 100.0;
	const double Stay = C(TEXT("stay_base")) + C(TEXT("stay_affection")) * Aff + C(TEXT("stay_lonely")) * Lonely
		- C(TEXT("stay_per_turn")) * FMath::Max(0, Turns - static_cast<int32>(C(TEXT("free_turns"))));
	const FOption* Best = nullptr;
	const TArray<FOption> Opts = Options(Vil);
	for (const FOption& O : Opts)
	{
		if (O.Activity == TEXT("socialise") || O.Activity == TEXT("idle") || O.Activity == TEXT("visit") || O.Activity == TEXT("approach"))
		{
			continue; // talking already is company
		}
		if (!Best || O.Score > Best->Score)
		{
			Best = &O;
		}
	}
	OutWhy.Reset();
	if (Best && Best->Activity == TEXT("flee") && Best->Score > Stay) // fear does not wait for min_turns, but must outweigh staying
	{
		OutWhy = Best->Reason;
		return true;
	}
	if (Turns < static_cast<int32>(C(TEXT("min_turns"))))
	{
		return false;
	}
	if (Best && Best->Score > Stay)
	{
		OutWhy = Best->Reason;
		return true;
	}
	if (Stay < C(TEXT("stay_floor")))
	{
		OutWhy = TEXT("the talk has run its course");
		return true;
	}
	return false;
}

FString FVillageLife::DescribeStay(const FVillager& Vil, int32 Turns) const
{
	const FLifeData& D = Data();
	auto C = [&D](const TCHAR* K) { return D.Num(TEXT("conversation"), K); };
	const FRel* R = Vil.FindRel(TEXT("player"));
	const double Stay = C(TEXT("stay_base")) + C(TEXT("stay_affection")) * (R ? R->Affection : 0.0) + C(TEXT("stay_lonely")) * (1.0 - Vil.Needs[2] / 100.0)
		- C(TEXT("stay_per_turn")) * FMath::Max(0, Turns - static_cast<int32>(C(TEXT("free_turns"))));
	const FOption* Best = nullptr;
	const TArray<FOption> Opts = Options(Vil);
	for (const FOption& O : Opts)
	{
		if (O.Activity != TEXT("socialise") && O.Activity != TEXT("idle") && O.Activity != TEXT("visit") && O.Activity != TEXT("approach") && (!Best || O.Score > Best->Score))
		{
			Best = &O;
		}
	}
	return Best ? FString::Printf(TEXT("stay %.2f vs %s %.2f (%s)"), Stay, *Best->Activity, Best->Score, *Best->Reason) : FString::Printf(TEXT("stay %.2f, nothing pulls it away"), Stay);
}

void FVillageLife::SpokeWithPlayer(const FString& Name)
{
	if (FVillager* Vil = V.Find(Name))
	{
		Vil->ApproachUntil = FMath::Max(Vil->ApproachUntil, Minute + static_cast<int64>(Data().Num(TEXT("utility"), TEXT("approach"), TEXT("cooldown_minutes"))));
	}
}

bool FVillageLife::TalkingWithOther(const FString& Agent, const FString& Me) const
{
	if (const FVillager* T = V.Find(Agent))
	{
		return !T->TalkingWith.IsEmpty() && T->TalkingWith != Me;
	}
	for (const TPair<FString, FVillager>& P : V)
	{
		if (P.Key != Me && P.Value.TalkingWith == Agent)
		{
			return true;
		}
	}
	return false;
}

FString FVillageLife::ApproachTopic(const FVillager& Vil) const
{
	const FIntention* It = CurIntention(Vil);
	return !Vil.TopicText.IsEmpty() ? Vil.TopicText : ((It && It->Verb == TEXT("seek_player")) ? It->Reason : FString());
}

void FVillageLife::SetTopic(const FString& Name, double Weight, const FString& Text)
{
	if (FVillager* Vil = V.Find(Name))
	{
		Vil->Topic = Weight;
		Vil->TopicText = Text;
	}
}

void FVillageLife::Decide(FVillager& Vil)
{
	const TArray<FOption> Opts = Options(Vil);
	const double Keep = Data().Num(TEXT("utility"), TEXT("keep_bonus"));
	const FOption* Best = nullptr;
	double BestS = 0.0;
	for (const FOption& O : Opts)
	{
		const double S = O.Score + ((O.Activity == Vil.Activity && O.Place == Vil.Place && O.Target == Vil.TargetAgent) ? Keep : 0.0);
		if (!Best || S > BestS)
		{
			Best = &O;
			BestS = S;
		}
	}
	if (!Best)
	{
		return;
	}
	if (Vil.bHasTogether && Best->Activity != Vil.Together.Kind)
	{
		EndTogether(Vil, false, Best->Reason); // something outweighed the promise: never reported as done
	}
	if (Best->Activity != Vil.Activity || Best->Place != Vil.Place || Best->Target != Vil.TargetAgent)
	{
		Vil.Activity = Best->Activity;
		Vil.Place = Best->Place;
		Vil.TargetAgent = Best->Target;
		Vil.Reason = Best->Reason;
		Vil.bEating = false;
		Vil.BusyUntil = 0;
		Emit(Vil.Name, TEXT("start"), {{TEXT("activity"), Vil.Activity}, {TEXT("place"), Vil.Place}, {TEXT("target"), Vil.TargetAgent}, {TEXT("reason"), Vil.Reason}});
	}
}

// ---------- encounters ----------
bool FVillageLife::Free(const FVillager& Vil) const
{
	return !Vil.bAsleep && !Vil.bEating && !Vil.bHasTogether && Vil.Activity != TEXT("flee") && Vil.Activity != TEXT("confront") && Vil.Activity != TEXT("talk") && Vil.Activity != TEXT("sleep")
		&& Vil.Activity != TEXT("approach") && Vil.Activity != TEXT("await");
}

void FVillageLife::Encounters()
{
	const FLifeData& D = Data();
	auto C = [&D](const TCHAR* K) { return D.Num(TEXT("encounters"), K); };
	TArray<FString> Names = Order;
	Names.Sort([](const FString& A, const FString& B) { return A.Compare(B, ESearchCase::CaseSensitive) < 0; });
	for (int32 i = 0; i < Names.Num(); ++i)
	{
		for (int32 j = i + 1; j < Names.Num(); ++j)
		{
			FVillager& VA = V[Names[i]];
			FVillager& VB = V[Names[j]];
			if (!(Free(VA) && Free(VB)) || Dist(VA.Pos, VB.Pos) > C(TEXT("radius")))
			{
				continue;
			}
			const FString Key = Names[i] + TEXT("|") + Names[j];
			const int64* CD = PairCooldown.Find(Key);
			if (Minute < (CD ? *CD : -1))
			{
				continue;
			}
			FRel& RA = VA.R(Names[j]);
			FRel& RB = VB.R(Names[i]);
			const double Lonely = (2.0 - VA.Needs[2] / 100.0 - VB.Needs[2] / 100.0) / 2.0;
			const double Aff = (RA.Affection + RB.Affection) / 2.0;
			const double Fam = (RA.Familiarity + RB.Familiarity) / 2.0;
			double P = C(TEXT("start_base")) + C(TEXT("start_lonely")) * Lonely + C(TEXT("start_affection")) * Aff + C(TEXT("start_familiarity")) * Fam;
			P *= std::sqrt(VA.Trait(TEXT("sociability")) * VB.Trait(TEXT("sociability")));
			if (VA.Activity == TEXT("work") || VB.Activity == TEXT("work"))
			{
				P *= C(TEXT("working_factor"));
			}
			P -= 0.5 * (RA.Fear + RB.Fear);
			if (Rnd({TEXT("enc"), Names[i], Names[j], I(Minute)}) >= P)
			{
				continue;
			}
			PairCooldown.Add(Key, Minute + static_cast<int64>(C(TEXT("cooldown_minutes"))));
			Talk(VA, VB, Aff);
		}
	}
}

double FVillageLife::Compat(const FVillager& A, const FVillager& B) const
{
	TSet<FString> IA(A.Interests), IB(B.Interests);
	const double Shared = static_cast<double>(IA.Intersect(IB).Num()) / static_cast<double>(IA.Union(IB).Num());
	return 2.0 * Shared - 0.2 - 0.5 * A.Trait(TEXT("temper")) * B.Trait(TEXT("temper"));
}

void FVillageLife::Talk(FVillager& A, FVillager& B, double Aff)
{
	const FLifeData& D = Data();
	auto C = [&D](const TCHAR* K) { return D.Num(TEXT("encounters"), K); };
	const double Noise = (Rnd({TEXT("talk"), A.Name, B.Name, I(Minute)}) * 2 - 1) * C(TEXT("outcome_noise"));
	double Outcome = C(TEXT("outcome_compat")) * Compat(A, B) + C(TEXT("outcome_mood")) * (A.Mood + B.Mood) / 2.0 + C(TEXT("outcome_affection")) * Aff + Noise + C(TEXT("outcome_bias"));
	Outcome = Clamp(Outcome, -1.0, 1.0);
	TArray<FString> Shared;
	for (const FString& X : A.Interests)
	{
		if (B.Interests.Contains(X))
		{
			Shared.AddUnique(X);
		}
	}
	Shared.Sort([](const FString& L, const FString& R) { return L.Compare(R, ESearchCase::CaseSensitive) < 0; });
	TArray<FString> Pool = Shared;
	TArray<FString> Topics;
	D.Obj(TEXT("encounters"))->TryGetStringArrayField(TEXT("topics"), Topics);
	Pool.Append(Topics);
	const FString Topic = Pool[static_cast<int32>(Rnd({TEXT("topic"), A.Name, B.Name, I(Minute)}) * Pool.Num())];
	FVillager* Pair[2][2] = {{&A, &B}, {&B, &A}};
	for (auto& MO : Pair)
	{
		FVillager& Me = *MO[0];
		FVillager& Other = *MO[1];
		FRel& R = Me.R(Other.Name);
		double Lift = 0.2 + (1.0 - Me.Needs[2] / 100.0);
		Lift *= 1.0 - 0.6 * R.Familiarity;
		R.Affection = Clamp(R.Affection + C(TEXT("affection_step")) * Outcome * (1.0 - FMath::Abs(R.Affection)), -1.0, 1.0);
		R.Familiarity = Clamp(R.Familiarity + C(TEXT("familiarity_step")), 0.0, 1.0);
		Me.Needs[2] = Clamp(Me.Needs[2] + C(TEXT("social_gain")) * (0.5 + 0.5 * FMath::Max(0.0, Outcome)), 0.0, 100.0);
		if (Outcome > 0)
		{
			Feel(Me, 0, C(TEXT("emotion_gain")) * Outcome * Lift, TEXT("a chat with ") + Other.Name);
		}
		else
		{
			Feel(Me, 2, C(TEXT("emotion_gain")) * -Outcome, Other.Name);
		}
		Me.Activity = TEXT("talk");
		Me.TargetAgent = Other.Name;
		Me.Reason = TEXT("talking with ") + Other.Name;
		Me.BusyUntil = Minute + static_cast<int64>(C(TEXT("minutes")));
	}
	Emit(A.Name, TEXT("talk"), {{TEXT("other"), B.Name}, {TEXT("topic"), Topic}, {TEXT("outcome"), F(Round2(Outcome))}});
}

void FVillageLife::OnTalked(const FString& AName, const FString& BName, double Outcome)
{
	FVillager* A = V.Find(AName);
	FVillager* B = V.Find(BName);
	if (!A || !B)
	{
		return;
	}
	const FLifeData& D = Data();
	auto C = [&D](const TCHAR* K) { return D.Num(TEXT("encounters"), K); };
	FVillager* Pair[2][2] = {{A, B}, {B, A}};
	for (auto& MO : Pair)
	{
		FVillager& Me = *MO[0];
		FRel& R = Me.R(MO[1]->Name);
		double Lift = (0.2 + (1.0 - Me.Needs[2] / 100.0)) * (1.0 - 0.6 * R.Familiarity);
		R.Affection = Clamp(R.Affection + C(TEXT("affection_step")) * Outcome * (1.0 - FMath::Abs(R.Affection)), -1.0, 1.0);
		R.Familiarity = Clamp(R.Familiarity + C(TEXT("familiarity_step")), 0.0, 1.0);
		Me.Needs[2] = Clamp(Me.Needs[2] + C(TEXT("social_gain")) * (0.5 + 0.5 * FMath::Max(0.0, Outcome)), 0.0, 100.0);
		if (Outcome > 0)
		{
			Feel(Me, 0, C(TEXT("emotion_gain")) * Outcome * Lift, TEXT("a chat with ") + MO[1]->Name);
		}
		else
		{
			Feel(Me, 2, C(TEXT("emotion_gain")) * -Outcome, MO[1]->Name);
		}
	}
	Emit(AName, TEXT("talk"), {{TEXT("other"), BName}, {TEXT("topic"), TEXT("(talk system)")}, {TEXT("outcome"), F(Round2(Outcome))}});
}

// ---------- everyday ups and downs ----------
void FVillageLife::SmallEvents()
{
	TArray<FString> Names = Order;
	Names.Sort([](const FString& A, const FString& B) { return A.Compare(B, ESearchCase::CaseSensitive) < 0; });
	const TArray<TSharedPtr<FJsonValue>>& List = Data().Obj(TEXT("small_events"))->GetArrayField(TEXT("list"));
	for (const FString& Name : Names)
	{
		FVillager& Vil = V[Name];
		if (Vil.bAsleep)
		{
			continue;
		}
		for (int32 i = 0; i < List.Num(); ++i)
		{
			const TSharedPtr<FJsonObject> Ev = List[i]->AsObject();
			if (Ev->GetStringField(TEXT("during")) != Vil.Activity)
			{
				continue;
			}
			FString ScaleBy;
			const double Chance = Ev->GetNumberField(TEXT("chance_per_hour")) * (Ev->TryGetStringField(TEXT("scale_by"), ScaleBy) && !ScaleBy.IsEmpty() ? (Vil.Traits.Contains(ScaleBy) ? Vil.Traits[ScaleBy] : 1.0) : 1.0);
			if (Rnd({TEXT("small"), Name, I(i), I(Minute)}) < Chance)
			{
				Emit(Name, TEXT("small_event"), {{TEXT("what"), Ev->GetStringField(TEXT("what"))}});
				Appraise(Vil, FString(), Ev->GetNumberField(TEXT("desirability")), 0.0, Ev->GetStringField(TEXT("what")));
			}
		}
	}
}

// ---------- the minute step ----------
void FVillageLife::Step()
{
	if (!DataLoaded())
	{
		return;
	}
	const FLifeData& D = Data();
	++Minute;
	if (Minute % 1440 == 4 * 60)
	{
		for (const FString& N : Order)
		{
			StartDay(V[N]);
		}
	}
	const double RelHl = D.Num(TEXT("appraisal"), TEXT("relationship_fear_half_life_days")) * 1440.0;
	const int64 DecideEvery = static_cast<int64>(D.Num(TEXT("utility"), TEXT("decide_minutes")));
	TArray<FString> Names = Order;
	Names.Sort([](const FString& A, const FString& B) { return A.Compare(B, ESearchCase::CaseSensitive) < 0; });
	TArray<FString> All = Order;
	for (const TPair<FString, TArray<double>>& S : Sources)
	{
		All.Add(S.Key);
	}
	for (const FString& Name : Names)
	{
		FVillager& Vil = V[Name];
		for (int32 n = 0; n < 3; ++n)
		{
			double Rate = D.Num(TEXT("needs"), GNeedNames[n], TEXT("decay")) * ((Vil.bAsleep && n != 0) ? 0.4 : 1.0);
			if (n == 2)
			{
				Rate *= 0.4 + 0.8 * Vil.Trait(TEXT("sociability"));
			}
			if (!(Vil.bAsleep && n == 0))
			{
				Vil.Needs[n] -= Rate / 60.0;
			}
		}
		for (int32 e = 0; e < FVillager::NumEmo; ++e)
		{
			Vil.Emo[e] *= std::pow(0.5, 1.0 / (D.Num(TEXT("emotions"), TEXT("half_life_hours"), GEmoNames[e]) * 60.0));
		}
		for (TPair<FString, FRel>& R : Vil.Rel)
		{
			R.Value.Fear *= std::pow(0.5, 1.0 / RelHl);
		}
		BeliefEffects(Vil);
		Act(Vil);
		if (!Vil.bAsleep)
		{
			int32 Company = 0;
			for (const FString& O : All)
			{
				if (O == Name)
				{
					continue;
				}
				const double* OP = PosOf(O);
				const FVillager* OV = V.Find(O);
				if (OP && !(OV && OV->bAsleep) && Dist(Vil.Pos, OP) <= NearPlaceCm)
				{
					++Company;
				}
			}
			Vil.Needs[2] += D.Num(TEXT("needs"), TEXT("social"), TEXT("company_per_hour")) * FMath::Min(2, Company) / 60.0;
		}
		for (int32 n = 0; n < 3; ++n)
		{
			Vil.Needs[n] = Clamp(Vil.Needs[n], 0.0, 100.0);
		}
		UpdateMood(Vil);
		if (Vil.bForceDecide || (Minute % DecideEvery == 0 && Minute >= Vil.BusyUntil))
		{
			Vil.bForceDecide = false;
			Decide(Vil);
		}
	}
	if (Minute % DecideEvery == 0 && !bLive)
	{
		Encounters();
	}
	if (Minute % 60 == 30)
	{
		SmallEvents();
	}
}

void FVillageLife::Act(FVillager& Vil)
{
	const FLifeData& D = Data();
	const FString A = Vil.Activity;
	const TSharedPtr<FJsonObject>* SpecP = nullptr;
	D.Obj(TEXT("activities"))->TryGetObjectField(A, SpecP);
	if (Vil.bHasTogether && A == Vil.Together.Kind)
	{
		ActTogether(Vil);
		return;
	}
	if (A == TEXT("talk") || A == TEXT("await"))
	{
		if (Minute >= Vil.BusyUntil)
		{
			Vil.bForceDecide = true;
		}
		return;
	}
	if ((A == TEXT("visit") || A == TEXT("confront") || A == TEXT("approach")) && !Vil.TargetAgent.IsEmpty() && Vil.TargetAgent == Vil.TalkingWith)
	{
		return; // spec C7: already with them in a conversation: held, no arrival effects; C3 decides whether it leaves
	}
	double Goal[2] = {0.0, 0.0};
	bool bGoal = false;
	if ((A == TEXT("visit") || A == TEXT("confront") || A == TEXT("flee") || A == TEXT("approach")) && !Vil.TargetAgent.IsEmpty())
	{
		const double* TP = PosOf(Vil.TargetAgent);
		if (A == TEXT("flee"))
		{
			if (!Vil.Place.IsEmpty())
			{
				const TArray<double>& P = D.PlaceXY[Vil.Place];
				Goal[0] = P[0];
				Goal[1] = P[1];
				bGoal = true;
			}
		}
		else if (TP)
		{
			Goal[0] = TP[0];
			Goal[1] = TP[1];
			bGoal = true;
		}
	}
	else if (!Vil.Place.IsEmpty())
	{
		const TArray<double>& P = D.PlaceXY[Vil.Place];
		Goal[0] = P[0];
		Goal[1] = P[1];
		bGoal = true;
	}
	if (!bGoal)
	{
		Vil.bForceDecide = A == TEXT("visit") || A == TEXT("confront") || A == TEXT("approach");
		return;
	}
	const double Dd = Dist(Vil.Pos, Goal);
	const double Stop = A == TEXT("approach") ? D.Num(TEXT("utility"), TEXT("approach"), TEXT("stop_cm"))
		: ((A == TEXT("visit") || A == TEXT("confront")) ? (bLive ? FMath::Max(150.0, ArriveCm) : 150.0) : ArriveCm);
	if (Dd > Stop)
	{
		Vil.bIndoors = false;
		if (Vil.bAsleep)
		{
			Vil.bAsleep = false;
			OnWake(Vil);
		}
		if (!bLive) // in the game the navmesh walks the actor; its position is read back each minute
		{
			const double Speed = WalkCmPerMin * MoodSpeed(Vil.MoodLabel);
			const double K = FMath::Min(1.0, Speed / Dd);
			Vil.Pos[0] += (Goal[0] - Vil.Pos[0]) * K;
			Vil.Pos[1] += (Goal[1] - Vil.Pos[1]) * K;
		}
		return;
	}
	// arrived
	Vil.bIndoors = (A == TEXT("sleep") || A == TEXT("flee")) && Vil.Place == Vil.Home;
	if (A == TEXT("sleep"))
	{
		if (!Vil.bAsleep)
		{
			Vil.bAsleep = true;
			Emit(Vil.Name, TEXT("asleep"), {{TEXT("place"), Vil.Place}});
		}
		Vil.Needs[0] += (*SpecP)->GetNumberField(TEXT("energy")) / 60.0;
		return;
	}
	if (Vil.bAsleep)
	{
		Vil.bAsleep = false;
		OnWake(Vil);
	}
	if (A == TEXT("eat"))
	{
		const double Mins = (*SpecP)->GetNumberField(TEXT("minutes"));
		if (!Vil.bEating)
		{
			Vil.bEating = true;
			Vil.BusyUntil = Minute + static_cast<int64>(Mins);
			Emit(Vil.Name, TEXT("meal"), {{TEXT("place"), Vil.Place}});
		}
		Vil.Needs[1] += (*SpecP)->GetNumberField(TEXT("satiety")) / Mins;
		if (Minute >= Vil.BusyUntil)
		{
			Vil.bEating = false;
			Vil.Activity = TEXT("done eating");
			Vil.bForceDecide = true;
		}
		return;
	}
	if (A == TEXT("work"))
	{
		Vil.Needs[0] += (*SpecP)->GetNumberField(TEXT("energy")) / 60.0;
		return;
	}
	if (A == TEXT("visit"))
	{
		const FIntention* It = CurIntention(Vil);
		if (It && It->Verb == TEXT("warn") && Vil.TargetAgent == It->Target && V.Contains(It->Target))
		{
			const FIntention Copy = *It;
			Warn(Vil, V[Copy.Target], Copy);
			Vil.bHasIntention = false;
			Vil.bForceDecide = true;
		}
		return;
	}
	if (A == TEXT("approach"))
	{
		if (TalkingWithOther(Vil.TargetAgent, Vil.Name))
		{
			return; // spec C8: it does not interrupt: it waits, topic kept, no cooldown; its life may take it elsewhere meanwhile
		}
		const FIntention* It = CurIntention(Vil);
		const bool bSeek = It && It->Verb == TEXT("seek_player");
		Emit(Vil.Name, TEXT("approaches"), {{TEXT("target"), Vil.TargetAgent}, {TEXT("topic"), ApproachTopic(Vil)}});
		if (bSeek)
		{
			Vil.bHasIntention = false;
		}
		Vil.Topic = 0.0;
		Vil.TopicText.Reset();
		Vil.ApproachUntil = Minute + static_cast<int64>(D.Num(TEXT("utility"), TEXT("approach"), TEXT("cooldown_minutes")));
		Vil.Activity = TEXT("await"); // spec C2: stays a moment for an answer
		Vil.Reason = TEXT("waits for the player's answer");
		Vil.BusyUntil = Minute + static_cast<int64>(D.Num(TEXT("utility"), TEXT("approach"), TEXT("await_minutes")));
		return;
	}
	if (A == TEXT("confront"))
	{
		Emit(Vil.Name, TEXT("confronts"), {{TEXT("target"), Vil.TargetAgent}});
		Vil.Emo[2] *= 0.4;
		if (V.Contains(Vil.TargetAgent))
		{
			Event(Vil.Name, Vil.TargetAgent, -0.3, 0.4 * Vil.Trait(TEXT("bravery")), TEXT("was confronted"));
		}
		Vil.bForceDecide = true;
	}
}

// ---------- doing things with the player (spec A5) ----------
bool FVillageLife::RecogniseRequest(const FString& Line, FString& OutKind, FString& OutPlace, FString& OutSaid)
{
	OutKind.Reset();
	OutPlace.Reset();
	OutSaid.Reset();
	if (!DataLoaded())
	{
		return false;
	}
	const FLifeData& D = Data();
	TArray<FString> Toks;
	LifeTokens(Line, Toks);
	auto PlaceAt = [&D, &Toks](int32 i) -> FString
	{
		for (const TPair<TArray<FString>, FString>& N : D.PlaceNames)
		{
			bool bMatch = i + N.Key.Num() <= Toks.Num() && N.Key.Num() > 0;
			for (int32 k = 0; bMatch && k < N.Key.Num(); ++k)
			{
				bMatch = Toks[i + k] == N.Key[k];
			}
			if (bMatch)
			{
				return N.Value;
			}
		}
		return FString();
	};
	const TSharedPtr<FJsonObject> Tg = D.Obj(TEXT("together"));
	TArray<FString> Skip;
	Tg->TryGetStringArrayField(TEXT("skip_words"), Skip);
	for (const TPair<FString, TSharedPtr<FJsonValue>>& K : Tg->GetObjectField(TEXT("activities"))->Values)
	{
		const TSharedPtr<FJsonObject> Spec = K.Value->AsObject();
		const FString Target = Spec->GetStringField(TEXT("target"));
		TArray<FString> Requests;
		Spec->TryGetStringArrayField(TEXT("requests"), Requests);
		for (const FString& Phrase : Requests)
		{
			TArray<FString> P;
			Phrase.ParseIntoArrayWS(P);
			for (int32 i = 0; i + P.Num() <= Toks.Num(); ++i)
			{
				bool bMatch = P.Num() > 0;
				for (int32 k = 0; bMatch && k < P.Num(); ++k)
				{
					bMatch = Toks[i + k] == P[k];
				}
				if (!bMatch)
				{
					continue;
				}
				OutKind = K.Key;
				int32 j = i + P.Num();
				if (Target == TEXT("place"))
				{
					while (j < Toks.Num() && Skip.Contains(Toks[j]) && PlaceAt(j).IsEmpty())
					{
						++j;
					}
					OutPlace = j < Toks.Num() ? PlaceAt(j) : FString();
					OutSaid = (!OutPlace.IsEmpty() || j >= Toks.Num()) ? FString() : Toks[j];
					return true;
				}
				if (Target == TEXT("food"))
				{
					for (int32 n = 0; n < Toks.Num(); ++n)
					{
						const FString Place = PlaceAt(n);
						if (!Place.IsEmpty() && D.PlaceKinds[Place].Contains(TEXT("food")))
						{
							OutPlace = Place;
							return true;
						}
					}
				}
				return true;
			}
		}
	}
	return false;
}

FString FVillageLife::PlaceIn(const FString& Text, bool bFood)
{
	if (!DataLoaded())
	{
		return FString();
	}
	const FLifeData& D = Data();
	TArray<FString> Toks;
	LifeTokens(Text, Toks);
	for (int32 i = 0; i < Toks.Num(); ++i)
	{
		for (const TPair<TArray<FString>, FString>& N : D.PlaceNames)
		{
			bool bMatch = i + N.Key.Num() <= Toks.Num() && N.Key.Num() > 0;
			for (int32 k = 0; bMatch && k < N.Key.Num(); ++k)
			{
				bMatch = Toks[i + k] == N.Key[k];
			}
			if (bMatch) // the longest name at this word is the one meant (as _place_at), food or not
			{
				if (!bFood || D.PlaceKinds[N.Value].Contains(TEXT("food")))
				{
					return N.Value;
				}
				break;
			}
		}
	}
	return FString();
}

TArray<FString> FVillageLife::PlaceWords()
{
	TArray<FString> Out;
	if (DataLoaded())
	{
		for (const TPair<TArray<FString>, FString>& N : Data().PlaceNames)
		{
			for (const FString& W : N.Key)
			{
				Out.AddUnique(W);
			}
		}
	}
	return Out;
}

TArray<FString> FVillageLife::SkipWords()
{
	TArray<FString> Skip;
	if (DataLoaded())
	{
		Data().Obj(TEXT("together"))->TryGetStringArrayField(TEXT("skip_words"), Skip);
	}
	return Skip;
}

FString FVillageLife::PlaceDisplay(const FString& Place)
{
	const FString* S = DataLoaded() ? Data().PlaceShown.Find(Place) : nullptr;
	return S ? *S : Place;
}

namespace
{
	/** The named place nearest Pos within Within cm (file order breaks ties), or '' (tools/village_life.py _nearest_place). */
	FString NearestPlace(const double Pos[2], double Within, const FString& Skip)
	{
		FString Best;
		double Bd = Within;
		for (const FString& K : Data().PlaceOrder)
		{
			if (K == Skip || !Data().PlaceShown.Contains(K))
			{
				continue;
			}
			const TArray<double>& P = Data().PlaceXY[K];
			const double D = FMath::Sqrt((Pos[0] - P[0]) * (Pos[0] - P[0]) + (Pos[1] - P[1]) * (Pos[1] - P[1]));
			if (D <= Bd && (Best.IsEmpty() || D < Bd))
			{
				Best = K;
				Bd = D;
			}
		}
		return Best;
	}
}

TSet<FString> FVillageLife::PlacesHere(const double Pos[2])
{
	TSet<FString> Out;
	if (!DataLoaded())
	{
		return Out;
	}
	const double Ok = Data().Num(TEXT("now"), TEXT("claim_ok_cm"));
	for (const FString& K : Data().PlaceOrder)
	{
		const TArray<double>& P = Data().PlaceXY[K];
		if (Data().PlaceShown.Contains(K) && FMath::Sqrt((Pos[0] - P[0]) * (Pos[0] - P[0]) + (Pos[1] - P[1]) * (Pos[1] - P[1])) <= Ok)
		{
			Out.Add(K);
		}
	}
	return Out;
}

TArray<TPair<FString, FString>> FVillageLife::PlaceForms()
{
	TArray<TPair<FString, FString>> Out;
	if (!DataLoaded())
	{
		return Out;
	}
	const TSharedPtr<FJsonObject> Places = Data().Obj(TEXT("places"));
	for (const FString& K : Data().PlaceOrder)
	{
		TArray<FString> Names;
		Places->GetObjectField(K)->TryGetStringArrayField(TEXT("names"), Names);
		for (const FString& N : Names)
		{
			Out.Add(TPair<FString, FString>(N.ToLower().Replace(TEXT("\u2019"), TEXT("'")), K));
		}
	}
	return Out;
}

FVillageLife::FNow FVillageLife::Now(const FString& Name) const
{
	FNow N;
	const FVillager* VilP = V.Find(Name);
	if (!VilP || !DataLoaded())
	{
		return N;
	}
	const FVillager& Vil = *VilP;
	const FLifeData& D = Data();
	const bool bT = Vil.bHasTogether;
	const FString Skip = bT && Vil.Together.State == TEXT("go") ? Vil.Together.Place : FString();
	N.Here = NearestPlace(Vil.Pos, D.Num(TEXT("now"), TEXT("here_cm")), Skip);
	N.Near = N.Here.IsEmpty() ? NearestPlace(Vil.Pos, D.Num(TEXT("now"), TEXT("near_cm")), Skip) : FString();
	if (bT && Vil.Together.State == TEXT("go") && !Vil.Together.Place.IsEmpty())
	{
		N.Heading = Vil.Together.Place;
	}
	else if (D.PlaceXY.Contains(Vil.Place) && Vil.Activity != TEXT("visit") && Vil.Activity != TEXT("confront") && Vil.Activity != TEXT("approach"))
	{
		const TArray<double>& P = D.PlaceXY[Vil.Place];
		const double G[2] = {P[0], P[1]};
		if (Dist(Vil.Pos, G) > ArriveCm)
		{
			N.Heading = Vil.Place;
		}
	}
	if (N.Heading == N.Here)
	{
		N.Heading.Reset();
	}
	N.Doing = Vil.Activity;
	N.Other = Vil.TargetAgent;
	if (bT)
	{
		N.bTogether = true;
		N.TKind = Vil.Together.Kind;
		N.TPlace = Vil.Together.Place;
		N.TState = Vil.Together.State;
		N.bWaiting = Vil.bWaiting;
		N.bEating = Vil.bEating;
	}
	const FTogetherLast& L = Vil.TogetherLast;
	if (L.bHas && !bT && Minute - L.Minute <= static_cast<int64>(D.Num(TEXT("together"), TEXT("recent_minutes"))))
	{
		N.bLast = true;
		N.bLastDone = L.bDone;
		N.LastKind = L.Kind;
		N.LastPlace = L.Place;
		N.LastWhy = L.Why;
	}
	return N;
}

FVillageLife::FShare FVillageLife::ShareChoice(const FString& Teller, const FString& Listener, int32 Importance, int32 Valence, const FString& About, int32 Hops, bool bAsked) const
{
	FShare Out;
	const FVillager* T = V.Find(Teller);
	if (!T)
	{
		return Out;
	}
	const FString File = TEXT("data/gossip.json");
	const TSharedPtr<FJsonObject> Sh = VillageData::Obj(VillageData::Json(File), TEXT("share"), File);
	auto W = [&](const TCHAR* K) { return VillageData::Num(Sh, K, File); };
	const double Bad = FMath::Clamp(-static_cast<double>(Valence) / W(TEXT("valence_scale")), 0.0, 1.0);
	const FRel* RL = T->FindRel(Listener);
	const FRel* RP = T->FindRel(TEXT("player"));
	const double AffL = RL ? RL->Affection : 0.0, AffP = RP ? RP->Affection : 0.0;
	const FString A = About.IsEmpty() ? FString(TEXT("nothing")) : About;
	const FVillager* L = V.Find(Listener);
	const double* CareP = L ? L->Values.Find(A) : nullptr;
	const double Care = CareP ? *CareP : 0.0;
	const TArray<TPair<FString, double>> Terms = {
		{TEXT("newsworthy"), W(TEXT("news")) * Importance / 10.0},
		{TEXT("chatty"), W(TEXT("chatty")) * (T->Trait(TEXT("sociability")) - 0.5)},
		{TEXT("close to ") + Listener, W(TEXT("friend")) * AffL},
		{TEXT("it matters to ") + Listener, W(TEXT("relevant")) * Care},
		{TEXT("keeps ") + A + TEXT(" to itself"), T->Guards.Contains(A) ? -W(TEXT("guard")) : 0.0},
		{TEXT("fond of the player"), -W(TEXT("protect")) * Bad * FMath::Max(0.0, AffP)},
		{TEXT("dislikes the player"), W(TEXT("spite")) * Bad * FMath::Max(0.0, -AffP)},
		{TEXT("second-hand"), -W(TEXT("hops")) * Hops},
		{TEXT("the player asked"), bAsked ? W(TEXT("asked")) + W(TEXT("asked_affection")) * AffP : 0.0}}; // spec A6: pass_message
	const double Noise = (Rnd({TEXT("share"), Teller, Listener, I(Minute / 1440)}) - 0.5) * W(TEXT("noise"));
	double Sum = W(TEXT("base")) + Noise;
	int32 Hi = 0, Lo = 0;
	for (int32 k = 0; k < Terms.Num(); ++k)
	{
		Sum += Terms[k].Value;
		Hi = Terms[k].Value > Terms[Hi].Value ? k : Hi; // first max wins (Python max)
		Lo = Terms[k].Value < Terms[Lo].Value ? k : Lo;
	}
	Out.Score = Sum;
	Out.bShare = Sum > 0.0;
	Out.Why = Out.bShare ? Terms[Hi].Key : (Terms[Lo].Value < 0.0 ? Terms[Lo].Key : FString(TEXT("not worth telling")));
	return Out;
}

FVillageLife::FSit FVillageLife::SitScore(const FString& Name, const FString& Activity) const
{
	FSit Out;
	const FVillager* Vil = V.Find(Name);
	const FLifeData& D = Data();
	const TSharedPtr<FJsonObject> P = D.Obj(TEXT("poses"));
	TArray<FString> Acts, Meals, Restless;
	P->TryGetStringArrayField(TEXT("activities"), Acts);
	P->TryGetStringArrayField(TEXT("meals"), Meals);
	P->TryGetStringArrayField(TEXT("restless_moods"), Restless);
	if (!Vil || !Acts.Contains(Activity))
	{
		Out.Why = TEXT("not a time to sit");
		return Out;
	}
	auto W = [&](const TCHAR* K) { return D.Num(TEXT("poses"), K); };
	const TArray<TPair<FString, double>> Terms = {
		{TEXT("tired"), W(TEXT("tired")) * (1.0 - Vil->Needs[0] / 100.0)},
		{TEXT("calm"), W(TEXT("calm")) * (Vil->Trait(TEXT("stability")) - 0.5)},
		{TEXT("a meal"), Meals.Contains(Activity) ? W(TEXT("meal")) : 0.0},
		{TEXT("restless"), Restless.Contains(Vil->MoodLabel) ? -W(TEXT("restless")) : 0.0}};
	double Sum = W(TEXT("base"));
	int32 Hi = 0, Lo = 0;
	for (int32 k = 0; k < Terms.Num(); ++k)
	{
		Sum += Terms[k].Value;
		Hi = Terms[k].Value > Terms[Hi].Value ? k : Hi; // first max wins (Python max)
		Lo = Terms[k].Value < Terms[Lo].Value ? k : Lo;
	}
	Out.Score = Sum;
	Out.bSit = Sum > 0.0;
	Out.Why = Out.bSit ? Terms[Hi].Key : (Terms[Lo].Value < 0.0 ? Terms[Lo].Key : FString(TEXT("rested")));
	return Out;
}

void FVillageLife::EmitNow(const FString& Name)
{
	const FNow N = Now(Name);
	Emit(Name, TEXT("now"), {{TEXT("here"), N.Here}, {TEXT("near"), N.Near}, {TEXT("heading"), N.Heading}, {TEXT("doing"), N.Doing},
		{TEXT("other"), N.Other}, {TEXT("with_player"), N.TKind}, {TEXT("state"), N.TState}, {TEXT("place"), N.TPlace},
		{TEXT("waiting"), N.bWaiting ? TEXT("yes") : TEXT("no")}, {TEXT("eating"), N.bEating ? TEXT("yes") : TEXT("no")},
		{TEXT("last"), N.LastKind}, {TEXT("last_done"), N.bLast ? (N.bLastDone ? TEXT("yes") : TEXT("no")) : TEXT("")}});
}

TArray<FString> FVillageLife::NamedPlaces()
{
	TArray<FString> Out;
	if (DataLoaded())
	{
		for (const FString& P : Data().PlaceOrder)
		{
			if (const FString* S = Data().PlaceShown.Find(P))
			{
				Out.Add(*S);
			}
		}
	}
	return Out;
}

FString FVillageLife::TogetherText(const FString& Kind, const TCHAR* Key)
{
	FString Out;
	const TSharedPtr<FJsonObject>* Spec = nullptr;
	if (DataLoaded() && Data().Obj(TEXT("together"))->GetObjectField(TEXT("activities"))->TryGetObjectField(Kind, Spec))
	{
		(*Spec)->TryGetStringField(Key, Out);
	}
	return Out;
}

bool FVillageLife::EatScore(const FVillager& Vil, double& Out) const
{
	const FLifeData& D = Data();
	if (Vil.Needs[1] >= D.Num(TEXT("utility"), TEXT("eat"), TEXT("full")))
	{
		return false;
	}
	const double H = Hour();
	const double Hungry = std::pow(1.0 - Vil.Needs[1] / 100.0, 1.5);
	double Mealtime = 0.0;
	for (const TSharedPtr<FJsonValue>& W : D.Obj(TEXT("utility"))->GetObjectField(TEXT("eat"))->GetArrayField(TEXT("meal_hours")))
	{
		const TArray<TSharedPtr<FJsonValue>>& AB = W->AsArray();
		if (AB[0]->AsNumber() <= H && H < AB[1]->AsNumber())
		{
			Mealtime = 1.0;
			break;
		}
	}
	Out = D.Num(TEXT("utility"), TEXT("eat"), TEXT("hungry")) * Hungry + D.Num(TEXT("utility"), TEXT("eat"), TEXT("mealtime")) * Mealtime;
	return true;
}

FString FVillageLife::FoodPlace(const FVillager& Vil) const
{
	const FLifeData& D = Data();
	FString Best;
	double BestS = 0.0;
	for (const FString& Name : D.PlaceOrder)
	{
		if (!D.PlaceKinds[Name].Contains(TEXT("food")))
		{
			continue;
		}
		const double S = -D.Num(TEXT("utility"), TEXT("distance_cost_per_m")) * Dist(Vil.Pos, D.PlaceXY[Name].GetData()) / 100.0 - PlacePenalty(Vil, Name);
		if (Best.IsEmpty() || S > BestS)
		{
			Best = Name;
			BestS = S;
		}
	}
	return Best;
}

double FVillageLife::Help(const FVillager& Vil, const FString& Kind, const double* Goal, FString& OutAgainst) const
{
	const FLifeData& D = Data();
	auto Tg = [&D](const TCHAR* K) { return D.Num(TEXT("together"), K); };
	const FRel* R = Vil.FindRel(TEXT("player"));
	const double Aff = R ? R->Affection : 0.0;
	const double Lonely = 1.0 - Vil.Needs[2] / 100.0;
	const double FearP = FMath::Max(FMath::Max(R ? R->Fear : 0.0, Vil.EmoSource[3] == TEXT("player") ? Vil.Emo[3] : 0.0), PlanFear(Vil, TEXT("player")));
	const double AngerP = Vil.EmoSource[2] == TEXT("player") ? Vil.Emo[2] : 0.0;
	double H = Tg(TEXT("base")) + Tg(TEXT("affection")) * Aff + Tg(TEXT("sociability")) * (Vil.Trait(TEXT("sociability")) - 0.5) + Tg(TEXT("lonely")) * Lonely
		- Tg(TEXT("fear")) * FearP - Tg(TEXT("anger")) * AngerP - D.Num(TEXT("utility"), TEXT("distance_cost_per_m")) * Dist(Vil.Pos, Goal) / 100.0;
	if (TogetherText(Kind, TEXT("satisfies")) == TEXT("eat"))
	{
		double E = 0.0;
		H += EatScore(Vil, E) ? E : 0.0;
	}
	// the strongest of its feelings against the player, if any (the first on a tie)
	double Against = 0.0;
	OutAgainst = TEXT("not worth it");
	const TPair<double, const TCHAR*> Feelings[] = {{Tg(TEXT("fear")) * FearP, TEXT("afraid of player")}, {Tg(TEXT("anger")) * AngerP, TEXT("angry at player")},
		{-Tg(TEXT("affection")) * Aff, TEXT("dislikes player")}};
	for (const TPair<double, const TCHAR*>& F : Feelings)
	{
		if (F.Key > Against)
		{
			Against = F.Key;
			OutAgainst = F.Value;
		}
	}
	return H;
}

FVillageLife::FRequestResult FVillageLife::Request(const FString& Name, const FString& Line)
{
	FString Kind, Place, Said;
	RecogniseRequest(Line, Kind, Place, Said);
	return RequestKnown(Name, Kind, Place, Said);
}

FVillageLife::FRequestResult FVillageLife::RequestKnown(const FString& Name, const FString& Kind, const FString& InPlace, const FString& Said)
{
	FRequestResult Out;
	FVillager* VilP = V.Find(Name);
	FString Place = InPlace;
	if (!VilP || Kind.IsEmpty() || !Data().Obj(TEXT("together"))->GetObjectField(TEXT("activities"))->HasField(Kind))
	{
		return Out;
	}
	FVillager& Vil = *VilP;
	const FLifeData& D = Data();
	const FString Target = TogetherText(Kind, TEXT("target"));
	Out.Kind = Kind;
	Out.Place = Place;
	if (Target == TEXT("place") && Place.IsEmpty())
	{
		Out.Why = Said.IsEmpty() ? TEXT("no place") : TEXT("unknown place");
		Out.Unknown = Said;
	}
	else if (Vil.bHasTogether)
	{
		Out.Why = TEXT("already promised");
	}
	if (!Out.Why.IsEmpty())
	{
		Emit(Name, TEXT("together"), {{TEXT("activity"), Kind}, {TEXT("place"), Place}, {TEXT("accepted"), TEXT("no")}, {TEXT("why"), Out.Why}});
		return Out;
	}
	if (Target == TEXT("food") && Place.IsEmpty())
	{
		Place = FoodPlace(Vil);
	}
	double Goal[2] = {Vil.Pos[0], Vil.Pos[1]};
	if (Target != TEXT("here"))
	{
		PlacePos(Place, Goal[0], Goal[1]);
	}
	Out.Place = Place;
	FString Against;
	const double H = Help(Vil, Kind, Goal, Against);
	const TArray<FOption> Opts = Options(Vil);
	const FOption* Best = nullptr;
	for (const FOption& O : Opts)
	{
		if (O.Activity != TEXT("socialise") && O.Activity != TEXT("idle") && O.Activity != TEXT("visit") && O.Activity != TEXT("approach") && (!Best || O.Score > Best->Score))
		{
			Best = &O;
		}
	}
	if (H > 0.0 && (!Best || H > Best->Score))
	{
		Out.bAccepted = true;
		Out.Why = TEXT("agreed");
		FTogether& T = Vil.Together;
		T = FTogether();
		T.Kind = Kind;
		T.Place = Place;
		T.Pos[0] = Goal[0];
		T.Pos[1] = Goal[1];
		T.State = TEXT("go");
		T.Since = Minute;
		Vil.bHasTogether = true;
		Vil.bForceDecide = true;
	}
	else
	{
		Out.Why = (H <= 0.0 || !Best) ? Against : Best->Reason;
	}
	Emit(Name, TEXT("together"), {{TEXT("activity"), Kind}, {TEXT("place"), Place}, {TEXT("accepted"), Out.bAccepted ? TEXT("yes") : TEXT("no")}, {TEXT("why"), Out.Why}});
	return Out;
}

void FVillageLife::EndTogether(FVillager& Vil, bool bDone, const FString& Why)
{
	const FTogether T = Vil.Together;
	Emit(Vil.Name, bDone ? TEXT("together_done") : TEXT("together_cancelled"), {{TEXT("activity"), T.Kind}, {TEXT("place"), T.Place}, {TEXT("why"), Why}});
	Vil.TogetherLast.Kind = T.Kind;
	Vil.TogetherLast.Place = T.Place;
	Vil.TogetherLast.Why = Why;
	Vil.TogetherLast.bDone = bDone;
	Vil.TogetherLast.bHas = true;
	Vil.TogetherLast.Minute = Minute;
	Vil.bHasTogether = false;
	Vil.bWaiting = false;
	Vil.bEating = false;
}

void FVillageLife::ActTogether(FVillager& Vil)
{
	const FLifeData& D = Data();
	FTogether& T = Vil.Together;
	const TSharedPtr<FJsonObject> Spec = D.Obj(TEXT("together"))->GetObjectField(TEXT("activities"))->GetObjectField(T.Kind);
	const TSharedPtr<FJsonObject> Eat = D.Obj(TEXT("activities"))->GetObjectField(TEXT("eat"));
	const FString Then = Spec->GetStringField(TEXT("then"));
	const double* PP = PosOf(TEXT("player"));
	if (T.State == TEXT("go"))
	{
		const double Dd = Dist(Vil.Pos, T.Pos);
		if (Dd > ArriveCm)
		{
			const double Speed = WalkCmPerMin * MoodSpeed(Vil.MoodLabel);
			if (Spec->GetBoolField(TEXT("with_player")) && (!PP || Dist(Vil.Pos, PP) > D.Num(TEXT("together"), TEXT("follow_cm")) - Speed))
			{
				Vil.bWaiting = true; // the player has fallen behind: wait for them
				if (T.Lost < 0)
				{
					T.Lost = Minute;
					if (!T.bWaited) // once per promise: the log says it happened, not every pause
					{
						T.bWaited = true;
						Emit(Vil.Name, TEXT("waits_for_player"), {{TEXT("activity"), T.Kind}});
					}
				}
				else if (Minute - T.Lost >= static_cast<int64>(D.Num(TEXT("together"), TEXT("give_up_minutes"))))
				{
					EndTogether(Vil, false, TEXT("the player did not follow"));
					Vil.Activity = TEXT("gave up");
					Vil.bForceDecide = true;
				}
				return;
			}
			Vil.bWaiting = false;
			T.Lost = -1;
			Vil.bIndoors = false;
			if (!bLive) // in the game the navmesh walks the actor; its position is read back each minute
			{
				const double K = FMath::Min(1.0, Speed / Dd);
				Vil.Pos[0] += (T.Pos[0] - Vil.Pos[0]) * K;
				Vil.Pos[1] += (T.Pos[1] - Vil.Pos[1]) * K;
			}
			return;
		}
		Vil.bWaiting = false;
		T.State = TEXT("there");
		Emit(Vil.Name, TEXT("arrives"), {{TEXT("activity"), T.Kind}, {TEXT("place"), T.Place}});
		if (Then == TEXT("eat"))
		{
			Vil.bEating = true;
			Vil.BusyUntil = Minute + static_cast<int64>(Eat->GetNumberField(TEXT("minutes")));
			Emit(Vil.Name, TEXT("meal"), {{TEXT("place"), T.Place}, {TEXT("with"), TEXT("player")}});
		}
		else
		{
			T.Until = Minute + static_cast<int64>(Spec->GetNumberField(Then == TEXT("stay") ? TEXT("then_minutes") : TEXT("minutes")));
		}
		return;
	}
	if (Then == TEXT("eat"))
	{
		Vil.Needs[1] += Eat->GetNumberField(TEXT("satiety")) / Eat->GetNumberField(TEXT("minutes"));
		if (Minute >= Vil.BusyUntil)
		{
			EndTogether(Vil, true, TEXT("ate together"));
			Vil.Activity = TEXT("done eating");
			Vil.bForceDecide = true;
		}
		return;
	}
	if (Then == TEXT("wait"))
	{
		const bool bNear = PP && Dist(Vil.Pos, PP) <= Spec->GetNumberField(TEXT("back_cm"));
		if (!PP || Dist(Vil.Pos, PP) > Spec->GetNumberField(TEXT("away_cm")))
		{
			T.bAway = true;
		}
		if (T.bAway && bNear)
		{
			EndTogether(Vil, true, TEXT("the player came back"));
			Vil.Activity = TEXT("done waiting");
			Vil.bForceDecide = true;
		}
		else if (Minute >= T.Until)
		{
			EndTogether(Vil, false, TEXT("waited long enough"));
			Vil.Activity = TEXT("gave up");
			Vil.bForceDecide = true;
		}
		return;
	}
	if (Minute >= T.Until)
	{
		EndTogether(Vil, true, TEXT("arrived"));
		Vil.Activity = TEXT("done");
		Vil.bForceDecide = true;
	}
}

void FVillageLife::Run(int64 Minutes)
{
	for (int64 i = 0; i < Minutes; ++i)
	{
		Step();
	}
}

FString FVillageLife::CanonicalLog() const
{
	FString Out;
	for (const FLogEntry& E : Log)
	{
		Out += I(E.Minute) + TEXT(" ") + E.Who + TEXT(" ") + E.Kind;
		for (const TPair<FString, FString>& F : E.Fields)
		{
			Out += TEXT(" ") + F.Key + TEXT("=") + F.Value;
		}
		Out += TEXT("\n");
	}
	return Out;
}

FString FVillageLife::SaveState() const
{
	// every field by name (an added field is just a new key; a save without it keeps the default), numbers stored exactly
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetNumberField(TEXT("minute"), static_cast<double>(Minute));
	Root->SetNumberField(TEXT("seed"), Seed);
	Root->SetStringField(TEXT("villagers"), FString::Join(Order, TEXT(",")));
	TSharedRef<FJsonObject> Vs = MakeShared<FJsonObject>();
	for (const FString& N : Order)
	{
		const FVillager& Vil = V[N];
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("x"), Bits(Vil.Pos[0]));
		O->SetStringField(TEXT("y"), Bits(Vil.Pos[1]));
		for (int32 n = 0; n < 3; ++n)
		{
			O->SetStringField(FString(TEXT("need_")) + GNeedNames[n], Bits(Vil.Needs[n]));
		}
		for (int32 e = 0; e < FVillager::NumEmo; ++e)
		{
			TSharedRef<FJsonObject> Em = MakeShared<FJsonObject>();
			Em->SetStringField(TEXT("value"), Bits(Vil.Emo[e]));
			Em->SetStringField(TEXT("source"), Vil.EmoSource[e]);
			Em->SetStringField(TEXT("cause"), Vil.EmoCause[e]);
			Em->SetStringField(TEXT("about"), Vil.EmoAbout[e]);
			O->SetObjectField(FString(TEXT("emotion_")) + GEmoNames[e], Em);
		}
		const TPair<const TCHAR*, double> Nums[] = {{TEXT("wake_today"), Vil.WakeToday}, {TEXT("bed_today"), Vil.BedToday}, {TEXT("day_mood"), Vil.DayMood},
			{TEXT("day_base"), Vil.DayBase}, {TEXT("sleep_adj"), Vil.SleepAdj}, {TEXT("mood"), Vil.Mood}, {TEXT("topic"), Vil.Topic}};
		for (const TPair<const TCHAR*, double>& P : Nums)
		{
			O->SetStringField(P.Key, Bits(P.Value));
		}
		const TPair<const TCHAR*, FString> Strs[] = {{TEXT("activity"), Vil.Activity}, {TEXT("reason"), Vil.Reason}, {TEXT("place"), Vil.Place},
			{TEXT("target"), Vil.TargetAgent}, {TEXT("day_cause"), Vil.DayCause}, {TEXT("mood_label"), Vil.MoodLabel}, {TEXT("mood_cause"), Vil.MoodCause},
			{TEXT("topic_text"), Vil.TopicText}};
		for (const TPair<const TCHAR*, FString>& P : Strs)
		{
			O->SetStringField(P.Key, P.Value);
		}
		O->SetStringField(TEXT("busy_until"), FString::Printf(TEXT("%lld"), Vil.BusyUntil));
		O->SetStringField(TEXT("approach_until"), FString::Printf(TEXT("%lld"), Vil.ApproachUntil));
		O->SetBoolField(TEXT("asleep"), Vil.bAsleep);
		O->SetBoolField(TEXT("force_decide"), Vil.bForceDecide);
		O->SetBoolField(TEXT("eating"), Vil.bEating);
		O->SetBoolField(TEXT("indoors"), Vil.bIndoors);
		TArray<TSharedPtr<FJsonValue>> Rels; // in insertion order (ties in decisions depend on it)
		for (const TPair<FString, FRel>& R : Vil.Rel)
		{
			TSharedRef<FJsonObject> RO = MakeShared<FJsonObject>();
			RO->SetStringField(TEXT("with"), R.Key);
			RO->SetStringField(TEXT("affection"), Bits(R.Value.Affection));
			RO->SetStringField(TEXT("familiarity"), Bits(R.Value.Familiarity));
			RO->SetStringField(TEXT("fear"), Bits(R.Value.Fear));
			Rels.Add(MakeShared<FJsonValueObject>(RO));
		}
		O->SetArrayField(TEXT("relationships"), Rels);
		TArray<TSharedPtr<FJsonValue>> Bs; // in insertion order
		for (const TPair<FString, FBelief>& B : Vil.Beliefs)
		{
			TSharedRef<FJsonObject> BO = MakeShared<FJsonObject>();
			BO->SetStringField(TEXT("claim"), B.Key);
			BO->SetStringField(TEXT("strength"), Bits(B.Value.Strength));
			BO->SetStringField(TEXT("evidence"), B.Value.Evidence);
			BO->SetNumberField(TEXT("day"), B.Value.Day);
			Bs.Add(MakeShared<FJsonValueObject>(BO));
		}
		O->SetArrayField(TEXT("beliefs"), Bs);
		if (Vil.bHasIntention)
		{
			TSharedRef<FJsonObject> IO = MakeShared<FJsonObject>();
			IO->SetStringField(TEXT("verb"), Vil.Intention.Verb);
			IO->SetStringField(TEXT("target"), Vil.Intention.Target);
			IO->SetStringField(TEXT("reason"), Vil.Intention.Reason);
			IO->SetStringField(TEXT("until"), FString::Printf(TEXT("%lld"), Vil.Intention.Until));
			O->SetObjectField(TEXT("intention"), IO);
		}
		TSharedRef<FJsonObject> RdO = MakeShared<FJsonObject>();
		for (const TPair<FString, FString>& Rd : Vil.Readings)
		{
			RdO->SetStringField(Rd.Key, Rd.Value);
		}
		O->SetObjectField(TEXT("readings"), RdO);
		if (Vil.bHasTogether)
		{
			const FTogether& T = Vil.Together;
			TSharedRef<FJsonObject> TO = MakeShared<FJsonObject>();
			TO->SetStringField(TEXT("kind"), T.Kind);
			TO->SetStringField(TEXT("place"), T.Place);
			TO->SetStringField(TEXT("state"), T.State);
			TO->SetStringField(TEXT("x"), Bits(T.Pos[0]));
			TO->SetStringField(TEXT("y"), Bits(T.Pos[1]));
			TO->SetStringField(TEXT("since"), I(T.Since));
			TO->SetStringField(TEXT("lost"), I(T.Lost));
			TO->SetStringField(TEXT("until"), I(T.Until));
			TO->SetBoolField(TEXT("away"), T.bAway);
			TO->SetBoolField(TEXT("waited"), T.bWaited);
			O->SetObjectField(TEXT("together"), TO);
		}
		O->SetBoolField(TEXT("waiting"), Vil.bWaiting);
		if (Vil.TogetherLast.bHas)
		{
			TSharedRef<FJsonObject> LO = MakeShared<FJsonObject>();
			LO->SetStringField(TEXT("kind"), Vil.TogetherLast.Kind);
			LO->SetStringField(TEXT("place"), Vil.TogetherLast.Place);
			LO->SetStringField(TEXT("why"), Vil.TogetherLast.Why);
			LO->SetBoolField(TEXT("done"), Vil.TogetherLast.bDone);
			LO->SetStringField(TEXT("minute"), I(Vil.TogetherLast.Minute));
			O->SetObjectField(TEXT("together_last"), LO);
		}
		Vs->SetObjectField(N, O);
	}
	Root->SetObjectField(TEXT("state"), Vs);
	TArray<TSharedPtr<FJsonValue>> Src;
	for (const TPair<FString, TArray<double>>& S : Sources)
	{
		Src.Add(MakeShared<FJsonValueString>(S.Key + TEXT("|") + Bits(S.Value[0]) + TEXT("|") + Bits(S.Value[1])));
	}
	Root->SetArrayField(TEXT("sources"), Src);
	TSharedRef<FJsonObject> CD = MakeShared<FJsonObject>();
	for (const TPair<FString, int64>& P : PairCooldown)
	{
		CD->SetStringField(P.Key, FString::Printf(TEXT("%lld"), P.Value));
	}
	Root->SetObjectField(TEXT("pair_cooldown"), CD);
	FString Out;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Out));
	return Out;
}

bool FVillageLife::LoadState(const FString& Json)
{
	TSharedPtr<FJsonObject> Root;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Root) || !Root.IsValid()
		|| Root->GetStringField(TEXT("villagers")) != FString::Join(Order, TEXT(",")) || static_cast<int32>(Root->GetNumberField(TEXT("seed"))) != Seed)
	{
		return false;
	}
	const TSharedPtr<FJsonObject>* VsP = nullptr;
	if (!Root->TryGetObjectField(TEXT("state"), VsP))
	{
		return false;
	}
	for (const FString& N : Order)
	{
		const TSharedPtr<FJsonObject>* OP = nullptr;
		if (!(*VsP)->TryGetObjectField(N, OP) || !(*OP)->HasField(TEXT("x")))
		{
			return false; // not this format (an older save): start the lives afresh
		}
	}
	for (const FString& N : Order)
	{
		const TSharedPtr<FJsonObject> O = (*VsP)->GetObjectField(N);
		FVillager& Vil = V[N];
		// a field the save lacks keeps its current value (names, not positions: adding a field never breaks old saves)
		auto ReadNum = [&O](const TCHAR* K, double& Out) { FString H; if (O->TryGetStringField(K, H)) { Out = FromBits(H); } };
		auto ReadStr = [&O](const TCHAR* K, FString& Out) { O->TryGetStringField(K, Out); };
		ReadNum(TEXT("x"), Vil.Pos[0]);
		ReadNum(TEXT("y"), Vil.Pos[1]);
		for (int32 n = 0; n < 3; ++n)
		{
			ReadNum(*(FString(TEXT("need_")) + GNeedNames[n]), Vil.Needs[n]);
		}
		for (int32 e = 0; e < FVillager::NumEmo; ++e)
		{
			const TSharedPtr<FJsonObject>* Em = nullptr;
			if (O->TryGetObjectField(FString(TEXT("emotion_")) + GEmoNames[e], Em))
			{
				FString H;
				if ((*Em)->TryGetStringField(TEXT("value"), H))
				{
					Vil.Emo[e] = FromBits(H);
				}
				(*Em)->TryGetStringField(TEXT("source"), Vil.EmoSource[e]);
				(*Em)->TryGetStringField(TEXT("cause"), Vil.EmoCause[e]);
				Vil.EmoAbout[e].Reset();
				(*Em)->TryGetStringField(TEXT("about"), Vil.EmoAbout[e]);
			}
		}
		ReadNum(TEXT("wake_today"), Vil.WakeToday);
		ReadNum(TEXT("bed_today"), Vil.BedToday);
		ReadNum(TEXT("day_mood"), Vil.DayMood);
		ReadNum(TEXT("day_base"), Vil.DayBase);
		ReadNum(TEXT("sleep_adj"), Vil.SleepAdj);
		ReadNum(TEXT("mood"), Vil.Mood);
		ReadNum(TEXT("topic"), Vil.Topic);
		ReadStr(TEXT("activity"), Vil.Activity);
		ReadStr(TEXT("reason"), Vil.Reason);
		ReadStr(TEXT("place"), Vil.Place);
		ReadStr(TEXT("target"), Vil.TargetAgent);
		ReadStr(TEXT("day_cause"), Vil.DayCause);
		ReadStr(TEXT("mood_label"), Vil.MoodLabel);
		ReadStr(TEXT("mood_cause"), Vil.MoodCause);
		ReadStr(TEXT("topic_text"), Vil.TopicText);
		FString I64;
		if (O->TryGetStringField(TEXT("busy_until"), I64))
		{
			Vil.BusyUntil = FCString::Atoi64(*I64);
		}
		if (O->TryGetStringField(TEXT("approach_until"), I64))
		{
			Vil.ApproachUntil = FCString::Atoi64(*I64);
		}
		O->TryGetBoolField(TEXT("asleep"), Vil.bAsleep);
		O->TryGetBoolField(TEXT("force_decide"), Vil.bForceDecide);
		O->TryGetBoolField(TEXT("eating"), Vil.bEating);
		O->TryGetBoolField(TEXT("indoors"), Vil.bIndoors);
		const TArray<TSharedPtr<FJsonValue>>* Rels = nullptr;
		if (O->TryGetArrayField(TEXT("relationships"), Rels))
		{
			Vil.Rel.Reset();
			for (const TSharedPtr<FJsonValue>& RV : *Rels)
			{
				const TSharedPtr<FJsonObject> RO = RV->AsObject();
				FRel Rel;
				FString H;
				if (RO->TryGetStringField(TEXT("affection"), H)) { Rel.Affection = FromBits(H); }
				if (RO->TryGetStringField(TEXT("familiarity"), H)) { Rel.Familiarity = FromBits(H); }
				if (RO->TryGetStringField(TEXT("fear"), H)) { Rel.Fear = FromBits(H); }
				Vil.Rel.Add(TPair<FString, FRel>(RO->GetStringField(TEXT("with")), Rel));
			}
		}
		const TArray<TSharedPtr<FJsonValue>>* Bs = nullptr;
		if (O->TryGetArrayField(TEXT("beliefs"), Bs))
		{
			Vil.Beliefs.Reset();
			for (const TSharedPtr<FJsonValue>& BV : *Bs)
			{
				const TSharedPtr<FJsonObject> BO = BV->AsObject();
				FBelief B;
				FString H;
				if (BO->TryGetStringField(TEXT("strength"), H)) { B.Strength = FromBits(H); }
				BO->TryGetStringField(TEXT("evidence"), B.Evidence);
				B.Day = static_cast<int32>(BO->GetNumberField(TEXT("day")));
				Vil.Beliefs.Add(TPair<FString, FBelief>(BO->GetStringField(TEXT("claim")), B));
			}
		}
		const TSharedPtr<FJsonObject>* IO = nullptr;
		Vil.bHasIntention = O->TryGetObjectField(TEXT("intention"), IO);
		if (Vil.bHasIntention)
		{
			(*IO)->TryGetStringField(TEXT("verb"), Vil.Intention.Verb);
			(*IO)->TryGetStringField(TEXT("target"), Vil.Intention.Target);
			(*IO)->TryGetStringField(TEXT("reason"), Vil.Intention.Reason);
			Vil.Intention.Until = FCString::Atoi64(*(*IO)->GetStringField(TEXT("until")));
		}
		const TSharedPtr<FJsonObject>* TO = nullptr;
		Vil.bHasTogether = O->TryGetObjectField(TEXT("together"), TO);
		if (Vil.bHasTogether)
		{
			FTogether& T = Vil.Together;
			(*TO)->TryGetStringField(TEXT("kind"), T.Kind);
			(*TO)->TryGetStringField(TEXT("place"), T.Place);
			(*TO)->TryGetStringField(TEXT("state"), T.State);
			T.Pos[0] = FromBits((*TO)->GetStringField(TEXT("x")));
			T.Pos[1] = FromBits((*TO)->GetStringField(TEXT("y")));
			T.Since = FCString::Atoi64(*(*TO)->GetStringField(TEXT("since")));
			T.Lost = FCString::Atoi64(*(*TO)->GetStringField(TEXT("lost")));
			T.Until = FCString::Atoi64(*(*TO)->GetStringField(TEXT("until")));
			(*TO)->TryGetBoolField(TEXT("away"), T.bAway);
			(*TO)->TryGetBoolField(TEXT("waited"), T.bWaited);
		}
		O->TryGetBoolField(TEXT("waiting"), Vil.bWaiting);
		const TSharedPtr<FJsonObject>* LO = nullptr;
		Vil.TogetherLast.bHas = O->TryGetObjectField(TEXT("together_last"), LO);
		if (Vil.TogetherLast.bHas)
		{
			(*LO)->TryGetStringField(TEXT("kind"), Vil.TogetherLast.Kind);
			(*LO)->TryGetStringField(TEXT("place"), Vil.TogetherLast.Place);
			(*LO)->TryGetStringField(TEXT("why"), Vil.TogetherLast.Why);
			(*LO)->TryGetBoolField(TEXT("done"), Vil.TogetherLast.bDone);
			Vil.TogetherLast.Minute = FCString::Atoi64(*(*LO)->GetStringField(TEXT("minute")));
		}
		const TSharedPtr<FJsonObject>* RdO = nullptr;
		if (O->TryGetObjectField(TEXT("readings"), RdO))
		{
			Vil.Readings.Reset();
			for (const TPair<FString, TSharedPtr<FJsonValue>>& Rd : (*RdO)->Values)
			{
				Vil.Readings.Add(Rd.Key, Rd.Value->AsString());
			}
		}
	}
	Sources.Reset();
	for (const TSharedPtr<FJsonValue>& S : Root->GetArrayField(TEXT("sources")))
	{
		TArray<FString> P;
		S->AsString().ParseIntoArray(P, TEXT("|"), false);
		if (P.Num() == 3)
		{
			TArray<double> XY;
			XY.Add(FromBits(P[1]));
			XY.Add(FromBits(P[2]));
			Sources.Add(TPair<FString, TArray<double>>(P[0], XY));
		}
	}
	PairCooldown.Reset();
	for (const TPair<FString, TSharedPtr<FJsonValue>>& P : Root->GetObjectField(TEXT("pair_cooldown"))->Values)
	{
		PairCooldown.Add(P.Key, FCString::Atoi64(*P.Value->AsString()));
	}
	Minute = static_cast<int64>(Root->GetNumberField(TEXT("minute")));
	return true;
}
