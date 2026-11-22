#include "VillageUI.h"

#include "Components/Image.h"
#include "Engine/FontFace.h"
#include "Fonts/CompositeFont.h"
#include "Engine/Texture2D.h"
#include "PixelFormat.h"
#include "Styling/CoreStyle.h"
#include "TextureResource.h"
#include "UObject/StrongObjectPtr.h"

namespace
{
	UTexture2D* VillageUITexture(const FString& Asset)
	{
		const FString Path = FString::Printf(TEXT("/Game/Art/UI/%s.%s"), *Asset, *Asset);
		return LoadObject<UTexture2D>(nullptr, *Path, nullptr, LOAD_NoWarn);
	}
}

FSlateBrush VillageUI::Frame()
{
	FSlateBrush Brush;
	UTexture2D* Texture = VillageUITexture(TEXT("Frame"));
	Brush.DrawAs = Texture ? ESlateBrushDrawType::Box : ESlateBrushDrawType::RoundedBox;
	Brush.SetResourceObject(Texture);
	Brush.TintColor = Texture ? FLinearColor::White : Ink;
	Brush.SetImageSize(FVector2D(32, 32)); // The 16-pixel source is displayed at 2x.
	Brush.Margin = FMargin(10.0f / 32.0f);
	return Brush;
}

FSlateFontInfo VillageUI::Font(int32 PixelMultiple)
{
	// Slate converts points to pixels at 96 DPI, so 6 points is one 8-pixel em.
	const int32 Points = 6 * PixelMultiple;
	static const TSharedPtr<FStandaloneCompositeFont> Typeface = []
	{
		const UFontFace* Face = LoadObject<UFontFace>(nullptr, TEXT("/Game/Art/UI/PixelOperator8.PixelOperator8"), nullptr, LOAD_NoWarn);
		if (!Face)
		{
			return TSharedPtr<FStandaloneCompositeFont>();
		}
		TSharedPtr<FStandaloneCompositeFont> Font = MakeShared<FStandaloneCompositeFont>();
		FTypefaceEntry& Entry = Font->DefaultTypeface.Fonts.Emplace_GetRef(TEXT("Regular"));
		Entry.Font = FFontData(Face);
		return Font;
	}();
	if (Typeface)
	{
		return FSlateFontInfo(Typeface, static_cast<float>(Points));
	}
	return FCoreStyle::GetDefaultFontStyle(TEXT("Regular"), Points);
}

bool VillageUI::SetIcon(UImage& Image, const FString& Asset, FVector2D Size)
{
	UTexture2D* Texture = VillageUITexture(Asset);
	if (!Texture)
	{
		Image.SetVisibility(ESlateVisibility::Collapsed);
		return false;
	}

	FSlateBrush Brush;
	Brush.SetResourceObject(Texture);
	Brush.SetImageSize(Size);
	Brush.DrawAs = ESlateBrushDrawType::Image;
	Image.SetBrush(Brush);
	Image.SetVisibility(ESlateVisibility::HitTestInvisible);
	return true;
}

FString VillageUI::ItemIconAsset(const FString& ItemId)
{
	TArray<FString> Words;
	ItemId.ParseIntoArray(Words, TEXT("_"));
	for (FString& Word : Words)
	{
		if (!Word.IsEmpty())
		{
			Word[0] = FChar::ToUpper(Word[0]);
		}
	}
	return FString::Join(Words, TEXT(""));
}

FSlateBrush VillageUI::PageArrowBrush()
{
	static TStrongObjectPtr<UTexture2D> ArrowTex;
	if (!ArrowTex.IsValid())
	{
		// 9x6 nearest-filtered Endesga 32 downward triangle, displayed at 2x (18x12) so it matches the pixel-art frame.
		constexpr int32 W = 9, H = 6;
		static const char* Pattern[H] = {
			"#########",
			"#GGGGGGG#",
			".#GGGGG#.",
			"..#GGG#..",
			"...#G#...",
			"....#...."
		};
		UTexture2D* Tex = UTexture2D::CreateTransient(W, H, PF_B8G8R8A8);
		if (Tex && Tex->GetPlatformData() && Tex->GetPlatformData()->Mips.Num() > 0)
		{
			Tex->Filter = TF_Nearest;
			Tex->SRGB = true;
			Tex->CompressionSettings = TC_EditorIcon;
			Tex->MipGenSettings = TMGS_NoMipmaps;
			Tex->AddressX = TA_Clamp;
			Tex->AddressY = TA_Clamp;
			const FColor GoldPx = FColor::FromHex(TEXT("EAD4AA"));
			const FColor InkPx = FColor::FromHex(TEXT("181425"));
			FTexture2DMipMap& Mip = Tex->GetPlatformData()->Mips[0];
			if (void* Data = Mip.BulkData.Lock(LOCK_READ_WRITE))
			{
				FColor* Pixels = static_cast<FColor*>(Data);
				for (int32 Y = 0; Y < H; ++Y)
				{
					for (int32 X = 0; X < W; ++X)
					{
						const char C = Pattern[Y][X];
						Pixels[Y * W + X] = (C == 'G') ? GoldPx : (C == '#') ? InkPx : FColor(0, 0, 0, 0);
					}
				}
				Mip.BulkData.Unlock();
				Tex->UpdateResource();
			}
			ArrowTex.Reset(Tex);
		}
	}
	FSlateBrush Brush;
	Brush.SetResourceObject(ArrowTex.Get());
	Brush.SetImageSize(FVector2D(18.0f, 12.0f));
	Brush.DrawAs = ESlateBrushDrawType::Image;
	return Brush;
}
