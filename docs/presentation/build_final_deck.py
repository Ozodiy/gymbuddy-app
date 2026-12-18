"""Build docs/presentation.pdf (final presentation, 13 slides, 16:9).  python docs/presentation/build_final_deck.py"""
import os
from PIL import Image as PI
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
SH = os.path.join(HERE, "..", "screenshots", "lab3")
OUT = os.path.join(HERE, "..", "presentation.pdf")
VIDEO = "https://wsbdg-my.sharepoint.com/:v:/g/personal/ozodbek_tursunaliyev_student_wsb_edu_pl/IQCO41AxlZgCRIdf1s5pMS3oAcCqKG-36d6Kmtj485pVi1U?nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&e=RUEqqr"
W, H = 960, 540
PINK = colors.HexColor("#C8105F"); DARK = colors.HexColor("#1F2937"); GREY = colors.HexColor("#6B7280"); LIGHT = colors.HexColor("#FCE7F0")
c = canvas.Canvas(OUT, pagesize=(W, H)); c.setTitle("GymBuddy - final presentation"); c.setAuthor("GymBuddy team")
state = {"n": 0}

def style(size=18, color=DARK, bold=False, lead=None):
    return ParagraphStyle("s", fontName="Helvetica-Bold" if bold else "Helvetica", fontSize=size, leading=lead or size * 1.3, textColor=color)

def text(x, ytop, w, html, size=18, color=DARK, bold=False):
    p = Paragraph(html, style(size, color, bold)); _, h = p.wrap(w, 1000); p.drawOn(c, x, ytop - h); return ytop - h

def bullets(items, x=50, y=420, w=860, size=19, gap=10):
    for it in items:
        y = text(x, y, w, "&bull;&nbsp; " + it, size) - gap
    return y

def slide(title):
    if state["n"]: c.showPage()
    state["n"] += 1
    c.setFillColor(colors.white); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(PINK); c.rect(0, H - 8, W, 8, fill=1, stroke=0)
    c.setFont("Helvetica-Bold", 30); c.setFillColor(PINK); c.drawString(50, H - 65, title)
    c.setFont("Helvetica", 10); c.setFillColor(GREY); c.drawString(50, 18, "GymBuddy - Team Project: Mobile Application in the Cloud - Akademia WSB")
    c.drawRightString(W - 50, 18, str(state["n"]))

def img(name, x, y, h):
    p = os.path.join(SH, name); iw, ih = PI.open(p).size; w = h * iw / ih
    c.drawImage(p, x, y, width=w, height=h); return w

def box(x, y, w, h, label, fill=LIGHT, size=14):
    c.setFillColor(fill); c.setStrokeColor(PINK); c.roundRect(x, y, w, h, 8, fill=1, stroke=1)
    p = Paragraph(label, ParagraphStyle("b", fontName="Helvetica-Bold", fontSize=size, leading=size * 1.25, textColor=DARK, alignment=1)); _, ph = p.wrap(w - 10, h)
    p.drawOn(c, x + 5, y + (h - ph) / 2)

def arrow(x1, y1, x2, y2):
    c.setStrokeColor(GREY); c.setLineWidth(2); c.line(x1, y1, x2, y2)

def table(rows, x, ytop, widths, size=13):
    data = [[Paragraph(str(v), ParagraphStyle("t", fontName="Helvetica-Bold" if i == 0 else "Helvetica", fontSize=size, leading=size * 1.25, textColor=colors.white if i == 0 else DARK)) for v in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths); t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), PINK), ("GRID", (0, 0), (-1, -1), 0.5, GREY), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT])]))
    _, h = t.wrap(0, 0); t.drawOn(c, x, ytop - h); return ytop - h

