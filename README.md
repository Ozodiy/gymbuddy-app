# GymBuddy

> Gym-goers forget what they trained and struggle to find training partners, so progress stalls and motivation drops.

GymBuddy lets you log workouts in the cloud, review your history, and find people to train with.

## Demo video and report

- **Demo video (walkthrough of the app, the server-side rule, the tests and CI):** [Watch the video](https://wsbdg-my.sharepoint.com/:v:/g/personal/ozodbek_tursunaliyev_student_wsb_edu_pl/IQCO41AxlZgCRIdf1s5pMS3oAcCqKG-36d6Kmtj485pVi1U?nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&e=RUEqqr)
- **Lab 3 report (PDF):** [docs/report/GymBuddy_Lab3_Report.pdf](docs/report/GymBuddy_Lab3_Report.pdf)
- **Final presentation (PDF, 13 slides):** [docs/presentation.pdf](docs/presentation.pdf)
- **How to run the backend and the app:** see [How to run](#how-to-run)

**Name:** Gym + Buddy. "Buddy" is gym slang for a training partner.
**Where it can be used:** individual gym-goers, friends and training groups, newcomers looking for a partner, university sports clubs, workplace wellness programmes and small gyms. More in [docs/planning/project-overview.md](docs/planning/project-overview.md).

## Team

| Member | Role |
|---|---|
| Aida Ismayilova (57689) | Product Owner + Developer |
| Ozodbek Tursunaliyev (57264) | Tech Lead + Developer |
| Elturan Valizada (58990) | QA / DevOps + Developer |

Everyone writes code; roles say who is accountable for a decision.

## MVP features

| # | Feature | Sprint |
|---|---|---|
| 1 | Register, log in, log out, auto-login (Firebase Auth) | 1 |
| 2 | List my workouts (live, only mine) | 1 (Lab 2) |
| 3 | Add / edit / delete a workout (one form, delete with confirmation) | 1 (Lab 2) |
| 4 | Server-side check of every workout (Cloud Function): Pending → Confirmed / Rejected with a reason | 3 (Lab 3) |
| 4b | Weekly statistics header | 2 (Lab 2) |
| 5 | Find a training partner / join a session | later |

## Screens (5)

Login · Register · Workouts (list) · Workout form (create and edit) · Partners (later, not built yet). Mockups: [docs/design/mockups](docs/design/mockups/00_overview.png).

## Tech stack

| Layer | Choice |
|---|---|
| App framework | Kotlin + Jetpack Compose (Material 3), Navigation Compose |
| Backend | Firebase (free Spark plan): cloud project + local Emulator Suite (Auth, Firestore, Functions) |
| Server-side logic | Cloud Functions 2nd gen, TypeScript (`functions/`), run locally in the emulator |
| Database | Cloud Firestore, with live snapshot listeners |
| Auth | Firebase Authentication (email and password) |
| Server-side access control | Firestore Security Rules (`firestore.rules`) |
| Test tools | JUnit + coroutines-test (app), `node:test` (function logic), Firebase Emulator Suite + `@firebase/rules-unit-testing` (rules tests), GitHub Actions (CI) |
| Build | Gradle (version catalog), Android Studio |

## Data model (Cloud Firestore)

Two collections: the main `workouts` collection that users create, edit and delete, and the read-only reference collection `workoutTypes`. The "Set by" column says who writes each field: **user** (typed or picked in the form), **app** (code, from the session) or **server** (Firestore server clock).

**`workouts`**

| Field | Type | Set by |
|---|---|---|
| id | string (document id) | server |
| ownerId | string | app (uid of the signed-in user, never typed) |
| typeId | string (id in `workoutTypes`) | user (picks from the list) |
| typeName | string (copied for the list) | app |
| title | string, 1-60 characters | user |
| startAt | timestamp | user |
| endAt | timestamp, after `startAt` | user |
| notes | string, up to 200 characters | user |
| status | string: `pending`, `confirmed`, `rejected`, `cancelled` | app sets `pending` only; the Cloud Function sets `confirmed` / `rejected` |
| rejectReason | string, optional | server (Cloud Function), only when `rejected` |
| createdAt | timestamp | server (`serverTimestamp()`) |
| updatedAt | timestamp | server (`serverTimestamp()`) |

**`workoutTypes`** (reference data, read-only for users, at least 3 records)

| Field | Type | Set by |
|---|---|---|
| id | string (document id, for example `strength`) | team, in the console |
| name | string | team, in the console |
| sortOrder | number | team, in the console |

`ownerId` links a workout to its owner; the rules in `firestore.rules` make sure only the owner can read, change or delete it. The `users` and `sessions` collections from Lab 1 are not used yet (the partner finder comes later).

## Definition of Done

A story is done when it is merged to `main` through a reviewed PR, works on the device of a second team member, does not crash on invalid input and its issue is closed.

## Architecture

```mermaid
flowchart LR
  A[Android app<br/>Kotlin + Compose] -->|Auth SDK| B[Firebase Authentication]
  A -->|Firestore SDK| C[(Cloud Firestore)]
  D[Cloud Functions<br/>Lab 3] --> C
```

Layers in the app:

- `data`: `AuthRepository` / `WorkoutRepository` (interfaces) and their Firebase implementations. The only code that talks to the backend.
- `domain`: pure Kotlin with no UI, Android or backend imports: `AuthValidator`, `WorkoutValidator`, `WorkoutFilters`, `WorkoutStats`.
- `ui`: one state holder (ViewModel) per screen plus the screens and navigation. They get the repository through the constructor, so a fake can be passed in tests (Lab 3). `AppContainer` is the only place that creates the real repositories.

## Project structure

```
gymbuddy-app/
├── app/                      Android app (Kotlin + Compose)
│   └── src/
│       ├── main/java/com/ozodbek/gymbuddy/
│       │   ├── data/         repositories (+ model/ for Workout, WorkoutType)
│       │   ├── domain/       validators, filters, statistics (pure)
│       │   └── ui/           auth/, workouts/, navigation/
│       └── test/             unit tests (JUnit)
├── docs/
│   ├── planning/             problem statement, MVP, architecture, data model
│   ├── design/               UI mockups (+ generator script)
│   ├── sprint/               Sprint 1 user stories / issues
│   ├── presentation/         Lab 1 slides
│   └── TOOLS.md              tools used
├── firestore.rules           server-side access rules
├── rules-tests/              Security Rules tests (Firebase emulator)
├── gradle/                   version catalog (libs.versions.toml)
└── .github/                  pull request template
```

## Tools

| Phase | Tools |
|---|---|
| Planning & setup | Markdown, Mermaid, GitHub Issues and Projects, Git, GitHub, GitHub CLI |
| Design | Python + Pillow mockups |
| Development | Android Studio, Kotlin, Jetpack Compose, Navigation Compose, ViewModel and StateFlow, Coroutines, Gradle |
| Cloud backend | Firebase Authentication, Cloud Firestore, Security Rules, Cloud Functions (Lab 3) |
| Testing | JUnit, Android emulator, Firebase Emulator Suite (rules tests) |

Details: [docs/TOOLS.md](docs/TOOLS.md). Planning documents: [docs/planning](docs/planning).

## Server-side business rule (Lab 3)

Every new or edited workout is `pending` until the Cloud Function `checkWorkoutRules` ([functions/src/index.ts](functions/src/index.ts), pure logic in [decide.ts](functions/src/decide.ts)) decides, a few seconds later, and the live list shows the result without a refresh.

| Rule (needs the user's other workouts) | Result |
|---|---|
| Same title (ignoring case and spaces) already exists on a workout starting less than 24 h before or after | `rejected`: *You already have a workout called "…" within 24 hours of this one.* |
| 5 workouts already start on the same UTC day | `rejected`: *Daily limit reached: at most 5 workouts per day.* |
| otherwise | `confirmed` |

- **Boundaries:** exactly 24 h apart is allowed; the 5th workout of a day is confirmed, the 6th is rejected.
- **No loop:** the function returns unless `status == "pending"`, so its own update does not trigger another decision.
- **Deterministic:** the decision runs in a transaction. When two pending workouts conflict, the earlier `createdAt` wins (document id as tie-breaker); a confirmed workout always wins.
- **Logged:** one `workout decision` log line per decision, with the record id (Emulator UI → Logs).
- **The client cannot decide:** `firestore.rules` accept only `pending` on create, allow `pending`/`cancelled` or "keep the status" on update, and force `pending` when `title` or `startAt` changes. The app never sends `confirmed` or `rejected`.

## How to run

You need: Node.js 22 or 24, JDK 25 for the Firebase emulators (current firebase-tools refuses older Java; the Android build itself runs on Android Studio's JDK 21), `npm i -g firebase-tools`, Android Studio with an emulator image. **No paid plan and no cloud account are needed**: the whole backend runs in the Firebase Emulator Suite. Run everything from the repository root.

**1. Install and build the server code (once)**

```
npm --prefix functions install
npm --prefix functions run build
```

**2. Start the backend (terminal 1)** with the seed data from `emulator-data/` (4 workout types and 2 test users):

```
firebase emulators:start --project gymbuddy-ozodiy --import=./emulator-data
```

Emulator UI: http://127.0.0.1:4000 (Firestore data, Auth users, Functions logs).
Seed accounts: `tester1@gymbuddy-test.com` and `tester2@gymbuddy-test.com`, password `Test1234!`.
After editing `functions/src`, run `npm --prefix functions run build` again (or keep `npm --prefix functions run build:watch` running); the emulator reloads the function by itself.

**3. Run the app (debug build = local backend)**

Open the project in Android Studio and run the `debug` variant on an emulator (the emulator reaches the PC at `10.0.2.2`), or:

```
./gradlew installDebug
```

- Physical phone on the same Wi-Fi: `./gradlew installDebug -PemulatorHost=<PC LAN IP>` (allow ports 9099 and 8080 in the firewall).
- Debug build against the **cloud** project instead: `./gradlew installDebug -PuseCloud=true`.
- **Release builds always use the cloud project** (`USE_EMULATORS=false` in `app/build.gradle.kts`). Cloud Functions need the paid Blaze plan, so in the cloud project the function is not deployed and new workouts stay `pending`; the server-side rule is demonstrated on the emulators.

**4. Try it:** log in as tester1, add "Push day" (it shows *Pending*, then *Confirmed*), add "push day" again (it becomes *Rejected* with the reason), log in as tester2 and add the same title (confirmed: the rule is per user).

**5. Run the tests**

```
./gradlew testDebugUnitTest                                   # app unit tests (JUnit, no device or backend)
npm --prefix functions test                                   # business-rule unit tests
firebase emulators:exec --only firestore --project gymbuddy-rules-test "npm --prefix rules-tests test"   # security rules, scenarios 1-11
npm --prefix functions run e2e                                # Cloud Function against the running emulators (step 2 running)
```

(Install the rules-test dependencies once with `npm --prefix rules-tests install`.)

To recreate the seed data: start the emulators without `--import`, run `npm --prefix functions run seed`, then `firebase emulators:export ./emulator-data --project gymbuddy-ozodiy --force`.

### Cloud project and setting up your own

The cloud project **`gymbuddy-ozodiy`** (Spark plan, Firestore in `eur3`) is used by release builds: the app is registered, `app/google-services.json` is in the repository, Email/Password sign-in is enabled, `workoutTypes` has four records, and the rules and indexes from the repository are published with `firebase deploy --only firestore` (redeploy after changing `firestore.rules`). To use your own project: create it in the Firebase console, register the Android package `com.ozodbek.gymbuddy`, replace `app/google-services.json`, enable Email/Password, create Firestore in an EU region, change `.firebaserc`, and run `firebase deploy --only firestore`. Team members need access (Project settings → Users and permissions → Editor).

## Known limitations

- The Cloud Function runs only in the local emulator (deploying functions needs the Blaze plan). Workouts created by a release build stay `pending`.
- Workouts created before Lab 3 have no status and show no status label until they are edited.
- Date and time are typed as text (`yyyy-MM-dd HH:mm`); the daily limit counts UTC days.
- The Partners screen is not built yet.
