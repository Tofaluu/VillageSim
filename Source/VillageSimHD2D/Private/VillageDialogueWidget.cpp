#include "VillageDialogueWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/EditableTextBox.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/RichTextBlock.h"
#include "Components/ScaleBox.h"
#include "Components/ScaleBoxSlot.h"
#include "Components/ScrollBox.h"
#include "Components/SizeBox.h"
#include "Components/Spacer.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Dom/JsonObject.h"
#include "Engine/DataTable.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "VillageData.h"
#include "VillageUI.h"

namespace
{
	constexpr float DialogueAnchorLeft = 0.16f;
	constexpr float DialogueAnchorRight = 0.84f;
	constexpr float DialogueBoxPadH = 28.0f;
	constexpr float DialoguePageArrowReserve = 28.0f;

	float MeasureTextWidth(const FString& Text, const FSlateFontInfo& Font)
	{
		if (FSlateApplication::IsInitialized())
		{
			if (const FSlateRenderer* Renderer = FSlateApplication::Get().GetRenderer())
			{
				if (const TSharedRef<FSlateFontMeasure> Measure = Renderer->GetFontMeasureService(); true)
				{
					return static_cast<float>(Measure->Measure(Text, Font, 1.0f).X);
				}
			}
		}
		return static_cast<float>(Text.Len()) * Font.Size * 0.85f;
	}

	float MeasureLineHeight(const FSlateFontInfo& Font)
	{
		if (FSlateApplication::IsInitialized())
		{
			if (const FSlateRenderer* Renderer = FSlateApplication::Get().GetRenderer())
			{
				const float H = static_cast<float>(Renderer->GetFontMeasureService()->GetMaxCharacterHeight(Font, 1.0f));
				if (H > 1.0f)
				{
					return H;
				}
			}
		}
		return Font.Size * 1.65f;
	}

	FString EscapeRichText(const FString& In)
	{
		FString Out;
		Out.Reserve(In.Len() + 16);
		for (const TCHAR C : In)
		{
			if (C == TEXT('&')) { Out += TEXT("&amp;"); }
			else if (C == TEXT('<')) { Out += TEXT("&lt;"); }
			else if (C == TEXT('>')) { Out += TEXT("&gt;"); }
			else if (C == TEXT('"')) { Out += TEXT("&quot;"); }
			else { Out.AppendChar(C); }
		}
		return Out;
	}
}

UVillageActionButton::UVillageActionButton()
{
	InitIsFocusable(false);
}

void UVillageActionButton::HandleClick()
{
	if (OnPressed)
	{
		OnPressed();
	}
}

void UVillageDialogueWidget::LoadLayoutConfig()
{
	BodyLines = 3;
	TransitionSeconds = 0.12f;
	SlidePixels = 24.0f;
	MenuSlidePixels = 16.0f;
	const FString UiFile = TEXT("data/ui.json");
	if (const TSharedPtr<FJsonObject> Root = VillageData::Json(UiFile); Root.IsValid())
	{
		const TSharedPtr<FJsonObject>* Dlg = nullptr;
		if (Root->TryGetObjectField(TEXT("dialogue"), Dlg) && (*Dlg).IsValid())
		{
			double V = 0.0;
			if ((*Dlg)->TryGetNumberField(TEXT("body_lines"), V) && V >= 1.0)
			{
				BodyLines = FMath::RoundToInt(V);
			}
			if ((*Dlg)->TryGetNumberField(TEXT("transition_seconds"), V) && V >= 0.0)
			{
				TransitionSeconds = static_cast<float>(V);
			}
			if ((*Dlg)->TryGetNumberField(TEXT("slide_pixels"), V) && V >= 0.0)
			{
				SlidePixels = static_cast<float>(V);
			}
			if ((*Dlg)->TryGetNumberField(TEXT("menu_slide_pixels"), V) && V >= 0.0)
			{
				MenuSlidePixels = static_cast<float>(V);
			}
		}
	}
}

UVillageActionButton* UVillageDialogueWidget::MakeButton(const FString& Key, const FString& Label, int32 FontSize, TFunction<void()> Fn)
{
	UVillageActionButton* B = WidgetTree->ConstructWidget<UVillageActionButton>(UVillageActionButton::StaticClass());
	const FSlateBrush FrameBrush = VillageUI::Frame();
	FButtonStyle Style = B->GetStyle();
	Style.SetNormal(FrameBrush).SetHovered(FrameBrush).SetPressed(FrameBrush).SetDisabled(FrameBrush);
	Style.SetNormalForeground(FSlateColor(VillageUI::Text));
	Style.SetHoveredForeground(FSlateColor(VillageUI::Gold));
	Style.SetPressedForeground(FSlateColor(VillageUI::Muted));
	Style.SetDisabledForeground(FSlateColor(VillageUI::Muted));
	Style.SetNormalPadding(FMargin(10, 7)).SetPressedPadding(FMargin(10, 9, 10, 5));
	B->SetStyle(Style);
	UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>();
	T->SetText(FText::FromString(Label));
	T->SetFont(VillageUI::Font(FontSize));
	T->SetColorAndOpacity(FSlateColor::UseForeground());
	B->SetContent(T);
	B->OnPressed = MoveTemp(Fn);
	B->OnClicked.AddDynamic(B, &UVillageActionButton::HandleClick);
	Buttons.Add(Key, B);
	return B;
}

