#include "VillageBubbleWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "VillageUI.h"

TSharedRef<SWidget> UVillageBubbleWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UVerticalBox* Stack = WidgetTree->ConstructWidget<UVerticalBox>();
		WidgetTree->RootWidget = Stack;

		UBorder* Panel = WidgetTree->ConstructWidget<UBorder>();
		Panel->SetBrush(VillageUI::Frame());
		Panel->SetPadding(FMargin(16, 10));
		Label = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Label"));
		Label->SetAutoWrapText(true);
		Label->SetWrapTextAt(352.0f);
		Label->SetJustification(ETextJustify::Center);
		Panel->SetContent(Label);
		Stack->AddChildToVerticalBox(Panel);

		Tail = WidgetTree->ConstructWidget<UImage>();
		VillageUI::SetIcon(*Tail, TEXT("Tail"), FVector2D(24, 16));
		UVerticalBoxSlot* TailSlot = Stack->AddChildToVerticalBox(Tail);
		TailSlot->SetHorizontalAlignment(HAlign_Center);
		TailSlot->SetPadding(FMargin(0, -2, 0, 0));
	}
	TSharedRef<SWidget> W = Super::RebuildWidget();
	Apply();
	return W;
}

void UVillageBubbleWidget::SetLine(const FString& Text, bool bInDebug)
{
	Line = Text;
	bDebug = bInDebug;
	Apply();
}

void UVillageBubbleWidget::Apply()
{
	if (Label)
	{
		Label->SetText(FText::FromString(Line));
		Label->SetColorAndOpacity(FSlateColor(bDebug ? VillageUI::Muted : VillageUI::Gold));
		Label->SetFont(VillageUI::Font(bDebug ? 2 : 3));
		Tail->SetVisibility(bDebug ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	}
}
