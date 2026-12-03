#include "VillageCharacter.h"
#include "VillageCommissionSubsystem.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Components/TextRenderComponent.h"
#include "Components/WidgetComponent.h"
#include "VillageBubbleWidget.h"
#include "Materials/MaterialInterface.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"
#include "EngineUtils.h"
#include "VillageAIController.h"
#include "VillageDialogueSubsystem.h"
#include "VillageGatherSubsystem.h"
#include "VillageGossipSubsystem.h"
#include "Camera/PlayerCameraManager.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TimerManager.h"
#include "VillageClockSubsystem.h"
#include "VillageDialogueWidget.h"
#include "VillageMemorySubsystem.h"
#include "VillageQuestSubsystem.h"
#include "VillageHudWidget.h"
#include "VillageScheduleComponent.h"
#include "VillageLifeSubsystem.h"
#include "HAL/IConsoleManager.h"
#include "TimerManager.h"

namespace
{
	// village.Move <x> <y> <seconds> [run]: push the player's stick (x = right, y = up the screen) and log speed and animation after (spec A3)
	FAutoConsoleCommandWithWorldAndArgs GMoveCmd(TEXT("village.Move"), TEXT("village.Move <x> <y> <seconds> [run 0|1]: move the player as input would (tests)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
			AVillageCharacter* P = PC ? Cast<AVillageCharacter>(PC->GetPawn()) : nullptr;
			if (!P || Args.Num() < 3)
			{
				return;
			}
			const float Secs = FCString::Atof(*Args[2]);
			P->SetRunning(Args.Num() > 3 && Args[3] == TEXT("1"));
			P->TestMove(FVector2D(FCString::Atof(*Args[0]), FCString::Atof(*Args[1])), Secs);
			static int32 GMoveSerial = 0;
			const int32 Serial = ++GMoveSerial; // a newer village.Move replaces this one: its timer must not stop that one
			TWeakObjectPtr<AVillageCharacter> Weak(P);
			FTimerHandle H;
			World->GetTimerManager().SetTimer(H, [Weak, Serial]()
			{
				AVillageCharacter* Q = Weak.Get();
				if (Q && Serial == GMoveSerial)
				{
					UE_LOG(LogTemp, Log, TEXT("[village.Move] speed=%.0f anim=%s #%d"), Q->GetVelocity().Size2D(), *Q->GetAnimTag().ToString(), Serial);
					Q->SetRunning(false);
				}
			}, FMath::Max(0.1f, Secs - 0.2f), false);
		}));

	// 48 px sprite * 4 = 192 uu tall; capsule is sized to match so feet sit on the floor.
	constexpr float SpriteWorldScale = 4.0f;
	constexpr float CapsuleHalfHeight = 96.0f;
	constexpr float SpriteWorldYaw = 90.0f; // see the Sprite setup in the constructor
}

AVillageCharacter::AVillageCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	EntityID = TEXT("villager");
	DisplayName = TEXT("Villager");
	CurrentEmotion = TEXT("neutral");
	CharacterSpriteName = TEXT("player");
	WalkSpeedThreshold = 5.0f;

	// The sprite must never turn with the pawn: it always faces the camera.
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	UCharacterMovementComponent* Move = GetCharacterMovement();
	Move->bOrientRotationToMovement = false;
	Move->MaxWalkSpeed = 400.f;

	GetCapsuleComponent()->InitCapsuleSize(32.0f, CapsuleHalfHeight);

	// NPCs placed in the level get an AI controller (the player's pawn is spawned by the game mode and possessed by the
	// player controller, so PlacedInWorld deliberately excludes it) and follow their daily routine.
	AIControllerClass = AVillageAIController::StaticClass();
	AutoPossessAI = EAutoPossessAI::PlacedInWorld;
	Schedule = CreateDefaultSubobject<UVillageScheduleComponent>(TEXT("Schedule"));

	// Paper2D sprites live in the XZ plane. A sprite faces a camera looking down +X at world yaw +90 or -90, but only one of the two
	// draws the art unmirrored: +90 (checked by forcing r-idle and comparing with the sheet). The yaw is ABSOLUTE: it used to be relative
	// to the actor, so the player (actor yaw 180) and the NPCs (yaw 0) landed on opposite sides and every NPC's left/right art was swapped.
	Sprite = CreateDefaultSubobject<UPaperFlipbookComponent>(TEXT("Sprite"));
	Sprite->SetupAttachment(RootComponent);
	Sprite->SetUsingAbsoluteRotation(true);
	Sprite->SetWorldRotation(FRotator(0.0f, SpriteWorldYaw, 0.0f));
	// The sprites' pivot is at their FEET (tools/fix_sprite_pivots.py), 24 px * 4 uu = 96 uu above the capsule bottom,
	// i.e. exactly where the component sits. CharacterMovement also hovers the capsule ~2.15 uu above the floor
	// (MIN/MAX_FLOOR_DIST 1.9..2.4), so drop the sprite by that much to put the feet on the ground, not above it.
	Sprite->SetRelativeLocation(FVector(0.0f, 0.0f, -2.15f));
	Sprite->SetRelativeScale3D(FVector(SpriteWorldScale));
	Sprite->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Sprite->SetGenerateOverlapEvents(false);
	Sprite->SetCastShadow(true);

	// Speech bubble: text floating above the head, readable from the camera (which looks down +X)
	// spec U6: the bubble is a panel drawn on the screen above the head (dark backing, fixed size): readable by day and night
	Bubble = CreateDefaultSubobject<UWidgetComponent>(TEXT("Bubble"));
	Bubble->SetupAttachment(RootComponent);
	Bubble->SetRelativeLocation(FVector(0.0f, 0.0f, 150.0f));
	Bubble->SetWidgetSpace(EWidgetSpace::Screen);
	Bubble->SetWidgetClass(UVillageBubbleWidget::StaticClass());
	Bubble->SetDrawAtDesiredSize(true);
	Bubble->SetPivot(FVector2D(0.5f, 1.0f));
	Bubble->SetVisibility(false);
	Bubble->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Bubble->SetCastShadow(false);

	// Camera boom: 30 degrees down, long arm + narrow FOV for the flattened HD-2D look.
	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->TargetArmLength = 2100.0f;
	CameraBoom->SetRelativeRotation(FRotator(-30.0f, 0.0f, 0.0f));
	CameraBoom->bDoCollisionTest = false;
	CameraBoom->bInheritPitch = false;
	CameraBoom->bInheritYaw = false;
	CameraBoom->bInheritRoll = false;

	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	FollowCamera->bUsePawnControlRotation = false;
	FollowCamera->FieldOfView = 45.0f;
}

