#include "VillageDialogueWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/EditableTextBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Styling/CoreStyle.h"

TSharedRef<SWidget> UVillageDialogueWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		SetIsFocusable(true);

		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
		WidgetTree->RootWidget = Root;

		UBorder* Box = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Box"));
		Box->SetBrushColor(FLinearColor(0.04f, 0.03f, 0.07f, 0.9f));
		Box->SetPadding(FMargin(28.0f, 18.0f));

		UVerticalBox* Stack = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Stack"));
		Box->SetContent(Stack);

		auto MakeText = [this, Stack](const TCHAR* Name, const FLinearColor& Colour, int32 Size, const TCHAR* Weight)
		{
			UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), Name);
			T->SetColorAndOpacity(FSlateColor(Colour));
			T->SetFont(FCoreStyle::GetDefaultFontStyle(Weight, Size));
			T->SetAutoWrapText(true);
			Stack->AddChildToVerticalBox(T)->SetPadding(FMargin(0.0f, 4.0f));
			return T;
		};
		NameText = MakeText(TEXT("Name"), FLinearColor(0.99f, 0.78f, 0.35f), 24, TEXT("Bold"));
		PlayerText = MakeText(TEXT("Player"), FLinearColor(0.55f, 0.75f, 0.98f), 18, TEXT("Italic"));
		BodyText = MakeText(TEXT("Body"), FLinearColor(0.96f, 0.95f, 0.9f), 22, TEXT("Regular"));

		InputBox = WidgetTree->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass(), TEXT("Input"));
		InputBox->SetHintText(FText::FromString(TEXT("Say something...")));
		InputBox->OnTextCommitted.AddDynamic(this, &UVillageDialogueWidget::HandleCommitted);
		Stack->AddChildToVerticalBox(InputBox)->SetPadding(FMargin(0.0f, 8.0f));

		HintText = MakeText(TEXT("Hint"), FLinearColor(0.55f, 0.58f, 0.7f), 14, TEXT("Regular"));
		HintText->SetJustification(ETextJustify::Right);

		UCanvasPanelSlot* CS = Root->AddChildToCanvas(Box);
		CS->SetAnchors(FAnchors(0.2f, 0.7f, 0.8f, 0.96f));
		CS->SetOffsets(FMargin(0.0f));
	}
	return Super::RebuildWidget();
}

void UVillageDialogueWidget::Begin(const FString& SpeakerName, TFunction<void(const FString&)> OnSubmit, TFunction<void()> OnClosed)
{
	SubmitFn = MoveTemp(OnSubmit);
	ClosedFn = MoveTemp(OnClosed);
	if (!bOpen)
	{
		AddToViewport(50);
		bOpen = true;
	}
	NameText->SetText(FText::FromString(SpeakerName));
	PlayerText->SetVisibility(ESlateVisibility::Collapsed);
	BodyText->SetText(FText::GetEmpty());
	Full.Reset();
	EnterInputState();
}

void UVillageDialogueWidget::EnterInputState()
{
	State = EState::Input;
	InputBox->SetText(FText::GetEmpty());
	InputBox->SetVisibility(ESlateVisibility::Visible);
	HintText->SetText(FText::FromString(TEXT("[Enter] say   [Esc] leave")));
	InputBox->SetKeyboardFocus();
}

void UVillageDialogueWidget::HandleCommitted(const FText& Text, ETextCommit::Type Method)
{
	if (State != EState::Input || Method != ETextCommit::OnEnter)
	{
		return;
	}
	FString Line = Text.ToString().TrimStartAndEnd();
	if (Line.IsEmpty())
	{
		Line = TEXT("Hello.");
	}
	PlayerText->SetText(FText::FromString(FString::Printf(TEXT("You: %s"), *Line)));
	PlayerText->SetVisibility(ESlateVisibility::Visible);
	InputBox->SetVisibility(ESlateVisibility::Collapsed);
	HintText->SetText(FText::FromString(TEXT("[Esc] leave")));
	BodyText->SetText(FText::FromString(TEXT(".")));
	State = EState::Waiting;
	DotTimer = 0.0f;
	SetKeyboardFocus(); // keep Esc working while the text box is hidden
	if (SubmitFn)
	{
		SubmitFn(Line);
	}
}

void UVillageDialogueWidget::ShowLine(const FString& Text)
{
	Full = Text;
	Revealed = 0.0f;
	State = EState::Typing;
	BodyText->SetText(FText::GetEmpty());
	HintText->SetText(FText::FromString(TEXT("[Enter] skip   [Esc] leave")));
}

void UVillageDialogueWidget::FinishTyping()
{
	Revealed = static_cast<float>(Full.Len());
	BodyText->SetText(FText::FromString(Full));
	EnterInputState();
}

void UVillageDialogueWidget::Close()
{
	if (bOpen)
	{
		RemoveFromParent();
		bOpen = false;
	}
}

FReply UVillageDialogueWidget::NativeOnPreviewKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	if (InKeyEvent.GetKey() == EKeys::Escape || InKeyEvent.GetKey() == EKeys::Gamepad_FaceButton_Right)
	{
		Close();
		if (TFunction<void()> Fn = MoveTemp(ClosedFn))
		{
			Fn();
		}
		return FReply::Handled();
	}
	return Super::NativeOnPreviewKeyDown(InGeometry, InKeyEvent);
}

FReply UVillageDialogueWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	if (State == EState::Typing)
	{
		const FKey K = InKeyEvent.GetKey();
		if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::E || K == EKeys::Gamepad_FaceButton_Bottom)
		{
			FinishTyping();
			return FReply::Handled();
		}
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

void UVillageDialogueWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	if (!bOpen)
	{
		return;
	}
	if (State == EState::Waiting)
	{
		DotTimer += InDeltaTime;
		BodyText->SetText(FText::FromString(FString::ChrN(1 + static_cast<int32>(DotTimer * 3.0f) % 3, TEXT('.'))));
	}
	else if (State == EState::Typing)
	{
		Revealed += CharsPerSecond * InDeltaTime;
		if (Revealed >= Full.Len())
		{
			FinishTyping();
		}
		else
		{
			BodyText->SetText(FText::FromString(Full.Left(FMath::FloorToInt(Revealed))));
		}
	}
}
