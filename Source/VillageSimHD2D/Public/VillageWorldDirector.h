#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VillageWorldDirector.generated.h"

class ADirectionalLight;
class ASkyLight;
class APostProcessVolume;

/**
 * Drives the sun, a moon, the sky light and the exposure from the village clock, so the day/night cycle is live. It is the
 * runtime version of tools/time_of_day_core.py (same model: the sun's elevation follows a sine over the day, 0 deg at 06:00
 * and 18:00, 70 deg at noon). The sun and sky light must be Movable (tools/setup_navigation.py does that). Spawned by
 * AVillageGameMode; harmless if the level has no sun.
 *
 *   console: village.LightInfo      log the current lighting values (used by tools/test_world.py)
 */
UCLASS()
class VILLAGESIMHD2D_API AVillageWorldDirector : public AActor
{
	GENERATED_BODY()

public:
	AVillageWorldDirector();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** Sun yaw by hour: stays in the back half of the sky so character shadows fall toward the camera (see the .cpp). */
	static float YawForHour(float Hour);
	/** Sun elevation in degrees for an hour of the day (negative = below the horizon). */
	static float ElevationForHour(float Hour);

	void Apply(float Hour);
	FString Describe() const;

private:
	UPROPERTY(Transient)
	TObjectPtr<ADirectionalLight> Sun;
	UPROPERTY(Transient)
	TObjectPtr<ADirectionalLight> Moon;
	UPROPERTY(Transient)
	TObjectPtr<ASkyLight> Sky;
	UPROPERTY(Transient)
	TObjectPtr<APostProcessVolume> Post;

	float LastHour = -1.0f;
	float LastYaw = 180.0f, LastElevation = 0.0f;
	float LastSunIntensity = 0.0f;
	float LastMoonIntensity = 0.0f;
	float LastSkyIntensity = 0.0f;
};