FString AVillageCharacter::SpriteFolderName() const
{
	FString Name = CharacterSpriteName;
	if (Name.Len() > 0)
	{
		Name[0] = FChar::ToUpper(Name[0]);
	}
	return Name;
}

void AVillageCharacter::LoadFlipbooks()
{
	Flipbooks.Reset();
	if (CharacterSpriteName.IsEmpty())
	{
		return;
	}

	static const TCHAR Dirs[] = {TEXT('d'), TEXT('u'), TEXT('l'), TEXT('r')};
	static const TCHAR* States[] = {TEXT("idle"), TEXT("walk"), TEXT("run")};

	for (const TCHAR Dir : Dirs)
	{
		for (const TCHAR* State : States)
		{
			const FString Tag = FString::Printf(TEXT("%c-%s"), Dir, State);
			const FString Path = FString::Printf(TEXT("/Game/Art/Characters/%s/Flipbooks/%s__%s.%s__%s"),
				*SpriteFolderName(), *CharacterSpriteName, *Tag, *CharacterSpriteName, *Tag);
			if (UPaperFlipbook* FB = LoadObject<UPaperFlipbook>(nullptr, *Path))
			{
				Flipbooks.Add(FName(*Tag), FB);
			}
			else if (FCString::Strcmp(State, TEXT("run")) != 0) // run is optional: without it the walk plays faster
			{
				UE_LOG(LogTemp, Warning, TEXT("VillageCharacter: missing flipbook %s"), *Path);
			}
		}
	}
	// poses (spec PO1-PO4; tools/pose_sprites.py, tools/import_poses.py): only villagers have them, only in play (an editor level
	// holding them would stop tools/import_poses.py from replacing them)
	if (!GetWorld() || !GetWorld()->IsGameWorld())
	{
		return;
	}
	TArray<FString> PoseTags = {TEXT("lie")};
	for (const TCHAR Dir : Dirs)
	{
		PoseTags.Add(FString::Printf(TEXT("%c-sit"), Dir));
		PoseTags.Add(FString::Printf(TEXT("%c-eat"), Dir));
	}
	for (const FString& Tag : PoseTags)
	{
		const FString Path = FString::Printf(TEXT("/Game/Art/Characters/%s/Poses/Flipbooks/%s__%s.%s__%s"),
			*SpriteFolderName(), *CharacterSpriteName, *Tag, *CharacterSpriteName, *Tag);
		if (UPaperFlipbook* FB = LoadObject<UPaperFlipbook>(nullptr, *Path, nullptr, LOAD_Quiet | LOAD_NoWarn))
		{
			Flipbooks.Add(FName(*Tag), FB);
		}
	}
}

FString AVillageCharacter::PoseText() const
{
	switch (Pose)
	{
	case EVillagePose::Sit: return TEXT("sit@") + PoseSpot;
	case EVillagePose::Eat: return TEXT("eat@") + PoseSpot;
	case EVillagePose::Lie: return TEXT("lie@") + PoseSpot;
	default: return FString();
	}
}

void AVillageCharacter::SetPose(EVillagePose NewPose, const FVector& Feet, TCHAR Face, const FString& Spot)
{
	if (Pose == EVillagePose::None)
	{
		SpriteRest = Sprite->GetRelativeLocation();
	}
	Pose = NewPose;
	PoseFeet = Feet;
	PoseFace = Face;
	PoseSpot = Spot;
	Facing = Face;
	GetCharacterMovement()->StopMovementImmediately();
	GetCharacterMovement()->DisableMovement(); // nothing pushes a sitter off its seat or a sleeper out of bed
	const bool bLie = NewPose == EVillagePose::Lie;
	// Paper2D art lives in local XZ. Its top (+Z) points along the bed (+X) when lying down.
	const FVector ArtUp = bLie ? FVector::ForwardVector : FVector::UpVector;
	Sprite->SetWorldRotation(FRotationMatrix::MakeFromXZ(FVector::RightVector, ArtUp).ToQuat());
	// The pivot is 24 px from the lowest opaque row in the direction of the sprite's top.
	Sprite->SetWorldLocation(Feet + ArtUp * (24.0f * SpriteWorldScale));
	SetActorEnableCollision(!bLie);
	Sprite->SetCastShadow(!bLie);
	UpdateAnimation(true);
}

void AVillageCharacter::ClearPose()
{
	if (Pose == EVillagePose::None)
	{
		return;
	}
	Pose = EVillagePose::None;
	PoseSpot.Reset();
	Sprite->SetWorldRotation(FRotator(0.0f, SpriteWorldYaw, 0.0f));
	Sprite->SetRelativeLocation(SpriteRest);
	Sprite->SetCastShadow(true);
	SetActorEnableCollision(true);
	GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	UpdateAnimation(true);
}

