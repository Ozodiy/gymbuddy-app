import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { DAY_MS, decide, MAX_PER_DAY, WorkoutRecord } from "../src/decide";

const T0 = Date.UTC(2026, 10, 17, 10, 0); // 2026-11-17 10:00 UTC

const w = (id: string, over: Partial<WorkoutRecord> = {}): WorkoutRecord => ({
  id,
  title: `Workout ${id}`,
  startMs: T0,
  createdMs: 1000,
  status: "confirmed",
  ...over,
});

describe("decide", () => {
  it("confirms a workout when the user has no other workouts", () => {
    assert.deepEqual(decide(w("a", { status: "pending" }), []), { status: "confirmed" });
  });

  it("rejects a duplicate title within 24 hours, ignoring case and spaces", () => {
    const other = w("o", { title: "Push Day", startMs: T0 + 3 * 3600_000 });
    const result = decide(w("a", { title: "  push day ", status: "pending" }), [other]);
    assert.equal(result.status, "rejected");
    assert.match(result.reason!, /already have a workout called "push day"/);
  });

  it("confirms the same title exactly 24 hours apart (boundary)", () => {
    const other = w("o", { title: "Push day", startMs: T0 - DAY_MS });
    assert.equal(decide(w("a", { title: "Push day", status: "pending" }), [other]).status, "confirmed");
  });

  it("rejects the same title 24 hours minus one minute apart (boundary)", () => {
    const other = w("o", { title: "Push day", startMs: T0 - DAY_MS + 60_000 });
    assert.equal(decide(w("a", { title: "Push day", status: "pending" }), [other]).status, "rejected");
  });

  it("confirms different titles on the same day", () => {
    const other = w("o", { title: "Leg day" });
    assert.equal(decide(w("a", { status: "pending" }), [other]).status, "confirmed");
  });

  it("confirms the last allowed workout of the day (boundary N)", () => {
    const others = Array.from({ length: MAX_PER_DAY - 1 }, (_, i) => w(`o${i}`));
    assert.equal(decide(w("a", { status: "pending" }), others).status, "confirmed");
  });

  it("rejects the workout after the daily limit with a readable reason", () => {
    const others = Array.from({ length: MAX_PER_DAY }, (_, i) => w(`o${i}`));
    const result = decide(w("a", { status: "pending" }), others);
    assert.equal(result.status, "rejected");
    assert.match(result.reason!, /Daily limit reached: at most 5 workouts per day/);
  });

  it("does not count workouts of other days", () => {
    const others = Array.from({ length: MAX_PER_DAY }, (_, i) => w(`o${i}`, { startMs: T0 + DAY_MS }));
    assert.equal(decide(w("a", { status: "pending" }), others).status, "confirmed");
  });

  it("does not count rejected or cancelled workouts", () => {
    const others = [
      w("r", { title: "Push day", status: "rejected" }),
      w("c", { title: "Push day", status: "cancelled" }),
    ];
    assert.equal(decide(w("a", { title: "Push day", status: "pending" }), others).status, "confirmed");
  });

  it("two pending duplicates: the earlier created one wins, the later one is rejected", () => {
    const early = w("b", { title: "Run", status: "pending", createdMs: 1000 });
    const late = w("a", { title: "Run", status: "pending", createdMs: 2000 });
    assert.equal(decide(early, [late]).status, "confirmed");
    assert.equal(decide(late, [early]).status, "rejected");
  });

  it("two pending duplicates created at the same time: the smaller id wins", () => {
    const a = w("a", { title: "Run", status: "pending", createdMs: 1000 });
    const b = w("b", { title: "Run", status: "pending", createdMs: 1000 });
    assert.equal(decide(a, [b]).status, "confirmed");
    assert.equal(decide(b, [a]).status, "rejected");
  });

  it("a rejected earlier pending workout does not block a later one", () => {
    const first = w("1", { title: "Run", status: "confirmed", createdMs: 500 });
    const second = w("2", { title: "Run", status: "pending", createdMs: 1000 }); // will be rejected
    const third = w("3", { title: "Run", status: "pending", createdMs: 2000, startMs: T0 + 25 * 3600_000 });
    // third is 25h after first/second, so it is only blocked if second wrongly counted as occupying
    assert.equal(decide(third, [first, second]).status, "confirmed");
  });

  it("a confirmed workout always wins over a pending one, even if the pending one is older", () => {
    const confirmed = w("c", { title: "Run", status: "confirmed", createdMs: 5000 });
    const pending = w("p", { title: "Run", status: "pending", createdMs: 1000 });
    assert.equal(decide(pending, [confirmed]).status, "rejected");
  });
});
