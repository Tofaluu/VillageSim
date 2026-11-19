#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "InputActionValue.h"
#include "VillageCharacter.generated.h"

class UPaperFlipbook;
class UPaperFlipbookComponent;
class USpringArmComponent;
class UCameraComponent;
class UInputAction;
class UWidgetComponent;
class UInputMappingContext;
class UVillageDialogueWidget;
class UVillageScheduleComponent;
class UVillageHudWidget;
class UTextRenderComponent;

/** Spec PO1-PO4: how a villager shows what its life is doing when it is not walking. */
enum class EVillagePose : uint8 { None, Sit, Eat, Lie };

/**
 * Village character: 4-direction flipbook sprite, Enhanced Input movement for the player,
 * and the same animation logic for AI-driven NPCs.
 *
 * Mirrors ProjectExcalibur's setup (IA_Move Axis2D -> AddMovementInput on world X/Y, Locomotion
 * Idle/Walk states, directional d/u/l/r sequences) without needing a PaperZD AnimBP:
 * flipbooks are looked up as /Game/Art/Characters/<Name>/Flipbooks/<name>__<dir>-<state>.
 */
UCLASS()
class VILLAGESIMHD2D_API AVillageCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	AVillageCharacter();

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void Tick(float DeltaTime) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;
	virtual void PawnClientRestart() override;

	/** Unique identifier for NPC memory mapping (e.g. "blacksmith", "player") */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Village|AI")
	FString EntityID;

	/** Human-readable character name */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Village|AI")
	FString DisplayName;

	/** Who this NPC is: voice, background, secrets. Becomes the head of the LLM system prompt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Village|AI", meta = (MultiLine = "true"))
	FString Persona;

	/** Current emotional state */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Village|AI")
	FString CurrentEmotion;

	/** Lower-case sheet name, e.g. "player" or "blacksmith" (selects the flipbooks to load). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Village|Animation")
	FString CharacterSpriteName;

	/** Speed (uu/s) above which the walk animation plays. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Village|Animation")
	float WalkSpeedThreshold;

	/** Speed (uu/s) while the run key is held (spec A3). Anyone moving faster than RunAnimThreshold plays its run flipbooks, if it has them. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Village|Animation")
	float RunSpeed = 650.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Village|Animation")
	float RunAnimThreshold = 520.0f;

	/** Run (Shift) on or off: sets the movement speed between the walking and the running speed (spec A3). */
	void SetRunning(bool bRun);

	/** Test hook (village.Move): push the stick in Dir for Seconds, as the player's input does. */
	void TestMove(const FVector2D& Dir, float Seconds) { TestMoveDir = Dir; TestMoveUntil = GetWorld()->GetTimeSeconds() + Seconds; bTestLogFirstFrame = true; }
	FName GetAnimTag() const { return CurrentTag; }

	/** The 4-direction sprite (32 px art scaled to world size). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Village|Animation")
	TObjectPtr<UPaperFlipbookComponent> Sprite;

	/** Camera boom positioning the camera above the character */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<USpringArmComponent> CameraBoom;

	/** Follow camera angled for the HD-2D perspective */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<UCameraComponent> FollowCamera;

	/** Daily routine (data/schedules.json); idle on the player's character. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Village|AI")
	TObjectPtr<UVillageScheduleComponent> Schedule;

	/** How far (uu) the player can talk to an NPC with E. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Village|AI")
	float InteractRange = 300.0f;

	/** True while the player is talking to this NPC: schedules and wandering pause. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Village|AI")
	bool bInConversation = false;

	/** Floating line of text above the head (overheard gossip, barks). */
	void ShowBubble(const FString& Text, float Seconds);
	/** Spec RS4: the bubble gives way (to the dialogue box that now shows the same line). */
	void HideBubble();
	/** village.Debug: a second, smaller text above the head (mood, needs, activity); empty hides it. */
	void SetDebugText(const FString& Text);
	/** What the debug line shows ("" when hidden), for tests (village.Overlay). */
	FString GetDebugText() const { return DebugLine; }
	FString GetBubbleText() const;

	/** Turns the sprite toward a world position (4 directions, used when talking). */
	void FaceToward(const FVector& WorldPos);

	/** Facing: 'd' (toward camera), 'u' (away), 'l', 'r'. */
	TCHAR GetFacing() const { return Facing; }

	/** Opens the dialogue box with this NPC (E finds the one in front of the player; the village.UI test hook names one). */
	void StartConversation(AVillageCharacter* Npc);
	/** A villager spoke first (spec C2): for Seconds, E nearby answers it and the conversation opens with its line. */
	void OfferConversation(AVillageCharacter* Npc, const FString& Line, float Seconds);
	/** The villager the player is talking to, how many lines the player has said in this conversation, and whether the box waits for input. */
	AVillageCharacter* GetTalkingTo() const { return TalkingTo.Get(); }
	int32 GetPlayerTurns() const { return PlayerTurns; }
	bool IsDialogueIdle() const;
	/** The villager ends the conversation itself (spec C3): its goodbye, then the box closes. */
	void NpcEndsConversation(const FString& Why);
	void CloseDialogue();
	UVillageDialogueWidget* GetDialogueWidget() const { return DialogueWidget; }

	/** Spec PO1-PO4: sit, eat or lie: the sprite plays that pose with its lowest row at Feet (world), facing Face; Spot names the
	 *  seat or bed. Lying turns off collision and the sprite's shadow (it lies in a bed). */
	void SetPose(EVillagePose NewPose, const FVector& Feet, TCHAR Face, const FString& Spot);
	/** Back on its feet: the sprite returns over the capsule and walks again. */
	void ClearPose();
	EVillagePose GetPose() const { return Pose; }
	const FString& GetPoseSpot() const { return PoseSpot; }
	FVector GetPoseFeet() const { return PoseFeet; }
	TCHAR GetPoseFace() const { return PoseFace; }
	/** "sit@Plaza_Bench0", "eat@...", "lie@Elder", or "" standing (village.Where, tests). */
	FString PoseText() const;
	/** Asleep in bed or hidden: E, villager talks and speaking first leave it out (spec LG2, PO1). */
	bool IsOutOfReach() const { return IsHidden() || Pose == EVillagePose::Lie; }

	/** E: talk to the NPC in front of you; otherwise sleep at your bed (spec Z1) or gather from a spot in reach (spec I1). */
	void Interact();

	/** Beside the player's bed: sleep through the night if it is late enough (spec Z1, Z2). Returns true if the bed was in reach. */
	bool TrySleep();