void AVillageCharacter::UpdateAnimation(bool bForce)
{
	// Direction from the dominant velocity axis. Camera looks down +X, so screen-right is +Y.
	const FVector Vel = GetVelocity();
	const float Speed = Vel.Size2D();
	const bool bMoving = Speed > WalkSpeedThreshold;

	if (bMoving)
	{
		// Face where the character is heading (its input/acceleration), not where momentum still carries it, so a turn shows
		// at once. Diagonals face left or right: the tilted camera shortens up/down on screen, so a diagonal reads as mostly
		// sideways. Up/down only within ~27 degrees of straight up/down; once on an axis, keep it until clearly past ~34 degrees
		// so the sprite does not flicker at the boundary (spec A4).
		// this frame's input first (not yet turned into acceleration), then the acceleration (AI path following), then velocity
		FVector Dir = GetPendingMovementInputVector();
		if (Dir.SizeSquared2D() < 1e-4f)
		{
			Dir = GetCharacterMovement()->GetCurrentAcceleration();
		}
		if (Dir.SizeSquared2D() < 1.0f)
		{
			Dir = Vel;
		}
		const float Up = FMath::Abs(Dir.X), Side = FMath::Abs(Dir.Y);
		const bool bWasVertical = Facing == TEXT('u') || Facing == TEXT('d');
		const bool bVertical = Up > (bWasVertical ? 1.5f : 2.0f) * Side;
		if (bVertical)
		{
			Facing = (Dir.X > 0.0f) ? TEXT('u') : TEXT('d');
		}
		else
		{
			Facing = (Dir.Y > 0.0f) ? TEXT('r') : TEXT('l');
		}
	}

	if (Pose != EVillagePose::None) // seated, eating or in bed (spec PO1-PO4)
	{
		const FName PoseTag(*(Pose == EVillagePose::Lie ? FString(TEXT("lie"))
			: FString::Printf(TEXT("%c-%s"), Facing, Pose == EVillagePose::Eat ? TEXT("eat") : TEXT("sit"))));
		if ((bForce || PoseTag != CurrentTag) && Flipbooks.Contains(PoseTag))
		{
			CurrentTag = PoseTag;
			Sprite->SetFlipbook(Flipbooks[PoseTag].Get());
			Sprite->SetLooping(true);
			Sprite->PlayFromStart();
		}
		return;
	}

	// fast enough to be running and it has a run animation: run; otherwise walk (spec A3)
	const bool bRun = bMoving && Speed > RunAnimThreshold && Flipbooks.Contains(FName(*FString::Printf(TEXT("%c-run"), Facing)));
	const FName Tag(*FString::Printf(TEXT("%c-%s"), Facing, bRun ? TEXT("run") : (bMoving ? TEXT("walk") : TEXT("idle"))));
	if (!bForce && Tag == CurrentTag)
	{
		return;
	}

	if (const TObjectPtr<UPaperFlipbook>* FB = Flipbooks.Find(Tag))
	{
		CurrentTag = Tag;
		Sprite->SetFlipbook(FB->Get());
		Sprite->SetLooping(true);
		Sprite->PlayFromStart();
	}
}

void AVillageCharacter::ApplySpriteMaterial()
{
	if (!Sprite)
	{
		return;
	}
	UMaterialInterface* Lit = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/M_HD2D_Sprite.M_HD2D_Sprite"));
	if (!Lit)
	{
		UE_LOG(LogTemp, Warning, TEXT("VillageCharacter: /Game/Art/Materials/M_HD2D_Sprite missing, sprites stay unlit"));
		return;
	}
	// A dynamic instance on the component: Paper2D takes a flipbook's material from the component, and
	// SetMaterial alone does not stick on UPaperFlipbookComponent.
	Sprite->CreateDynamicMaterialInstance(0, Lit);
}

void AVillageCharacter::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Sprite->SetUsingAbsoluteRotation(true);
	Sprite->SetWorldRotation(FRotator(0.0f, SpriteWorldYaw, 0.0f));
	// Show the right sprite in the editor viewport, not only after Play.
	LoadFlipbooks();
	UpdateAnimation(true);
	ApplySpriteMaterial();
}

void AVillageCharacter::BeginPlay()
{
	Super::BeginPlay();
	Sprite->SetUsingAbsoluteRotation(true);
	Sprite->SetWorldRotation(FRotator(0.0f, SpriteWorldYaw, 0.0f));
	if (!IsPlayerControlled())
	{
		if (const FString Name = FVillageLife::VillagerName(EntityID); !Name.IsEmpty()) { DisplayName = Name; }
		GetCharacterMovement()->MaxWalkSpeed = 220.0f; // villagers stroll
	}
	if (Flipbooks.Num() == 0)
	{
		LoadFlipbooks();
	}
	UpdateAnimation(true);
	ApplySpriteMaterial();
}

void AVillageCharacter::ShowBubble(const FString& Text, float Seconds)
{
	UE_LOG(LogTemp, Log, TEXT("[bubble] %s: %s"), EntityID.IsEmpty() ? TEXT("player") : *EntityID, *Text); // tests read bubbles from the log (G4)
	BubbleLine = Text; // the panel wraps it
	if (UVillageBubbleWidget* W = BubbleWidget(Bubble))
	{
		W->SetLine(Text);
	}
	Bubble->SetVisibility(true);
	BubbleUntil = GetWorld()->GetTimeSeconds() + Seconds;
}

void AVillageCharacter::HideBubble()
{
	if (Bubble)
	{
		Bubble->SetVisibility(false);
	}
	BubbleUntil = 0.0;
}

FString AVillageCharacter::GetBubbleText() const
{
	return Bubble && Bubble->IsVisible() ? BubbleLine : FString();
}

