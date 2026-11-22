#pragma once

#include "Dom/JsonObject.h"
#include "VillageCommissions.h"
#include "VillageLife.h"
#include "VillageQuests.h"

#include <string>

class FLifeApi
{
public:
	TSharedRef<FJsonObject> Handle(const TSharedPtr<FJsonObject>& Request);
	bool HandleObservedRun(const TSharedPtr<FJsonObject>& Request, std::string& OutJson);

private:
	struct FSession
	{
		TUniquePtr<FVillageLife> Life;
		TUniquePtr<FVillageCommissions> Commissions;
	};
	TMap<int32, FSession> Sessions;
	int32 NextId = 1;
	TMap<int32, TUniquePtr<FVillageQuests>> QuestSessions;
	int32 NextQuestId = 1;
	TUniquePtr<FVillageQuests> StatelessQuests;

	TSharedPtr<FJsonValue> QuestCommand(const FJsonObject& Request);

	static TSharedPtr<FJsonValue> Get(const FVillageLife& Sim, const FString& Villager, const FString& Field);
	static void Set(FVillageLife& Sim, const FJsonObject& Request);
	static TSharedPtr<FJsonValue> Call(FVillageLife& Sim, const FString& Method, const TArray<TSharedPtr<FJsonValue>>& Args);
	static TSharedPtr<FJsonValue> Function(const FString& Method, const TArray<TSharedPtr<FJsonValue>>& Args);
	static TSharedPtr<FJsonValue> Run(FVillageLife& Sim, const FJsonObject& Request, bool bStep);
};

void RunLifeScenario(FVillageLife& Sim, const FString& Scenario, int64 Minutes);
