// Pure business logic (no Firebase imports) so it can be unit-tested without an emulator.
//
// Rule: a workout is confirmed unless it breaks one of two rules that need the user's OTHER workouts:
//   1. no duplicate: the same user has no workout with the same title (ignoring case and spaces)
//      that starts less than 24 hours before or after this one;
//   2. daily limit: at most MAX_PER_DAY workouts start on the same UTC day.
// When pending workouts compete, the one created earlier wins (the document id breaks ties),
// so the result does not depend on which function call runs first.

export const MAX_PER_DAY = 5;
export const DAY_MS = 24 * 60 * 60 * 1000;

export type Status = "pending" | "confirmed" | "rejected" | "cancelled";

export interface WorkoutRecord {
  id: string;
  title: string;
  startMs: number;
  createdMs: number;
  status: string;
}

export interface Decision {
  status: "confirmed" | "rejected";
  reason?: string;
}

export const normalizeTitle = (title: string): string => title.trim().toLowerCase();

export const utcDay = (ms: number): number => Math.floor(ms / DAY_MS);

/** True when `a` was created before `b`; the id is the tie-breaker. */
export function createdBefore(a: WorkoutRecord, b: WorkoutRecord): boolean {
  return a.createdMs < b.createdMs || (a.createdMs === b.createdMs && a.id < b.id);
}

/** The reason why `candidate` cannot be added next to the `occupying` workouts, or null. */
export function violation(candidate: WorkoutRecord, occupying: WorkoutRecord[]): string | null {
  const title = normalizeTitle(candidate.title);
  const duplicate = occupying.some(
    (o) => normalizeTitle(o.title) === title && Math.abs(o.startMs - candidate.startMs) < DAY_MS,
  );
  if (duplicate) {
    return `You already have a workout called "${candidate.title.trim()}" within 24 hours of this one.`;
  }
  const sameDay = occupying.filter((o) => utcDay(o.startMs) === utcDay(candidate.startMs)).length;
  if (sameDay >= MAX_PER_DAY) {
    return `Daily limit reached: at most ${MAX_PER_DAY} workouts per day.`;
  }
  return null;
}

/**
 * Decides one pending workout. `others` are the same user's other workouts.
 * Confirmed ones always count. Pending ones count only if they were created earlier AND would
 * themselves have been confirmed, so a rejected pending workout never blocks a later one.
 */
export function decide(self: WorkoutRecord, others: WorkoutRecord[]): Decision {
  const occupying = others.filter((o) => o.status === "confirmed");
  const earlierPending = others
    .filter((o) => o.status === "pending" && createdBefore(o, self))
    .sort((a, b) => (createdBefore(a, b) ? -1 : 1));
  for (const p of earlierPending) {
    if (violation(p, occupying) === null) occupying.push(p);
  }
  const reason = violation(self, occupying);
  return reason === null ? { status: "confirmed" } : { status: "rejected", reason };
}