void AVillageCharacter::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (Bubble && Bubble->IsVisible() && GetWorld()->GetTimeSeconds() > BubbleUntil)
	{
		Bubble->SetVisibility(false);
	}
	if (TestMoveUntil > 0.0)
	{
		if (GetWorld()->GetTimeSeconds() < TestMoveUntil || bTestLogFirstFrame) // at least one frame, however long frames are
		{
			AddMovementInput(FVector(1.0f, 0.0f, 0.0f), TestMoveDir.Y);
			AddMovementInput(FVector(0.0f, 1.0f, 0.0f), TestMoveDir.X);
		}
		else
		{
			TestMoveUntil = 0.0;
		}
	}
	UpdateAnimation(false);
	CheckInvite();
	if (bTestLogFirstFrame)
	{
		// the velocity here is still last frame's: a facing that follows the input already shows the new direction
		bTestLogFirstFrame = false;
		UE_LOG(LogTemp, Log, TEXT("[village.Move] first-frame vel=%.0f,%.0f anim=%s pending=%.2f,%.2f accel=%.0f,%.0f"), GetVelocity().X, GetVelocity().Y, *CurrentTag.ToString(),
			GetPendingMovementInputVector().X, GetPendingMovementInputVector().Y, GetCharacterMovement()->GetCurrentAcceleration().X, GetCharacterMovement()->GetCurrentAcceleration().Y);
	}
}

void AVillageCharacter::OfferConversation(AVillageCharacter* Npc, const FString& Line, float Seconds)
{
	InviteNpc = Npc;
	InviteLine = Line;
	InviteUntil = GetWorld()->GetTimeSeconds() + Seconds;
}

void AVillageCharacter::CheckInvite()
{
	AVillageCharacter* Npc = InviteNpc.Get();
	if (!Npc || !IsPlayerControlled())
	{
		return;
	}
	float Radius = 900.0f;
	if (UVillageLifeSubsystem* Life = GetWorld()->GetSubsystem<UVillageLifeSubsystem>())
	{
		Radius = Life->AnswerRadius();
	}
	if (TalkingTo.Get() == Npc)
	{
		InviteNpc.Reset(); // answered (the box was opened some other way)
		return;
	}
	if (GetWorld()->GetTimeSeconds() > InviteUntil || FVector::Dist2D(Npc->GetActorLocation(), GetActorLocation()) > Radius)
	{
		InviteNpc.Reset();
		// walking on is something the player did: the villager takes it according to its own temper (spec C2)
		if (UVillageLifeSubsystem* Life = GetWorld()->GetSubsystem<UVillageLifeSubsystem>())
		{
			Life->PlayerIgnored(Npc->EntityID);
		}
	}
}

bool AVillageCharacter::IsDialogueIdle() const
{
	return DialogueWidget && DialogueWidget->IsAwaitingInput();
}

void AVillageCharacter::NpcEndsConversation(const FString& Why)
{
	AVillageCharacter* Npc = TalkingTo.Get();
	UVillageDialogueSubsystem* D = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
	if (!Npc || !D || !DialogueWidget || bNpcEnding)
	{
		return;
	}
	bNpcEnding = true;
	UE_LOG(LogTemp, Log, TEXT("[life] %s ends the conversation (%s)"), *Npc->EntityID, *Why);
	DialogueWidget->BeginFarewell();
	TWeakObjectPtr<AVillageCharacter> WeakSelf(this);
	const int32 Serial = ConversationSerial;
	D->RequestGoodbye(Npc, Why, [WeakSelf, Serial](const FString& Line)
	{
		AVillageCharacter* Self = WeakSelf.Get();
		if (!Self || Self->ConversationSerial != Serial || !Self->DialogueWidget || !Self->DialogueWidget->IsOpen())
		{
			return;
		}
		Self->DialogueWidget->ShowFarewell(Line, [WeakSelf, Serial]()
		{
			AVillageCharacter* S = WeakSelf.Get();
			if (S && S->ConversationSerial == Serial)
			{
				S->CloseDialogue();
			}
		});
	});
}

UVillageBubbleWidget* AVillageCharacter::BubbleWidget(UWidgetComponent* C) const
{
	if (!C)
	{
		return nullptr;
	}
	if (!C->GetUserWidgetObject())
	{
		C->InitWidget();
	}
	return Cast<UVillageBubbleWidget>(C->GetUserWidgetObject());
}

void AVillageCharacter::SetDebugText(const FString& Text)
{
	DebugLine = Text;
	if (Text.IsEmpty())
	{
		if (DebugText)
		{
			DebugText->SetVisibility(false);
		}
		return;
	}
	if (!DebugText)
	{
		// the same readable panel as the bubble (spec U6), higher up and smaller
		DebugText = NewObject<UWidgetComponent>(this, TEXT("DebugText"));
		DebugText->SetupAttachment(RootComponent);
		DebugText->SetRelativeLocation(FVector(0.0f, 0.0f, 250.0f));
		DebugText->SetWidgetSpace(EWidgetSpace::Screen);
		DebugText->SetWidgetClass(UVillageBubbleWidget::StaticClass());
		DebugText->SetDrawAtDesiredSize(true);
		DebugText->SetPivot(FVector2D(0.5f, 1.0f));
		DebugText->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		DebugText->SetCastShadow(false);
		DebugText->RegisterComponent();
	}
	if (UVillageBubbleWidget* W = BubbleWidget(DebugText))
	{
		W->SetLine(Text, true);
	}
	DebugText->SetVisibility(true);
}

static FAutoConsoleCommandWithWorldAndArgs GOverlayCmd(TEXT("village.Overlay"), TEXT("village.Overlay: log what each villager's debug line shows (tests, spec LG6)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
	{
		for (TActorIterator<AVillageCharacter> It(World); It; ++It)
		{
			if (!It->IsPlayerControlled())
			{
				const FString Line = It->GetDebugText();
				UE_LOG(LogTemp, Log, TEXT("[village.Overlay] %s | %s | %s"), *It->EntityID, Line.IsEmpty() ? TEXT("False") : TEXT("True"),
					*Line.Replace(TEXT("\n"), TEXT(" / ")).Left(120));
			}
		}
	}));

void AVillageCharacter::SetRunning(bool bRun)
{
	UCharacterMovementComponent* M = GetCharacterMovement();
	if (WalkSpeed <= 0.0f)
	{
		WalkSpeed = M->MaxWalkSpeed;
	}
	M->MaxWalkSpeed = bRun ? RunSpeed : WalkSpeed;
}

