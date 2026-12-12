🦉 StudyPlan

A study-plan tracker for tutors. Claude writes the plan, StudyPlan keeps it live so the student and parent can tick off tasks.

StudyPlan has no AI inside it. There are no AI keys and no AI costs. The tutor connects their own Claude account to the app using MCP (Model Context Protocol). Claude does the thinking and writing, and this app does everything else: saving, editing, hosting the student link and tracking progress.

What it does
A tutor tells Claude: "Make a 4-week maths revision plan for Class 10 student Aarav."
Claude writes the plan and sends it to StudyPlan through MCP.
The plan appears on the tutor dashboard, where the tutor can edit names, classes, subjects and tasks.
The student and parent open a public link and tick tasks off as they finish.
The tutor asks Claude "How is Aarav doing?" and Claude reads the live progress.
Why not just use Claude?

Claude can write a study plan, but it can't:

keep a plan at a link that a student can open tomorrow,
let a student tick tasks off,
remember progress after the chat ends,
let the tutor edit the plan by hand and share it.

StudyPlan does all of that.

Connect it to Claude
Open Claude and go to Settings → Connectors.
Click Add custom connector.
Paste the MCP link: https://YOUR-APP-URL.onrender.com/mcp
Save it, then try this message:

Create a 4-week Maths study plan for Class 10 student Aarav. Use day labels like "Week 1 - Mon". Include revision of algebra, geometry and trigonometry.

Open https://YOUR-APP-URL.onrender.com/admin to see the plan Claude created.

Things Claude can do (MCP tools)
Tool	What it does
create_plan	Creates a plan with a student name, class, subject, number of weeks and a list of tasks. Returns the student link.
list_plans	Lists every plan with its progress and student link.
get_progress	Shows which tasks are done and which are pending for one plan.
The pages
Page	Who uses it	What it does
/admin	Tutor	Create plans, edit student details, edit or delete tasks, add tasks, and see progress.
/plan/{id}	Student and parent	Tick tasks off, see the progress ring, tasks grouped by week.
/mcp	Claude	The MCP endpoint (not for browsers).
Run it on your own computer
bash
pip install -r requirements.txt
python -m uvicorn main:app --reload

Then open http://127.0.0.1:8000/admin.

Deploy on Render
Setting	Value
Build Command	pip install -r requirements.txt
Start Command	uvicorn main:app --host 0.0.0.0 --port $PORT
Environment variable	BASE_URL = your Render address, with no slash at the end
Built with
FastAPI, for the web app
SQLite, for the database
MCP Python SDK, for the connection to Claude
No AI libraries and no API keys
Good to know
On the free Render plan, the SQLite file resets whenever the app restarts, so saved plans can disappear. A hosted database such as Supabase would keep the data permanently.
The tutor dashboard has no login in this first version. Login is the first thing to add before real customers use it.