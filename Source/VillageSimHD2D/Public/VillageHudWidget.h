#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "VillageHudWidget.generated.h"

class UHorizontalBox;
class UImage;
class UTextBlock;
class UVillageInventorySubsystem;

/**
 * Small always-on status panel in the top-left corner, built in code: day and time of day, what the player carries, and the
 * open chore. It only reads game state (clock, inventory, quests); nothing is stored here.
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageHudWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** The text currently shown (also used by tests). */
	FString GetShownText() const;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> TimeText;
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> CarryLabel;
	UPROPERTY(Transient)
	TObjectPtr<UHorizontalBox> ItemRow;
	UPROPERTY(Transient)
	TObjectPtr<UImage> ClockIcon;
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> TaskText;

	void UpdateInventory(const UVillageInventorySubsystem& Inventory);
	FString CarryContents;
	bool bInventoryReady = false;
	bool bClockReady = false;
	bool bWasNight = false;
	float Refresh = 0.0f;
};
