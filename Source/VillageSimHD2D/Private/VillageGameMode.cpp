#include "VillageGameMode.h"
#include "VillageCharacter.h"

AVillageGameMode::AVillageGameMode()
{
	DefaultPawnClass = AVillageCharacter::StaticClass();
}
