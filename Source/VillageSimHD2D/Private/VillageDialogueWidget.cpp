#include "VillageDialogueWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/EditableTextBox.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Dom/JsonObject.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Styling/CoreStyle.h"
#include "HAL/IConsoleManager.h"
#include "VillageData.h"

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

UVillageActionButton* UVillageDialogueWidget::MakeButton(const FString& Key, const FString& Label, int32 FontSize, TFunction<void()> Fn)
{
	UVillageActionButton* B = WidgetTree->ConstructWidget<UVillageActionButton>(UVillageActionButton::StaticClass());
	B->SetBackgroundColor(FLinearColor(0.22f, 0.2f, 0.36f, 1.0f));
	UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
	T->SetText(FText::FromString(Label));
	T->SetFont(FCoreStyle::GetDefaultFontStyle(TEXT("Bold"), FontSize));
	T->SetColorAndOpacity(FSlateColor(FLinearColor(0.97f, 0.93f, 0.8f)));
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
		MoodText = MakeText(TEXT("Mood"), FLinearColor(0.55f, 0.85f, 0.95f), 14, TEXT("Regular"));
		MoodText->SetVisibility(ESlateVisibility::Collapsed);
		PlayerText = MakeText(TEXT("Player"), FLinearColor(0.55f, 0.75f, 0.98f), 18, TEXT("Italic"));
		BodyText = MakeText(TEXT("Body"), FLinearColor(0.96f, 0.95f, 0.9f), 22, TEXT("Regular"));

		InputBox = WidgetTree->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass(), TEXT("Input"));
		FEditableTextBoxStyle InputStyle = InputBox->GetWidgetStyle();
		const FLinearColor InputInk(0.96f, 0.95f, 0.90f);
		InputStyle.SetBackgroundColor(FSlateColor(FLinearColor(0.11f, 0.09f, 0.18f)));
		InputStyle.SetForegroundColor(FSlateColor(InputInk));
		InputStyle.SetFocusedForegroundColor(FSlateColor(InputInk));
		InputStyle.TextStyle.SetColorAndOpacity(FSlateColor(InputInk));
		InputBox->SetWidgetStyle(InputStyle);
		InputBox->SetHintText(FText::FromString(TEXT("Say something...")));
		InputBox->OnTextCommitted.AddDynamic(this, &UVillageDialogueWidget::HandleCommitted);
		Stack->AddChildToVerticalBox(InputBox)->SetPadding(FMargin(0.0f, 8.0f));

		// buttons: the same game rules as typing the equivalent sentence
		ActionRow = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(), TEXT("Actions"));
		auto AddAction = [this](UVillageActionButton* B)
		{
			ActionRow->AddChildToHorizontalBox(B)->SetPadding(FMargin(0.0f, 0.0f, 10.0f, 0.0f));
			return B;
		};
		AddAction(MakeButton(TEXT("give"), TEXT("Give..."), 16, [this]() { OpenItemPanel(TEXT("give")); }));
		AddAction(MakeButton(TEXT("ask_work"), TEXT("Ask for work"), 16, [this]() { SubmitAction(TEXT("ask_work"), {}); }));
		AddAction(MakeButton(TEXT("buy"), TEXT("Buy..."), 16, [this]() { OpenItemPanel(TEXT("buy")); }));
		AddAction(MakeButton(TEXT("sell"), TEXT("Sell..."), 16, [this]() { OpenItemPanel(TEXT("sell")); }));
		AcceptButton = AddAction(MakeButton(TEXT("accept"), TEXT("Accept"), 16, [this]() { SubmitAction(TEXT("accept"), {}); }));
		PassOnButton = AddAction(MakeButton(TEXT("pass_on"), TEXT("Pass on"), 16, [this]() { SubmitAction(TEXT("pass_on"), {}); }));
		DeclineButton = AddAction(MakeButton(TEXT("decline"), TEXT("Decline"), 16, [this]() { SubmitAction(TEXT("decline"), {}); }));
		AcceptButton->SetBackgroundColor(FLinearColor(0.2f, 0.45f, 0.25f, 1.0f));
		DeclineButton->SetBackgroundColor(FLinearColor(0.5f, 0.2f, 0.2f, 1.0f));
		Stack->AddChildToVerticalBox(ActionRow)->SetPadding(FMargin(0.0f, 6.0f));

		HintText = MakeText(TEXT("Hint"), FLinearColor(0.72f, 0.74f, 0.83f), 15, TEXT("Regular"));
		HintText->SetJustification(ETextJustify::Right);

		UCanvasPanelSlot* CS = Root->AddChildToCanvas(Box);
		CS->SetAnchors(FAnchors(0.2f, 0.66f, 0.8f, 0.96f));
		CS->SetOffsets(FMargin(0.0f));

		// the item list sits above the dialogue box, growing upward from its top-right corner
		ItemPanel = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("ItemPanel"));
		ItemPanel->SetBrushColor(FLinearColor(0.07f, 0.05f, 0.12f, 0.95f));
		ItemPanel->SetPadding(FMargin(18.0f, 12.0f));
		ItemList = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("ItemList"));
		ItemPanel->SetContent(ItemList);
		ItemPanel->SetVisibility(ESlateVisibility::Collapsed);
		UCanvasPanelSlot* PS = Root->AddChildToCanvas(ItemPanel);
		PS->SetAutoSize(true);
		PS->SetAnchors(FAnchors(0.8f, 0.66f));
		PS->SetAlignment(FVector2D(1.0f, 1.0f));
		PS->SetPosition(FVector2D(0.0f, -8.0f));
	}
	return Super::RebuildWidget();
}

