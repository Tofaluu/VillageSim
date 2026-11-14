#pragma once

#include "CoreMinimal.h"

/**
 * Consistent saving (spec W1, ROADMAP E53). The village's state lives in several files (inventories, chores, memories).
 * A subsystem never writes its file directly: it stages the new content, and everything staged during a frame is
 * written together at the end of it (UVillageClockSubsystem::Tick calls Flush). Every file is first written next to
 * its target as ".tmp", and only when all of them are written are they moved into place. So a trade or a finished
 * chore, which touches several files in one frame, is saved as one set, a crash never leaves half a file, and ten
 * changes in one frame cost one write per file instead of ten.
 *
 * The moves are a transaction (spec W1, W2): before the first move, a journal (Saved/Village/commit.journal) naming every
 * file of the set is put in place in one rename; it is deleted only after every move succeeded. Recover(), which every
 * loader calls before reading, finishes the moves of an interrupted set (journal present) or throws away the temp files of
 * a set that never reached the journal. Either way the files on disk are the whole old set or the whole new set.
 */
namespace VillageSave
{
	/** Remember the latest content for a file; written at the next Flush. */
	VILLAGESIMHD2D_API void Stage(const FString& Path, const FString& Text);

	/** Write everything staged as one set (temp files, journal, renames). Returns the number of files written. */
	VILLAGESIMHD2D_API int32 Flush();

	/** Before reading any save file: complete or discard a set a crash interrupted (spec W2). Cheap when there is nothing to do. */
	VILLAGESIMHD2D_API void Recover();

	/** Test hook (village.SaveCrash): stage two files and stop after moving only the first, as a crash would. */
	VILLAGESIMHD2D_API void DebugInterruptedFlush(const FString& PathA, const FString& TextA, const FString& PathB, const FString& TextB);
}
