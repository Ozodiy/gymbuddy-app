import { logger } from "firebase-functions";
import { onDocumentWritten } from "firebase-functions/v2/firestore";
import { initializeApp } from "firebase-admin/app";
import { FieldValue, getFirestore, QueryDocumentSnapshot, Timestamp } from "firebase-admin/firestore";
import { DAY_MS, Decision, decide, WorkoutRecord } from "./decide";

initializeApp();
const db = getFirestore();

function toRecord(doc: { id: string; data(): FirebaseFirestore.DocumentData | undefined }): WorkoutRecord {
  const d = doc.data() ?? {};
  return {
    id: doc.id,
    title: String(d.title ?? ""),
    startMs: (d.startAt as Timestamp | undefined)?.toMillis() ?? 0,
    createdMs: (d.createdAt as Timestamp | undefined)?.toMillis() ?? 0,
    status: String(d.status ?? ""),
  };
}

/**
 * Runs on every write to /workouts/{id}. Only "pending" workouts are processed, and the function
 * moves them to "confirmed" or "rejected", so its own update never triggers another decision (no loop).
 */
export const checkWorkoutRules = onDocumentWritten("workouts/{id}", async (event) => {
  const after = event.data?.after;
  if (!after?.exists) return; // deleted
  if (after.get("status") !== "pending") return; // ignore own updates and finished records

  const id = event.params.id;
  const ownerId = String(after.get("ownerId"));

  const decision: Decision | null = await db.runTransaction(async (tx) => {
    // Re-read inside the transaction: the user may have edited the record in the meantime.
    const current = await tx.get(after.ref);
    if (!current.exists || current.get("status") !== "pending") return null;
    const self = toRecord(current);

    const window = await tx.get(
      db
        .collection("workouts")
        .where("ownerId", "==", ownerId)
        .where("startAt", ">", Timestamp.fromMillis(self.startMs - DAY_MS))
        .where("startAt", "<", Timestamp.fromMillis(self.startMs + DAY_MS)),
    );
    const others = window.docs.filter((d: QueryDocumentSnapshot) => d.id !== id).map(toRecord);
    const result = decide(self, others);

    tx.update(after.ref, {
      status: result.status,
      rejectReason: result.reason ?? FieldValue.delete(),
      updatedAt: FieldValue.serverTimestamp(),
    });
    return result;
  });

  if (decision === null) {
    logger.info("workout skipped (no longer pending)", { id });
  } else {
    logger.info("workout decision", { id, status: decision.status, reason: decision.reason ?? null });
  }
});
