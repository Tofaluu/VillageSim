#pragma once

#include "CoreMinimal.h"
#include "AIController.h"
#include "VillageAIController.generated.h"

UCLASS()
class VILLAGESIMHD2D_API AVillageAIController : public AAIController
{
	GENERATED_BODY()

public:
	AVillageAIController();

protected:
	virtual void BeginPlay() override;

public:
	/** Request an action execution from parsed LLM decision */
	UFUNCTION(BlueprintCallable, Category = "Village|AI")
	void ExecuteVillagerAction(const FString& ActionType, const FString& ActionPayloadJson);
};
