package com.ozodbek.gymbuddy.fakes

import com.ozodbek.gymbuddy.data.AppException
import com.ozodbek.gymbuddy.data.WorkoutRepository
import com.ozodbek.gymbuddy.data.model.Workout
import com.ozodbek.gymbuddy.data.model.WorkoutInput
import com.ozodbek.gymbuddy.data.model.WorkoutType
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.flow

/** In-memory implementation of the data layer. It counts calls so tests can check that nothing was written. */
class FakeWorkoutRepository : WorkoutRepository {
    val workouts = MutableStateFlow<List<Workout>>(emptyList())
    var types: List<WorkoutType> = listOf(WorkoutType("strength", "Strength", 1), WorkoutType("cardio", "Cardio", 2))

    val added = mutableListOf<WorkoutInput>()
    val updated = mutableListOf<Pair<String, WorkoutInput>>()
    val deleted = mutableListOf<String>()

    /** When set, every write and read returns this failure. */
    var failure: AppException? = null

    /** Lets a test make observeMyWorkouts() fail. */
    var observeFailure: AppException? = null

    override fun observeMyWorkouts(): Flow<List<Workout>> {
        val error = observeFailure
        return if (error != null) flow { throw error } else workouts
    }

    override suspend fun getWorkout(id: String): Result<Workout> {
        failure?.let { return Result.failure(it) }
        val found = workouts.value.firstOrNull { it.id == id }
        return if (found != null) Result.success(found) else Result.failure(AppException("This workout no longer exists"))
    }

    override suspend fun getWorkoutTypes(): Result<List<WorkoutType>> =
        failure?.let { Result.failure(it) } ?: Result.success(types)

    override suspend fun addWorkout(input: WorkoutInput): Result<String> {
        failure?.let { return Result.failure(it) }
        added += input
        return Result.success("new-${added.size}")
    }

    override suspend fun updateWorkout(id: String, input: WorkoutInput): Result<Unit> {
        failure?.let { return Result.failure(it) }
        updated += id to input
        return Result.success(Unit)
    }

    override suspend fun deleteWorkout(id: String): Result<Unit> {
        failure?.let { return Result.failure(it) }
        deleted += id
        return Result.success(Unit)
    }
}