TSharedRef<SWidget> UVillageDialogueWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		LoadLayoutConfig();
		SetIsFocusable(true);

		const FSlateFontInfo BodyFont = VillageUI::Font(3);
		const float LineHeight3 = MeasureLineHeight(BodyFont);

		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
		WidgetTree->RootWidget = Root;

		UVerticalBox* Window = WidgetTree->ConstructWidget<UVerticalBox>();
		Frame = WidgetTree->ConstructWidget<UOverlay>();
		UBorder* Box = WidgetTree->ConstructWidget<UBorder>();
		Box->SetBrush(VillageUI::Frame());
		Box->SetPadding(FMargin(DialogueBoxPadH, 40.0f, DialogueBoxPadH, 16.0f));
		UOverlaySlot* BoxSlot = Frame->AddChildToOverlay(Box);
		BoxSlot->SetPadding(FMargin(0, 22, 0, 0));
		BoxSlot->SetHorizontalAlignment(HAlign_Fill);
		BoxSlot->SetVerticalAlignment(VAlign_Fill);

		UVerticalBox* Stack = WidgetTree->ConstructWidget<UVerticalBox>();
		Box->SetContent(Stack);
		auto MakeText = [this](const TCHAR* Name, const FLinearColor& Colour, int32 Size)
		{
			UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), Name);
			T->SetColorAndOpacity(FSlateColor(Colour));
			T->SetFont(VillageUI::Font(Size));
			T->SetAutoWrapText(true);
			return T;
		};

		UBorder* NamePlate = WidgetTree->ConstructWidget<UBorder>();
		NamePlate->SetBrush(VillageUI::Frame());
		NamePlate->SetPadding(FMargin(22, 8));
		NameText = MakeText(TEXT("Name"), VillageUI::Gold, 4);
		NameText->SetAutoWrapText(false);
		NamePlate->SetContent(NameText);
		UOverlaySlot* NameSlot = Frame->AddChildToOverlay(NamePlate);
		NameSlot->SetHorizontalAlignment(HAlign_Left);
		NameSlot->SetVerticalAlignment(VAlign_Top);
		NameSlot->SetPadding(FMargin(24, 0, 0, 0));

		// Debug-only mood/trust line: stays collapsed during normal play (village.Debug 0).
		MoodText = MakeText(TEXT("Mood"), VillageUI::Muted, 3);
		MoodText->SetVisibility(ESlateVisibility::Collapsed);
		Stack->AddChildToVerticalBox(MoodText)->SetPadding(FMargin(0, 0, 0, 6));

		// Fixed single-line player echo row: Hidden (not Collapsed) when empty so height never changes.
		PlayerText = MakeText(TEXT("Player"), VillageUI::Muted, 3);
		PlayerText->SetAutoWrapText(false);
		PlayerText->SetTextOverflowPolicy(ETextOverflowPolicy::Ellipsis);
		PlayerText->SetVisibility(ESlateVisibility::Hidden);
		USizeBox* PlayerSpace = WidgetTree->ConstructWidget<USizeBox>();
		PlayerSpace->SetHeightOverride(FMath::CeilToFloat(LineHeight3) + 2.0f);
		PlayerSpace->SetContent(PlayerText);
		Stack->AddChildToVerticalBox(PlayerSpace)->SetPadding(FMargin(0, 0, 0, 6));

		// Fixed N-line body area (dialogue.body_lines) with pre-wrapped rich text (no word hops) and page arrow.
		BodyStyleTable = NewObject<UDataTable>(this, TEXT("BodyStyleTable"));
		BodyStyleTable->RowStruct = FRichTextStyleRow::StaticStruct();
		{
			FRichTextStyleRow DefaultRow;
			DefaultRow.TextStyle.SetFont(BodyFont);
			DefaultRow.TextStyle.SetColorAndOpacity(FSlateColor(VillageUI::Text));
			BodyStyleTable->AddRow(TEXT("Default"), DefaultRow);

			FRichTextStyleRow HiddenRow;
			HiddenRow.TextStyle.SetFont(BodyFont);
			HiddenRow.TextStyle.SetColorAndOpacity(FSlateColor(FLinearColor(1.0f, 1.0f, 1.0f, 0.0f)));
			BodyStyleTable->AddRow(TEXT("Hidden"), HiddenRow);
		}

		BodyText = WidgetTree->ConstructWidget<URichTextBlock>(URichTextBlock::StaticClass(), TEXT("Body"));
		BodyText->SetTextStyleSet(BodyStyleTable);
		BodyText->SetAutoWrapText(false);

		PageArrow = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("PageArrow"));
		PageArrow->SetBrush(VillageUI::PageArrowBrush());
		PageArrow->SetVisibility(ESlateVisibility::Hidden);

		UOverlay* BodyOverlay = WidgetTree->ConstructWidget<UOverlay>();
		UOverlaySlot* TextSlot = BodyOverlay->AddChildToOverlay(BodyText);
		TextSlot->SetHorizontalAlignment(HAlign_Fill);
		TextSlot->SetVerticalAlignment(VAlign_Top);
		TextSlot->SetPadding(FMargin(0.0f, 0.0f, DialoguePageArrowReserve, 0.0f));
		UOverlaySlot* ArrowSlot = BodyOverlay->AddChildToOverlay(PageArrow);
		ArrowSlot->SetHorizontalAlignment(HAlign_Right);
		ArrowSlot->SetVerticalAlignment(VAlign_Bottom);
		ArrowSlot->SetPadding(FMargin(0.0f, 0.0f, 2.0f, 4.0f));

		BodySpace = WidgetTree->ConstructWidget<USizeBox>();
		BodySpace->SetHeightOverride(FMath::CeilToFloat(LineHeight3 * static_cast<float>(BodyLines)) + 14.0f);
		BodySpace->SetContent(BodyOverlay);
		Stack->AddChildToVerticalBox(BodySpace);

		// Fixed-height input area: swaps InputBox and WaitingBox in place (Hidden, never Collapsed).
		InputBox = WidgetTree->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass(), TEXT("Input"));
		FEditableTextBoxStyle InputStyle = InputBox->GetWidgetStyle();
		const FSlateBrush InputFrame = VillageUI::Frame();
		InputStyle.SetBackgroundImageNormal(InputFrame).SetBackgroundImageHovered(InputFrame).SetBackgroundImageFocused(InputFrame);
		InputStyle.SetPadding(FMargin(16, 8)).SetFont(BodyFont);
		InputStyle.SetBackgroundColor(FSlateColor(FLinearColor::White));
		InputStyle.SetForegroundColor(FSlateColor(VillageUI::Text));
		InputStyle.SetFocusedForegroundColor(FSlateColor(VillageUI::Text));
		InputStyle.TextStyle.SetColorAndOpacity(FSlateColor(VillageUI::Text));
		InputBox->SetWidgetStyle(InputStyle);
		InputBox->SetHintText(FText::FromString(TEXT("Say something...")));
		InputBox->OnTextCommitted.AddDynamic(this, &UVillageDialogueWidget::HandleCommitted);

		WaitingBox = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("WaitingBox"));
		WaitingBox->SetBrush(InputFrame);
		WaitingBox->SetPadding(FMargin(16, 8));
		WaitingBox->SetRenderOpacity(0.55f);
		WaitingBox->SetVisibility(ESlateVisibility::Hidden);
		WaitingText = MakeText(TEXT("WaitingText"), VillageUI::Muted, 3);
		WaitingText->SetAutoWrapText(false);
		WaitingBox->SetContent(WaitingText);

		UOverlay* InputOverlay = WidgetTree->ConstructWidget<UOverlay>();
		UOverlaySlot* InSlot = InputOverlay->AddChildToOverlay(InputBox);
		InSlot->SetHorizontalAlignment(HAlign_Fill);
		InSlot->SetVerticalAlignment(VAlign_Fill);
		UOverlaySlot* WaitSlot = InputOverlay->AddChildToOverlay(WaitingBox);
		WaitSlot->SetHorizontalAlignment(HAlign_Fill);
		WaitSlot->SetVerticalAlignment(VAlign_Fill);

		USizeBox* InputSpace = WidgetTree->ConstructWidget<USizeBox>();
		InputSpace->SetHeightOverride(FMath::CeilToFloat(LineHeight3) + 22.0f);
		InputSpace->SetContent(InputOverlay);
		Stack->AddChildToVerticalBox(InputSpace)->SetPadding(FMargin(0.0f, 8.0f));

		// Action row: always stays visible at the same height; primary buttons disable & dim while busy;
		// Accept, Pass on and Decline keep reserved slots via Hidden so the row never reflows.
		ActionRow = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(), TEXT("Actions"));
		PrimaryButtons.Reset();
		auto AddPrimary = [this](UVillageActionButton* B)
		{
			ActionRow->AddChildToHorizontalBox(B)->SetPadding(FMargin(0.0f, 0.0f, 6.0f, 0.0f));
			PrimaryButtons.Add(B);
			return B;
		};
		auto AddContext = [this](UVillageActionButton* B)
		{
			ActionRow->AddChildToHorizontalBox(B)->SetPadding(FMargin(6.0f, 0.0f, 0.0f, 0.0f));
			B->SetVisibility(ESlateVisibility::Hidden);
			return B;
		};
		AddPrimary(MakeButton(TEXT("give"), TEXT("Give..."), 3, [this]() { OpenItemPanel(TEXT("give")); }));
		AddPrimary(MakeButton(TEXT("ask_work"), TEXT("Ask for work"), 3, [this]() { SubmitAction(TEXT("ask_work"), {}); }));
		AddPrimary(MakeButton(TEXT("buy"), TEXT("Buy..."), 3, [this]() { OpenItemPanel(TEXT("buy")); }));
		AddPrimary(MakeButton(TEXT("sell"), TEXT("Sell..."), 3, [this]() { OpenItemPanel(TEXT("sell")); }));

		USpacer* RowSpacer = WidgetTree->ConstructWidget<USpacer>();
		ActionRow->AddChildToHorizontalBox(RowSpacer)->SetSize(FSlateChildSize(ESlateSizeRule::Fill));

		PassOnButton = AddContext(MakeButton(TEXT("pass_on"), TEXT("Pass on"), 3, [this]() { SubmitAction(TEXT("pass_on"), {}); }));
		AcceptButton = AddContext(MakeButton(TEXT("accept"), TEXT("Accept"), 3, [this]() { SubmitAction(TEXT("accept"), {}); }));
		DeclineButton = AddContext(MakeButton(TEXT("decline"), TEXT("Decline"), 3, [this]() { SubmitAction(TEXT("decline"), {}); }));
		// The row's reserved slots (four actions + Pass on, Accept, Decline) are wider than the box on windows narrower than
		// 16:9, and a horizontal box overflows its parent: Accept/Decline went outside the box (owner playtest, 2026-11-26).
		// Shrink the whole row to the box width instead (never enlarge); at full width nothing changes.
		UScaleBox* ActionFit = WidgetTree->ConstructWidget<UScaleBox>();
		ActionFit->SetStretch(EStretch::ScaleToFitX);
		ActionFit->SetStretchDirection(EStretchDirection::DownOnly);
		ActionFit->SetContent(ActionRow);
		if (UScaleBoxSlot* FitSlot = Cast<UScaleBoxSlot>(ActionRow->Slot))
		{
			FitSlot->SetHorizontalAlignment(HAlign_Fill); // the spacer still pushes Pass on/Accept/Decline to the right edge
		}
		Stack->AddChildToVerticalBox(ActionFit)->SetPadding(FMargin(0, 0, 0, 6));

		// Key hints row: fixed min widths and Hidden (not Collapsed) so the row never shifts or collapses.
		UHorizontalBox* Hints = WidgetTree->ConstructWidget<UHorizontalBox>();
		auto AddKey = [this, Hints, &MakeText](const TCHAR* Key, const TCHAR* Name, float MinVerbWidth)
		{
			UHorizontalBox* Hint = WidgetTree->ConstructWidget<UHorizontalBox>();
			UBorder* Cap = WidgetTree->ConstructWidget<UBorder>();
			Cap->SetBrush(VillageUI::Frame());
			Cap->SetPadding(FMargin(10, 6));
			UTextBlock* Glyph = MakeText(Key, VillageUI::Gold, 2);
			Glyph->SetAutoWrapText(false);
			Glyph->SetText(FText::FromString(Key));
			Cap->SetContent(Glyph);
			Hint->AddChildToHorizontalBox(Cap);
			UTextBlock* Verb = MakeText(Name, VillageUI::Muted, 2);
			Verb->SetAutoWrapText(false);
			Verb->SetMinDesiredWidth(MinVerbWidth);
			UHorizontalBoxSlot* VerbSlot = Hint->AddChildToHorizontalBox(Verb);
			VerbSlot->SetPadding(FMargin(6, 0, 0, 0));
			VerbSlot->SetVerticalAlignment(VAlign_Center);
			Hints->AddChildToHorizontalBox(Hint)->SetPadding(FMargin(12, 0, 0, 0));
			return Verb;
		};
		EnterHint = AddKey(TEXT("Enter"), TEXT("EnterVerb"), 68.0f);
		EscapeHint = AddKey(TEXT("Esc"), TEXT("EscapeVerb"), 74.0f);
		Stack->AddChildToVerticalBox(Hints)->SetHorizontalAlignment(HAlign_Right);

		// The Buy/Sell/Give menu floats above the box so opening or closing it never shifts the box's top edge.
		ItemPanel = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("ItemPanel"));
		ItemPanel->SetBrush(VillageUI::Frame());
		ItemPanel->SetPadding(FMargin(20, 14));
		ItemList = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("ItemList"));
		UScrollBox* Scroll = WidgetTree->ConstructWidget<UScrollBox>();
		Scroll->SetScrollBarVisibility(ESlateVisibility::Collapsed);
		Scroll->AddChild(ItemList);
		USizeBox* MenuSize = WidgetTree->ConstructWidget<USizeBox>();
		MenuSize->SetMaxDesiredHeight(420.0f);
		MenuSize->SetContent(Scroll);
		ItemPanel->SetContent(MenuSize);
		ItemPanel->SetVisibility(ESlateVisibility::Collapsed);
		UVerticalBoxSlot* MenuSlot = Window->AddChildToVerticalBox(ItemPanel);
		MenuSlot->SetHorizontalAlignment(HAlign_Right);
		MenuSlot->SetPadding(FMargin(0, 0, 0, 12));
		Window->AddChildToVerticalBox(Frame)->SetHorizontalAlignment(HAlign_Fill);

		UCanvasPanelSlot* CS = Root->AddChildToCanvas(Window);
		CS->SetAnchors(FAnchors(DialogueAnchorLeft, 1.0f, DialogueAnchorRight, 1.0f));
		CS->SetAlignment(FVector2D(0, 1));
		CS->SetOffsets(FMargin(0, -30, 0, 0));
		CS->SetAutoSize(true);
	}
	return Super::RebuildWidget();
}

