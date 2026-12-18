"""Build the Lab 3 report PDF -> docs/report/GymBuddy_Lab3_Report.pdf  (python docs/report/build_lab3_report.py)"""
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "..", "screenshots", "lab3")
OUT = os.path.join(HERE, "GymBuddy_Lab3_Report.pdf")
PINK = colors.HexColor("#C8105F")
LIGHT = colors.HexColor("#F8E6EE")

ss = getSampleStyleSheet()
body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=10, leading=14, spaceAfter=6)
small = ParagraphStyle("small", parent=body, fontSize=8.5, leading=11)
cell = ParagraphStyle("cell", parent=body, fontSize=8.5, leading=11, spaceAfter=0)
cellb = ParagraphStyle("cellb", parent=cell, textColor=colors.white, fontName="Helvetica-Bold")
h1 = ParagraphStyle("h1", parent=body, fontName="Helvetica-Bold", fontSize=15, textColor=PINK, spaceBefore=12, spaceAfter=6)
h2 = ParagraphStyle("h2", parent=body, fontName="Helvetica-Bold", fontSize=11.5, textColor=PINK, spaceBefore=8, spaceAfter=4)
cap = ParagraphStyle("cap", parent=small, textColor=colors.HexColor("#555555"), fontName="Helvetica-Oblique")
mono = ParagraphStyle("mono", parent=small, fontName="Courier", fontSize=7.5, leading=10, backColor=colors.HexColor("#F3F3F3"), borderPadding=4)


def P(t, s=body): return Paragraph(t, s)


