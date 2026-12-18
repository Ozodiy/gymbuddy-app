package com.ozodbek.gymbuddy

import com.ozodbek.gymbuddy.domain.WorkoutStatus
import com.ozodbek.gymbuddy.domain.WorkoutValidator
import org.junit.Assert.assertEquals
import org.junit.Test

class WorkoutStatusTest {
    private val start = WorkoutValidator.parseDateTime("2026-11-17 18:00")!!
    private val laterStart = WorkoutValidator.parseDateTime("2026-11-17 18:01")!!

    @Test fun newWorkout_startsAsPending() {
        assertEquals(WorkoutStatus.PENDING, WorkoutStatus.statusForSave(null, "", null, "Run", start))
    }

    @Test fun unchangedRuleFields_keepTheCurrentStatus() {
        assertEquals(WorkoutStatus.CONFIRMED, WorkoutStatus.statusForSave(WorkoutStatus.CONFIRMED, "Run", start, "Run", start))
        assertEquals(WorkoutStatus.REJECTED, WorkoutStatus.statusForSave(WorkoutStatus.REJECTED, "Run", start, "Run", start))
    }

    @Test fun titleChange_goesBackToPending_butSurroundingSpacesDoNot() {
        assertEquals(WorkoutStatus.PENDING, WorkoutStatus.statusForSave(WorkoutStatus.CONFIRMED, "Run", start, "Run 2", start))
        assertEquals(WorkoutStatus.CONFIRMED, WorkoutStatus.statusForSave(WorkoutStatus.CONFIRMED, "Run", start, "  Run ", start))
    }

    @Test fun startChangeByOneMinute_goesBackToPending() {
        assertEquals(WorkoutStatus.PENDING, WorkoutStatus.statusForSave(WorkoutStatus.CONFIRMED, "Run", start, "Run", laterStart))
    }

    @Test fun oldRecordWithoutStatus_becomesPending() {
        assertEquals(WorkoutStatus.PENDING, WorkoutStatus.statusForSave("", "Run", start, "Run", start))
    }

    @Test fun labels_areReadableAndEmptyForUnknownStatus() {
        assertEquals("Pending", WorkoutStatus.label(WorkoutStatus.PENDING))
        assertEquals("Confirmed", WorkoutStatus.label(WorkoutStatus.CONFIRMED))
        assertEquals("Rejected", WorkoutStatus.label(WorkoutStatus.REJECTED))
        assertEquals("", WorkoutStatus.label(""))
    }
}