void AVillageCharacter::EnsureInputAssets()
{
	if (MoveAction && MoveContext && InteractAction && RunAction)
	{
		return;
	}

	// Same shape as Excalibur's IA_Move (Axis2D) + IMC_RPG, built in code so no assets are needed.
	MoveAction = NewObject<UInputAction>(this, TEXT("IA_Move"));
	MoveAction->ValueType = EInputActionValueType::Axis2D;

	MoveContext = NewObject<UInputMappingContext>(this, TEXT("IMC_Village"));

	InteractAction = NewObject<UInputAction>(this, TEXT("IA_Interact"));
	InteractAction->ValueType = EInputActionValueType::Boolean;

	auto MapKey = [this](const FKey& Key, bool bSwizzleToY, bool bNegate)
	{
		FEnhancedActionKeyMapping& Mapping = MoveContext->MapKey(MoveAction, Key);
		if (bSwizzleToY)
		{
			UInputModifierSwizzleAxis* Swizzle = NewObject<UInputModifierSwizzleAxis>(this);
			Swizzle->Order = EInputAxisSwizzle::YXZ;
			Mapping.Modifiers.Add(Swizzle);
		}
		if (bNegate)
		{
			Mapping.Modifiers.Add(NewObject<UInputModifierNegate>(this));
		}
	};

	// X = right, Y = forward (up the screen)
	MapKey(EKeys::D, false, false);
	MapKey(EKeys::A, false, true);
	MapKey(EKeys::W, true, false);
	MapKey(EKeys::S, true, true);
	MapKey(EKeys::Right, false, false);
	MapKey(EKeys::Left, false, true);
	MapKey(EKeys::Up, true, false);
	MapKey(EKeys::Down, true, true);
	MoveContext->MapKey(MoveAction, EKeys::Gamepad_Left2D);
	MoveContext->MapKey(InteractAction, EKeys::E);
	MoveContext->MapKey(InteractAction, EKeys::Gamepad_FaceButton_Bottom);

	RunAction = NewObject<UInputAction>(this, TEXT("IA_Run"));
	RunAction->ValueType = EInputActionValueType::Boolean;
	MoveContext->MapKey(RunAction, EKeys::LeftShift);
	MoveContext->MapKey(RunAction, EKeys::Gamepad_FaceButton_Left);
}

void AVillageCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	EnsureInputAssets();
	if (UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		EIC->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AVillageCharacter::Move);
		EIC->BindAction(InteractAction, ETriggerEvent::Started, this, &AVillageCharacter::Interact);
		EIC->BindAction(RunAction, ETriggerEvent::Started, this, &AVillageCharacter::RunStarted);
		EIC->BindAction(RunAction, ETriggerEvent::Completed, this, &AVillageCharacter::RunStopped);
	}
}

void AVillageCharacter::PawnClientRestart()
{
	Super::PawnClientRestart();

	if (APlayerController* HudPC = Cast<APlayerController>(GetController()))
	{
		if (!Hud)
		{
			Hud = CreateWidget<UVillageHudWidget>(HudPC, UVillageHudWidget::StaticClass());
			Hud->AddToViewport(10);
		}
	}

	if (const APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (const ULocalPlayer* LP = PC->GetLocalPlayer())
		{
			if (UEnhancedInputLocalPlayerSubsystem* Subsystem = LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
			{
				EnsureInputAssets();
				Subsystem->AddMappingContext(MoveContext, 0);
			}
		}
	}
}

void AVillageCharacter::Move(const FInputActionValue& Value)
{
	const FVector2D Axis = Value.Get<FVector2D>();
	AddMovementInput(FVector(1.0f, 0.0f, 0.0f), Axis.Y); // up the screen
	AddMovementInput(FVector(0.0f, 1.0f, 0.0f), Axis.X); // right
}

AVillageCharacter* AVillageCharacter::FindInteractTarget() const
{
	FVector Fwd(0.0f);
	switch (Facing)
	{
	case TEXT('r'): Fwd = FVector(0.0f, 1.0f, 0.0f); break;
	case TEXT('l'): Fwd = FVector(0.0f, -1.0f, 0.0f); break;
	case TEXT('u'): Fwd = FVector(1.0f, 0.0f, 0.0f); break;
	default: Fwd = FVector(-1.0f, 0.0f, 0.0f); break;
	}

	AVillageCharacter* Best = nullptr;
	float BestDist = InteractRange;
	for (TActorIterator<AVillageCharacter> It(GetWorld()); It; ++It)
	{
		AVillageCharacter* Other = *It;
		if (Other == this || Other->IsPlayerControlled() || Other->EntityID.IsEmpty() || Other->IsOutOfReach())
		{
			continue; // a villager asleep in bed is out of reach (spec LG2, PO1)
		}
		const FVector To = (Other->GetActorLocation() - GetActorLocation()) * FVector(1.0f, 1.0f, 0.0f);
		const float Dist = To.Size();
		// in front of the player, unless already very close
		if (Dist < BestDist && (Dist < 120.0f || FVector::DotProduct(To / FMath::Max(Dist, 1.0f), Fwd) > 0.25f))
		{
			Best = Other;
			BestDist = Dist;
		}
	}
	return Best;
}

void AVillageCharacter::FaceToward(const FVector& WorldPos)
{
	const FVector To = WorldPos - GetActorLocation();
	if (FMath::Abs(To.Y) >= FMath::Abs(To.X))
	{
		Facing = To.Y > 0.0f ? TEXT('r') : TEXT('l');
	}
	else
	{
		Facing = To.X > 0.0f ? TEXT('u') : TEXT('d');
	}
	UpdateAnimation(true);
}

void AVillageCharacter::CloseDialogue()
{
	if (AVillageCharacter* Npc = TalkingTo.Get())
	{
		Npc->bInConversation = false;
		if (UVillageDialogueSubsystem* D = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr)
		{
			D->CancelPending(Npc->EntityID); // an answer nobody will read is not worth the GPU time
			D->BridgeEvent(TEXT("bye")); // the bridge's conversation ends too (nothing when there is no bridge)
		}
	}
	if (AVillageCharacter* Npc = TalkingTo.Get())
	{
		if (UVillageMemorySubsystem* Mem = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr)
		{
			Mem->EndConversation(Npc->EntityID);
		}
		if (UVillageLifeSubsystem* Life = GetWorld()->GetSubsystem<UVillageLifeSubsystem>())
		{
			Life->ConversationEnded(Npc->EntityID);
		}
	}
	TalkingTo.Reset();
	++ConversationSerial; // any reply still on its way belongs to the conversation that just ended
	if (DialogueWidget)
	{
		DialogueWidget->Close();
	}
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		PC->SetInputMode(FInputModeGameOnly());
		PC->SetIgnoreMoveInput(false);
		PC->bShowMouseCursor = false;
	}
}

