#include "VillageSave.h"

#include "HAL/FileManager.h"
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
		// 2) move them all into place (a short window instead of one per change)
		for (const FString& Path : Written)
		{
			IFileManager::Get().Move(*Path, *(Path + TEXT(".tmp")), /*bReplace*/ true, /*bEvenIfReadOnly*/ true);
		}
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
}
