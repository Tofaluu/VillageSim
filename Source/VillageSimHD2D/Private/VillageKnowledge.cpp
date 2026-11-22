// Spec K1: what the village knows about where things are, from the game's own data, told to a villager before it answers
// 'where is X' (the where_is capability, handled by the "knowledge" system). Mirrors tools/village_knowledge.py.
#include "VillageCapabilities.h"

#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "VillageData.h"
#include "VillageInventorySubsystem.h"
#include "VillageLife.h"
#include "VillageLifeSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageKnowledge, Log, All);

namespace VillageKnowledge
{
	const TCHAR* KFile = TEXT("prompts/knowledge.json");

	FString K(const TCHAR* Key) { return VillageData::Str(VillageData::Json(KFile), Key, KFile); }

	/** 8-way direction of the vector (Dx north, Dy east). */
	FString Direction(double Dx, double Dy)
	{
		TArray<FString> Dirs;
		VillageData::Json(KFile)->TryGetStringArrayField(TEXT("directions"), Dirs);
		double A = FMath::RadiansToDegrees(FMath::Atan2(Dy, Dx));
		A = FMath::Fmod(A + 360.0, 360.0);
		const int32 I = static_cast<int32>(FMath::FloorToDouble((A + 22.5) / 45.0)) % 8;
		return Dirs.IsValidIndex(I) ? Dirs[I] : FString();
	}

	/** The named place nearest (X, Y), in file order on ties, and its distance. */
	FString NearestNamed(double X, double Y, double& OutD)
	{
		FString Best;
		OutD = -1.0;
		const TSharedPtr<FJsonObject> Places = VillageData::Obj(VillageData::Json(TEXT("data/life.json")), TEXT("places"), TEXT("data/life.json"));
		for (const auto& P : Places->Values)
		{
			const TSharedPtr<FJsonObject> O = P.Value->AsObject();
			const TArray<TSharedPtr<FJsonValue>>* Names = nullptr;
			if (!O->TryGetArrayField(TEXT("names"), Names) || Names->Num() == 0)
			{
				continue;
			}
			const double D = FMath::Sqrt(FMath::Square(O->GetNumberField(TEXT("x")) - X) + FMath::Square(O->GetNumberField(TEXT("y")) - Y));
			if (OutD < 0.0 || D < OutD)
			{
				Best = FString(P.Key);
				OutD = D;
			}
		}
		return Best;
	}

	TArray<FString> Sources(const FString& Item, const FString& Npc, const UVillageInventorySubsystem* Inv, const TMap<FString, FString>& Names)
	{
		TArray<FString> Out;
		const TSharedPtr<FJsonObject> G = VillageData::Json(TEXT("data/gather.json"));
		const TArray<TSharedPtr<FJsonValue>>* Spots = nullptr;
		const double AtCm = VillageData::Num(VillageData::Json(KFile), TEXT("at_cm"), KFile);
		if (G.IsValid() && G->TryGetArrayField(TEXT("spots"), Spots))
		{
			for (const TSharedPtr<FJsonValue>& V : *Spots)
			{
				const TSharedPtr<FJsonObject> S = V->AsObject();
				if (S->GetStringField(TEXT("item")) != Item)
				{
					continue;
				}
				const double SX = S->GetNumberField(TEXT("x")), SY = S->GetNumberField(TEXT("y"));
				double D = 0.0;
				const FString Place = NearestNamed(SX, SY, D);
				const FString Shown = FVillageLife::PlaceDisplay(Place);
				if (D <= AtCm)
				{
					Out.Add(K(TEXT("source_gather")).Replace(TEXT("{label}"), *S->GetStringField(TEXT("label"))).Replace(TEXT("{place}"), *Shown));
				}
				else
				{
					double PX = 0.0, PY = 0.0;
					FVillageLife::PlacePos(Place, PX, PY);
					Out.Add(K(TEXT("source_gather_dir")).Replace(TEXT("{label}"), *S->GetStringField(TEXT("label"))).Replace(TEXT("{place}"), *Shown)
						.Replace(TEXT("{direction}"), *Direction(SX - PX, SY - PY)));
				}
			}
		}
		const TSharedPtr<FJsonObject> Trade = VillageData::Obj(VillageData::Json(TEXT("data/tasks.json")), TEXT("trade"), TEXT("data/tasks.json"));
		for (const auto& T : Trade->Values)
		{
			TArray<FString> Sells;
			T.Value->AsObject()->TryGetStringArrayField(TEXT("sells"), Sells);
			if (!Sells.Contains(Item))
			{
				continue;
			}
			const FString Who = FString(T.Key);
			const int32 Stock = Inv ? Inv->Count(Who, Item) : 0;
			const TCHAR* Key = Who == Npc ? (Stock > 0 ? TEXT("source_sells_self") : TEXT("source_sells_self_out"))
				: (Stock > 0 ? TEXT("source_sells") : TEXT("source_sells_out"));
			const FString* Name = Names.Find(Who);
			Out.Add(K(Key).Replace(TEXT("{name}"), Name ? **Name : *Who).Replace(TEXT("{stock}"), *FString::FromInt(Stock)));
		}
		return Out;
	}

	FString ItemShown(const FString& Item)
	{
		const TSharedPtr<FJsonObject> Items = VillageData::Obj(VillageData::Json(TEXT("data/items.json")), TEXT("items"), TEXT("data/items.json"));
		const TSharedPtr<FJsonObject>* I = nullptr;
		return Items.IsValid() && Items->TryGetObjectField(Item, I) ? (*I)->GetStringField(TEXT("name")) : Item;
	}

