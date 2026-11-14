#pragma once

#include "CoreMinimal.h"

/**
 * Consistent saving (spec W1, ROADMAP E53). The village's state lives in several files (inventories, chores, memories).
 * A subsystem never writes its file directly: it stages the new content, and everything staged during a frame is
 * written together at the end of it (UVillageClockSubsystem::Tick calls Flush). Every file is first written next to
 * its target as ".tmp", and only when all of them are written are they moved into place. So a trade or a finished
 * chore, which touches several files in one frame, is saved as one set, a crash never leaves half a file, and ten
 * changes in one frame cost one write per file instead of ten.
 */
namespace VillageSave
{
	/** Remember the latest content for a file; written at the next Flush. */
	VILLAGESIMHD2D_API void Stage(const FString& Path, const FString& Text);

	/** Write everything staged as one set (temp files, then rename). Returns the number of files written. */
	VILLAGESIMHD2D_API int32 Flush();
}