void UVillageDialogueWidget::Begin(const FString& SpeakerName, FVillageDialogueHooks InHooks, const FString& SpeakerId)
{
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
	if (!bOpen)
	{
		AddToViewport(50);
		bOpen = true;
		// spec RS3b: rendering shares the GPU with the model, so while the box is open the game draws fewer frames and the
		// villager thinks faster; a lower cap already set is kept
		const float Want = static_cast<float>(VillageData::Num(VillageData::Json(TEXT("data/performance.json")), TEXT("dialogue_max_fps"), TEXT("data/performance.json")));
		if (IConsoleVariable* Cap = IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS")); Cap && Want > 0.0f)
		{
			const float Now = Cap->GetFloat();
			if (Now <= 0.0f || Now > Want)
			{
				CapBefore = Now;
				Cap->Set(Want, ECVF_SetByConsole); // console priority, so a cap set from the console is replaced, not refused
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
	PlayerText->SetVisibility(ESlateVisibility::Collapsed);
	BodyText->SetText(FText::GetEmpty());
	Full.Reset();
	HideItemPanel();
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
	HintText->SetText(FText::FromString(TEXT("[Enter] say   [Esc] leave   or click a button")));
	RefreshActions();
	if (bFocus)
	{
		InputBox->SetKeyboardFocus();
	}
}

void UVillageDialogueWidget::RefreshActions()
{
	const bool bInput = State == EState::Input && !bFarewell;
	ActionRow->SetVisibility(bInput ? ESlateVisibility::Visible : ESlateVisibility::Collapsed);
	// Accept / Decline only while the NPC is waiting for an answer to an offer or a price
	const bool bPending = bInput && Hooks.PendingKind && !Hooks.PendingKind().IsEmpty();
	AcceptButton->SetVisibility(bPending ? ESlateVisibility::Visible : ESlateVisibility::Collapsed);
	DeclineButton->SetVisibility(bPending ? ESlateVisibility::Visible : ESlateVisibility::Collapsed);
	const bool bCanPass = bInput && Hooks.PassOnLine && !Hooks.PassOnLine().IsEmpty();
	PassOnButton->SetVisibility(bCanPass ? ESlateVisibility::Visible : ESlateVisibility::Collapsed);
}

void UVillageDialogueWidget::StartWaiting(const FString& PlayerLine)
{
	PlayerText->SetText(FText::FromString(FString::Printf(TEXT("You: %s"), *PlayerLine)));
	PlayerText->SetVisibility(ESlateVisibility::Visible);
	InputBox->SetVisibility(ESlateVisibility::Collapsed);
	HintText->SetText(FText::FromString(TEXT("[Esc] leave")));
	BodyText->SetText(FText::FromString(TEXT(".")));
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

void UVillageDialogueWidget::HideItemPanel()
{
	if (ItemPanel)
	{
		ItemPanel->SetVisibility(ESlateVisibility::Collapsed);
	}
	ItemMode.Reset();
}

void UVillageDialogueWidget::OpenItemPanel(const FString& Mode)
{
	if (State != EState::Input || !Hooks.ListItems)
	{
		return;
	}
	if (ItemMode == Mode && ItemPanel->GetVisibility() != ESlateVisibility::Collapsed)
	{
		HideItemPanel(); // pressing the same button again closes the list
		return;
	}
	ItemMode = Mode;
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

	auto MakeLabel = [this](const FString& Text, const FLinearColor& Colour, int32 Size, const TCHAR* Weight)
	{
		UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		T->SetText(FText::FromString(Text));
		T->SetColorAndOpacity(FSlateColor(Colour));
		T->SetFont(FCoreStyle::GetDefaultFontStyle(Weight, Size));
		return T;
	};
	const TCHAR* Title = Mode == TEXT("give") ? TEXT("Give what?") : Mode == TEXT("buy") ? TEXT("Buy what?") : TEXT("Sell what?");
	ItemList->AddChildToVerticalBox(MakeLabel(Title, FLinearColor(0.99f, 0.78f, 0.35f), 20, TEXT("Bold")))->SetPadding(FMargin(0.0f, 0.0f, 0.0f, 8.0f));

	if (Rows.Num() == 0)
	{
		const TCHAR* Empty = Mode == TEXT("give") ? TEXT("You are carrying nothing.") : TEXT("Nothing can be traded right now.");
		ItemList->AddChildToVerticalBox(MakeLabel(Empty, FLinearColor(0.7f, 0.7f, 0.78f), 16, TEXT("Italic")));
	}
	for (const FVillageItemRow& Row : Rows)
	{
		Quantities.Add(Row.Item, 1);
		UHorizontalBox* Line = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());

		UTextBlock* Label = MakeLabel(Row.Label, FLinearColor(0.96f, 0.95f, 0.9f), 17, TEXT("Regular"));
		UHorizontalBoxSlot* LS = Line->AddChildToHorizontalBox(Label);
		LS->SetVerticalAlignment(VAlign_Center);
		LS->SetPadding(FMargin(0.0f, 0.0f, 24.0f, 0.0f));
		LS->SetSize(FSlateChildSize(ESlateSizeRule::Fill));

		const FString Item = Row.Item;
		Line->AddChildToHorizontalBox(MakeButton(TEXT("minus:") + Item, TEXT("-"), 16, [this, Item]() { ChangeQuantity(Item, -1); }))->SetPadding(FMargin(2.0f));
		UTextBlock* Qty = MakeLabel(TEXT("1"), FLinearColor(0.97f, 0.93f, 0.8f), 18, TEXT("Bold"));
		Qty->SetMinDesiredWidth(34.0f);
		Qty->SetJustification(ETextJustify::Center);
		UHorizontalBoxSlot* QS = Line->AddChildToHorizontalBox(Qty);
		QS->SetVerticalAlignment(VAlign_Center);
		QuantityTexts.Add(Item, Qty);
		Line->AddChildToHorizontalBox(MakeButton(TEXT("plus:") + Item, TEXT("+"), 16, [this, Item]() { ChangeQuantity(Item, +1); }))->SetPadding(FMargin(2.0f));

		const FString Verb = Mode == TEXT("give") ? TEXT("Give") : Mode == TEXT("buy") ? TEXT("Buy") : TEXT("Sell");
		UVillageActionButton* Go = MakeButton(TEXT("go:") + Item, Verb, 16, [this, Item, Mode]()
		{
			const int32 Q = Quantities.FindRef(Item);
			if (Q > 0)
			{
				SubmitAction(Mode, {{Item, Q}});
			}
		});
		Go->SetBackgroundColor(FLinearColor(0.2f, 0.45f, 0.25f, 1.0f));
		Line->AddChildToHorizontalBox(Go)->SetPadding(FMargin(12.0f, 2.0f, 0.0f, 2.0f));

		ItemList->AddChildToVerticalBox(Line)->SetPadding(FMargin(0.0f, 3.0f));
	}
	ItemPanel->SetVisibility(ESlateVisibility::Visible);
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
	const TCHAR* StateName = State == EState::Input ? TEXT("Input") : State == EState::Waiting ? TEXT("Waiting") : TEXT("Typing");
	auto Shown = [](const UWidget* W) { return W && W->GetVisibility() != ESlateVisibility::Collapsed && W->GetVisibility() != ESlateVisibility::Hidden; };
	TArray<FString> Qty;
	for (const TPair<FString, int32>& P : Quantities)
	{
		Qty.Add(FString::Printf(TEXT("%s=%d"), *P.Key, P.Value));
	}
	Qty.Sort();
	return FString::Printf(TEXT("open=%d state=%s input_focus=%d actions=%d accept=%d decline=%d panel=%s rows=%d qty={%s} mood=<%s> body=<%s>"), bOpen ? 1 : 0, StateName,
		InputBox && InputBox->HasKeyboardFocus() ? 1 : 0, Shown(ActionRow) ? 1 : 0, Shown(AcceptButton) ? 1 : 0, Shown(DeclineButton) ? 1 : 0,
		Shown(ItemPanel) ? *ItemMode : TEXT("closed"), Rows.Num(), *FString::Join(Qty, TEXT(",")),
		// one log line: the box's own line breaks (the "thinks" line) become " / "
		MoodText && MoodText->GetVisibility() != ESlateVisibility::Collapsed ? *MoodText->GetText().ToString().Replace(TEXT("\n"), TEXT(" / ")) : TEXT(""),
		BodyText ? *BodyText->GetText().ToString().Left(80).Replace(TEXT("\n"), TEXT(" / ")) : TEXT(""));
}

bool UVillageDialogueWidget::DebugPress(const FString& Key)
{
#if !UE_BUILD_SHIPPING
	if (Key == TEXT("audio_fixture") && bOpen && State == EState::Input)
	{
		ShowLine(TEXT("The rain has eased. The path past the well is dry again. I can take the long way home before supper."), TEXT("chuckle"));
		return true;
	}
	if (Key == TEXT("skip") && State == EState::Typing)
	{
		FinishTyping();
		return true;
	}
#endif
	const TObjectPtr<UVillageActionButton>* B = Buttons.Find(Key);
	if (!B || !*B || (*B)->GetVisibility() == ESlateVisibility::Collapsed)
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
	Revealed = 0.0f;
	LastBlipGlyph = 0;
	State = EState::Typing;
	BodyText->SetText(FText::GetEmpty());
	if (SentAt > 0.0)
	{
		UE_LOG(LogTemp, Log, TEXT("[rs] box: reply shown %.0f ms after the player's line%s"), (FPlatformTime::Seconds() - SentAt) * 1000.0, bFarewell ? TEXT(" (goodbye)") : TEXT(""));
	}
	else
	{
		UE_LOG(LogTemp, Log, TEXT("[rs] box: line shown%s"), bFarewell ? TEXT(" (goodbye)") : TEXT("")); // an opening line, or a goodbye nobody prompted
	}
	SentAt = 0.0;
	HintText->SetText(FText::FromString(TEXT("[Enter] skip   [Esc] leave")));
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
	Revealed = static_cast<float>(Full.Len());
	BodyText->SetText(FText::FromString(Full));
	SentAt = 0.0;
	UE_LOG(LogTemp, Log, TEXT("[rs] box: line shown (already heard)"));
	// input as after typing, but the focus waits a few ticks as in Begin, so the E that opened the box is not typed into it
	EnterInputState(false);
	FocusDelayTicks = FMath::Max(FocusDelayTicks, 3);
}

void UVillageDialogueWidget::FinishTyping()
{
	Revealed = static_cast<float>(Full.Len());
	BodyText->SetText(FText::FromString(Full));
	if (bFarewell)
	{
		State = EState::Input; // done typing; input stays hidden and blocked while bFarewell
		FarewellLeft = 3.5f; // let the goodbye be read, then the box closes (spec C3)
		InputBox->SetVisibility(ESlateVisibility::Collapsed);
		HintText->SetText(FText::FromString(TEXT("[Esc] close")));
		return;
	}
	EnterInputState();
}

void UVillageDialogueWidget::BeginFarewell()
{
	bFarewell = true;
	FarewellLeft = -1.0f;
	PlayerText->SetVisibility(ESlateVisibility::Collapsed);
	InputBox->SetVisibility(ESlateVisibility::Collapsed);
	HintText->SetText(FText::FromString(TEXT("[Esc] close")));
	BodyText->SetText(FText::FromString(TEXT(".")));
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
		HideItemPanel();
		RemoveFromParent();
		bOpen = false;
	}
}

FReply UVillageDialogueWidget::NativeOnPreviewKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	if (InKeyEvent.GetKey() == EKeys::Escape || InKeyEvent.GetKey() == EKeys::Gamepad_FaceButton_Right)
	{
		Close();
		if (TFunction<void()> Fn = MoveTemp(Hooks.OnClosed))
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
	if (FocusDelayTicks > 0 && --FocusDelayTicks == 0 && State == EState::Input)
	{
		InputBox->SetText(FText::GetEmpty()); // in case the opening key press still got through
		InputBox->SetKeyboardFocus();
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
			const int32 Glyphs = FMath::FloorToInt(Revealed);
			BodyText->SetText(FText::FromString(Full.Left(Glyphs)));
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
}