protected:
	virtual void BeginPlay() override;

	/** IA_Move handler: X = right (+Y world), Y = up the screen (+X world). */
	void Move(const FInputActionValue& Value);

	/** The screen is black: run the skipped evening, move the clock to the morning, put everyone in place, fade back in. */
	void FinishNight();
	bool bSleeping = false;
	FTimerHandle SleepTimer;
	AVillageCharacter* FindInteractTarget() const;

	void LoadFlipbooks();
	void UpdateAnimation(bool bForce);
	EVillagePose Pose = EVillagePose::None;
	FString PoseSpot;
	FVector PoseFeet = FVector::ZeroVector;
	TCHAR PoseFace = TEXT('d');
	FVector SpriteRest = FVector::ZeroVector; // the sprite's place over the capsule when standing

	/**
	 * Sprites default to Paper2D's UNLIT material, which ignores lights and cannot receive shadows. Replace it with
	 * /Game/Art/Materials/M_HD2D_Sprite (lit, masked, normal pinned to world-up) so sprites receive the sun/sky light
	 * and shadows cast by buildings, trees and other characters.
	 */
	void ApplySpriteMaterial();
	FString SpriteFolderName() const;

	UPROPERTY(Transient)
	TMap<FName, TObjectPtr<UPaperFlipbook>> Flipbooks;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> MoveAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputMappingContext> MoveContext;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> InteractAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> RunAction;
	void RunStarted() { SetRunning(true); }
	void RunStopped() { SetRunning(false); }
	float WalkSpeed = 0.0f; // MaxWalkSpeed when not running (read at BeginPlay)
	FVector2D TestMoveDir = FVector2D::ZeroVector;
	double TestMoveUntil = 0.0;
	bool bTestLogFirstFrame = false; // village.Move: log the facing chosen on the first frame of the new input (spec A4)

	UPROPERTY(Transient)
	TObjectPtr<UVillageDialogueWidget> DialogueWidget;

	UPROPERTY(Transient)
	TObjectPtr<UVillageHudWidget> Hud;

	UPROPERTY(VisibleAnywhere, Category = "Village|AI")
	TObjectPtr<UWidgetComponent> Bubble; // spec U6: a screen-space panel, readable in any light

	UPROPERTY(Transient)
	TObjectPtr<UWidgetComponent> DebugText;

	double BubbleUntil = 0.0;

	/** Bumped for every conversation; a reply carries the number it was asked under and is dropped if it no longer matches (spec U5). */
	int32 ConversationSerial = 0;

	/** The NPC the open dialogue is with (player only). */
	TWeakObjectPtr<AVillageCharacter> TalkingTo;
	FString BubbleLine, DebugLine;
	/** The bubble widget of one of the two text components, set up on first use. */
	class UVillageBubbleWidget* BubbleWidget(UWidgetComponent* C) const;
	int32 PlayerTurns = 0;
	bool bNpcEnding = false;
	TWeakObjectPtr<AVillageCharacter> InviteNpc;
	FString InviteLine;
	double InviteUntil = 0.0;
	void CheckInvite();

private:
	void EnsureInputAssets();

	TCHAR Facing = TEXT('d');
	FName CurrentTag;
};