void UVillageDialogueWidget::ApplyBoxTransition()
{
	if (!Frame)
	{
		return;
	}
	const float T = FMath::Clamp(BoxAnim, 0.0f, 1.0f);
	const float Eased = bClosing ? (T * T) : (1.0f - FMath::Square(1.0f - T));
	const float OffsetY = FMath::RoundToFloat(SlidePixels * (1.0f - Eased));
	Frame->SetRenderTranslation(FVector2D(0.0f, OffsetY));
	Frame->SetRenderOpacity(Eased);
}

void UVillageDialogueWidget::ApplyMenuTransition()
{
	if (!ItemPanel)
	{
		return;
	}
	const float T = FMath::Clamp(ItemAnim, 0.0f, 1.0f);
	const float Eased = bItemPanelOpen ? (1.0f - FMath::Square(1.0f - T)) : (T * T);
	const float OffsetY = FMath::RoundToFloat(MenuSlidePixels * (1.0f - Eased));
	ItemPanel->SetRenderTranslation(FVector2D(0.0f, OffsetY));
	ItemPanel->SetRenderOpacity(Eased);
}

void UVillageDialogueWidget::PaginateReply(const FString& Text)
{
	Pages.Reset();
	CurrentPage = 0;

	const FSlateFontInfo BodyFont = VillageUI::Font(3);
	float WrapWidth = (1920.0f * (DialogueAnchorRight - DialogueAnchorLeft)) - (DialogueBoxPadH * 2.0f) - DialoguePageArrowReserve - 8.0f;
	if (BodySpace)
	{
		const float LocalW = static_cast<float>(BodySpace->GetCachedGeometry().GetLocalSize().X);
		if (LocalW > 100.0f)
		{
			WrapWidth = LocalW - DialoguePageArrowReserve - 8.0f;
		}
	}
	WrapWidth = FMath::Max(WrapWidth, 200.0f);

	TArray<FString> Paragraphs;
	Text.ParseIntoArray(Paragraphs, TEXT("\n"), false);
	if (Paragraphs.IsEmpty())
	{
		Paragraphs.Add(FString());
	}

	TArray<FString> Lines;
	for (const FString& Para : Paragraphs)
	{
		TArray<FString> Words;
		Para.ParseIntoArrayWS(Words);
		if (Words.IsEmpty())
		{
			Lines.Add(FString());
			continue;
		}
		FString Cur;
		for (const FString& Word : Words)
		{
			const FString Candidate = Cur.IsEmpty() ? Word : (Cur + TEXT(" ") + Word);
			if (!Cur.IsEmpty() && MeasureTextWidth(Candidate, BodyFont) > WrapWidth)
			{
				Lines.Add(Cur);
				Cur.Reset();
			}
			if (Cur.IsEmpty() && MeasureTextWidth(Word, BodyFont) > WrapWidth)
			{
				// Single word wider than the box: break by character so it never overflows horizontally.
				FString Part;
				for (const TCHAR Ch : Word)
				{
					FString Next = Part;
					Next.AppendChar(Ch);
					if (!Part.IsEmpty() && MeasureTextWidth(Next, BodyFont) > WrapWidth)
					{
						Lines.Add(Part);
						Part.Reset();
					}
					Part.AppendChar(Ch);
				}
				Cur = Part;
			}
			else
			{
				Cur = Cur.IsEmpty() ? Word : (Cur + TEXT(" ") + Word);
			}
		}
		if (!Cur.IsEmpty())
		{
			Lines.Add(Cur);
		}
	}

	const int32 PerPage = FMath::Max(1, BodyLines);
	for (int32 i = 0; i < Lines.Num(); i += PerPage)
	{
		FString Page;
		const int32 End = FMath::Min(i + PerPage, Lines.Num());
		for (int32 k = i; k < End; ++k)
		{
			if (k > i)
			{
				Page.AppendChar(TEXT('\n'));
			}
			Page += Lines[k];
		}
		Pages.Add(MoveTemp(Page));
	}
	if (Pages.IsEmpty())
	{
		Pages.Add(FString());
	}
}

