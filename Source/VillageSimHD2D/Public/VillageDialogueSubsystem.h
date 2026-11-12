#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VillageLLMBackend.h"
#include "VillageDialogueSubsystem.generated.h"

class AVillageCharacter;
class FJsonObject;

struct FVillageGameAction
{
	FString Type;
	TSharedPtr<FJsonObject> Parameters;
};

/** A parsed schemas/npc_action_schema.json reply. */
struct FVillageNPCResponse
{
	bool bOk = false;
	FString Dialogue;
	FString Emotion = TEXT("neutral");
	FString AudioBark;
	TArray<FVillageGameAction> Actions;
	FString Error;
};

/**
 * Owns the LLM backend and each NPC's working memory (last few exchanges). Backend choice:
 *   VILLAGE_LLM_BACKEND = ollama (default) | gemini
 *   VILLAGE_LLM_MODEL   = model name (default llama3.2:3b for ollama, gemini-2.5-flash for gemini)
 *   VILLAGE_OLLAMA_URL  = default http://127.0.0.1:11434
 *   GEMINI_API_KEY      = only for the gemini backend
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageDialogueSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	/** Asks the NPC to answer PlayerLine. OnDone runs on the game thread, always (bOk=false carries a fallback line). */
	void RequestDialogue(const AVillageCharacter* Npc, const FString& PlayerLine, TFunction<void(const FVillageNPCResponse&)> OnDone);

	/** Forgets the working memory of one NPC. */
	void ClearHistory(const FString& EntityID) { History.Remove(EntityID); }

	static FVillageNPCResponse ParseResponse(const FString& Json);

private:
	/** Executes the model's game_actions against game state. Unimplemented ones are logged. */
	void ApplyActions(const AVillageCharacter* Npc, const FString& NpcId, const FVillageNPCResponse& R);
	/** Background second pass after a reply: judges the player's treatment and extracts a fact to remember. */
	void Reflect(const FString& NpcId, const FString& NpcName, const FString& PlayerLine, const FString& Reply);
	FString BuildSystemPrompt(const AVillageCharacter* Npc) const;

	TUniquePtr<IVillageLLMBackend> Backend;
	FString SchemaJson;
	TMap<FString, TArray<FVillageChatMessage>> History;

	static constexpr int32 MaxHistoryMessages = 12; // 6 exchanges
};
