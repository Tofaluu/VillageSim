#pragma once

#include "CoreMinimal.h"
#include "Dom/JsonObject.h"

/**
 * One registry for the project's data and prompt files (spec X1, ROADMAP E51). Every file under <Project>/data and
 * <Project>/prompts is read through here: parsed once, kept, and read again when the file changes on disk (checked at most
 * once a second), so an edit takes effect without restarting the editor. Code that builds its own structures from a file
 * compares Version() to know when to rebuild them.
 *
 * Checked reads: Num/Str/Obj/Arr take the file name too, and report a missing key in the log once (file and key), instead
 * of silently reading 0 or "".
 *
 *   console: village.DataProbe <file> <object> <key>   read a number through the checked path (tests)
 */
namespace VillageData
{
	/** The parsed file (relative to the project, e.g. "data/life.json"); an empty object if missing or broken (logged once per change). */
	VILLAGESIMHD2D_API TSharedPtr<FJsonObject> Json(const FString& RelPath);
	/** A text file (e.g. "prompts/npc_rules.txt"); empty if missing. */
	VILLAGESIMHD2D_API FString Text(const FString& RelPath);
	/** Changes whenever the file is read again; compare it to rebuild structures derived from the file. */
	VILLAGESIMHD2D_API uint32 Version(const FString& RelPath);

	/** Checked reads from an object of the file RelPath: a missing key is reported once and the fallback returned. */
	VILLAGESIMHD2D_API double Num(const TSharedPtr<FJsonObject>& O, const FString& Key, const FString& RelPath, double Fallback = 0.0);
	VILLAGESIMHD2D_API FString Str(const TSharedPtr<FJsonObject>& O, const FString& Key, const FString& RelPath, const FString& Fallback = FString());
	VILLAGESIMHD2D_API TSharedPtr<FJsonObject> Obj(const TSharedPtr<FJsonObject>& O, const FString& Key, const FString& RelPath);
	VILLAGESIMHD2D_API void Missing(const FString& RelPath, const FString& Key);
}