void UVillageDialogueWidget::SetBodyDisplay(const FString& PageText, int32 RevealedChars)
{
	const int32 Clamped = FMath::Clamp(RevealedChars, 0, PageText.Len());
	ShownBodyText = PageText.Left(Clamped);
	if (!BodyText)
	{
		return;
	}
	if (PageText.IsEmpty())
	{
		BodyText->SetText(FText::GetEmpty());
		return;
	}
	if (Clamped >= PageText.Len())
	{
		BodyText->SetText(FText::FromString(EscapeRichText(PageText)));
		return;
	}

	// Build markup line-by-line so '\n' breaks sit outside <Hidden> runs while keeping exact full-page layout.
	TArray<FString> PageLines;
	PageText.ParseIntoArray(PageLines, TEXT("\n"), false);
	FString Markup;
	Markup.Reserve(PageText.Len() + PageLines.Num() * 20);
	int32 Remaining = Clamped;
	for (int32 i = 0; i < PageLines.Num(); ++i)
	{
		if (i > 0)
		{
			Markup.AppendChar(TEXT('\n'));
			if (Remaining > 0)
			{
				--Remaining; // consume the '\n' between lines
			}
		}
		const FString& Line = PageLines[i];
		const int32 ShowInLine = FMath::Clamp(Remaining, 0, Line.Len());
		Remaining -= ShowInLine;
		if (ShowInLine > 0)
		{
			Markup += EscapeRichText(Line.Left(ShowInLine));
		}
		if (ShowInLine < Line.Len())
		{
			Markup += TEXT("<Hidden>");
			Markup += EscapeRichText(Line.Mid(ShowInLine));
			Markup += TEXT("</>");
		}
	}
	BodyText->SetText(FText::FromString(Markup));
}

