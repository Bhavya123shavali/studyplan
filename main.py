"""Tutor Study-Plan Tracker
FastAPI + SQLite + MCP (Streamable HTTP). No AI inside, no API keys.

Run:  uvicorn main:app --reload
MCP endpoint:  http://127.0.0.1:8000/mcp
"""
import os
import sqlite3
from html import escape
from typing import List, Dict

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

DB_PATH = os.environ.get("DB_PATH", "studyplan.db")
BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000").rstrip("/")


# ---------- Database ----------
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with db() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT NOT NULL,
                subject TEXT NOT NULL,
                weeks INTEGER NOT NULL DEFAULT 4,
                class_name TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plan_id INTEGER NOT NULL REFERENCES plans(id) ON DELETE CASCADE,
                day TEXT NOT NULL,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0
            );
            """
        )
        # databases made before 'class_name' existed
        cols = [r["name"] for r in c.execute("PRAGMA table_info(plans)")]
        if "class_name" not in cols:
            c.execute("ALTER TABLE plans ADD COLUMN class_name TEXT NOT NULL DEFAULT ''")


def add_plan(student_name: str, subject: str, weeks: int, tasks: List[Dict], class_name: str = "") -> int:
    with db() as c:
        cur = c.execute(
            "INSERT INTO plans (student_name, subject, weeks, class_name) VALUES (?, ?, ?, ?)",
            (student_name, subject, weeks, class_name),
        )
        pid = cur.lastrowid
        for t in tasks:
            c.execute(
                "INSERT INTO tasks (plan_id, day, title) VALUES (?, ?, ?)",
                (pid, str(t.get("day", "")), str(t.get("title", ""))),
            )
        return pid


def subtitle(p) -> str:
    """'Class 10 · Maths' (or just the subject when no class is set)."""
    return f"{p['class_name']} · {p['subject']}" if p["class_name"] else p["subject"]


def progress(plan_id: int):
    with db() as c:
        row = c.execute(
            "SELECT COUNT(*) AS total, COALESCE(SUM(done),0) AS done FROM tasks WHERE plan_id=?",
            (plan_id,),
        ).fetchone()
    total, done = row["total"], row["done"]
    pct = round(done * 100 / total) if total else 0
    return total, done, pct


# ---------- MCP server (what Claude uses) ----------
mcp = FastMCP(
    "Study Plan Tracker",
    streamable_http_path="/mcp",
    stateless_http=True,
    # allow any host so it works behind Render / ngrok
    transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
)


@mcp.tool()
def create_plan(student_name: str, subject: str, weeks: int, tasks: List[Dict[str, str]], class_name: str = "") -> str:
    """Create a study plan for a student.

    class_name: the student's class or grade, for example "Class 10" (optional).

    tasks: list of objects like {"day": "Week 1 - Mon", "title": "Algebra: revise linear equations"}.
    Returns the plan id and the public link to share with the student and parent.
    """
    pid = add_plan(student_name, subject, weeks, tasks, class_name)
    return (
        f"Plan #{pid} created for {student_name} ({subject}, {weeks} weeks, {len(tasks)} tasks).\n"
        f"Student/parent link: {BASE_URL}/plan/{pid}\n"
        f"Tutor edit page: {BASE_URL}/admin"
    )


@mcp.tool()
def list_plans() -> str:
    """List all study plans with their progress."""
    with db() as c:
        plans = c.execute("SELECT * FROM plans ORDER BY id").fetchall()
    if not plans:
        return "No plans yet."
    lines = []
    for p in plans:
        total, done, pct = progress(p["id"])
        lines.append(
            f"#{p['id']} {p['student_name']} - {subtitle(p)} ({p['weeks']} weeks): "
            f"{done}/{total} done ({pct}%) - {BASE_URL}/plan/{p['id']}"
        )
    return "\n".join(lines)


@mcp.tool()
def get_progress(plan_id: int) -> str:
    """Get detailed progress for one plan: which tasks are done and which are pending."""
    with db() as c:
        p = c.execute("SELECT * FROM plans WHERE id=?", (plan_id,)).fetchone()
        if not p:
            return f"Plan {plan_id} not found."
        tasks = c.execute("SELECT * FROM tasks WHERE plan_id=? ORDER BY id", (plan_id,)).fetchall()
    total, done, pct = progress(plan_id)
    out = [f"{p['student_name']} - {subtitle(p)}: {done}/{total} done ({pct}%)", "", "Done:"]
    out += [f"  [x] {t['day']}: {t['title']}" for t in tasks if t["done"]] or ["  (none)"]
    out += ["", "Pending:"]
    out += [f"  [ ] {t['day']}: {t['title']}" for t in tasks if not t["done"]] or ["  (none)"]
    return "\n".join(out)


# ---------- Web app ----------
app = FastAPI(title="Study Plan Tracker")

# Cartoon doodle background (stars, school emojis, formulas) drawn as a repeating tile
_DOODLES = [
    (30, 50, -8, 24, "E = mc²", "#1e3a8a", .16), (220, 80, 6, 22, "a² + b² = c²", "#1e3a8a", .16),
    (30, 150, 5, 26, "∫ x dx = x²/2", "#1e3a8a", .14), (250, 190, -6, 22, "sin²θ + cos²θ = 1", "#1e3a8a", .15),
    (20, 250, -4, 22, "F = ma", "#1e3a8a", .16), (200, 290, 7, 24, "π ≈ 3.14", "#1e3a8a", .16),
    (330, 40, 0, 34, "★", "#ffffff", .75), (110, 105, 0, 26, "★", "#ffffff", .7),
    (400, 240, 0, 30, "★", "#ffffff", .7), (140, 215, 0, 22, "✦", "#ffffff", .8),
    (440, 130, 0, 36, "✏️", "#000000", 1), (340, 300, 0, 34, "📚", "#000000", 1),
    (460, 60, 0, 32, "🧪", "#000000", 1), (90, 305, 0, 32, "📐", "#000000", 1),
    (310, 150, 0, 30, "💡", "#000000", 1), (470, 280, 0, 30, "🔬", "#000000", 1),
]
_svg = "<svg xmlns='http://www.w3.org/2000/svg' width='520' height='330'>"
for _x, _y, _rot, _size, _txt, _fill, _op in _DOODLES:
    _svg += (
        f"<text x='{_x}' y='{_y}' transform='rotate({_rot} {_x} {_y})' "
        f"font-family='Comic Sans MS, Chalkboard SE, Georgia, serif' font-size='{_size}' "
        f"fill='{_fill}' fill-opacity='{_op}'>{_txt}</text>"
    )
_svg += "</svg>"
from urllib.parse import quote
_BG = "url(\"data:image/svg+xml," + quote(_svg) + "\")"

STYLE = """
<style>
 :root{--ink:#1e1b4b;--purple:#6c5ce7;--pink:#ff6b9d;--yellow:#ffd23f;--green:#2ecc71;--red:#ff5c5c;--sky:#b9e4ff}
 *{box-sizing:border-box}
 body{margin:0;font-family:"Comic Sans MS","Chalkboard SE","Comic Neue","Trebuchet MS",system-ui,sans-serif;color:var(--ink);
      background-color:var(--sky);background-image:__BG__;line-height:1.5}
 .topbar{background:var(--yellow);border-bottom:4px solid var(--ink)}
 .topbar .in{max-width:900px;margin:0 auto;padding:12px 20px;display:flex;justify-content:space-between;align-items:center}
 .brand{font-weight:800;font-size:22px;display:flex;align-items:center;gap:10px}
 .logo{width:38px;height:38px;border-radius:12px;background:#fff;border:3px solid var(--ink);display:grid;place-items:center;font-size:22px;box-shadow:3px 3px 0 var(--ink)}
 .topbar a,.topbar span.nav{color:var(--ink);font-weight:700;text-decoration:none;font-size:14px;background:#fff;border:3px solid var(--ink);border-radius:999px;padding:5px 14px;box-shadow:3px 3px 0 var(--ink)}
 .wrap{max-width:900px;margin:0 auto;padding:28px 20px 60px}
 h1{font-size:28px;margin:0 0 4px} h2{font-size:20px;margin:0}
 h3{font-size:13px;text-transform:uppercase;letter-spacing:.08em;margin:18px 0 6px;opacity:.7}
 .muted{font-size:14px;opacity:.75}
 .card{border:3px solid var(--ink);border-radius:22px;padding:22px;margin:22px 0;box-shadow:6px 6px 0 var(--ink);background:#fff}
 .c0{background:#ffe1ec} .c1{background:#d8f8e4} .c2{background:#fff4b8} .c3{background:#e6dcff} .c4{background:#ffe5cf}
 .head{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap}
 .chip{display:inline-block;background:#fff;border:2px solid var(--ink);border-radius:999px;padding:2px 12px;font-size:13px;font-weight:700}
 .chip.ok{background:var(--green);color:#fff}
 .bar{background:#fff;border:3px solid var(--ink);border-radius:999px;height:22px;overflow:hidden;margin-top:14px}
 .bar>div{background:repeating-linear-gradient(45deg,var(--green),var(--green) 10px,#53e08c 10px,#53e08c 20px);height:100%;border-right:3px solid var(--ink)}
 .bar>div[style*="width:0%"]{border-right:0}
 .row{display:flex;gap:10px;align-items:center;padding:10px 0;border-bottom:2px dashed rgba(30,27,75,.25)}
 .row:last-child{border-bottom:0}
 .day{min-width:120px;font-size:13px;font-weight:700;opacity:.7}
 input[type=text]{flex:1;padding:8px 12px;border:3px solid var(--ink);border-radius:12px;font-size:14px;font-family:inherit;background:#fff;min-width:0;color:var(--ink)}
 input[type=text]:focus{outline:3px solid var(--yellow)}
 input[type=checkbox]{appearance:none;-webkit-appearance:none;width:30px;height:30px;border:3px solid var(--ink);border-radius:10px;background:#fff;cursor:pointer;flex:none;display:grid;place-items:center;box-shadow:2px 2px 0 var(--ink)}
 input[type=checkbox]:checked{background:var(--green)}
 input[type=checkbox]:checked::after{content:"✓";color:#fff;font-weight:900;font-size:20px;line-height:1}
 button{padding:8px 16px;border:3px solid var(--ink);border-radius:14px;background:var(--purple);color:#fff;cursor:pointer;font-size:14px;font-weight:800;font-family:inherit;box-shadow:3px 3px 0 var(--ink)}
 button:hover{filter:brightness(1.08)} button:active{transform:translate(3px,3px);box-shadow:0 0 0 var(--ink)}
 button.ghost{background:#fff;color:var(--red)}
 button.ok{background:var(--green)}
 a{color:var(--purple);font-weight:700;text-decoration:none}
 .done{text-decoration:line-through;opacity:.55}
 form{margin:0} .task{display:flex;gap:12px;align-items:center;flex:1;cursor:pointer}
 .hero{display:flex;align-items:center;gap:24px;flex-wrap:wrap}
 .ring{width:130px;height:130px;border-radius:50%;display:grid;place-items:center;flex:none;border:4px solid var(--ink);box-shadow:4px 4px 0 var(--ink)}
 .ring>div{width:92px;height:92px;border-radius:50%;background:#fff;border:3px solid var(--ink);display:grid;place-items:center;font-size:24px;font-weight:900}
 .mascot{font-size:54px;line-height:1}
 .stats{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
 .empty{text-align:center;padding:34px 10px}
 details{margin-top:14px} summary{cursor:pointer;font-weight:800}
 .fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:12px 0}
 .fields label{font-size:12px;font-weight:800;display:block;margin-bottom:4px;text-transform:uppercase;letter-spacing:.05em}
 .fields input{width:100%}
 .foot{text-align:center;font-size:13px;font-weight:700;margin-top:30px;opacity:.7}
 .trow input[name=day]{flex:0 0 150px} .trow{gap:8px}
 .addmore{background:#fff;color:var(--purple);margin:6px 0 14px}
 @media(max-width:600px){.day{min-width:80px}.row{flex-wrap:wrap}.trow input[name=day]{flex:1 1 100%}}
</style>
""".replace("__BG__", _BG)

COLORS = ["c0", "c1", "c2", "c3", "c4"]

TASK_ROW = (
    "<div class='trow row'>"
    "<input type='text' name='day' placeholder='Week 1 - Mon'>"
    "<input type='text' name='title' placeholder='What should the student study?'>"
    "<button type='button' class='ghost' title='Remove' onclick='removeTask(this)'>✕</button></div>"
)

NEW_PLAN_FORM = """
<div class='card c3'>
 <h2>➕ Create a new study plan</h2>
 <p class='muted'>Step 1: who is it for? Step 2: add the tasks. Start with one and press the button to add more.</p>
 <form method='post' action='/admin/plan/create'>
  <h3>Step 1 · Student details</h3>
  <div class='fields'>
   <div><label>Student name</label><input type='text' name='student_name' placeholder='e.g. Aarav' required></div>
   <div><label>Class</label><input type='text' name='class_name' placeholder='e.g. Class 10'></div>
   <div><label>Subject</label><input type='text' name='subject' placeholder='e.g. Maths' required></div>
   <div><label>Weeks</label><input type='number' name='weeks' value='4' min='1' max='52' style='padding:8px 12px;border:3px solid var(--ink);border-radius:12px;font-family:inherit;font-size:14px'></div>
  </div>
  <h3>Step 2 · Tasks</h3>
  <div id='tasklist'>__ROW__</div>
  <button type='button' class='addmore' onclick='addTask()'>➕ Add one more task</button><br>
  <button class='ok'>✅ Create plan</button>
 </form>
</div>
<script>
 var ROW = document.getElementById('tasklist').firstElementChild.outerHTML;
 function addTask(){
   var box = document.getElementById('tasklist');
   box.insertAdjacentHTML('beforeend', ROW);
   var inputs = box.lastElementChild.querySelectorAll('input');
   inputs.forEach(function(i){ i.value=''; });
   inputs[0].focus();
 }
 function removeTask(btn){
   var box = document.getElementById('tasklist');
   if (box.children.length > 1) { btn.parentNode.remove(); }
   else { btn.parentNode.querySelectorAll('input').forEach(function(i){ i.value=''; }); }
 }
</script>
""".replace("__ROW__", TASK_ROW)


def page(title: str, body: str, admin: bool = True) -> HTMLResponse:
    nav = "<a href='/admin'>🧑‍🏫 Tutor dashboard</a>" if admin else "<span class='nav'>🎒 Student view</span>"
    return HTMLResponse(
        f"<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{escape(title)}</title>{STYLE}</head><body>"
        f"<div class='topbar'><div class='in'><div class='brand'><span class='logo'>🦉</span>StudyPlan</div>{nav}</div></div>"
        f"<div class='wrap'>{body}<div class='foot'>StudyPlan · plans written by Claude, tracked by you</div></div>"
        f"</body></html>"
    )


@app.get("/", response_class=HTMLResponse)
def home():
    return RedirectResponse("/admin")


@app.get("/admin", response_class=HTMLResponse)
def admin():
    with db() as c:
        plans = c.execute("SELECT * FROM plans ORDER BY id DESC").fetchall()
        html = (
            "<h1>🧑‍🏫 Tutor dashboard</h1>"
            "<p class='muted'>Plans created by Claude appear here. You can also create one yourself, change student details, edit task titles, or add and remove tasks.</p>"
        ) + NEW_PLAN_FORM
        if not plans:
            html += (
                "<div class='card c2 empty'><div class='mascot'>📭</div><h2>No study plans yet</h2>"
                "</div>"
            )
        for i, p in enumerate(plans):
            total, done, pct = progress(p["id"])
            tasks = c.execute("SELECT * FROM tasks WHERE plan_id=? ORDER BY id", (p["id"],)).fetchall()
            html += (
                f"<div class='card {COLORS[i % len(COLORS)]}'><div class='head'><div><h2>🎓 {escape(p['student_name'])}</h2>"
                f"<div class='muted'>{escape(subtitle(p))}</div>"
                f"<div class='stats'><span class='chip'>{p['weeks']} weeks</span>"
                f"<span class='chip {'ok' if pct == 100 else ''}'>{done}/{total} tasks done</span></div></div>"
                f"<div><a href='/plan/{p['id']}' target='_blank'><button type='button'>Open student link ↗</button></a></div></div>"
                f"<div class='bar'><div style='width:{pct}%'></div></div>"
                f"<p class='muted' style='margin:6px 0 0'>{pct}% complete</p>"
                f"<details><summary>✏️ Edit student details</summary>"
                f"<form method='post' action='/admin/plan/{p['id']}/details'><div class='fields'>"
                f"<div><label>Student name</label><input type='text' name='student_name' value='{escape(p['student_name'], quote=True)}' required></div>"
                f"<div><label>Class</label><input type='text' name='class_name' value='{escape(p['class_name'], quote=True)}' placeholder='e.g. Class 10'></div>"
                f"<div><label>Subject</label><input type='text' name='subject' value='{escape(p['subject'], quote=True)}' required></div>"
                f"</div><button class='ok'>💾 Save details</button></form></details>"
                f"<h3>Tasks</h3>"
            )
            for t in tasks:
                html += (
                    f"<div class='row'><span class='day'>{escape(t['day'])}</span>"
                    f"<form method='post' action='/admin/task/{t['id']}/edit' style='display:flex;flex:1;gap:8px'>"
                    f"<input type='text' name='title' value='{escape(t['title'], quote=True)}'>"
                    f"<button>Save</button></form>"
                    f"<form method='post' action='/admin/task/{t['id']}/delete'><button class='ghost'>Delete</button></form></div>"
                )
            html += (
                f"<form method='post' action='/admin/plan/{p['id']}/task/add' class='trow row' style='margin-top:6px'>"
                f"<input type='text' name='day' placeholder='Week 1 - Fri'>"
                f"<input type='text' name='title' placeholder='New task' required>"
                f"<button class='ok'>➕ Add task</button></form>"
            )
            html += (
                f"<form method='post' action='/admin/plan/{p['id']}/delete' style='margin-top:16px'>"
                f"<button class='ghost'>🗑️ Delete whole plan</button></form></div>"
            )
    return page("Tutor dashboard", html)


@app.post("/admin/plan/create")
def create_plan_form(
    student_name: str = Form(...),
    class_name: str = Form(""),
    subject: str = Form(...),
    weeks: int = Form(4),
    day: List[str] = Form(default=[]),
    title: List[str] = Form(default=[]),
):
    tasks = [
        {"day": d.strip() or "Task", "title": t.strip()}
        for d, t in zip(day, title)
        if t.strip()
    ]
    add_plan(student_name.strip(), subject.strip(), weeks, tasks, class_name.strip())
    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/plan/{plan_id}/task/add")
def add_task(plan_id: int, title: str = Form(...), day: str = Form("")):
    with db() as c:
        c.execute(
            "INSERT INTO tasks (plan_id, day, title) VALUES (?, ?, ?)",
            (plan_id, day.strip() or "Task", title.strip()),
        )
    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/plan/{plan_id}/details")
def edit_details(plan_id: int, student_name: str = Form(...), class_name: str = Form(""), subject: str = Form(...)):
    with db() as c:
        c.execute(
            "UPDATE plans SET student_name=?, class_name=?, subject=? WHERE id=?",
            (student_name.strip(), class_name.strip(), subject.strip(), plan_id),
        )
    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/task/{task_id}/edit")
def edit_task(task_id: int, title: str = Form(...)):
    with db() as c:
        c.execute("UPDATE tasks SET title=? WHERE id=?", (title.strip(), task_id))
    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/task/{task_id}/delete")
def delete_task(task_id: int):
    with db() as c:
        c.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/plan/{plan_id}/delete")
def delete_plan(plan_id: int):
    with db() as c:
        c.execute("DELETE FROM plans WHERE id=?", (plan_id,))
    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/sample")
def sample():
    add_plan(
        "Aarav", "Maths", 4,
        [
            {"day": "Week 1 - Mon", "title": "Real numbers: revise HCF and LCM"},
            {"day": "Week 1 - Wed", "title": "Polynomials: zeros and coefficients"},
            {"day": "Week 2 - Mon", "title": "Linear equations: solve 10 problems"},
            {"day": "Week 3 - Mon", "title": "Trigonometry: ratios and identities"},
            {"day": "Week 4 - Mon", "title": "Full mock test"},
        ],
        class_name="Class 10",
    )
    return RedirectResponse("/admin", status_code=303)


@app.get("/plan/{plan_id}", response_class=HTMLResponse)
def student_page(plan_id: int):
    with db() as c:
        p = c.execute("SELECT * FROM plans WHERE id=?", (plan_id,)).fetchone()
        if not p:
            return HTMLResponse("Plan not found", status_code=404)
        tasks = c.execute("SELECT * FROM tasks WHERE plan_id=? ORDER BY id", (plan_id,)).fetchall()
    total, done, pct = progress(plan_id)

    html = (
        f"<div class='card c2'><div class='hero'>"
        f"<div class='ring' style='background:conic-gradient(#6c5ce7 {pct}%, #ffffff 0)'><div>{pct}%</div></div>"
        f"<div><h1>🎒 {escape(p['student_name'])}'s study plan</h1>"
        f"<div class='muted'>{escape(subtitle(p))}</div>"
        f"<div class='stats'><span class='chip'>{p['weeks']} weeks</span>"
        f"<span class='chip {'ok' if pct == 100 else ''}'>{done} of {total} tasks done</span></div></div>"
        f"</div></div>"
    )
    if pct == 100 and total:
        html += "<div class='card c1'><b>🎉 All tasks complete. Great work, superstar!</b></div>"

    # group tasks by week (the part of "Week 1 - Mon" before the dash)
    groups = {}
    for t in tasks:
        label = t["day"].split(" - ")[0].strip() if " - " in t["day"] else "Tasks"
        groups.setdefault(label, []).append(t)

    for gi, (label, items) in enumerate(groups.items()):
        gdone = sum(1 for t in items if t["done"])
        html += (
            f"<div class='card {COLORS[(gi + 1) % len(COLORS)]}'><div class='head'>"
            f"<h2>📅 {escape(label)}</h2><span class='chip'>{gdone}/{len(items)}</span></div>"
        )
        for t in items:
            checked = "checked" if t["done"] else ""
            cls = "done" if t["done"] else ""
            short_day = t["day"].split(" - ", 1)[1] if " - " in t["day"] else t["day"]
            html += (
                f"<form method='post' action='/plan/{plan_id}/toggle/{t['id']}' class='row'>"
                f"<label class='task'><input type='checkbox' {checked} onchange='this.form.submit()'>"
                f"<span class='day' style='min-width:60px'>{escape(short_day)}</span>"
                f"<span class='{cls}'>{escape(t['title'])}</span></label></form>"
            )
        html += "</div>"
    if not tasks:
        html += "<div class='card empty'>No tasks in this plan yet.</div>"
    return page(f"{p['student_name']} - study plan", html, admin=False)


@app.post("/plan/{plan_id}/toggle/{task_id}")
def toggle(plan_id: int, task_id: int):
    with db() as c:
        c.execute(
            "UPDATE tasks SET done = 1 - done WHERE id=? AND plan_id=?", (task_id, plan_id)
        )
    return RedirectResponse(f"/plan/{plan_id}", status_code=303)


init_db()

# Mount MCP last so it does not shadow the web routes. Endpoint: /mcp
mcp_app = mcp.streamable_http_app()
app.router.lifespan_context = mcp_app.router.lifespan_context
app.mount("/", mcp_app)