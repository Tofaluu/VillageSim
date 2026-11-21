#include "VillageHudWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Styling/CoreStyle.h"
#include "VillageCommissionSubsystem.h"
#include "VillageInventorySubsystem.h"
#include "VillageMemorySubsystem.h"
#include "VillagePrompts.h"
#include "VillageQuestSubsystem.h"

TSharedRef<SWidget> UVillageHudWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
		WidgetTree->RootWidget = Root;

		UBorder* Box = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Box"));
		Box->SetBrushColor(FLinearColor(0.04f, 0.03f, 0.07f, 0.90f));
		Box->SetPadding(FMargin(16.0f, 10.0f));
		UVerticalBox* Stack = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Stack"));
		Box->SetContent(Stack);

		auto MakeText = [this, Stack](const TCHAR* Name, const FLinearColor& Colour, int32 Size, const TCHAR* Weight)
		{
			UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), Name);
			T->SetColorAndOpacity(FSlateColor(Colour));
			T->SetFont(FCoreStyle::GetDefaultFontStyle(Weight, Size));
			Stack->AddChildToVerticalBox(T)->SetPadding(FMargin(0.0f, 2.0f));
			return T;
		};
		TimeText = MakeText(TEXT("Time"), FLinearColor(0.99f, 0.78f, 0.35f), 20, TEXT("Bold"));
		ItemsText = MakeText(TEXT("Items"), FLinearColor(0.96f, 0.95f, 0.9f), 17, TEXT("Regular"));
		TaskText = MakeText(TEXT("Task"), FLinearColor(0.68f, 0.82f, 1.0f), 17, TEXT("Regular"));

		UCanvasPanelSlot* CS = Root->AddChildToCanvas(Box);
		CS->SetAnchors(FAnchors(0.0f, 0.0f, 0.0f, 0.0f));
		CS->SetAutoSize(true);
		CS->SetPosition(FVector2D(18.0f, 18.0f));
	}
	return Super::RebuildWidget();
}

void UVillageHudWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	Refresh -= InDeltaTime;
	if (Refresh > 0.0f || !TimeText)
	{
		return;
	}
	Refresh = 0.4f;

	UGameInstance* GI = GetGameInstance();
	if (!GI)
	{
		return;
	}
	if (const UVillageMemorySubsystem* Mem = GI->GetSubsystem<UVillageMemorySubsystem>())
	{
		const float H = Mem->GetHour();
		const int32 Hours = FMath::FloorToInt(H);
		const int32 Minutes = FMath::FloorToInt((H - Hours) * 60.0f);
		TimeText->SetText(FText::FromString(FString::Printf(TEXT("Day %d   %02d:%02d   %s"), Mem->GetDay(), Hours, Minutes, *VillagePrompts::PeriodName(H))));
	}
	if (const UVillageInventorySubsystem* Inv = GI->GetSubsystem<UVillageInventorySubsystem>())
	{
		ItemsText->SetText(FText::FromString(TEXT("You carry: ") + Inv->Contents(TEXT("player"))));
	}
	if (const UVillageQuestSubsystem* Q = GI->GetSubsystem<UVillageQuestSubsystem>())
	{
		const FString Line = Q->ActiveTaskLine();
		FString Tasks = Line.IsEmpty() ? FString(TEXT("No open chores. Ask around for work.")) : TEXT("Chore: ") + Line;
		if (const auto* C = GetWorld()->GetSubsystem<UVillageCommissionSubsystem>())
		{
			const FString Errands = C->ActiveErrands();
			if (!Errands.IsEmpty()) { Tasks += TEXT("\n") + Errands; }
		}
		TaskText->SetText(FText::FromString(Tasks));
	}
}

FString UVillageHudWidget::GetShownText() const
{
	if (!TimeText)
	{
		return FString();
	}
	return TimeText->GetText().ToString() + TEXT(" | ") + ItemsText->GetText().ToString() + TEXT(" | ") + TaskText->GetText().ToString();
}

#include "HAL/IConsoleManager.h"
#include "UObject/UObjectIterator.h"

static FAutoConsoleCommandWithWorldAndArgs GHudCmd(TEXT("village.Hud"), TEXT("Log the text currently shown on the HUD"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
	{
		for (TObjectIterator<UVillageHudWidget> It; It; ++It)
		{
			if (It->GetWorld() == World)
			{
				UE_LOG(LogTemp, Log, TEXT("[village.Hud] %s"), *It->GetShownText());
			}
		}
	}));