void AVillageCharacter::Interact()
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || (DialogueWidget && DialogueWidget->IsOpen()))
	{
		return;
	}

	// a villager who just spoke to the player first: E answers it, and the conversation opens with its line (spec C2)
	if (AVillageCharacter* Inviter = InviteNpc.Get(); Inviter && !Inviter->IsOutOfReach()
		&& FVector::Dist2D(Inviter->GetActorLocation(), GetActorLocation()) <= InteractRange * 1.5f)
	{
		const FString Line = InviteLine;
		InviteNpc.Reset();
		UE_LOG(LogTemp, Log, TEXT("[life] the player answers %s"), *Inviter->EntityID);
		if (UVillageDialogueSubsystem* D = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr)
		{
			D->SeedOpening(Inviter->EntityID, Line);
		}
		StartConversation(Inviter);
		if (DialogueWidget && DialogueWidget->IsOpen())
		{
			// spec RS4: the player has read this line in the bubble: the bubble gives way and the box shows it whole, ready for an answer
			Inviter->HideBubble();
			DialogueWidget->ShowHeardLine(Line);
		}
		return;
	}
	if (AVillageCharacter* Npc = FindInteractTarget())
	{
		StartConversation(Npc);
		return;
	}
	if (TrySleep())
	{
		return;
	}
	// no villager in front: gather from a spot in reach (spec I1)
	if (UVillageGatherSubsystem* G = GetWorld() ? GetWorld()->GetSubsystem<UVillageGatherSubsystem>() : nullptr)
	{
		FString Msg;
		if (G->TryGather(GetActorLocation(), Msg))
		{
			ShowBubble(Msg, 2.5f);
		}
	}
}

namespace
{
	struct FPlayerData
	{
		FVector2D Bed = FVector2D(0, 0);
		float BedRadius = 170.0f, SleepFrom = 18.0f, SleepUntil = 4.0f, WakeHour = 6.0f, Fade = 1.2f;
		FString TooEarly = TEXT("It's too early to sleep."), Woke = TEXT("Day {day}. You slept until morning.");
		bool bOk = false;
	};

	const FPlayerData& PlayerData()
	{
		static FPlayerData D;
		static bool bLoaded = false;
		if (!bLoaded)
		{
			bLoaded = true;
			FString Text;
			TSharedPtr<FJsonObject> Root;
			if (FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("data"), TEXT("player.json")))
				&& FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) && Root.IsValid())
			{
				const TSharedPtr<FJsonObject>* Bed = nullptr;
				if (Root->TryGetObjectField(TEXT("bed"), Bed))
				{
					D.Bed = FVector2D((*Bed)->GetNumberField(TEXT("x")), (*Bed)->GetNumberField(TEXT("y")));
					D.BedRadius = static_cast<float>((*Bed)->GetNumberField(TEXT("radius")));
				}
				D.SleepFrom = static_cast<float>(Root->GetNumberField(TEXT("sleep_from_hour")));
				D.SleepUntil = static_cast<float>(Root->GetNumberField(TEXT("sleep_until_hour")));
				D.WakeHour = static_cast<float>(Root->GetNumberField(TEXT("wake_hour")));
				D.Fade = static_cast<float>(Root->GetNumberField(TEXT("fade_seconds")));
				Root->TryGetStringField(TEXT("too_early"), D.TooEarly);
				Root->TryGetStringField(TEXT("woke"), D.Woke);
				D.bOk = true;
			}
			else
			{
				UE_LOG(LogTemp, Error, TEXT("data/player.json is missing or unreadable: the player cannot sleep"));
			}
		}
		return D;
	}
}

bool AVillageCharacter::TrySleep()
{
	const FPlayerData& D = PlayerData();
	if (!D.bOk || FVector2D::Distance(D.Bed, FVector2D(GetActorLocation().X, GetActorLocation().Y)) > D.BedRadius)
	{
		return false;
	}
	if (bSleeping)
	{
		return true;
	}
	UVillageClockSubsystem* Clock = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageClockSubsystem>() : nullptr;
	if (!Clock)
	{
		return true;
	}
	const float Hour = Clock->GetHour();
	if (!(Hour >= D.SleepFrom || Hour < D.SleepUntil))
	{
		ShowBubble(D.TooEarly, 2.5f);
		UE_LOG(LogTemp, Log, TEXT("[sleep] too early (%05.2f h)"), Hour);
		return true;
	}
	bSleeping = true;
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (PC)
	{
		PC->SetIgnoreMoveInput(true);
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StartCameraFade(0.0f, 1.0f, D.Fade, FLinearColor::Black, false, true);
		}
	}
	UE_LOG(LogTemp, Log, TEXT("[sleep] the player goes to bed on day %d at %05.2f h"), Clock->GetDay(), Hour);
	GetWorldTimerManager().SetTimer(SleepTimer, FTimerDelegate::CreateUObject(this, &AVillageCharacter::FinishNight), D.Fade + 0.2f, false);
	return true;
}

