package com.ozodbek.gymbuddy

import com.ozodbek.gymbuddy.data.AppException
import com.ozodbek.gymbuddy.data.model.Workout
import com.ozodbek.gymbuddy.domain.WorkoutStatus
import com.ozodbek.gymbuddy.fakes.FakeWorkoutRepository
import com.ozodbek.gymbuddy.fakes.MainDispatcherRule
import com.ozodbek.gymbuddy.ui.workouts.WorkoutListViewModel
import java.util.Date
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test

class WorkoutListViewModelTest {
    @get:Rule val mainDispatcherRule = MainDispatcherRule()

    private val repo = FakeWorkoutRepository()

    private fun workout(id: String, title: String, startMs: Long, status: String = WorkoutStatus.PENDING) =
        Workout(id = id, title = title, typeName = "Strength", startAt = Date(startMs), endAt = Date(startMs + 3_600_000), status = status)

    @Test fun whenTheLiveQueryEmits_showsTheWorkoutsNewestFirst_withoutLoadingIndicator() {
        repo.workouts.value = listOf(workout("a", "Old", 1_000), workout("b", "New", 2_000))

        val vm = WorkoutListViewModel(repo)

        assertFalse(vm.uiState.value.isLoading)
        assertEquals(listOf("New", "Old"), vm.uiState.value.workouts.map { it.title })
    }

    @Test fun whenTheServerDecides_theListUpdatesWithoutARefresh() {
        repo.workouts.value = listOf(workout("a", "Run", 1_000, WorkoutStatus.PENDING))
        val vm = WorkoutListViewModel(repo)
        assertEquals(WorkoutStatus.PENDING, vm.uiState.value.workouts.single().status)

        // the Cloud Function rejects the workout; the snapshot listener delivers the new state
        repo.workouts.value = listOf(workout("a", "Run", 1_000, WorkoutStatus.REJECTED).copy(rejectReason = "Daily limit reached"))

        val shown = vm.uiState.value.workouts.single()
        assertEquals(WorkoutStatus.REJECTED, shown.status)
        assertEquals("Daily limit reached", shown.rejectReason)
    }

    @Test fun whenTheLiveQueryFails_showsAReadableError_notACrash() {
        repo.observeFailure = AppException("You do not have access to this data")

        val vm = WorkoutListViewModel(repo)

        assertEquals("You do not have access to this data", vm.uiState.value.error)
        assertFalse(vm.uiState.value.isLoading)
    }

    @Test fun delete_callsTheDataLayerOnce_andShowsAMessageWithTheTitle() {
        val vm = WorkoutListViewModel(repo)

        vm.delete(workout("a", "Run", 1_000))

        assertEquals(listOf("a"), repo.deleted)
        assertEquals("Deleted “Run”", vm.uiState.value.message)
    }

    @Test fun search_filtersTheVisibleWorkouts_butKeepsAllOfThem() {
        repo.workouts.value = listOf(workout("a", "Push day", 1_000), workout("b", "Morning run", 2_000))
        val vm = WorkoutListViewModel(repo)

        vm.onQueryChange("RUN")

        assertEquals(listOf("Morning run"), vm.uiState.value.visible.map { it.title })
        assertTrue(vm.uiState.value.workouts.size == 2)
    }
}
