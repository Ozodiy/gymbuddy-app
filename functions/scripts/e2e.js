// End-to-end check of the Cloud Function against the running emulators.
// Usage (emulators running, seeded):  npm --prefix functions run e2e
process.env.FIRESTORE_EMULATOR_HOST ??= "127.0.0.1:8080";

const assert = require("node:assert/strict");
const { initializeApp } = require("firebase-admin/app");
const { FieldValue, Timestamp, getFirestore } = require("firebase-admin/firestore");

initializeApp({ projectId: process.env.GCLOUD_PROJECT || "gymbuddy-ozodiy" });
const db = getFirestore();
const col = db.collection("workouts");
const HOUR = 3600_000;
const BASE = Date.UTC(2031, 0, 6, 8, 0); // far in the future: never collides with real data
let dayOffset = 0;
const freshDay = () => BASE + 7 * 24 * HOUR * ++dayOffset;
const RUN = Date.now().toString(36); // every run uses new owner ids, so old data cannot interfere
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Writes a pending workout the way the app does (the Admin SDK skips the rules, which are tested separately).
async function createPending(owner, title, startMs) {
  const ownerId = `${owner}-${RUN}`;
  const ref = await col.add({
    ownerId, title, typeId: "strength", typeName: "Strength",
    startAt: Timestamp.fromMillis(startMs), endAt: Timestamp.fromMillis(startMs + HOUR),
    notes: "", status: "pending", createdAt: FieldValue.serverTimestamp(), updatedAt: FieldValue.serverTimestamp(),
  });
  return ref;
}

async function settled(ref, timeoutMs = 15000) {
  const until = Date.now() + timeoutMs;
  while (Date.now() < until) {
    const s = await ref.get();
    if (s.get("status") !== "pending") return s.data();
    await sleep(250);
  }
  throw new Error(`still pending after ${timeoutMs} ms: ${ref.path} (is the Functions emulator running and built?)`);
}

const results = [];
async function check(name, fn) {
  try { await fn(); results.push(`PASS  ${name}`); } catch (e) { results.push(`FAIL  ${name}: ${e.message}`); process.exitCode = 1; }
}

(async () => {
  await check("a workout that passes the rule is confirmed", async () => {
    const d = await settled(await createPending("e2e-a", "Push day", freshDay()));
    assert.equal(d.status, "confirmed");
    assert.equal(d.rejectReason, undefined);
  });

  await check("a duplicate title within 24 h is rejected with a reason; another user is not affected", async () => {
    const t = freshDay();
    assert.equal((await settled(await createPending("e2e-b", "Run", t))).status, "confirmed");
    const dup = await settled(await createPending("e2e-b", "run", t + 3 * HOUR));
    assert.equal(dup.status, "rejected");
    assert.match(dup.rejectReason, /already have a workout called/);
    assert.equal((await settled(await createPending("e2e-c", "Run", t + 3 * HOUR))).status, "confirmed"); // second account
  });

  await check("boundary: the same title exactly 24 h later is confirmed", async () => {
    const t = freshDay();
    await settled(await createPending("e2e-d", "Long run", t));
    assert.equal((await settled(await createPending("e2e-d", "Long run", t + 24 * HOUR))).status, "confirmed");
  });

  await check("boundary: the 5th workout of a day is confirmed, the 6th is rejected", async () => {
    const t = freshDay();
    for (let i = 1; i <= 5; i++) {
      assert.equal((await settled(await createPending("e2e-e", `Session ${i}`, t + i * 10 * 60_000))).status, "confirmed", `#${i}`);
    }
    const sixth = await settled(await createPending("e2e-e", "Session 6", t + 70 * 60_000));
    assert.equal(sixth.status, "rejected");
    assert.match(sixth.rejectReason, /Daily limit reached/);
  });

  await check("two simultaneous duplicates: exactly one is confirmed (the earlier created one)", async () => {
    const t = freshDay();
    const [r1, r2] = await Promise.all([createPending("e2e-f", "Same", t), createPending("e2e-f", "Same", t)]);
    const [d1, d2] = await Promise.all([settled(r1), settled(r2)]);
    assert.deepEqual([d1.status, d2.status].sort(), ["confirmed", "rejected"]);
    const [s1, s2] = [await r1.get(), await r2.get()];
    const earlier = s1.get("createdAt").toMillis() < s2.get("createdAt").toMillis() || (s1.get("createdAt").isEqual(s2.get("createdAt")) && r1.id < r2.id) ? s1 : s2;
    assert.equal(earlier.get("status"), "confirmed");
  });

  await check("editing a rejected workout back to pending starts the check again", async () => {
    const t = freshDay();
    await settled(await createPending("e2e-g", "Swim", t));
    const dupRef = await createPending("e2e-g", "Swim", t + HOUR);
    assert.equal((await settled(dupRef)).status, "rejected");
    await dupRef.update({ title: "Swim 2", status: "pending", updatedAt: FieldValue.serverTimestamp() });
    await sleep(300);
    const d = await settled(dupRef);
    assert.equal(d.status, "confirmed");
    assert.equal(d.rejectReason, undefined);
  });

  await check("no loop: a decided workout is not updated again", async () => {
    const ref = await createPending("e2e-h", "Stable", freshDay());
    const first = await settled(ref);
    await sleep(2500);
    const later = (await ref.get()).data();
    assert.ok(first.updatedAt.isEqual(later.updatedAt), "updatedAt changed after the decision");
  });

  console.log(results.join("\n"));
  process.exit(process.exitCode ?? 0);
})();