	FString WhereItemNote(const FString& Item, const FString& Npc, const UVillageInventorySubsystem* Inv, const TMap<FString, FString>& Names)
	{
		const TArray<FString> Src = Sources(Item, Npc, Inv, Names);
		if (Src.Num() == 0)
		{
			return K(TEXT("where_item_none")).Replace(TEXT("{item}"), *ItemShown(Item));
		}
		return K(TEXT("where_item")).Replace(TEXT("{item}"), *ItemShown(Item)).Replace(TEXT("{sources}"), *FString::Join(Src, TEXT("; ")));
	}

	FString WherePlaceNote(const FString& Place, const double Pos[2])
	{
		double PX = 0.0, PY = 0.0;
		FVillageLife::PlacePos(Place, PX, PY);
		const double D = FMath::Sqrt(FMath::Square(PX - Pos[0]) + FMath::Square(PY - Pos[1]));
		const FString Shown = FVillageLife::PlaceDisplay(Place);
		const TArray<TSharedPtr<FJsonValue>>* Dist = nullptr;
		VillageData::Json(KFile)->TryGetArrayField(TEXT("distance"), Dist);
		if (Dist && Dist->Num() > 0 && D <= (*Dist)[0]->AsArray()[0]->AsNumber())
		{
			return K(TEXT("where_place_here")).Replace(TEXT("{place}"), *Shown);
		}
		FString Words;
		for (int32 i = 0; Dist && i < Dist->Num(); ++i)
		{
			const TArray<TSharedPtr<FJsonValue>>& E = (*Dist)[i]->AsArray();
			if (D <= E[0]->AsNumber())
			{
				Words = E[1]->AsString();
				break;
			}
		}
		return K(TEXT("where_place")).Replace(TEXT("{place}"), *Shown).Replace(TEXT("{direction}"), *Direction(PX - Pos[0], PY - Pos[1]))
			.Replace(TEXT("{distance}"), *Words);
	}

	FString WhereUnknownNote(const FString& Said)
	{
		return K(TEXT("where_unknown")).Replace(TEXT("{said}"), Said.IsEmpty() ? TEXT("that") : *Said);
	}

	/** The note for a resolved where_is request (items first, then a place, else unknown). */
	FString Note(const VillageCapabilities::FResolved& R, const FString& Npc, const UVillageInventorySubsystem* Inv, const TMap<FString, FString>& Names,
		const double Pos[2])
	{
		if (R.Items.Num() > 0)
		{
			return WhereItemNote(R.Items[0].Key, Npc, Inv, Names);
		}
		if (!R.Place.IsEmpty())
		{
			return WherePlaceNote(R.Place, Pos);
		}
		return WhereUnknownNote(R.Said);
	}

	TMap<FString, FString> NamesOf(UWorld* World)
	{
		TMap<FString, FString> Names;
		for (const VillageCapabilities::FPerson& P : VillageCapabilities::People(World, FString()))
		{
			Names.Add(P.Id, P.Name);
		}
		return Names;
	}
}

// the knowledge system's capabilities (where_is), registered by definition and handler alone (spec A6, K1)
static struct FRegisterKnowledgeHandler
{
	FRegisterKnowledgeHandler()
	{
		VillageCapabilities::RegisterHandler(TEXT("knowledge"), [](const VillageCapabilities::FHandlerArgs& A)
		{
			VillageCapabilities::FHandlerResult R;
			const UVillageLifeSubsystem* Life = A.World ? A.World->GetSubsystem<UVillageLifeSubsystem>() : nullptr;
			const FVillageLife::FVillager* V = Life ? Life->Find(A.NpcId) : nullptr;
			const double Pos[2] = {V ? V->Pos[0] : 0.0, V ? V->Pos[1] : 0.0};
			const UVillageInventorySubsystem* Inv = A.World && A.World->GetGameInstance() ? A.World->GetGameInstance()->GetSubsystem<UVillageInventorySubsystem>() : nullptr;
			R.Note = VillageKnowledge::Note(A.Asked, A.NpcId, Inv, VillageKnowledge::NamesOf(A.World), Pos);
			UE_LOG(LogVillageKnowledge, Log, TEXT("[knowledge] %s asked where: %s"), *A.NpcId, *R.Note.TrimStartAndEnd());
			return R;
		});
	}
} GRegisterKnowledgeHandler;

// spec K1 parity: village.Where_ <npc>|item|place|said|x|y  -> "[village.Knowledge] <args> => note"
static FAutoConsoleCommandWithWorldAndArgs GKnowledgeCmd(TEXT("village.Knowledge"), TEXT("village.Knowledge npc|item|place|said|x|y: the knowledge note (tests, spec K1)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		TArray<FString> P;
		FString::Join(Args, TEXT(" ")).ParseIntoArray(P, TEXT("|"), false);
		if (P.Num() < 6)
		{
			return;
		}
		VillageCapabilities::FResolved R;
		if (!P[1].IsEmpty())
		{
			R.Items.Add({P[1], 1});
		}
		R.Place = P[2];
		R.Said = P[3];
		const double Pos[2] = {FCString::Atod(*P[4]), FCString::Atod(*P[5])};
		const UVillageInventorySubsystem* Inv = nullptr;
		for (TObjectIterator<UVillageInventorySubsystem> It; It; ++It)
		{
			Inv = *It;
		}
		TMap<FString, FString> Names;
		for (const FString& Id : FVillageLife::AllVillagers(true))
		{
			Names.Add(Id, FVillageLife::VillagerName(Id));
		}
		UE_LOG(LogVillageKnowledge, Log, TEXT("[village.Knowledge] %s => %s"), *FString::Join(Args, TEXT(" ")),
			*VillageKnowledge::Note(R, P[0], Inv, Names, Pos).Replace(TEXT("\n"), TEXT(" ")));
	}));