void AVillageCharacter::FinishNight()
{
	const FPlayerData& D = PlayerData();
	UVillageClockSubsystem* Clock = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageClockSubsystem>() : nullptr;
	if (Clock)
	{
		const int32 Day = Clock->GetDay();
		const float Hour = Clock->GetHour();
		const bool bEvening = Hour >= D.SleepFrom;
		// what the villagers would have done in the skipped hours still happens: the life rules run through them when the clock
		// jumps, and their meetings move news (UVillageLifeSubsystem, spec Z2, G8)
		Clock->SetTime(bEvening ? Day + 1 : Day, D.WakeHour);
		for (TActorIterator<AVillageCharacter> It(GetWorld()); It; ++It)
		{
			if (UVillageScheduleComponent* S = It->FindComponentByClass<UVillageScheduleComponent>())
			{
				if (!It->IsPlayerControlled())
				{
					S->SnapToSchedule(D.WakeHour);
				}
			}
		}
		UE_LOG(LogTemp, Log, TEXT("[sleep] woke on day %d at %05.2f h"), Clock->GetDay(), Clock->GetHour());
		ShowBubble(D.Woke.Replace(TEXT("{day}"), *FString::FromInt(Clock->GetDay())), 3.0f);
	}
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		PC->SetIgnoreMoveInput(false);
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StartCameraFade(1.0f, 0.0f, D.Fade, FLinearColor::Black, false, false);
		}
	}
	bSleeping = false;
}

