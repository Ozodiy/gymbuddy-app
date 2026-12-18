package com.ozodbek.gymbuddy.domain

import java.util.Date

/**
 * The status workflow (pure logic, no UI or backend imports).
 *
 * The app only ever writes [PENDING]. [CONFIRMED] and [REJECTED] are set by the server-side
 * Cloud Function, and the Firestore rules refuse them from the client.
 */
object WorkoutStatus {
    const val PENDING = "pending"
    const val CONFIRMED = "confirmed"
    const val REJECTED = "rejected"
    const val CANCELLED = "cancelled"

    private val known = setOf(PENDING, CONFIRMED, REJECTED, CANCELLED)

    /** The text shown in the list. Old records without a status get no label (empty text). */
    fun label(status: String): String = when (status) {
        PENDING -> "Pending"
        CONFIRMED -> "Confirmed"
        REJECTED -> "Rejected"
        CANCELLED -> "Cancelled"
        else -> ""
    }

    /**
     * The status to send when the form is saved.
     * - A new workout starts as pending.
     * - Changing the title or the start time (the fields the server rule depends on) sends the
     *   workout for a new check, so it becomes pending again.
     * - Any other edit keeps the current status.
     */
    fun statusForSave(
        existingStatus: String?,
        oldTitle: String,
        oldStart: Date?,
        newTitle: String,
        newStart: Date
    ): String {
        if (existingStatus == null || existingStatus !in known) return PENDING
        val ruleFieldsChanged = oldTitle.trim() != newTitle.trim() || oldStart?.time != newStart.time
        return if (ruleFieldsChanged) PENDING else existingStatus
    }
}