# 1 title
state["n"] = 1
c.setFillColor(PINK); c.rect(0, 0, W, H, fill=1, stroke=0)
c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 64); c.drawString(60, 330, "GymBuddy")
c.setFont("Helvetica", 24); c.drawString(60, 285, "Log your workouts. Let the server check them.")
c.setFont("Helvetica", 16); c.drawString(60, 200, "Team Project - Mobile Application in the Cloud  |  Akademia WSB")
c.drawString(60, 175, "Aida Ismayilova (57689)   Ozodbek Tursunaliyev (57264)   Elturan Valizada (58990)")
c.drawString(60, 150, "Professor: Mateusz Kawulok   |   18 December 2026")
c.setFont("Helvetica-Bold", 18); c.drawString(60, 90, "Demo video (click): Watch the video  >")
c.linkURL(VIDEO, (60, 80, 420, 112), relative=0)

slide("Problem and users")
bullets(["<b>Problem:</b> gym-goers forget what they trained and struggle to find training partners, so progress stalls and motivation drops.",
         "<b>Users:</b> individual gym-goers, friends and training groups, newcomers, university sports clubs, small gyms.",
         "<b>Solution:</b> an Android app with a cloud backend: a workout diary today, a partner finder later.",
         "<b>Why the cloud:</b> data survives a new phone, each user sees only their own data, and the server can check rules that need other records."])

slide("MVP and tech stack")
bullets(["Register, log in, log out, stay logged in (Firebase Authentication)",
         "Live list of my workouts, create / edit / delete with validation and confirmation",
         "Search, empty states, weekly statistics (3 extensions)",
         "<b>Lab 3:</b> every workout is checked by a Cloud Function: Pending, then Confirmed or Rejected with a reason"], y=430, size=18)
table([["Layer", "Choice"], ["App", "Kotlin, Jetpack Compose (Material 3), Navigation, ViewModel + StateFlow"],
       ["Backend", "Firebase: Auth, Cloud Firestore, Cloud Functions 2nd gen (TypeScript), Emulator Suite"],
       ["Tests / CI", "JUnit, node:test, rules-unit-testing, GitHub Actions"]], 50, 230, [120, 740], 14)

slide("Architecture")
box(50, 330, 200, 70, "Android app<br/>Kotlin + Compose"); box(330, 330, 200, 70, "Repository interface<br/>(data layer)"); box(610, 330, 300, 70, "Cloud Firestore<br/>workouts, workoutTypes")
box(610, 190, 300, 70, "Cloud Function<br/>checkWorkoutRules"); box(330, 190, 200, 70, "Security Rules<br/>firestore.rules"); box(50, 190, 200, 70, "Firebase Auth")
arrow(250, 365, 330, 365); arrow(530, 365, 610, 365); arrow(760, 330, 760, 260); arrow(610, 225, 530, 225); arrow(150, 330, 150, 260)
text(50, 150, 860, "UI shows state only. State holders get the repository through the constructor (fakes in tests). Validation and filtering are pure Kotlin. "
     "The function writes with admin rights; the client is limited by the rules. Everything runs locally in the Emulator Suite.", 15, GREY)

slide("Data model (Cloud Firestore)")
table([["workouts field", "Type", "Set by"], ["ownerId", "string", "app (signed-in uid)"], ["title, typeId, typeName, notes", "string", "user / app"],
       ["startAt, endAt", "timestamp (end after start)", "user"], ["status", "pending | confirmed | rejected | cancelled", "app: pending only; server: confirmed / rejected"],
       ["rejectReason", "string, optional", "server"], ["createdAt, updatedAt", "timestamp", "server clock"]], 50, 440, [250, 330, 280], 14)
text(50, 200, 860, "<b>workoutTypes</b> (reference, read-only for users): name (string), sortOrder (number); 4 records.", 16)

slide("Live demo: Pending, Confirmed, Rejected")
x = 50
for n, cap in (("05_confirmed.png", "Confirmed"), ("06_rejected.png", "Rejected + reason"), ("08_after_edit.png", "Edit: checked again"), ("10_user2_confirmed.png", "Second account")):
    w = img(n, x, 70, 360); text(x, 62, w, cap, 13, GREY); x += w + 22

