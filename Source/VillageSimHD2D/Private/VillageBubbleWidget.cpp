#include "VillageBubbleWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/TextBlock.h"
#include "Styling/CoreStyle.h"

TSharedRef<SWidget> UVillageBubbleWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		Panel = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Panel"));
		Panel->SetBrushColor(FLinearColor(0.03f, 0.03f, 0.06f, 0.78f)); // dark, slightly see-through: readable on sunny grass and at night
		Panel->SetPadding(FMargin(10.0f, 5.0f));
		Label = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Label"));
		Label->SetAutoWrapText(true);
		Label->SetWrapTextAt(320.0f);
		Label->SetJustification(ETextJustify::Center);
		Panel->SetContent(Label);
		WidgetTree->RootWidget = Panel;
	}
	TSharedRef<SWidget> W = Super::RebuildWidget();
	Apply();
	return W;
}

void UVillageBubbleWidget::SetLine(const FString& Text, const FLinearColor& InColour, int32 InFontSize)
{
	Line = Text;
	Colour = InColour;
	FontSize = InFontSize;
	Apply();
}

void UVillageBubbleWidget::Apply()
{
	if (Label)
	{
		Label->SetText(FText::FromString(Line));
		Label->SetColorAndOpacity(FSlateColor(Colour));
		Label->SetFont(FCoreStyle::GetDefaultFontStyle(TEXT("Bold"), FontSize));
	}
}