void UVillageDialogueWidget::Begin(const FString& SpeakerName, FVillageDialogueHooks InHooks, const FString& SpeakerId)
{
	LoadLayoutConfig();
	if (BodySpace)
	{
		const float LineHeight3 = MeasureLineHeight(VillageUI::Font(3));
		BodySpace->SetHeightOverride(FMath::CeilToFloat(LineHeight3 * static_cast<float>(BodyLines)) + 14.0f);
	}

	const FString AudioFile = TEXT("data/audio.json");
	const TSharedPtr<FJsonObject> Audio = VillageData::Json(AudioFile);
	const TSharedPtr<FJsonObject> Pitches = VillageData::Obj(Audio, TEXT("pitch"), AudioFile);
	double Pitch = 1.0;
	Pitches->TryGetNumberField(SpeakerId, Pitch);
	VoicePitch = FMath::Clamp(static_cast<float>(Pitch), 0.5f, 2.0f);
	BlipVolume = FMath::Clamp(static_cast<float>(VillageData::Num(Audio, TEXT("blip_volume"), AudioFile)), 0.0f, 1.0f);
	BarkVolume = FMath::Clamp(static_cast<float>(VillageData::Num(Audio, TEXT("bark_volume"), AudioFile)), 0.0f, 1.0f);
	TextBlip = LoadObject<USoundBase>(nullptr, TEXT("/Game/Audio/TextBlip.TextBlip"));
	Hooks = MoveTemp(InHooks);

	const bool bWasOpen = bOpen;
	bClosing = false;
	SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	if (!bWasOpen)
	{
		if (!IsInViewport())
		{
			AddToViewport(50);
		}
		bOpen = true;
		BoxAnim = TransitionSeconds > 0.0f ? 0.0f : 1.0f;
		ApplyBoxTransition();

		// spec RS3b: rendering shares the GPU with the model, so while the box is open the game draws fewer frames and the
		// villager thinks faster; a lower cap already set is kept
		const float Want = static_cast<float>(VillageData::Num(VillageData::Json(TEXT("data/performance.json")), TEXT("dialogue_max_fps"), TEXT("data/performance.json")));
		if (IConsoleVariable* Cap = IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS")); Cap && Want > 0.0f)
		{
			const float Now = Cap->GetFloat();
			if (Now <= 0.0f || Now > Want)
			{
				CapBefore = Now;
				Cap->Set(Want, ECVF_SetByConsole);
				UE_LOG(LogTemp, Log, TEXT("[rs] box: frame cap %.0f while open (was %.0f)"), Want, Now);
			}
		}
	}
	NameText->SetText(FText::FromString(SpeakerName));
	UE_LOG(LogTemp, Log, TEXT("[rs] box opened: %s"), *SpeakerName); // spec RS2: each visible event, when shown
	SentAt = 0.0;
	bFarewell = false;
	FarewellLeft = -1.0f;
	OnFarewellDone = nullptr;
	PlayerText->SetText(FText::GetEmpty());
	PlayerText->SetVisibility(ESlateVisibility::Hidden);
	Full.Reset();
	Pages.Reset();
	CurrentPage = 0;
	SetBodyDisplay(FString(), 0);
	if (PageArrow)
	{
		PageArrow->SetVisibility(ESlateVisibility::Hidden);
	}
	HideItemPanel(true);
	// Do not focus the text box in this call. The box is opened from the E key press: the character event for that "e" arrives right
	// after the key-down, so a focused text box would type it, and the caller then sets the input mode (which moves focus to the
	// widget itself). NativeTick gives the text box the focus a few frames later.
	EnterInputState(false);
	FocusDelayTicks = 3;
}

void UVillageDialogueWidget::EnterInputState(bool bFocus)
{
	State = EState::Input;
	InputBox->SetText(FText::GetEmpty());
	InputBox->SetVisibility(ESlateVisibility::Visible);
	InputBox->SetIsEnabled(true);
	WaitingBox->SetVisibility(ESlateVisibility::Hidden);
	WaitingText->SetText(FText::GetEmpty());
	if (PageArrow)
	{
		PageArrow->SetVisibility(ESlateVisibility::Hidden);
	}
	SetKeyHints(TEXT("Say"), TEXT("Leave"));
	RefreshActions();
	if (bFocus)
	{
		InputBox->SetKeyboardFocus();
	}
}

void UVillageDialogueWidget::SetKeyHints(const TCHAR* EnterVerb, const TCHAR* EscapeVerb)
{
	if (UWidget* EnterRow = EnterHint ? EnterHint->GetParent() : nullptr)
	{
		EnterRow->SetVisibility(EnterVerb ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
	}
	if (EnterHint)
	{
		EnterHint->SetText(EnterVerb ? FText::FromString(EnterVerb) : FText::GetEmpty());
	}
	if (EscapeHint)
	{
		EscapeHint->SetText(FText::FromString(EscapeVerb));
	}
}

void UVillageDialogueWidget::RefreshActions()
{
	const bool bInput = State == EState::Input && !bFarewell;
	if (ActionRow)
	{
		ActionRow->SetVisibility(ESlateVisibility::Visible);
	}
	for (UVillageActionButton* B : PrimaryButtons)
	{
		if (B)
		{
			B->SetIsEnabled(bInput);
			B->SetRenderOpacity(bInput ? 1.0f : 0.42f);
		}
	}
	// Accept / Decline / Pass on keep reserved slots via Hidden so the row never reflows.
	const bool bPending = bInput && Hooks.PendingKind && !Hooks.PendingKind().IsEmpty();
	AcceptButton->SetVisibility(bPending ? ESlateVisibility::Visible : ESlateVisibility::Hidden);
	AcceptButton->SetIsEnabled(bPending);
	DeclineButton->SetVisibility(bPending ? ESlateVisibility::Visible : ESlateVisibility::Hidden);
	DeclineButton->SetIsEnabled(bPending);

	const bool bCanPass = bInput && Hooks.PassOnLine && !Hooks.PassOnLine().IsEmpty();
	PassOnButton->SetVisibility(bCanPass ? ESlateVisibility::Visible : ESlateVisibility::Hidden);
	PassOnButton->SetIsEnabled(bCanPass);
}

void UVillageDialogueWidget::StartWaiting(const FString& PlayerLine)
{
	PlayerText->SetText(FText::FromString(FString::Printf(TEXT("You: %s"), *PlayerLine)));
	PlayerText->SetVisibility(ESlateVisibility::HitTestInvisible);
	InputBox->SetVisibility(ESlateVisibility::Hidden);
	InputBox->SetIsEnabled(false);
	WaitingText->SetText(FText::FromString(TEXT(".")));
	WaitingBox->SetVisibility(ESlateVisibility::HitTestInvisible);
	SetKeyHints(nullptr, TEXT("Leave"));
	Full.Reset();
	Pages.Reset();
	CurrentPage = 0;
	SetBodyDisplay(FString(), 0);
	if (PageArrow)
	{
		PageArrow->SetVisibility(ESlateVisibility::Hidden);
	}
	State = EState::Waiting;
	DotTimer = 0.0f;
	HideItemPanel();
	RefreshActions();
	SetKeyboardFocus(); // keep Esc working while the text box is hidden
	SentAt = FPlatformTime::Seconds();
	UE_LOG(LogTemp, Log, TEXT("[rs] box: player line sent"));
}

bool UVillageDialogueWidget::DebugSay(const FString& Line)
{
	if (!bOpen || State != EState::Input || bFarewell)
	{
		return false;
	}
	InputBox->SetText(FText::FromString(Line));
	HandleCommitted(FText::FromString(Line), ETextCommit::OnEnter);
	return true;
}

void UVillageDialogueWidget::HandleCommitted(const FText& Text, ETextCommit::Type Method)
{
	if (State != EState::Input || Method != ETextCommit::OnEnter || bFarewell)
	{
		return;
	}
	FString Line = Text.ToString().TrimStartAndEnd();
	if (Line.IsEmpty())
	{
		Line = TEXT("Hello.");
	}
	StartWaiting(Line);
	if (Hooks.OnSubmit)
	{
		Hooks.OnSubmit(Line);
	}
}

void UVillageDialogueWidget::SubmitAction(const FString& Kind, const TArray<TPair<FString, int32>>& Items)
{
	if (State != EState::Input || !Hooks.OnAction)
	{
		return;
	}
	const FString Line = Hooks.LineFor ? Hooks.LineFor(Kind, Items) : Kind;
	StartWaiting(Line); // before dispatching: the answer may arrive immediately
	Hooks.OnAction(Kind, Items);
}

void UVillageDialogueWidget::HideItemPanel(bool bImmediate)
{
	bItemPanelOpen = false;
	ItemMode.Reset();
	if (!ItemPanel)
	{
		return;
	}
	if (bImmediate || TransitionSeconds <= 0.0f || ItemPanel->GetVisibility() == ESlateVisibility::Collapsed)
	{
		ItemAnim = 0.0f;
		ItemPanel->SetVisibility(ESlateVisibility::Collapsed);
		ApplyMenuTransition();
		return;
	}
	ItemPanel->SetVisibility(ESlateVisibility::HitTestInvisible);
}

void UVillageDialogueWidget::OpenItemPanel(const FString& Mode)
{
	if (State != EState::Input || !Hooks.ListItems)
	{
		return;
	}
	if (bItemPanelOpen && ItemMode == Mode)
	{
		HideItemPanel(); // pressing the same button again closes the list
		return;
	}
	ItemMode = Mode;
	bItemPanelOpen = true;
	Rows = Hooks.ListItems(Mode);
	ItemList->ClearChildren();
	for (auto It = Buttons.CreateIterator(); It; ++It)
	{
		if (It.Key().StartsWith(TEXT("plus:")) || It.Key().StartsWith(TEXT("minus:")) || It.Key().StartsWith(TEXT("go:")))
		{
			It.RemoveCurrent();
		}
	}
	QuantityTexts.Reset();
	Quantities.Reset();

	const FSlateFontInfo MainFont = VillageUI::Font(3);
	const FSlateFontInfo SubFont = VillageUI::Font(2);
	auto MakeLabel = [this](const FString& Text, const FLinearColor& Colour, int32 Size)
	{
		UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		T->SetText(FText::FromString(Text));
		T->SetColorAndOpacity(FSlateColor(Colour));
		T->SetFont(VillageUI::Font(Size));
		T->SetAutoWrapText(false);
		return T;
	};
	const TCHAR* Title = Mode == TEXT("give") ? TEXT("Give what?") : Mode == TEXT("buy") ? TEXT("Buy what?") : TEXT("Sell what?");
	ItemList->AddChildToVerticalBox(MakeLabel(Title, VillageUI::Gold, 4))->SetPadding(FMargin(0.0f, 0.0f, 0.0f, 10.0f));

	if (Rows.Num() == 0)
	{
		const TCHAR* Empty = Mode == TEXT("give") ? TEXT("You are carrying nothing.") : TEXT("Nothing can be traded right now.");
		ItemList->AddChildToVerticalBox(MakeLabel(Empty, VillageUI::Muted, 3));
	}
	else
	{
		// Pre-build both lines per row and measure the widest label so the label column fits cleanly and every button column lines up.
		TArray<FString> PrimaryLines;
		TArray<FString> SecondaryLines;
		PrimaryLines.Reserve(Rows.Num());
		SecondaryLines.Reserve(Rows.Num());
		float MaxLabelWidth = 220.0f;
		for (const FVillageItemRow& Row : Rows)
		{
			const FString Name = Row.Name.IsEmpty() ? Row.Item : Row.Name;
			const FString Primary = Row.bHasPrice
				? FString::Printf(TEXT("%s - %d %s"), *Name, Row.Price, Row.Price == 1 ? TEXT("coin") : TEXT("coins"))
				: Name;
			const FString Secondary = (Mode == TEXT("buy"))
				? FString::Printf(TEXT("(%d in stock)"), Row.Max)
				: FString::Printf(TEXT("(you have %d)"), Row.Max);
			MaxLabelWidth = FMath::Max(MaxLabelWidth, MeasureTextWidth(Primary, MainFont));
			MaxLabelWidth = FMath::Max(MaxLabelWidth, MeasureTextWidth(Secondary, SubFont));
			PrimaryLines.Add(Primary);
			SecondaryLines.Add(Secondary);
		}
		const float LabelColWidth = FMath::CeilToFloat(MaxLabelWidth) + 20.0f;
		const FString Verb = Mode == TEXT("give") ? TEXT("Give") : Mode == TEXT("buy") ? TEXT("Buy") : TEXT("Sell");

		for (int32 Idx = 0; Idx < Rows.Num(); ++Idx)
		{
			const FVillageItemRow& Row = Rows[Idx];
			Quantities.Add(Row.Item, 1);
			UHorizontalBox* Line = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());

			// Column 1: T-046 pixel item icon (fixed 32x32 slot).
			USizeBox* IconBox = WidgetTree->ConstructWidget<USizeBox>();
			IconBox->SetWidthOverride(32.0f);
			IconBox->SetHeightOverride(32.0f);
			UImage* Icon = WidgetTree->ConstructWidget<UImage>();
			if (VillageUI::SetIcon(*Icon, VillageUI::ItemIconAsset(Row.Item), FVector2D(32.0f, 32.0f)))
			{
				IconBox->SetContent(Icon);
			}
			UHorizontalBoxSlot* IS = Line->AddChildToHorizontalBox(IconBox);
			IS->SetVerticalAlignment(VAlign_Center);
			IS->SetPadding(FMargin(0.0f, 0.0f, 12.0f, 0.0f));

			// Column 2: item + price on line 1, dimmer count on line 2, fixed to widest row.
			UVerticalBox* TextCol = WidgetTree->ConstructWidget<UVerticalBox>();
			TextCol->AddChildToVerticalBox(MakeLabel(PrimaryLines[Idx], VillageUI::Text, 3));
			TextCol->AddChildToVerticalBox(MakeLabel(SecondaryLines[Idx], VillageUI::Muted, 2))->SetPadding(FMargin(0.0f, 2.0f, 0.0f, 0.0f));
			USizeBox* LabelBox = WidgetTree->ConstructWidget<USizeBox>();
			LabelBox->SetWidthOverride(LabelColWidth);
			LabelBox->SetContent(TextCol);
			UHorizontalBoxSlot* LS = Line->AddChildToHorizontalBox(LabelBox);
			LS->SetVerticalAlignment(VAlign_Center);
			LS->SetPadding(FMargin(0.0f, 0.0f, 20.0f, 0.0f));

			// Column 3: '-', fixed quantity slot (fits 3-digit counts), '+', and action button — all fixed width so rows align.
			const FString Item = Row.Item;
			USizeBox* MinusBox = WidgetTree->ConstructWidget<USizeBox>();
			MinusBox->SetWidthOverride(44.0f);
			MinusBox->SetContent(MakeButton(TEXT("minus:") + Item, TEXT("-"), 3, [this, Item]() { ChangeQuantity(Item, -1); }));
			UHorizontalBoxSlot* MS = Line->AddChildToHorizontalBox(MinusBox);
			MS->SetVerticalAlignment(VAlign_Center);
			MS->SetPadding(FMargin(2.0f));

			UTextBlock* Qty = MakeLabel(TEXT("1"), VillageUI::Gold, 3);
			Qty->SetJustification(ETextJustify::Center);
			USizeBox* QtyBox = WidgetTree->ConstructWidget<USizeBox>();
			QtyBox->SetWidthOverride(60.0f);
			QtyBox->SetContent(Qty);
			UHorizontalBoxSlot* QS = Line->AddChildToHorizontalBox(QtyBox);
			QS->SetVerticalAlignment(VAlign_Center);
			QuantityTexts.Add(Item, Qty);

			USizeBox* PlusBox = WidgetTree->ConstructWidget<USizeBox>();
			PlusBox->SetWidthOverride(44.0f);
			PlusBox->SetContent(MakeButton(TEXT("plus:") + Item, TEXT("+"), 3, [this, Item]() { ChangeQuantity(Item, +1); }));
			UHorizontalBoxSlot* PS = Line->AddChildToHorizontalBox(PlusBox);
			PS->SetVerticalAlignment(VAlign_Center);
			PS->SetPadding(FMargin(2.0f));

			UVillageActionButton* Go = MakeButton(TEXT("go:") + Item, Verb, 3, [this, Item, Mode]()
			{
				const int32 Q = Quantities.FindRef(Item);
				if (Q > 0)
				{
					SubmitAction(Mode, {{Item, Q}});
				}
			});
			USizeBox* GoBox = WidgetTree->ConstructWidget<USizeBox>();
			GoBox->SetWidthOverride(104.0f);
			GoBox->SetContent(Go);
			UHorizontalBoxSlot* GS = Line->AddChildToHorizontalBox(GoBox);
			GS->SetVerticalAlignment(VAlign_Center);
			GS->SetPadding(FMargin(12.0f, 2.0f, 0.0f, 2.0f));

			ItemList->AddChildToVerticalBox(Line)->SetPadding(FMargin(0.0f, 4.0f));
		}
	}

	ItemPanel->SetVisibility(ESlateVisibility::Visible);
	ItemAnim = TransitionSeconds > 0.0f ? 0.0f : 1.0f;
	ApplyMenuTransition();
}

void UVillageDialogueWidget::SetDebugInfo(const FString& Text)
{
	if (!MoodText)
	{
		return;
	}
	MoodText->SetText(FText::FromString(Text));
	MoodText->SetVisibility(Text.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
}

FString UVillageDialogueWidget::DebugState() const
{
	const TCHAR* StateName = State == EState::Input ? TEXT("Input")
		: State == EState::Waiting ? TEXT("Waiting")
		: State == EState::Paging ? TEXT("Paging")
		: TEXT("Typing");
	auto Shown = [](const UWidget* W) { return W && W->GetVisibility() != ESlateVisibility::Collapsed && W->GetVisibility() != ESlateVisibility::Hidden; };
	const bool bActionsActive = bOpen && State == EState::Input && !bFarewell && Shown(ActionRow);
	TArray<FString> Qty;
	for (const TPair<FString, int32>& P : Quantities)
	{
		Qty.Add(FString::Printf(TEXT("%s=%d"), *P.Key, P.Value));
	}
	Qty.Sort();
	return FString::Printf(TEXT("open=%d state=%s input_focus=%d actions=%d accept=%d decline=%d panel=%s rows=%d qty={%s} mood=<%s> body=<%s>"), bOpen ? 1 : 0, StateName,
		InputBox && InputBox->HasKeyboardFocus() ? 1 : 0, bActionsActive ? 1 : 0, Shown(AcceptButton) ? 1 : 0, Shown(DeclineButton) ? 1 : 0,
		bItemPanelOpen ? *ItemMode : TEXT("closed"), Rows.Num(), *FString::Join(Qty, TEXT(",")),
		MoodText && Shown(MoodText) ? *MoodText->GetText().ToString().Replace(TEXT("\n"), TEXT(" / ")) : TEXT(""),
		*ShownBodyText.Left(80).Replace(TEXT("\n"), TEXT(" / ")));
}

bool UVillageDialogueWidget::DebugPress(const FString& Key)
{
#if !UE_BUILD_SHIPPING
	if (Key == TEXT("audio_fixture") && bOpen && State == EState::Input)
	{
		ShowLine(TEXT("The rain has eased. The path past the well is dry again. I can take the long way home before supper."), TEXT("chuckle"));
		return true;
	}
	if (Key == TEXT("long_fixture") && bOpen && State == EState::Input)
	{
		ShowLine(TEXT("The road past the eastern ridge has stayed dry all week, and the timber carts have been rolling through since dawn. We stacked fresh oak along the stone wall behind the square so the winter rain will not spoil a single plank. If the wind stays mild through the evening, we can finish mending the loose shingles before the frost arrives."));
		return true;
	}
	if (Key == TEXT("skip"))
	{
		if (State == EState::Typing)
		{
			FinishPage();
			return true;
		}
		if (State == EState::Paging)
		{
			AdvancePage();
			return true;
		}
	}
	if (Key == TEXT("next") && State == EState::Paging)
	{
		AdvancePage();
		return true;
	}
#endif
	const TObjectPtr<UVillageActionButton>* B = Buttons.Find(Key);
	if (!B || !*B || (*B)->GetVisibility() != ESlateVisibility::Visible || !(*B)->GetIsEnabled())
	{
		return false;
	}
	(*B)->HandleClick(); // the same function UMG calls when the mouse clicks the button
	return true;
}

void UVillageDialogueWidget::ChangeQuantity(const FString& Item, int32 Delta)
{
	int32* Q = Quantities.Find(Item);
	if (!Q)
	{
		return;
	}
	int32 Max = 1;
	for (const FVillageItemRow& Row : Rows)
	{
		if (Row.Item == Item)
		{
			Max = FMath::Max(1, Row.Max);
		}
	}
	*Q = FMath::Clamp(*Q + Delta, 1, Max);
	if (const TObjectPtr<UTextBlock>* T = QuantityTexts.Find(Item))
	{
		(*T)->SetText(FText::AsNumber(*Q));
	}
}

void UVillageDialogueWidget::ShowLine(const FString& Text, const FString& Bark)
{
	Full = Text;
	PaginateReply(Full);
	CurrentPage = 0;
	Revealed = 0.0f;
	LastBlipGlyph = 0;
	State = EState::Typing;
	InputBox->SetVisibility(ESlateVisibility::Hidden);
	InputBox->SetIsEnabled(false);
	WaitingText->SetText(FText::GetEmpty());
	WaitingBox->SetVisibility(ESlateVisibility::HitTestInvisible);
	if (PageArrow)
	{
		PageArrow->SetVisibility(ESlateVisibility::Hidden);
	}
	SetBodyDisplay(Pages[0], 0);
	RefreshActions();
	SetKeyboardFocus();
	if (SentAt > 0.0)
	{
		UE_LOG(LogTemp, Log, TEXT("[rs] box: reply shown %.0f ms after the player's line%s"), (FPlatformTime::Seconds() - SentAt) * 1000.0, bFarewell ? TEXT(" (goodbye)") : TEXT(""));
	}
	else
	{
		UE_LOG(LogTemp, Log, TEXT("[rs] box: line shown%s"), bFarewell ? TEXT(" (goodbye)") : TEXT("")); // an opening line, or a goodbye nobody prompted
	}
	SentAt = 0.0;
	SetKeyHints(TEXT("Skip"), bFarewell ? TEXT("Close") : TEXT("Leave"));
	if (!Bark.IsEmpty() && BarkVolume > 0.0f)
	{
		const FString AudioFile = TEXT("data/audio.json");
		const TSharedPtr<FJsonObject> Barks = VillageData::Obj(VillageData::Json(AudioFile), TEXT("barks"), AudioFile);
		FString Asset;
		if (Barks->TryGetStringField(Bark, Asset))
		{
			const FString Path = FString::Printf(TEXT("/Game/Audio/%s.%s"), *Asset, *Asset);
			if (USoundBase* Sound = LoadObject<USoundBase>(nullptr, *Path);
				Sound && UGameplayStatics::SpawnSound2D(this, Sound, BarkVolume, VoicePitch))
			{
				UE_LOG(LogTemp, Log, TEXT("[audio] bark %s"), *Bark);
			}
		}
	}
}

void UVillageDialogueWidget::ShowHeardLine(const FString& Text)
{
	Full = Text;
	PaginateReply(Full);
	CurrentPage = Pages.Num() - 1;
	const FString& ShownPage = Pages[CurrentPage];
	Revealed = static_cast<float>(ShownPage.Len());
	SetBodyDisplay(ShownPage, ShownPage.Len());
	SentAt = 0.0;
	UE_LOG(LogTemp, Log, TEXT("[rs] box: line shown (already heard)"));
	// input as after typing, but the focus waits a few ticks as in Begin, so the E that opened the box is not typed into it
	EnterInputState(false);
	FocusDelayTicks = FMath::Max(FocusDelayTicks, 3);
}

void UVillageDialogueWidget::FinishPage()
{
	if (!Pages.IsValidIndex(CurrentPage))
	{
		FinishAllTyping();
		return;
	}
	const FString& PageText = Pages[CurrentPage];
	Revealed = static_cast<float>(PageText.Len());
	SetBodyDisplay(PageText, PageText.Len());
	if (CurrentPage + 1 < Pages.Num())
	{
		State = EState::Paging;
		ArrowTimer = 0.0f;
		if (PageArrow)
		{
			PageArrow->SetRenderTranslation(FVector2D::ZeroVector);
			PageArrow->SetVisibility(ESlateVisibility::HitTestInvisible);
		}
		SetKeyHints(TEXT("Next"), bFarewell ? TEXT("Close") : TEXT("Leave"));
		RefreshActions();
		SetKeyboardFocus();
		return;
	}
	FinishAllTyping();
}

void UVillageDialogueWidget::AdvancePage()
{
	if (State != EState::Paging)
	{
		return;
	}
	if (CurrentPage + 1 < Pages.Num())
	{
		++CurrentPage;
		Revealed = 0.0f;
		LastBlipGlyph = 0;
		State = EState::Typing;
		if (PageArrow)
		{
			PageArrow->SetVisibility(ESlateVisibility::Hidden);
		}
		SetBodyDisplay(Pages[CurrentPage], 0);
		SetKeyHints(TEXT("Skip"), bFarewell ? TEXT("Close") : TEXT("Leave"));
		SetKeyboardFocus();
		return;
	}
	FinishAllTyping();
}

void UVillageDialogueWidget::FinishAllTyping()
{
	if (PageArrow)
	{
		PageArrow->SetVisibility(ESlateVisibility::Hidden);
	}
	if (bFarewell)
	{
		State = EState::Input; // done typing; input stays hidden and disabled while bFarewell
		FarewellLeft = 3.5f;   // let the goodbye be read, then the box closes (spec C3)
		InputBox->SetVisibility(ESlateVisibility::Hidden);
		InputBox->SetIsEnabled(false);
		WaitingText->SetText(FText::GetEmpty());
		WaitingBox->SetVisibility(ESlateVisibility::HitTestInvisible);
		SetKeyHints(nullptr, TEXT("Close"));
		RefreshActions();
		return;
	}
	EnterInputState();
}

void UVillageDialogueWidget::BeginFarewell()
{
	bFarewell = true;
	FarewellLeft = -1.0f;
	PlayerText->SetText(FText::GetEmpty());
	PlayerText->SetVisibility(ESlateVisibility::Hidden);
	InputBox->SetVisibility(ESlateVisibility::Hidden);
	InputBox->SetIsEnabled(false);
	WaitingText->SetText(FText::FromString(TEXT(".")));
	WaitingBox->SetVisibility(ESlateVisibility::HitTestInvisible);
	SetKeyHints(nullptr, TEXT("Close"));
	Full.Reset();
	Pages.Reset();
	CurrentPage = 0;
	SetBodyDisplay(FString(), 0);
	if (PageArrow)
	{
		PageArrow->SetVisibility(ESlateVisibility::Hidden);
	}
	State = EState::Waiting;
	DotTimer = 0.0f;
	HideItemPanel();
	RefreshActions();
	SetKeyboardFocus();
}

void UVillageDialogueWidget::ShowFarewell(const FString& Text, TFunction<void()> OnDone, const FString& Bark)
{
	bFarewell = true;
	OnFarewellDone = MoveTemp(OnDone);
	ShowLine(Text, Bark);
}

void UVillageDialogueWidget::Close()
{
	if (bOpen)
	{
		UE_LOG(LogTemp, Log, TEXT("[rs] box closed"));
		if (IConsoleVariable* Cap = IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS")); Cap && CapBefore >= 0.0f)
		{
			Cap->Set(CapBefore, ECVF_SetByConsole); // spec RS3b: the earlier cap returns
		}
		CapBefore = -1.0f;
		bOpen = false;
		HideItemPanel();
		if (TransitionSeconds <= 0.0f)
		{
			bClosing = false;
			BoxAnim = 0.0f;
			RemoveFromParent();
		}
		else
		{
			bClosing = true;
			SetVisibility(ESlateVisibility::HitTestInvisible);
		}
	}
}

FReply UVillageDialogueWidget::NativeOnPreviewKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	if (!bOpen)
	{
		return Super::NativeOnPreviewKeyDown(InGeometry, InKeyEvent);
	}
	const FKey K = InKeyEvent.GetKey();
	if (K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Right)
	{
		Close();
		if (TFunction<void()> Fn = MoveTemp(Hooks.OnClosed))
		{
			Fn();
		}
		return FReply::Handled();
	}
	if ((State == EState::Typing || State == EState::Paging)
		&& (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::E || K == EKeys::Gamepad_FaceButton_Bottom))
	{
		if (State == EState::Typing)
		{
			FinishPage();
		}
		else
		{
			AdvancePage();
		}
		return FReply::Handled();
	}
	return Super::NativeOnPreviewKeyDown(InGeometry, InKeyEvent);
}

FReply UVillageDialogueWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	if (bOpen && (State == EState::Typing || State == EState::Paging))
	{
		const FKey K = InKeyEvent.GetKey();
		if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::E || K == EKeys::Gamepad_FaceButton_Bottom)
		{
			if (State == EState::Typing)
			{
				FinishPage();
			}
			else
			{
				AdvancePage();
			}
			return FReply::Handled();
		}
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

void UVillageDialogueWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);

	// 0.12 s whole-pixel slide-and-fade on open/close for the box and the Buy/Sell/Give menu.
	if (bClosing)
	{
		const float Step = TransitionSeconds > 0.0f ? (InDeltaTime / TransitionSeconds) : 1.0f;
		BoxAnim = FMath::Max(0.0f, BoxAnim - Step);
		ApplyBoxTransition();
		if (ItemPanel && ItemPanel->GetVisibility() != ESlateVisibility::Collapsed)
		{
			ItemAnim = FMath::Max(0.0f, ItemAnim - Step);
			ApplyMenuTransition();
			if (ItemAnim <= 0.0f)
			{
				ItemPanel->SetVisibility(ESlateVisibility::Collapsed);
			}
		}
		if (BoxAnim <= 0.0f)
		{
			bClosing = false;
			RemoveFromParent();
		}
		return;
	}
	if (!bOpen)
	{
		return;
	}
	if (BoxAnim < 1.0f)
	{
		const float Step = TransitionSeconds > 0.0f ? (InDeltaTime / TransitionSeconds) : 1.0f;
		BoxAnim = FMath::Min(1.0f, BoxAnim + Step);
		ApplyBoxTransition();
	}
	if (ItemPanel && ItemPanel->GetVisibility() != ESlateVisibility::Collapsed)
	{
		const float Step = TransitionSeconds > 0.0f ? (InDeltaTime / TransitionSeconds) : 1.0f;
		if (bItemPanelOpen && ItemAnim < 1.0f)
		{
			ItemAnim = FMath::Min(1.0f, ItemAnim + Step);
			ApplyMenuTransition();
		}
		else if (!bItemPanelOpen)
		{
			ItemAnim = FMath::Max(0.0f, ItemAnim - Step);
			ApplyMenuTransition();
			if (ItemAnim <= 0.0f)
			{
				ItemPanel->SetVisibility(ESlateVisibility::Collapsed);
			}
		}
	}

	if (bFarewell && FarewellLeft > 0.0f)
	{
		FarewellLeft -= InDeltaTime;
		if (FarewellLeft <= 0.0f && OnFarewellDone)
		{
			TFunction<void()> Done = MoveTemp(OnFarewellDone);
			OnFarewellDone = nullptr;
			Done();
			return;
		}
	}
	if (FocusDelayTicks > 0 && --FocusDelayTicks == 0 && State == EState::Input && !bFarewell)
	{
		InputBox->SetText(FText::GetEmpty()); // in case the opening key press still got through
		InputBox->SetKeyboardFocus();
	}
	if (State == EState::Waiting)
	{
		DotTimer += InDeltaTime;
		WaitingText->SetText(FText::FromString(FString::ChrN(1 + static_cast<int32>(DotTimer * 3.0f) % 3, TEXT('.'))));
	}
	else if (State == EState::Typing)
	{
		if (!Pages.IsValidIndex(CurrentPage))
		{
			FinishAllTyping();
			return;
		}
		const FString& PageText = Pages[CurrentPage];
		Revealed += CharsPerSecond * InDeltaTime;
		if (Revealed >= PageText.Len())
		{
			FinishPage();
		}
		else
		{
			const int32 Glyphs = FMath::FloorToInt(Revealed);
			SetBodyDisplay(PageText, Glyphs);
			if (Glyphs - LastBlipGlyph >= 3)
			{
				LastBlipGlyph = Glyphs;
				if (TextBlip && BlipVolume > 0.0f && UGameplayStatics::SpawnSound2D(this, TextBlip, BlipVolume, VoicePitch))
				{
					UE_LOG(LogTemp, Log, TEXT("[audio] blip glyph=%d"), Glyphs);
				}
			}
		}
	}
	else if (State == EState::Paging && PageArrow)
	{
		ArrowTimer += InDeltaTime;
		const float Bob = (FMath::FloorToInt(ArrowTimer * 2.5f) % 2 == 0) ? 0.0f : 2.0f;
		PageArrow->SetRenderTranslation(FVector2D(0.0f, Bob));
	}
}
