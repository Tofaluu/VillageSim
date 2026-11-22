#pragma once

#include "CoreMinimal.h"
#include "Fonts/SlateFontInfo.h"
#include "Styling/SlateBrush.h"

class UImage;

namespace VillageUI
{
	const FLinearColor Ink = FLinearColor::FromSRGBColor(FColor::FromHex(TEXT("181425")));
	const FLinearColor Text = FLinearColor::FromSRGBColor(FColor::FromHex(TEXT("FFFFFF")));
	const FLinearColor Gold = FLinearColor::FromSRGBColor(FColor::FromHex(TEXT("EAD4AA")));
	const FLinearColor Muted = FLinearColor::FromSRGBColor(FColor::FromHex(TEXT("C0CBDC")));

	FSlateBrush Frame();
	FSlateFontInfo Font(int32 PixelMultiple);
	bool SetIcon(UImage& Image, const FString& Asset, FVector2D Size = FVector2D(32, 32));
	FString ItemIconAsset(const FString& ItemId);
	FSlateBrush PageArrowBrush();
}
