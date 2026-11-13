#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "VillageHudWidget.generated.h"

class UTextBlock;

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
	TObjectPtr<UTextBlock> ItemsText;
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> TaskText;

	float Refresh = 0.0f;
};
