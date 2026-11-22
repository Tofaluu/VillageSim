#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Components/Button.h"
#include "VillageQuestSubsystem.h"
#include "VillageDialogueWidget.generated.h"

class UTextBlock;
class URichTextBlock;
class UEditableTextBox;
class UHorizontalBox;
class UVerticalBox;
class UBorder;
class UOverlay;
class USizeBox;
class UImage;
class UDataTable;
class USoundBase;

/** A button that runs a lambda (UMG's OnClicked only takes UFUNCTIONs). It never takes keyboard focus, so typing keeps working after a click. */
UCLASS()
class VILLAGESIMHD2D_API UVillageActionButton : public UButton
{
	GENERATED_BODY()

public:
	UVillageActionButton();

	TFunction<void()> OnPressed;

	UFUNCTION()
	void HandleClick();
};

/** Everything the dialogue box needs from the game; the character supplies it when a conversation starts. */
struct FVillageDialogueHooks
{
	/** The player typed a line. */
	TFunction<void(const FString&)> OnSubmit;
	/** The player pressed a button (kind = give | ask_work | accept | decline | buy | sell). LineFor gives the sentence shown for it. */
	TFunction<FString(const FString& Kind, const TArray<TPair<FString, int32>>& Items)> LineFor;
	TFunction<void(const FString& Kind, const TArray<TPair<FString, int32>>& Items)> OnAction;
	/** Rows for the give / buy / sell lists. */
	TFunction<TArray<FVillageItemRow>(const FString& Mode)> ListItems;
	/** "" | task | buy | sell: whether the NPC is waiting for Accept / Decline. */
	TFunction<FString()> PendingKind;
	TFunction<FString()> PassOnLine;
	/** The player pressed Esc. */
	TFunction<void()> OnClosed;
};

/**
 * JRPG dialogue box along the bottom of the screen, built entirely in code (no widget blueprint).
 * Flow: Input (player types or presses a button) -> Waiting (their line shown, waiting dots in input) -> Typing (typewriter,
 * pre-wrapped into fixed pages with no word hops) -> [Paging (Enter shows the next page)] -> Input ...
 * Fixed layout height across every state; 0.12 s whole-pixel slide-and-fade on open/close and item menu.
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageDialogueWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Opens the box for a new conversation. */
	void Begin(const FString& SpeakerName, FVillageDialogueHooks InHooks, const FString& SpeakerId);
	/** The NPC's answer: starts the typewriter. */
	void ShowLine(const FString& Text, const FString& Bark = FString());
	/** Spec RS4: a line the player has already seen (a villager's opening bubble): shown whole, input ready, no typewriter. */
	void ShowHeardLine(const FString& Text);
	/** Closes the box with a short slide-and-fade out (does not call OnClosed). */
	void Close();
	/** Testing aid (spec LG8): a small line under the name with the villager's mood, trust and what pulls it away; empty hides it. */
	void SetDebugInfo(const FString& Text);
	/** True when the box waits for the player (nothing typing, no reply on its way). */
	bool IsAwaitingInput() const { return bOpen && State == EState::Input && !bFarewell; }
	/** The NPC is leaving (spec C3): no more input; its goodbye is on its way. */
	void BeginFarewell();
	/** Types the NPC's goodbye, then calls OnDone a few seconds after it is fully shown. */
	void ShowFarewell(const FString& Text, TFunction<void()> OnDone, const FString& Bark = FString());

	bool IsOpen() const { return bOpen; }

	/** Test hooks (village.UI): what the box shows, and a click on a named button (give, ask_work, buy, sell, accept, decline, plus:<item>, minus:<item>, go:<item>). */
	FString DebugState() const;
	bool DebugPress(const FString& Key);
	/** Test hook (village.UI say): type a line into the box and press Enter, exactly as the player does. False if the box is not waiting for input. */
	bool DebugSay(const FString& Line);

	/** Characters revealed per second. */
	float CharsPerSecond = 45.0f;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual FReply NativeOnPreviewKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

