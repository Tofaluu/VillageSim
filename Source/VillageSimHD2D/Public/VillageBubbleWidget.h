#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "VillageBubbleWidget.generated.h"

class UBorder;
class UTextBlock;

/**
 * A speech bubble (and the debug line) above a character, built in code: the text on a dark, slightly see-through panel,
 * drawn on the screen at a fixed size, so it stays readable over bright ground by day and at any distance (spec U6).
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageBubbleWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetLine(const FString& Text, const FLinearColor& Colour, int32 FontSize);
	const FString& GetLine() const { return Line; }

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;

private:
	void Apply();

	UPROPERTY(Transient)
	TObjectPtr<UBorder> Panel;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> Label;

	FString Line;
	FLinearColor Colour = FLinearColor::White;
	int32 FontSize = 15;
};
