#include "VillageGameMode.h"
#include "EngineUtils.h"
#include "VillageCharacter.h"
#include "VillageWorldDirector.h"

AVillageGameMode::AVillageGameMode()
{
	DefaultPawnClass = AVillageCharacter::StaticClass();
}

void AVillageGameMode::StartPlay()
{
	Super::StartPlay();
	// the live day/night cycle: one director per world
	UWorld* World = GetWorld();
	bool bHasDirector = false;
	for (TActorIterator<AVillageWorldDirector> It(World); It; ++It)
	{
		bHasDirector = true;
	}
	if (World && !bHasDirector)
	{
		World->SpawnActor<AVillageWorldDirector>();
	}
}
