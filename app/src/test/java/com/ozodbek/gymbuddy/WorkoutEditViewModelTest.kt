package com.ozodbek.gymbuddy

import com.ozodbek.gymbuddy.data.AppException
import com.ozodbek.gymbuddy.data.model.Workout
import com.ozodbek.gymbuddy.domain.WorkoutStatus
import com.ozodbek.gymbuddy.domain.WorkoutValidator
import com.ozodbek.gymbuddy.fakes.FakeWorkoutRepository
import com.ozodbek.gymbuddy.fakes.MainDispatcherRule
import com.ozodbek.gymbuddy.ui.workouts.WorkoutEditViewModel
import java.util.Date
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test

class WorkoutEditViewModelTest {
    @get:Rule val mainDispatcherRule = MainDispatcherRule()

    private val repo = FakeWorkoutRepository()

    // 2026-11-17 12:00 in the default zone: the clock is injected, so the tests never depend on today's date.
    private val fixedNow = WorkoutValidator.parseDateTime("2026-11-17 12:00")!!

    private fun createViewModel(id: String? = null) = WorkoutEditViewModel(repo, id, now = { fixedNow })

    private fun existing(status: String) = Workout(
        id = "w1", ownerId = "u1", typeId = "strength", typeName = "Strength", title = "Push day",
        startAt = WorkoutValidator.parseDateTime("2026-11-17 18:00"),
        endAt = WorkoutValidator.parseDateTime("2026-11-17 19:00"),
        notes = "Bench", status = status, rejectReason = if (status == WorkoutStatus.REJECTED) "Daily limit reached" else ""
    )

    @Test fun save_withEmptyTitle_showsFieldError_andDoesNotCallTheDataLayer() {
        val vm = createViewModel()

        vm.save()

        assertEquals("Title is required", vm.uiState.value.errors.title)
        assertTrue(repo.added.isEmpty())
        assertTrue(repo.updated.isEmpty())
    }

    @Test fun save_withEndBeforeStart_showsCrossFieldError_andDoesNotCallTheDataLayer() {
        val vm = createViewModel()
        vm.onTitleChange("Push day")
        vm.onStartChange("2026-11-17 12:00")
        vm.onEndChange("2026-11-17 11:00")

        vm.save()

        assertEquals("End must be after start", vm.uiState.value.errors.end)
        assertTrue(repo.added.isEmpty())
    }

    @Test fun save_withValidInput_createsAPendingWorkout_andReportsSuccess() {
        val vm = createViewModel()
        vm.onTitleChange("  Push day  ")

        vm.save()

        assertEquals(1, repo.added.size)
        assertEquals("Push day", repo.added.single().title)
        assertEquals("Strength", repo.added.single().typeName)
        assertEquals(WorkoutStatus.PENDING, repo.added.single().status)
        assertTrue(vm.uiState.value.saved)
        assertFalse(vm.uiState.value.isSaving)
    }

    @Test fun save_whenTheDataLayerFails_showsAReadableError_andDoesNotReportSuccess() {
        val vm = createViewModel()
        vm.onTitleChange("Push day")
        repo.failure = AppException("No connection. Check your internet and try again")

        vm.save()

        assertEquals("No connection. Check your internet and try again", vm.uiState.value.error)
        assertFalse(vm.uiState.value.saved)
        assertFalse(vm.uiState.value.isSaving)
    }

    @Test fun newForm_usesTheInjectedClockForTheDefaultTimes() {
        val vm = createViewModel()

        assertEquals("2026-11-17 12:00", vm.uiState.value.form.start)
        assertEquals("2026-11-17 13:00", vm.uiState.value.form.end)
    }

    @Test fun editingTheTitleOfAConfirmedWorkout_sendsItBackAsPending() {
        repo.workouts.value = listOf(existing(WorkoutStatus.CONFIRMED))
        val vm = createViewModel("w1")
        vm.onTitleChange("Pull day")

        vm.save()

        val (id, input) = repo.updated.single()
        assertEquals("w1", id)
        assertEquals(WorkoutStatus.PENDING, input.status)
    }

    @Test fun editingTheStartOfARejectedWorkout_sendsItBackAsPending() {
        repo.workouts.value = listOf(existing(WorkoutStatus.REJECTED))
        val vm = createViewModel("w1")
        vm.onStartChange("2026-11-18 18:00")
        vm.onEndChange("2026-11-18 19:00")

        vm.save()

        assertEquals(WorkoutStatus.PENDING, repo.updated.single().second.status)
    }

    @Test fun editingOnlyTheNotesOfAConfirmedWorkout_keepsItConfirmed() {
        repo.workouts.value = listOf(existing(WorkoutStatus.CONFIRMED))
        val vm = createViewModel("w1")
        vm.onNotesChange("Bench 4x8, felt strong")

        vm.save()

        assertEquals(WorkoutStatus.CONFIRMED, repo.updated.single().second.status)
    }

    @Test fun editMode_whenTheWorkoutCannotBeLoaded_showsAReadableError() {
        val vm = createViewModel("missing")

        assertEquals("This workout no longer exists", vm.uiState.value.error)
        assertFalse(vm.uiState.value.isLoading)
    }

    @Test fun theAppNeverSendsConfirmedOrRejected() {
        for (status in listOf(WorkoutStatus.PENDING, WorkoutStatus.CONFIRMED, WorkoutStatus.REJECTED)) {
            val sent = WorkoutStatus.statusForSave(status, "Push day", fixedNow, "Push day 2", fixedNow)
            assertEquals(WorkoutStatus.PENDING, sent)
        }
        // a new workout too
        assertEquals(WorkoutStatus.PENDING, WorkoutStatus.statusForSave(null, "", null, "x", Date()))
    }
}
