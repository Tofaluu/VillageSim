#include "VillageData.h"

#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageData, Log, All);

namespace
{
	struct FDataFile
	{
		FDateTime Stamp;
		double LastCheck = -1.0;
		uint32 Version = 0;
		FString Text;
		TSharedPtr<FJsonObject> Json;
		bool bJsonParsed = false;
	};

	TMap<FString, FDataFile>& DataFiles()
	{
		static TMap<FString, FDataFile> Files;
		return Files;
	}

	TSet<FString>& Reported()
	{
		static TSet<FString> R;
		return R;
	}

	/** The cached file, read again if it changed on disk (checked at most once a second). */
	FDataFile& Fresh(const FString& RelPath)
	{
		FDataFile& F = DataFiles().FindOrAdd(RelPath);
		const double Now = FPlatformTime::Seconds();
		if (F.Version != 0 && Now - F.LastCheck < 1.0)
		{
			return F;
		}
		F.LastCheck = Now;
		const FString Full = FPaths::Combine(FPaths::ProjectDir(), RelPath);
		const FDateTime Stamp = IFileManager::Get().GetTimeStamp(*Full);
		if (F.Version != 0 && Stamp == F.Stamp)
		{
			return F;
		}
		F.Stamp = Stamp;
		F.Text.Reset();
		F.Json.Reset();
		F.bJsonParsed = false;
		if (!FFileHelper::LoadFileToString(F.Text, *Full))
		{
			UE_LOG(LogVillageData, Error, TEXT("%s is missing"), *RelPath);
		}
		++F.Version;
		if (F.Version > 1)
		{
			UE_LOG(LogVillageData, Log, TEXT("%s changed on disk: read again (version %u)"), *RelPath, F.Version);
			Reported().Empty(); // a fixed file may lack other keys now: report again
		}
		return F;
	}

	FAutoConsoleCommand GDataProbeCmd(TEXT("village.DataProbe"), TEXT("village.DataProbe <file> <object> <key>: read a number through the checked path (tests, spec X1)"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			if (Args.Num() >= 3)
			{
				const TSharedPtr<FJsonObject> O = VillageData::Obj(VillageData::Json(Args[0]), Args[1], Args[0]);
				UE_LOG(LogVillageData, Log, TEXT("[village.DataProbe] %s %s.%s = %f"), *Args[0], *Args[1], *Args[2], VillageData::Num(O, Args[2], Args[0]));
			}
		}));
}

namespace VillageData
{
	TSharedPtr<FJsonObject> Json(const FString& RelPath)
	{
		FDataFile& F = Fresh(RelPath);
		if (!F.bJsonParsed)
		{
			F.bJsonParsed = true;
			if (!F.Text.IsEmpty() && (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(F.Text), F.Json) || !F.Json.IsValid()))
			{
				UE_LOG(LogVillageData, Error, TEXT("%s is not valid JSON"), *RelPath);
				F.Json.Reset();
			}
			if (!F.Json.IsValid())
			{
				F.Json = MakeShared<FJsonObject>();
			}
		}
		return F.Json;
	}

	FString Text(const FString& RelPath)
	{
		return Fresh(RelPath).Text;
	}

	uint32 Version(const FString& RelPath)
	{
		return Fresh(RelPath).Version;
	}

	void Missing(const FString& RelPath, const FString& Key)
	{
		const FString Id = RelPath + TEXT(":") + Key;
		if (!Reported().Contains(Id))
		{
			Reported().Add(Id);
			UE_LOG(LogVillageData, Error, TEXT("%s has no '%s' (read as a default)"), *RelPath, *Key);
		}
	}

	double Num(const TSharedPtr<FJsonObject>& O, FStringView Key, const FString& RelPath, double Fallback)
	{
		double V = Fallback;
		if (!O.IsValid() || !O->TryGetNumberField(Key, V))
		{
			Missing(RelPath, FString(Key));
			return Fallback;
		}
		return V;
	}

	FString Str(const TSharedPtr<FJsonObject>& O, FStringView Key, const FString& RelPath, const FString& Fallback)
	{
		FString V;
		if (!O.IsValid() || !O->TryGetStringField(Key, V))
		{
			Missing(RelPath, FString(Key));
			return Fallback;
		}
		return V;
	}

	TSharedPtr<FJsonObject> Obj(const TSharedPtr<FJsonObject>& O, FStringView Key, const FString& RelPath)
	{
		const TSharedPtr<FJsonObject>* P = nullptr;
		if (!O.IsValid() || !O->TryGetObjectField(Key, P) || !P->IsValid())
		{
			Missing(RelPath, FString(Key));
			return MakeShared<FJsonObject>();
		}
		return *P;
	}
}
