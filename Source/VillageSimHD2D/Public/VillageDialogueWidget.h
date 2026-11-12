#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "VillageDialogueWidget.generated.h"

class UTextBlock;
class UEditableTextBox;

/**
 * JRPG dialogue box along the bottom of the screen, built entirely in code (no widget blueprint).
 * Flow: Input (player types) -> Waiting (their line shown, NPC "thinking") -> Typing (typewriter) -> Input ...
 * Enter sends, Esc leaves, Enter/Space/E skips the typewriter.
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageDialogueWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Opens the box for a new conversation. OnSubmit gets the player's line; OnClosed runs when the player presses Esc. */
	void Begin(const FString& SpeakerName, TFunction<void(const FString&)> OnSubmit, TFunction<void()> OnClosed);
	/** The NPC's answer: starts the typewriter. */
	void ShowLine(const FString& Text);
	/** Removes the box (does not call OnClosed). */
	void Close();

	bool IsOpen() const { return bOpen; }

	/** Characters revealed per second. */
	float CharsPerSecond = 45.0f;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual FReply NativeOnPreviewKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

private:
	enum class EState : uint8 { Input, Waiting, Typing };

	UFUNCTION()
	void HandleCommitted(const FText& Text, ETextCommit::Type Method);

	void EnterInputState();
	void FinishTyping();

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> NameText;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> PlayerText;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> BodyText;

	UPROPERTY(Transient)
	TObjectPtr<UEditableTextBox> InputBox;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> HintText;

	TFunction<void(const FString&)> SubmitFn;
	TFunction<void()> ClosedFn;

	FString Full;
	float Revealed = 0.0f;
	float DotTimer = 0.0f;
	EState State = EState::Input;
	bool bOpen = false;
};
