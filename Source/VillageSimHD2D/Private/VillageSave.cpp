#include "VillageSave.h"

#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageSave, Log, All);

namespace
{
	TMap<FString, FString>& Staged()
	{
		static TMap<FString, FString> S;
		return S;
	}

	FString JournalPath() { return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Village"), TEXT("commit.journal")); }

	/** Every file of the set, one absolute path per line, put in place in one rename: its presence is the commit point. */
	bool WriteJournal(const TArray<FString>& Paths)
	{
		const FString Tmp = JournalPath() + TEXT(".tmp");
		return FFileHelper::SaveStringToFile(FString::Join(Paths, TEXT("\n")), *Tmp, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)
			&& IFileManager::Get().Move(*JournalPath(), *Tmp, /*bReplace*/ true, /*bEvenIfReadOnly*/ true);
	}

	/** Move every temp file of the journal's set into place; true if none is left over. */
	bool RollForward(const TArray<FString>& Paths)
	{
		bool bAll = true;
		for (const FString& Path : Paths)
		{
			const FString Tmp = Path + TEXT(".tmp");
			if (IFileManager::Get().FileExists(*Tmp) && !IFileManager::Get().Move(*Path, *Tmp, /*bReplace*/ true, /*bEvenIfReadOnly*/ true))
			{
				UE_LOG(LogVillageSave, Error, TEXT("[save] could not move %s into place; the journal is kept so the next start finishes it"), *Path);
				bAll = false;
			}
		}
		return bAll;
	}

	FAutoConsoleCommand GSaveCrashCmd(TEXT("village.SaveCrash"), TEXT("village.SaveCrash: stage a quests + inventory set and stop after the first move, as a crash would (tests, spec W2)"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			if (Args.Num() >= 1)
			{
				const FString Base = FString::Join(Args, TEXT(" ")); // the path may contain spaces ("Unreal Projects")
				const FString Dir = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Village"));
				FString A, B;
				FFileHelper::LoadFileToString(A, *(Base + TEXT(".a")));
				FFileHelper::LoadFileToString(B, *(Base + TEXT(".b")));
				if (A.IsEmpty() || B.IsEmpty())
				{
					UE_LOG(LogVillageSave, Error, TEXT("[village.SaveCrash] fixture %s.a/.b not found or empty: nothing done"), *Base);
					return;
				}
				VillageSave::DebugInterruptedFlush(FPaths::Combine(Dir, TEXT("world_state.json")), A, FPaths::Combine(Dir, TEXT("quests.json")), B);
			}
		}));
}

namespace VillageSave
{
	void Stage(const FString& Path, const FString& Text)
	{
		Staged().Add(Path, Text);
	}

	int32 Flush()
	{
		TMap<FString, FString>& S = Staged();
		if (S.Num() == 0)
		{
			return 0;
		}
		// 1) every file to a temp file next to it; if any of these fails, nothing is moved and the old set stays intact
		TArray<FString> Written;
		for (const TPair<FString, FString>& P : S)
		{
			const FString Tmp = P.Key + TEXT(".tmp");
			if (!FFileHelper::SaveStringToFile(P.Value, *Tmp, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
			{
				UE_LOG(LogVillageSave, Error, TEXT("[save] could not write %s: the previous save is kept"), *Tmp);
				for (const FString& W : Written)
				{
					IFileManager::Get().Delete(*(W + TEXT(".tmp")), false, true, true);
				}
				return 0; // keep the staged content: the next flush tries again
			}
			Written.Add(P.Key);
		}
		// 2) the commit point: the journal names the whole set. From here a crash is finished by Recover() at the next start.
		if (!WriteJournal(Written))
		{
			UE_LOG(LogVillageSave, Error, TEXT("[save] could not write the journal: the previous save is kept"));
			for (const FString& W : Written)
			{
				IFileManager::Get().Delete(*(W + TEXT(".tmp")), false, true, true);
			}
			return 0;
		}
		// 3) move them all into place; only when every move succeeded is the journal removed
		if (!RollForward(Written))
		{
			return 0; // staged content kept; the journal finishes the set at the next start
		}
		IFileManager::Get().Delete(*JournalPath(), false, true, true);
		TArray<FString> Names;
		for (const FString& Path : Written)
		{
			Names.Add(FPaths::GetCleanFilename(Path));
		}
		Names.Sort();
		UE_LOG(LogVillageSave, Log, TEXT("[save] wrote %d file(s) as one set: %s"), Written.Num(), *FString::Join(Names, TEXT(", ")));
		S.Reset();
		return Written.Num();
	}

	void Recover()
	{
		const FString Dir = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Village"));
		FString Journal;
		if (FFileHelper::LoadFileToString(Journal, *JournalPath()))
		{
			TArray<FString> Paths;
			Journal.ParseIntoArrayLines(Paths);
			if (RollForward(Paths))
			{
				IFileManager::Get().Delete(*JournalPath(), false, true, true);
			}
			UE_LOG(LogVillageSave, Warning, TEXT("[save] recovered an interrupted save: finished moving %d file(s) of the set"), Paths.Num());
		}
		// temp files with no journal belong to a set that never reached its commit point: the old set stands
		TArray<FString> Stray;
		IFileManager::Get().FindFiles(Stray, *FPaths::Combine(Dir, TEXT("*.tmp")), true, false);
		for (const FString& F : Stray)
		{
			IFileManager::Get().Delete(*FPaths::Combine(Dir, F), false, true, true);
			UE_LOG(LogVillageSave, Warning, TEXT("[save] discarded %s (its set was never committed)"), *F);
		}
	}

	void DebugInterruptedFlush(const FString& PathA, const FString& TextA, const FString& PathB, const FString& TextB)
	{
		FFileHelper::SaveStringToFile(TextA, *(PathA + TEXT(".tmp")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		FFileHelper::SaveStringToFile(TextB, *(PathB + TEXT(".tmp")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		WriteJournal({PathA, PathB});
		IFileManager::Get().Move(*PathA, *(PathA + TEXT(".tmp")), true, true); // ... and the "crash" comes before PathB is moved
		UE_LOG(LogVillageSave, Warning, TEXT("[village.SaveCrash] moved %s, left %s.tmp and the journal"), *FPaths::GetCleanFilename(PathA), *FPaths::GetCleanFilename(PathB));
	}
}
