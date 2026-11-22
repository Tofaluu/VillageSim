#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "VillageBubbleWidget.generated.h"

class UImage;
class UTextBlock;

/**
 * A speech bubble (and the debug line) above a character, built in code: the text on a dark pixel frame,
 * drawn on the screen at a fixed size, so it stays readable over bright ground by day and at any distance (spec U6).
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageBubbleWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetLine(const FString& Text, bool bInDebug = false);
	const FString& GetLine() const { return Line; }

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;

private:
	void Apply();

	UPROPERTY(Transient)
	TObjectPtr<UImage> Tail;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> Label;

	FString Line;
	bool bDebug = false;
};
