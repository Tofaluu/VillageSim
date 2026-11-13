#include "VillageWorldDirector.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/GameInstance.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "VillageMemorySubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageSky, Log, All);

namespace
{
	// same constants as tools/time_of_day_core.py
	constexpr float NoonElevation = 70.0f;
	constexpr float DaySun = 6.0f;
	constexpr float DaySky = 1.5f, NightSky = 0.12f;
	constexpr float DayExposureBias = 1.0f, NightExposureBias = -2.8f;
	constexpr float MoonIntensity = 0.25f;

	FAutoConsoleCommandWithWorldAndArgs GLightInfoCmd(TEXT("village.LightInfo"), TEXT("Log the current sun/moon/sky values"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			if (!World)
			{
				return;
			}
			for (TActorIterator<AVillageWorldDirector> It(World); It; ++It)
			{
				UE_LOG(LogVillageSky, Log, TEXT("[village.LightInfo] %s"), *It->Describe());
			}
		}));
}

AVillageWorldDirector::AVillageWorldDirector()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.2f;
	SetActorTickEnabled(true);
}

float AVillageWorldDirector::YawForHour(float Hour)
{
	// The camera looks down +X and a sprite is a flat plane facing it, so a sprite only throws a visible shadow when the sun's
	// light has a good component along X: shadows then fall toward the camera, in front of the character. The sun therefore stays
	// in the back half of the sky (light travelling toward the camera) and arcs from back-right (morning, yaw 240) through
	// straight behind (noon, yaw 180) to back-left (evening, yaw 120). A sun sweeping across the screen from east to west
	// (yaw 90 at noon) runs the light along the sprite's face and the shadow collapses to a line.
	return 180.0f - FMath::Clamp((Hour - 12.0f) * 10.0f, -60.0f, 60.0f);
}

float AVillageWorldDirector::ElevationForHour(float Hour)
{
	return NoonElevation * FMath::Sin(PI * (Hour - 6.0f) / 12.0f);
}

void AVillageWorldDirector::BeginPlay()
{
	Super::BeginPlay();
	UWorld* World = GetWorld();
	for (TActorIterator<ADirectionalLight> It(World); It; ++It)
	{
		if (!Sun && *It != Moon)
		{
			Sun = *It;
		}
	}
	for (TActorIterator<ASkyLight> It(World); It; ++It)
	{
		Sky = *It;
		break;
	}
	for (TActorIterator<APostProcessVolume> It(World); It; ++It)
	{
		if (It->bUnbound)
		{
			Post = *It;
			break;
		}
	}
	if (!Sun)
	{
		UE_LOG(LogVillageSky, Warning, TEXT("no directional light in the level: the day/night cycle is off"));
		return;
	}

	// the sun must be movable to turn at runtime (tools/setup_navigation.py sets it in the level; this covers old saves)
	if (Sun->GetRootComponent()->Mobility != EComponentMobility::Movable)
	{
		UE_LOG(LogVillageSky, Warning, TEXT("the sun is not Movable; run tools/setup_navigation.py. Forcing it for this session."));
		Sun->GetRootComponent()->SetMobility(EComponentMobility::Movable);
	}
	if (Sky && Sky->GetRootComponent()->Mobility != EComponentMobility::Movable)
	{
		Sky->GetRootComponent()->SetMobility(EComponentMobility::Movable);
	}
	if (Sky)
	{
		Sky->GetLightComponent()->SetRealTimeCapture(true); // the sky colour follows the moving sun
	}

	// a dim blue moon on the opposite side of the sky, so the village is not black outside the lamp pools
	FActorSpawnParameters P;
	P.Name = TEXT("VillageMoon");
	Moon = World->SpawnActor<ADirectionalLight>(FVector(0, 0, 0), FRotator(-40.0f, 0.0f, 0.0f), P);
	if (Moon)
	{
		Moon->GetRootComponent()->SetMobility(EComponentMobility::Movable);
		UDirectionalLightComponent* M = Cast<UDirectionalLightComponent>(Moon->GetLightComponent());
		M->SetAtmosphereSunLight(false);
		M->SetLightColor(FLinearColor(0.5f, 0.6f, 1.0f));
		M->SetIntensity(0.0f);
		M->SetCastShadows(true);
	}
	UE_LOG(LogVillageSky, Log, TEXT("day/night director ready (sun=%s, moon=%s, sky=%s, post=%s)"), *GetNameSafe(Sun), *GetNameSafe(Moon), *GetNameSafe(Sky), *GetNameSafe(Post));
}