private:
	enum class EState : uint8 { Input, Waiting, Typing, Paging };

	UFUNCTION()
	void HandleCommitted(const FText& Text, ETextCommit::Type Method);

	/** bFocus: put the keyboard focus in the text box now (not when opening: see Begin / NativeTick). */
	void EnterInputState(bool bFocus = true);
	void StartWaiting(const FString& PlayerLine);
	void FinishPage();
	void AdvancePage();
	void FinishAllTyping();

	void LoadLayoutConfig();
	void PaginateReply(const FString& Text);
	void SetBodyDisplay(const FString& PageText, int32 RevealedChars);
	void ApplyBoxTransition();
	void ApplyMenuTransition();

	UVillageActionButton* MakeButton(const FString& Key, const FString& Label, int32 FontSize, TFunction<void()> Fn);
	void RefreshActions();
	void SetKeyHints(const TCHAR* EnterVerb, const TCHAR* EscapeVerb);
	void OpenItemPanel(const FString& Mode);
	void HideItemPanel(bool bImmediate = false);
	void SubmitAction(const FString& Kind, const TArray<TPair<FString, int32>>& Items);
	void ChangeQuantity(const FString& Item, int32 Delta);

	UPROPERTY(Transient)
	TObjectPtr<UOverlay> Frame;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> NameText;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> MoodText;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> PlayerText;

	UPROPERTY(Transient)
	TObjectPtr<USizeBox> BodySpace;

	UPROPERTY(Transient)
	TObjectPtr<URichTextBlock> BodyText;

	UPROPERTY(Transient)
	TObjectPtr<UDataTable> BodyStyleTable;

	UPROPERTY(Transient)
	TObjectPtr<UImage> PageArrow;

	UPROPERTY(Transient)
	TObjectPtr<UEditableTextBox> InputBox;

	UPROPERTY(Transient)
	TObjectPtr<UBorder> WaitingBox;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> WaitingText;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> EnterHint;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> EscapeHint;

	// the always-visible action buttons
	UPROPERTY(Transient)
	TObjectPtr<UHorizontalBox> ActionRow;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UVillageActionButton>> PrimaryButtons;

	UPROPERTY(Transient)
	TObjectPtr<UVillageActionButton> AcceptButton;

	UPROPERTY(Transient)
	TObjectPtr<UVillageActionButton> DeclineButton;

	UPROPERTY(Transient)
	TObjectPtr<UVillageActionButton> PassOnButton;

	// the item list opened by Give / Buy / Sell
	UPROPERTY(Transient)
	TObjectPtr<UBorder> ItemPanel;

	UPROPERTY(Transient)
	TObjectPtr<UVerticalBox> ItemList;

	UPROPERTY(Transient)
	TMap<FString, TObjectPtr<UTextBlock>> QuantityTexts;

	UPROPERTY(Transient)
	TMap<FString, TObjectPtr<UVillageActionButton>> Buttons;

	FVillageDialogueHooks Hooks;
	FString ItemMode;
	TArray<FVillageItemRow> Rows;
	TMap<FString, int32> Quantities;

	/** Frames left before the text box takes the keyboard focus after the box opens. */
	int32 FocusDelayTicks = 0;

	/** Layout and transition settings loaded from data/ui.json. */
	int32 BodyLines = 3;
	float TransitionSeconds = 0.12f;
	float SlidePixels = 24.0f;
	float MenuSlidePixels = 16.0f;

	/** Pre-wrapped pages for the active reply (no word hops during reveal). */
	FString Full;
	TArray<FString> Pages;
	int32 CurrentPage = 0;
	FString ShownBodyText;

	/** Slide-and-fade state for the main box and the Buy/Sell/Give menu. */
	float BoxAnim = 0.0f;
	bool bClosing = false;
	float ItemAnim = 0.0f;
	bool bItemPanelOpen = false;
	float ArrowTimer = 0.0f;

	UPROPERTY(Transient)
	TObjectPtr<USoundBase> TextBlip;
	float BlipVolume = 0.0f;
	float BarkVolume = 0.0f;
	float VoicePitch = 1.0f;
	int32 LastBlipGlyph = 0;
	float Revealed = 0.0f;
	float DotTimer = 0.0f;
	double SentAt = 0.0; // spec RS2: when the player's line was sent (real seconds), 0 = none waiting
	EState State = EState::Input;
	bool bFarewell = false;
	float FarewellLeft = -1.0f;
	TFunction<void()> OnFarewellDone;
	bool bOpen = false;
	/** Spec RS3b: the frame cap before the box capped it (restored on close); negative = the box did not change it. */
	float CapBefore = -1.0f;
};
