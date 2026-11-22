#include "VillageHudWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "VillageCommissionSubsystem.h"
#include "VillageInventorySubsystem.h"
#include "VillageMemorySubsystem.h"
#include "VillagePrompts.h"
#include "VillageQuestSubsystem.h"
#include "VillageUI.h"

TSharedRef<SWidget> UVillageHudWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>();
		WidgetTree->RootWidget = Root;

		auto MakePanel = [this, Root](UWidget* Content, bool bRight)
		{
			UBorder* Panel = WidgetTree->ConstructWidget<UBorder>();
			Panel->SetBrush(VillageUI::Frame());
			Panel->SetPadding(FMargin(20, 12));
			Panel->SetContent(Content);
			UCanvasPanelSlot* Slot = Root->AddChildToCanvas(Panel);
			Slot->SetAnchors(FAnchors(bRight ? 1.0f : 0.0f, 0.0f));
			Slot->SetAlignment(FVector2D(bRight ? 1.0f : 0.0f, 0.0f));
			Slot->SetPosition(FVector2D(bRight ? -24.0f : 24.0f, 24.0f));
			Slot->SetAutoSize(true);
		};
		auto MakeLabel = [this](const FLinearColor& Colour, int32 Size)
		{
			UTextBlock* Label = WidgetTree->ConstructWidget<UTextBlock>();
			Label->SetColorAndOpacity(FSlateColor(Colour));
			Label->SetFont(VillageUI::Font(Size));
			return Label;
		};

		UVerticalBox* Status = WidgetTree->ConstructWidget<UVerticalBox>();
		UHorizontalBox* Clock = WidgetTree->ConstructWidget<UHorizontalBox>();
		ClockIcon = WidgetTree->ConstructWidget<UImage>();
		Clock->AddChildToHorizontalBox(ClockIcon)->SetPadding(FMargin(0, 0, 10, 0));
		TimeText = MakeLabel(VillageUI::Gold, 3);
		Clock->AddChildToHorizontalBox(TimeText)->SetVerticalAlignment(VAlign_Center);
		Status->AddChildToVerticalBox(Clock);

		UHorizontalBox* Carry = WidgetTree->ConstructWidget<UHorizontalBox>();
		CarryLabel = MakeLabel(VillageUI::Muted, 3);
		CarryLabel->SetText(FText::FromString(TEXT("You carry:")));
		UHorizontalBoxSlot* Caption = Carry->AddChildToHorizontalBox(CarryLabel);
		Caption->SetPadding(FMargin(0, 0, 16, 0));
		Caption->SetVerticalAlignment(VAlign_Center);
		ItemRow = WidgetTree->ConstructWidget<UHorizontalBox>();
		Carry->AddChildToHorizontalBox(ItemRow)->SetVerticalAlignment(VAlign_Center);
		Status->AddChildToVerticalBox(Carry)->SetPadding(FMargin(0, 6, 0, 0));
		MakePanel(Status, false);

		UVerticalBox* Tasks = WidgetTree->ConstructWidget<UVerticalBox>();
		UTextBlock* Heading = MakeLabel(VillageUI::Gold, 3);
		Heading->SetText(FText::FromString(TEXT("Errands")));
		Tasks->AddChildToVerticalBox(Heading)->SetPadding(FMargin(0, 0, 0, 4));
		TaskText = MakeLabel(VillageUI::Text, 3);
		TaskText->SetWrapTextAt(408.0f);
		Tasks->AddChildToVerticalBox(TaskText);
		MakePanel(Tasks, true);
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
		const FString Period = VillagePrompts::PeriodName(H);
		TimeText->SetText(FText::FromString(FString::Printf(TEXT("Day %d  %02d:%02d  %s"), Mem->GetDay(), Hours, Minutes, *Period)));
		const bool bNight = H < 6.0f || H >= 18.0f;
		if (!bClockReady || bNight != bWasNight)
		{
			VillageUI::SetIcon(*ClockIcon, bNight ? TEXT("Moon") : TEXT("Sun"));
			bClockReady = true;
			bWasNight = bNight;
		}
	}
	if (const UVillageInventorySubsystem* Inv = GI->GetSubsystem<UVillageInventorySubsystem>())
	{
		UpdateInventory(*Inv);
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

void UVillageHudWidget::UpdateInventory(const UVillageInventorySubsystem& Inventory)
{
	const FString Owner = TEXT("player");
	const FString Contents = Inventory.Contents(Owner);
	if (bInventoryReady && Contents == CarryContents)
	{
		return;
	}
	bInventoryReady = true;
	CarryContents = Contents;
	ItemRow->ClearChildren();

	TArray<FString> Items = Inventory.ItemsOf(Owner);
	Items.Sort();
	if (Items.RemoveSingle(TEXT("coin")))
	{
		Items.Insert(TEXT("coin"), 0);
	}
	if (Items.IsEmpty())
	{
		UTextBlock* Empty = WidgetTree->ConstructWidget<UTextBlock>();
		Empty->SetText(FText::FromString(Contents));
		Empty->SetFont(VillageUI::Font(3));
		Empty->SetColorAndOpacity(FSlateColor(VillageUI::Text));
		ItemRow->AddChildToHorizontalBox(Empty)->SetVerticalAlignment(VAlign_Center);
	}
	for (const FString& Item : Items)
	{
		const int32 Count = Inventory.Count(Owner, Item);
		UHorizontalBox* Entry = WidgetTree->ConstructWidget<UHorizontalBox>();
		UImage* Icon = WidgetTree->ConstructWidget<UImage>();
		TArray<FString> Words;
		Item.ParseIntoArray(Words, TEXT("_"));
		for (FString& Word : Words)
		{
			Word[0] = FChar::ToUpper(Word[0]);
		}
		const bool bHasIcon = VillageUI::SetIcon(*Icon, FString::Join(Words, TEXT("")));
		if (bHasIcon)
		{
			Entry->AddChildToHorizontalBox(Icon)->SetPadding(FMargin(0, 0, 4, 0));
		}

		UTextBlock* Quantity = WidgetTree->ConstructWidget<UTextBlock>();
		const FString Description = FString::Printf(TEXT("%d %s"), Count, *Inventory.ItemName(Item, Count));
		Quantity->SetText(FText::FromString(bHasIcon ? FString::FromInt(Count) : Description));
		Quantity->SetFont(VillageUI::Font(3));
		Quantity->SetColorAndOpacity(FSlateColor(VillageUI::Text));
		Entry->AddChildToHorizontalBox(Quantity)->SetVerticalAlignment(VAlign_Center);
		ItemRow->AddChildToHorizontalBox(Entry)->SetPadding(FMargin(0, 0, 16, 0));
	}
}

FString UVillageHudWidget::GetShownText() const
{
	if (!TimeText)
	{
		return FString();
	}
	return TimeText->GetText().ToString() + TEXT(" | ") + CarryLabel->GetText().ToString() + TEXT(" ")
		+ CarryContents + TEXT(" | ") + TaskText->GetText().ToString();
}

#include "HAL/IConsoleManager.h"
#include "UObject/UObjectIterator.h"

static FAutoConsoleCommandWithWorldAndArgs GHudCmd(TEXT("village.Hud"), TEXT("Log the current HUD state"),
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
