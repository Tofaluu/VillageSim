#include "VillageCharacter.h"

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
#include "Materials/MaterialInterface.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"

namespace
{
	// 48 px sprite * 4 = 192 uu tall; capsule is sized to match so feet sit on the floor.
	constexpr float SpriteWorldScale = 4.0f;
	constexpr float CapsuleHalfHeight = 96.0f;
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

	// Paper2D sprites live in the XZ plane. Yaw -90 turns them to face a camera looking down +X
	// WITHOUT mirroring the art (yaw +90 faces the camera too but renders every sprite left-right
	// flipped, which made right-facing frames look left-facing in game).
	Sprite = CreateDefaultSubobject<UPaperFlipbookComponent>(TEXT("Sprite"));
	Sprite->SetupAttachment(RootComponent);
	Sprite->SetRelativeRotation(FRotator(0.0f, -90.0f, 0.0f));
	// The sprites' pivot is at their FEET (tools/fix_sprite_pivots.py), 24 px * 4 uu = 96 uu above the capsule bottom,
	// i.e. exactly where the component sits. CharacterMovement also hovers the capsule ~2.15 uu above the floor
	// (MIN/MAX_FLOOR_DIST 1.9..2.4), so drop the sprite by that much to put the feet on the ground, not above it.
	Sprite->SetRelativeLocation(FVector(0.0f, 0.0f, -2.15f));
	Sprite->SetRelativeScale3D(FVector(SpriteWorldScale));
	Sprite->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Sprite->SetGenerateOverlapEvents(false);
	Sprite->SetCastShadow(true);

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
	static const TCHAR* States[] = {TEXT("idle"), TEXT("walk")};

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
			else
			{
				UE_LOG(LogTemp, Warning, TEXT("VillageCharacter: missing flipbook %s"), *Path);
			}
		}
	}
}

void AVillageCharacter::UpdateAnimation(bool bForce)
{
	// Direction from the dominant velocity axis. Camera looks down +X, so screen-right is +Y.
	const FVector Vel = GetVelocity();
	const float Speed = Vel.Size2D();
	const bool bMoving = Speed > WalkSpeedThreshold;

	if (bMoving)
	{
		if (FMath::Abs(Vel.Y) >= FMath::Abs(Vel.X))
		{
			Facing = (Vel.Y > 0.0f) ? TEXT('r') : TEXT('l');
		}
		else
		{
			Facing = (Vel.X > 0.0f) ? TEXT('u') : TEXT('d');
		}
	}

	const FName Tag(*FString::Printf(TEXT("%c-%s"), Facing, bMoving ? TEXT("walk") : TEXT("idle")));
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
	// Show the right sprite in the editor viewport, not only after Play.
	LoadFlipbooks();
	UpdateAnimation(true);
	ApplySpriteMaterial();
}

void AVillageCharacter::BeginPlay()
{
	Super::BeginPlay();
	if (Flipbooks.Num() == 0)
	{
		LoadFlipbooks();
	}
	UpdateAnimation(true);
	ApplySpriteMaterial();
}

void AVillageCharacter::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	UpdateAnimation(false);
}

void AVillageCharacter::EnsureInputAssets()
{
	if (MoveAction && MoveContext)
	{
		return;
	}

	// Same shape as Excalibur's IA_Move (Axis2D) + IMC_RPG, built in code so no assets are needed.
	MoveAction = NewObject<UInputAction>(this, TEXT("IA_Move"));
	MoveAction->ValueType = EInputActionValueType::Axis2D;

	MoveContext = NewObject<UInputMappingContext>(this, TEXT("IMC_Village"));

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
}

void AVillageCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	EnsureInputAssets();
	if (UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		EIC->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AVillageCharacter::Move);
	}
}

void AVillageCharacter::PawnClientRestart()
{
	Super::PawnClientRestart();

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