void AVillageWorldDirector::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const UVillageMemorySubsystem* Clock = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	if (Sun && Clock && !FMath::IsNearlyEqual(Clock->GetHour(), LastHour, 0.002f))
	{
		Apply(Clock->GetHour());
	}
}

void AVillageWorldDirector::Apply(float Hour)
{
	LastHour = Hour;
	const float Elev = ElevationForHour(Hour);
	LastElevation = Elev;
	const float Yaw = YawForHour(Hour);
	LastYaw = Yaw;

	// --- sun: its elevation continues below the horizon (the atmosphere goes dark by itself); light fades out around it ---
	const float Day = FMath::Clamp((Elev + 3.0f) / 15.0f, 0.0f, 1.0f);   // ~0.2 at the horizon (golden hour), 1.0 above ~12 deg
	const float Warm = FMath::Clamp(1.0f - Elev / 25.0f, 0.0f, 1.0f);    // 1 at the horizon, 0 high in the sky
	const float Fade = FMath::Clamp((Elev + 2.0f) / 4.0f, 0.0f, 1.0f);   // 0 below -2 deg
	LastSunIntensity = (Elev < 12.0f ? FMath::Lerp(2.0f, DaySun, Day) : DaySun) * Fade;
	Sun->SetActorRotation(FRotator(-Elev, Yaw, 0.0f));
	if (UDirectionalLightComponent* S = Cast<UDirectionalLightComponent>(Sun->GetLightComponent()))
	{
		S->SetIntensity(LastSunIntensity);
		S->SetLightColor(FLinearColor(1.0f, FMath::Lerp(0.95f, 0.55f, Warm), FMath::Lerp(0.85f, 0.30f, Warm)));
		S->SetAtmosphereSunLight(true);
	}

	// --- moon: fades in as the sun sets, stays opposite the sun ---
	LastMoonIntensity = MoonIntensity * FMath::Clamp((2.0f - Elev) / 8.0f, 0.0f, 1.0f);
	if (Moon)
	{
		Moon->SetActorRotation(FRotator(-FMath::Clamp(FMath::Abs(Elev), 15.0f, 60.0f), Yaw + 180.0f, 0.0f));
		Cast<UDirectionalLightComponent>(Moon->GetLightComponent())->SetIntensity(LastMoonIntensity);
	}

	// --- sky light and exposure ---
	LastSkyIntensity = FMath::Lerp(NightSky, DaySky, FMath::Clamp(0.25f + Elev / 30.0f, 0.0f, 1.0f));
	if (Sky)
	{
		Sky->GetLightComponent()->SetIntensity(LastSkyIntensity);
	}
	if (Post)
	{
		Post->Settings.bOverride_AutoExposureBias = true;
		Post->Settings.AutoExposureBias = FMath::Lerp(NightExposureBias, DayExposureBias, FMath::Clamp((Elev + 6.0f) / 20.0f, 0.0f, 1.0f));
	}
}

FString AVillageWorldDirector::Describe() const
{
	return FString::Printf(TEXT("hour=%.2f elevation=%.1f yaw=%.0f sun=%.2f moon=%.2f sky=%.2f"), LastHour, LastElevation, LastYaw, LastSunIntensity, LastMoonIntensity, LastSkyIntensity);
}
