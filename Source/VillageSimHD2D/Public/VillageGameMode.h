#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "VillageGameMode.generated.h"

UCLASS()
class VILLAGESIMHD2D_API AVillageGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AVillageGameMode();

	virtual void StartPlay() override;
};