void AVillageCharacter::StartConversation(AVillageCharacter* Npc)
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	UVillageDialogueSubsystem* Dialogue = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
	if (!PC || !Npc || !Dialogue || (DialogueWidget && DialogueWidget->IsOpen()))
	{
		return;
	}

	TalkingTo = Npc;
	Npc->bInConversation = true;
	++ConversationSerial;
	PlayerTurns = 0;
	bNpcEnding = false;
	// the village clock keeps running while we talk (spec R2); the memory notes when this conversation began (spec M7)
	if (UVillageMemorySubsystem* Mem = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
	{
		Mem->BeginConversation(Npc->EntityID);
	}
	if (UVillageLifeSubsystem* Life = GetWorld() ? GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
	{
		Life->ConversationStarted(Npc->EntityID);
	}
	if (auto* Commissions = GetWorld()->GetSubsystem<UVillageCommissionSubsystem>())
	{
		Commissions->PlayerMeets(Npc->EntityID);
	}
	Npc->FaceToward(GetActorLocation());

	if (!DialogueWidget)
	{
		DialogueWidget = CreateWidget<UVillageDialogueWidget>(PC, UVillageDialogueWidget::StaticClass());
	}

	TWeakObjectPtr<AVillageCharacter> WeakSelf(this);
	TWeakObjectPtr<AVillageCharacter> WeakNpc(Npc);
	TWeakObjectPtr<UVillageDialogueSubsystem> WeakDialogue(Dialogue);

	// What the dialogue box can do: type a line, or press a button (same game rules, no guessing from words)
	const int32 Serial = ConversationSerial;
	auto OnReply = [WeakSelf, WeakNpc, Serial](const FVillageNPCResponse& R)
	{
		AVillageCharacter* Self = WeakSelf.Get();
		if (!Self || Self->ConversationSerial != Serial)
		{
			UE_LOG(LogTemp, Log, TEXT("[dialogue] dropped a late reply from an earlier conversation"));
			return; // spec U5: never show an old reply in a new conversation
		}
		if (AVillageCharacter* Npc2 = WeakNpc.Get())
		{
			Npc2->CurrentEmotion = R.Emotion;
		}
		if (Self->DialogueWidget && Self->DialogueWidget->IsOpen())
		{
			if (R.bEndsConversation) // spec C6, A5: the player said goodbye, or the villager sets off with them
			{
				Self->bNpcEnding = true;
				UE_LOG(LogTemp, Log, TEXT("[dialogue] last reply, then the box closes"));
				TWeakObjectPtr<AVillageCharacter> WeakS(Self);
				Self->DialogueWidget->ShowFarewell(R.Dialogue, [WeakS, Serial]()
				{
					AVillageCharacter* S = WeakS.Get();
					if (S && S->ConversationSerial == Serial)
					{
						S->CloseDialogue();
					}
				}, R.AudioBark);
				return;
			}
			Self->DialogueWidget->ShowLine(R.Dialogue, R.AudioBark);
		}
	};
	auto Memory = [](const UGameInstance* GI) { return GI ? GI->GetSubsystem<UVillageMemorySubsystem>() : nullptr; };

	FVillageDialogueHooks Hooks;
	Hooks.OnSubmit = [WeakSelf, WeakNpc, WeakDialogue, OnReply](const FString& PlayerLine)
	{
		UVillageDialogueSubsystem* D = WeakDialogue.Get();
		AVillageCharacter* N = WeakNpc.Get();
		if (AVillageCharacter* Self = WeakSelf.Get())
		{
			++Self->PlayerTurns;
		}
		if (D && N)
		{
			D->RequestDialogue(N, PlayerLine, OnReply);
		}
	};
	Hooks.PassOnLine = [WeakNpc]()
	{
		const AVillageCharacter* N = WeakNpc.Get();
		const auto* C = N && N->GetWorld() ? N->GetWorld()->GetSubsystem<UVillageCommissionSubsystem>() : nullptr;
		return C ? C->PassOnLine(N->EntityID) : FString();
	};
	Hooks.LineFor = [WeakDialogue, PassOnLine = Hooks.PassOnLine](const FString& Kind, const TArray<TPair<FString, int32>>& Items)
	{
		if (Kind == TEXT("pass_on")) { return PassOnLine(); }
		UVillageDialogueSubsystem* D = WeakDialogue.Get();
		FVillagePlayerAction A;
		A.Kind = Kind;
		A.Items = Items;
		return D ? D->ActionLine(A) : Kind;
	};
	Hooks.OnAction = [WeakSelf, WeakNpc, WeakDialogue, OnReply](const FString& Kind, const TArray<TPair<FString, int32>>& Items)
	{
		UVillageDialogueSubsystem* D = WeakDialogue.Get();
		AVillageCharacter* N = WeakNpc.Get();
		if (AVillageCharacter* Self = WeakSelf.Get())
		{
			++Self->PlayerTurns;
		}
		if (D && N)
		{
			FVillagePlayerAction A;
			A.Kind = Kind;
			A.Items = Items;
			D->RequestAction(N, A, OnReply);
		}
	};
	Hooks.ListItems = [WeakSelf, WeakNpc, Memory](const FString& Mode)
	{
		AVillageCharacter* Self = WeakSelf.Get();
		AVillageCharacter* N = WeakNpc.Get();
		UGameInstance* GI = Self ? Self->GetGameInstance() : nullptr;
		UVillageQuestSubsystem* Q = GI ? GI->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
		const UVillageMemorySubsystem* Mem = Memory(GI);
		if (!Q || !N)
		{
			return TArray<FVillageItemRow>();
		}
		return Q->ListItems(N->EntityID, Mode, Mem ? Mem->GetRelationship(N->EntityID, TEXT("player")).Trust : 0);
	};
	Hooks.PendingKind = [WeakSelf, WeakNpc, WeakDialogue]()
	{
		AVillageCharacter* Self = WeakSelf.Get();
		AVillageCharacter* N = WeakNpc.Get();
		if (const UVillageDialogueSubsystem* D = WeakDialogue.Get(); D && D->IsBridged())
		{
			// a menu quote waits for Accept / Decline (the game's trade); otherwise the bridge says (VillageDialogueBridge.cpp)
			const UVillageQuestSubsystem* Q = Self && Self->GetGameInstance() ? Self->GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
			const FString Trade = Q && N ? Q->PendingKind(N->EntityID) : FString();
			if (Trade == TEXT("buy") || Trade == TEXT("sell"))
			{
				return Trade;
			}
			return N && D->BridgeButtons(N->EntityID).Contains(TEXT("accept")) ? FString(TEXT("bridge")) : FString();
		}
		const UVillageQuestSubsystem* Q = Self && Self->GetGameInstance() ? Self->GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
		const auto* C = N && N->GetWorld() ? N->GetWorld()->GetSubsystem<UVillageCommissionSubsystem>() : nullptr;
		const FString PendingQuest = Q && N ? Q->PendingKind(N->EntityID) : FString();
		return PendingQuest.IsEmpty() && C && C->OfferedBy(N->EntityID) ? FString(TEXT("commission")) : PendingQuest;
	};
	Hooks.OnClosed = [WeakSelf]()
	{
		if (AVillageCharacter* Self = WeakSelf.Get())
		{
			Self->CloseDialogue();
		}
	};
	DialogueWidget->Begin(Npc->DisplayName, MoveTemp(Hooks), Npc->EntityID);

	PC->bShowMouseCursor = true; // the dialogue has buttons
	PC->SetIgnoreMoveInput(true);
	FInputModeUIOnly Mode;
	Mode.SetWidgetToFocus(DialogueWidget->TakeWidget());
	PC->SetInputMode(Mode);
}

// --- in-engine test hook ----------------------------------------------------------------------------------------------
// village.UI open <entity> | state | press <button> | close: drives the real dialogue box (tools/test_in_engine.py, spec U2).
#include "HAL/IConsoleManager.h"

static FAutoConsoleCommandWithWorldAndArgs GInteractCmd(TEXT("village.Interact"), TEXT("village.Interact: press E for the player (talk, sleep or gather)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
	{
		for (TActorIterator<AVillageCharacter> It(World); It; ++It)
		{
			if (It->IsPlayerControlled())
			{
				It->Interact();
				return;
			}
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GUiCmd(TEXT("village.UI"), TEXT("village.UI open <entity> | state | press <button> | close: drive the dialogue box"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() == 0)
		{
			return;
		}
		AVillageCharacter* Player = nullptr;
		AVillageCharacter* Target = nullptr;
		for (TActorIterator<AVillageCharacter> It(World); It; ++It)
		{
			if (It->IsPlayerControlled())
			{
				Player = *It;
			}
			else if (Args.Num() > 1 && Args[0] == TEXT("open") && It->EntityID == Args[1])
			{
				Target = *It;
			}
		}
		if (!Player)
		{
			UE_LOG(LogTemp, Warning, TEXT("[village.UI] no player character"));
			return;
		}
		const APlayerController* PC = Cast<APlayerController>(Player->GetController());
		UVillageDialogueWidget* W = Player->GetDialogueWidget();
		if (Args[0] == TEXT("open"))
		{
			Player->StartConversation(Target);
			W = Player->GetDialogueWidget();
		}
		else if (Args[0] == TEXT("press") && Args.Num() > 1)
		{
			const bool bOk = W && W->DebugPress(Args[1]);
			UE_LOG(LogTemp, Log, TEXT("[village.UI] press %s -> %s"), *Args[1], bOk ? TEXT("clicked") : TEXT("no such visible button"));
		}
		else if (Args[0] == TEXT("close"))
		{
			Player->CloseDialogue();
		}
		else if (Args[0] == TEXT("say") && Args.Num() > 1)
		{
			TArray<FString> Words(Args);
			Words.RemoveAt(0);
			const bool bOk = W && W->DebugSay(FString::Join(Words, TEXT(" ")));
			UE_LOG(LogTemp, Log, TEXT("[village.UI] say -> %s"), bOk ? TEXT("sent") : TEXT("the box is not waiting for input"));
		}
		UE_LOG(LogTemp, Log, TEXT("[village.UI] state %s cursor=%d"), W ? *W->DebugState() : TEXT("no dialogue box"), PC && PC->bShowMouseCursor ? 1 : 0);
	}));
