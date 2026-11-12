#include "VillageAIController.h"

AVillageAIController::AVillageAIController()
{
	bWantsPlayerState = true;
}

void AVillageAIController::BeginPlay()
{
	Super::BeginPlay();
}

void AVillageAIController::ExecuteVillagerAction(const FString& ActionType, const FString& ActionPayloadJson)
{
	UE_LOG(LogTemp, Log, TEXT("Executing Villager Action: %s with Payload: %s"), *ActionType, *ActionPayloadJson);
}
