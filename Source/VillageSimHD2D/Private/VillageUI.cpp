#include "VillageUI.h"

#include "Components/Image.h"
#include "Engine/FontFace.h"
#include "Fonts/CompositeFont.h"
#include "Engine/Texture2D.h"
#include "Styling/CoreStyle.h"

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