slide("R4: server-side business rule")
bullets(["<b>Rule:</b> no workout with the same title within 24 h, and at most 5 workouts per user per day. Otherwise confirmed.",
         "<b>No loop:</b> the function returns unless status is pending, so its own update is ignored.",
         "<b>Deterministic:</b> a transaction; the earlier created workout wins, the document id breaks ties.",
         "<b>Boundaries:</b> exactly 24 h apart is allowed; the 5th workout of a day is confirmed, the 6th rejected.",
         "<b>Logged:</b> one 'workout decision' line per decision, with the record id."], size=18)

slide("R5: access rules enforced on the server")
bullets(["Create: status must be <b>pending</b>, no rejectReason", "Update: keep the status, or set pending / cancelled; never confirmed or rejected",
         "Title or start time changed: status must be <b>pending</b>", "Owner and createdAt cannot change; fields, types and lengths validated"], y=440, size=18)
table([["#", "Scenario", "Expected"], ["9", "Create a record with status confirmed", "Denied"], ["10", "Update own record from pending to confirmed", "Denied"],
       ["11", "Change a key field of a confirmed record and keep it confirmed", "Denied"]], 50, 250, [50, 650, 160], 15)
text(50, 120, 860, "Scenarios 1-11 run on the emulator: 42 of 42 tests pass, automatically on every pull request.", 16, GREY)

slide("Tests and continuous integration")
table([["Suite", "Tests"], ["App unit tests (JUnit): validators, pure logic, state holders with a fake data layer", "51"], ["Function logic (node:test)", "13"],
       ["Security rules on the emulator", "42"], ["Function end-to-end on the emulators", "7"]], 50, 440, [740, 120], 15)
bullets(["GitHub Actions on every pull request and push: app tests, server code, rules scenarios", "Proof: PR #40 has a deliberately broken test (red), then the fix (green)",
         "Ruleset protect-main requires the checks before merging"], y=270, size=17)

slide("Reproducible backend (no paid plan)")
bullets(["Backend config as code: firebase.json, firestore.rules, indexes, functions/", "Seed data in the repo: 4 workout types and 2 test users (emulator-data/)",
         "Debug build uses the local emulators, release build the cloud: a build setting, not a code edit"], y=440, size=18)
text(50, 260, 860, "npm --prefix functions install && npm --prefix functions run build<br/>firebase emulators:start --project gymbuddy-ozodiy --import=./emulator-data<br/>./gradlew installDebug", 15, DARK)
text(50, 170, 860, "Cloud Functions in production need the paid Blaze plan, so the function runs in the local emulator.", 15, GREY)

slide("Team process and status")
table([["Item", "Status"], ["Server logic, rules, tests, CI, reproducible backend (R2-R7)", "Done and verified"], ["Pull requests with Closes #..., CI checks green", "Done (open for merge)"],
       ["Cross-team usability test (R8)", "Still open"], ["Every member authors a reviewed PR (R9)", "Still open"], ["Retro - Lab 3, final-project issues", "Created"]], 50, 440, [620, 240], 15)
text(50, 230, 860, "Work is tracked as GitHub issues and a project board; every change goes through a pull request.", 15, GREY)

slide("Reflection")
table([["What worked", "What was hard", "What next"],
       ["Rule built as pure logic first, tested, then connected to Firebase. Emulators made everything testable without a paid plan.",
        "Reliable decisions when requests arrive at the same moment. Cloud Functions need a paid plan in production.",
        "Involve all three members in PRs and reviews from day one. Finish the usability test. Build the Partners screen."]], 50, 430, [286, 287, 287], 15)

slide("Thank you")
bullets(["Repository: github.com/Ozodiy/gymbuddy-app", "Questions?"], y=420, size=24)
text(50, 300, 860, "<b>Demo video:</b> <link href=\"%s\" color=\"#C8105F\"><u>click here to watch the video</u></link>" % VIDEO.replace("&", "&amp;"), 22)
text(50, 250, 860, "Link: " + VIDEO.split("?")[0], 11, GREY)
c.save(); print("wrote", OUT, "slides:", state["n"])
