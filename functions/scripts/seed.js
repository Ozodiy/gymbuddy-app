// Seeds the local emulators: the reference collection and 2 test users.
// Usage (emulators must be running):  npm --prefix functions run seed
process.env.FIRESTORE_EMULATOR_HOST ??= "127.0.0.1:8080";
process.env.FIREBASE_AUTH_EMULATOR_HOST ??= "127.0.0.1:9099";

const { initializeApp } = require("firebase-admin/app");
const { getAuth } = require("firebase-admin/auth");
const { getFirestore } = require("firebase-admin/firestore");

const projectId = process.env.GCLOUD_PROJECT || "gymbuddy-ozodiy";
initializeApp({ projectId });

const TYPES = [
  { id: "strength", name: "Strength", sortOrder: 1 },
  { id: "cardio", name: "Cardio", sortOrder: 2 },
  { id: "mobility", name: "Mobility", sortOrder: 3 },
  { id: "hiit", name: "HIIT", sortOrder: 4 },
];

const USERS = [
  { uid: "test-user-1", email: "tester1@gymbuddy-test.com", password: "Test1234!", displayName: "Tester One" },
  { uid: "test-user-2", email: "tester2@gymbuddy-test.com", password: "Test1234!", displayName: "Tester Two" },
];

async function main() {
  const db = getFirestore();
  for (const { id, ...data } of TYPES) {
    await db.collection("workoutTypes").doc(id).set(data); // sortOrder is a number
  }
  for (const user of USERS) {
    try {
      await getAuth().deleteUser(user.uid);
    } catch (e) {
      if (e.code !== "auth/user-not-found") throw e;
    }
    await getAuth().createUser(user);
  }
  console.log(`Seeded ${TYPES.length} workout types and ${USERS.length} users (${USERS.map((u) => u.email).join(", ")}).`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