def table(rows, widths, header=True):
    data = [[Paragraph(str(c), cellb if (header and i == 0) else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1 if header else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#777777")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), PINK))
        st += [("BACKGROUND", (0, i), (-1, i), LIGHT) for i in range(2, len(rows), 2)]
    t.setStyle(TableStyle(st))
    return t


def shot(name, caption, w=4.1):
    path = os.path.join(SHOTS, name)
    from PIL import Image as PI
    iw, ih = PI.open(path).size
    return [Image(path, width=w * cm, height=w * cm * ih / iw), Spacer(1, 3), Paragraph(caption, cap)]


def footer(c, d):
    c.saveState(); c.setFont("Helvetica", 8); c.setFillColor(colors.grey)
    c.drawString(2 * cm, 1.2 * cm, "GymBuddy - Lab 3 - Team Project: Mobile Application in the Cloud")
    c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {d.page}"); c.restoreState()


s = []
s += [Spacer(1, 3 * cm), P("<font color='#C8105F' size=30><b>Akademia WSB</b></font>", body), P("WSB University", body), Spacer(1, 2 * cm),
      P("<font color='#C8105F' size=26><b>Lab 3</b></font>", body),
      P("<font size=13 color='#555555'>Server-Side Logic, Testing and Usability</font>", body), Spacer(1, 1 * cm),
      P("<b>Team Project - Mobile Application in the Cloud</b><br/>Project: GymBuddy", body), Spacer(1, 1 * cm),
      table([["Subject", "Team Project - Mobile Application in the Cloud"], ["Professor", "Mateusz Kawulok"],
             ["Team members", "Aida Ismayilova (57689)<br/>Ozodbek Tursunaliyev (57264)<br/>Elturan Valizada (58990)"],
             ["Repository", "https://github.com/Ozodiy/gymbuddy-app"],
             ["Submission issue", "https://github.com/Ozodiy/gymbuddy-app/issues/57"], ["Date", "18 December 2026"]],
            [4, 12], header=False), PageBreak()]

s += [P("1. Summary", h1),
      P("In Lab 3 GymBuddy got a server-side business rule. Every new or edited workout starts as <b>Pending</b>; a Cloud Function (TypeScript, 2nd gen) "
        "looks at the user's other workouts and sets it to <b>Confirmed</b> or <b>Rejected</b> with a readable reason. The app shows the result live, without a manual refresh. "
        "Firestore Security Rules stop the client from ever setting Confirmed or Rejected. The backend runs completely locally (Firebase Emulator Suite) with seed data, "
        "so nobody needs a paid plan. CI runs on every pull request."),
      P("<b>Stack:</b> Kotlin + Jetpack Compose (Material 3) + Firebase (Authentication, Cloud Firestore, Cloud Functions, Emulator Suite), JUnit, node:test, GitHub Actions."),
      P("<b>Status:</b> R2-R7 are done and verified. R8 (cross-team usability test) and the 'every member authored a reviewed PR' part of R9 are <b>not done</b> yet "
        "(section 9). The pull requests are open and not merged yet."), P("2. Requirements overview", h1),
      table([["Req.", "What", "Evidence", "Status"],
             ["R1", "Sprint planning", "Issues #41-#49 (label sprint-3), project board", "Done (Sprint 3 column to add on the board)"],
             ["R2", "Reproducible backend", "firebase.json, emulator-data/, seed script, README 'How to run' (PR #37, #38)", "Done"],
             ["R3", "Status workflow in the app", "Pending/Confirmed/Rejected + reason, live list (PR #38)", "Done"],
             ["R4", "Server-side logic", "Cloud Function checkWorkoutRules (PR #37)", "Done"],
             ["R5", "Access rules", "firestore.rules, scenarios 1-11, 42 tests (PR #37)", "Done"],
             ["R6", "Unit tests", "51 app tests + 13 function tests (PR #38)", "Done"],
             ["R7", "Continuous integration", "ci.yml, red run PR #40 then fix, ruleset protect-main", "Done"],
             ["R8", "Cross-team usability test", "needs the paired team (issues #47, #52)", "Open"],
             ["R9", "Team process, demo, plan", "Retro #49, final-project issues #51-#56; reviews by teammates missing", "Partly"]],
            [1.2, 3.6, 8.2, 3.4]), PageBreak()]

s += [P("3. R4 - Server-side business rule", h1),
      P("<b>Chosen rule</b> (table 'Posts, notes, listings'): a workout is <b>rejected</b> when the same user already has a workout with the same title "
        "(ignoring case and spaces) that starts less than 24 hours before or after it, or when 5 workouts already start on the same UTC day. Otherwise it is <b>confirmed</b>."),
      table([["Requirement", "How it is met"],
             ["Runs on the server", "Cloud Function checkWorkoutRules, onDocumentWritten('workouts/{id}'); pure logic in functions/src/decide.ts"],
             ["Sets status, reason and updated timestamp", "confirmed, or rejected + rejectReason; updatedAt = server timestamp"],
             ["No infinite loop", "returns unless status == 'pending'; its own update is ignored"],
             ["Deterministic for simultaneous requests", "decision inside a transaction; the earlier createdAt wins, the document id breaks ties; a confirmed workout always wins; a rejected pending workout does not block a later one"],
             ["Boundary cases", "exactly 24 h apart is confirmed; the 5th workout of a day is confirmed, the 6th is rejected"],
             ["Every decision is logged", "one 'workout decision' log line per decision, with the record id"]], [4.6, 11.8]),
      Spacer(1, 6), P("Log lines from the demo run in section 7 (Emulator log, one entry per decision, no repetitions):", body),
      P("{\"id\":\"AYeT21Jw...\",\"status\":\"confirmed\",\"reason\":null,\"message\":\"workout decision\"}<br/>"
        "{\"id\":\"ghEyMcso...\",\"status\":\"rejected\",\"reason\":\"You already have a workout called \\\"push day\\\" within 24 hours of this one.\"}<br/>"
        "{\"id\":\"ghEyMcso...\",\"status\":\"confirmed\",\"reason\":null}   <- after the title was edited (pending again)<br/>"
        "{\"id\":\"cEZYEnnf...\",\"status\":\"confirmed\",\"reason\":null}   <- second account, same title", mono),
      P("4. R3 and R5 - status workflow and access rules", h1),
      P("The app creates workouts as <b>pending</b>. When the title or the start time (the fields the rule depends on) is edited, it sets <b>pending</b> again; "
        "other edits keep the current status. The app never sends confirmed or rejected. The Security Rules enforce this on the server:"),
      table([["Rule in firestore.rules", "Effect"],
             ["create", "status must be 'pending' and there must be no rejectReason"],
             ["update", "status may stay the same or become 'pending' / 'cancelled'; never confirmed/rejected"],
             ["key fields", "if title or startAt changes, status must be 'pending'"],
             ["rejectReason", "the client can neither write nor remove it"],
             ["status values", "restricted to pending, confirmed, rejected, cancelled"]], [4.6, 11.8]),
      Spacer(1, 6),
      table([["#", "Scenario", "Expected", "Result"],
             ["1-8", "Lab 2 scenarios (own read, other user, signed out, foreign owner id, end before start, change owner id, reference write/read)", "as in Lab 2", "Pass"],
             ["9", "Create a record with status confirmed", "Denied", "Pass"],
             ["10", "Update own record from pending to confirmed", "Denied", "Pass"],
             ["11", "Change a key field of a confirmed record and keep it confirmed", "Denied", "Pass"]], [1.2, 9.6, 3, 2.6]),
      P("Run on the Firestore emulator with @firebase/rules-unit-testing: <b>42 of 42 tests pass</b> (scenarios 1-11 plus 31 extra checks). "
        "They run on every pull request in CI.", body), PageBreak()]

s += [P("5. R2 - Reproducible backend", h1),
      P("Everything runs from the repository with no paid plan. Exact commands are in the README, section 'How to run':"),
      P("npm --prefix functions install &amp;&amp; npm --prefix functions run build<br/>"
        "firebase emulators:start --project gymbuddy-ozodiy --import=./emulator-data<br/>"
        "./gradlew installDebug      (debug build = emulators; -PuseCloud=true for the cloud)", mono),
      table([["Item", "Where"],
             ["Backend config as code", "firebase.json, firestore.rules, firestore.indexes.json, functions/ (source + tests)"],
             ["Seed data", "emulator-data/ (4 workout types, 2 users: tester1@gymbuddy-test.com and tester2@gymbuddy-test.com, password Test1234!); recreate with npm --prefix functions run seed"],
             ["Debug vs. release", "BuildConfig.USE_EMULATORS in app/build.gradle.kts: debug = local emulators (10.0.2.2), release = cloud; set before any Firebase call in GymBuddyApp"],
             ["Cleartext traffic", "app/src/debug/AndroidManifest.xml (debug only)"]], [4.6, 11.8]),
      P("Verification: the emulators were started from the committed seed data and the app was run on a Pixel 6 (Android 14) emulator; login with the seed users, list, create, "
        "edit and delete work (section 7). The Cloud Function itself runs only in the emulator, because deploying functions needs the paid Blaze plan.", body),
      P("6. R6 and R7 - unit tests and CI", h1),
      table([["Suite", "Count", "Content"],
             ["App (JUnit, no device or backend)", "51", "validators and boundaries, search/statistics/status logic, 15 state-holder tests with FakeWorkoutRepository (counts calls) and an injected clock"],
             ["Function logic (node:test)", "13", "duplicate rule, 24 h boundary, 5/6 per day, earlier-created wins, id tie-breaker, rejected does not block"],
             ["Security rules (emulator)", "42", "scenarios 1-11 plus extra checks"],
             ["Function end-to-end (emulator)", "7", "confirmed, rejected + reason, second account, boundaries, two simultaneous duplicates, edit back to pending, no loop"]], [5.2, 1.4, 9.8]),
      Spacer(1, 6),
      P("<b>CI</b> (.github/workflows/ci.yml) runs on every pull request and push to main with three jobs: <i>App unit tests</i> (report uploaded on failure), "
        "<i>Server code (functions) build and tests</i>, and <i>Security rules scenarios 1-11</i> (bonus B4). The ruleset <i>protect-main</i> requires these checks and one approving review."),
      P("<b>Proof of a red run:</b> PR #40 breaks WorkoutStatusTest on purpose - the check <i>App unit tests</i> failed "
        "(https://github.com/Ozodiy/gymbuddy-app/actions/runs/50316892892); the next commit fixes it and all checks are green again. "
        "One CI run also failed once because Gradle could not download dependencies; re-running the job fixed it."), PageBreak()]

s += [P("7. The app in action (R3, R4)", h1), P("Screenshots from the Android emulator (Pixel 6, Android 14) running against the local Firebase emulators with the committed seed data."),
      Table([[shot("01_login.png", "Login with a seed user (tester1)"), shot("03_form.png", "New workout: 'Push day'"), shot("05_confirmed.png", "R4: the passing workout is Confirmed")]],
            colWidths=[5.6 * cm] * 3),
      Spacer(1, 8),
      Table([[shot("06_rejected.png", "R4: a duplicate ('push day') is Rejected with a readable reason"),
              shot("08_after_edit.png", "R3: after editing the title it is checked again and Confirmed"),
              shot("10_user2_confirmed.png", "Second account: the same title is Confirmed (rule is per user)")]], colWidths=[5.6 * cm] * 3),
      Spacer(1, 6),
      P("Note: the Pending state lasts about one second on the emulator, so it is not visible in a still screenshot; the form shows the saving indicator while the "
        "workout is written, and the list updates by itself to Confirmed / Rejected. The weekly statistics header no longer counts rejected or cancelled workouts "
        "(first rejected screenshot: '1 this week').", small),
      PageBreak(), P("8. Pull requests", h1),
      table([["PR", "Title", "Covers"],
             ["#37", "Server-side rule, status rules, emulator seed, CI", "R2, R4, R5, R7, B4"],
             ["#38", "Status workflow, emulator switch, how to run, unit tests", "R2, R3, R6"],
             ["#40", "CI proof: failing test turns CI red, then the fix", "R7 (proof only, not for merging)"],
             ["#50", "GymBuddy launcher icon (leftover BookNest icon)", "polish"]], [1.4, 10, 5]),
      P("All PRs are open (not merged). Merge order: #37, #38, #50; close #40.", small), PageBreak()]

s += [P("9. Open points (honest status)", h1),
      table([["Item", "Status"],
             ["R8 Cross-team usability test", "Not done. It needs the paired team: 1 + 11 + 3 minutes, findings as issues labelled usability and P1/P2/P3, P1 fixes by PR (issues #47, #52)."],
             ["R9 Reviewed PRs, every member authored a merged PR", "Not met. All code and PRs of this lab come from one account; Aida and Elturan have to author and review PRs (issue #53)."],
             ["Retro - Lab 3", "Issue #49 exists with a draft; member comments are missing."],
             ["Cloud project", "Rules and indexes are not deployed to the cloud project yet; Cloud Functions cannot run there without the Blaze plan, so release builds keep new workouts pending (issue #56)."],
             ["Tag lab3", "To be pushed after the PRs are merged: git tag lab3 &amp;&amp; git push origin lab3."],
             ["Final project", "Presentation PDF, demo video, README screenshots, accessibility pass: issues #51, #54, #55."]], [5.6, 10.8]),
      P("10. Tools used", h1),
      table([["Area", "Tools"],
             ["App", "Android Studio, Kotlin, Jetpack Compose (Material 3), Navigation Compose, ViewModel and StateFlow, Coroutines, Gradle"],
             ["Backend", "Firebase Authentication, Cloud Firestore, Security Rules, Cloud Functions 2nd gen (TypeScript), Firebase Emulator Suite"],
             ["Testing", "JUnit + coroutines-test, node:test, @firebase/rules-unit-testing, Android emulator"],
             ["Team", "Git, GitHub (issues, pull requests, Projects, rulesets, Actions), GitHub CLI"]], [3, 13.4])]

SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
                  title="GymBuddy - Lab 3 report", author="GymBuddy team").build(s, onFirstPage=lambda c, d: None, onLaterPages=footer)
print("wrote", OUT)
