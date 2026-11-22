#include "LifeApi.h"

#include "HAL/PlatformTime.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

#include <iostream>
#include <string>

int wmain(int ArgC, wchar_t** ArgV)
{
	std::ios::sync_with_stdio(false);
	std::cin.tie(nullptr);

	if (ArgC != 2)
	{
		std::cerr << "Usage: LifeRunner.exe <project.uproject>\n";
		return 2;
	}
	FCommandLine::Set(TEXT(""));
	FPlatformTime::InitTiming();
	FPaths::SetProjectFilePath(ArgV[1]);
	FApp::SetProjectName(TEXT("VillageSimHD2D"));
	if (!FVillageLife::DataLoaded())
	{
		std::cerr << "Could not load data/life.json from the project directory\n";
		return 3;
	}

	FLifeApi Api;
	for (std::string Line; std::getline(std::cin, Line);)
	{
		TSharedPtr<FJsonObject> Request;
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(UTF8_TO_TCHAR(Line.c_str())), Request))
		{
			Request.Reset();
		}
		std::string FastOutput;
		if (Api.HandleObservedRun(Request, FastOutput))
		{
			std::cout << FastOutput << '\n' << std::flush;
			continue;
		}
		const TSharedRef<FJsonObject> Response = Api.Handle(Request);
		FString Output;
		FJsonSerializer::Serialize(Response, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Output));
		std::cout << TCHAR_TO_UTF8(*Output) << '\n' << std::flush;
	}
}
