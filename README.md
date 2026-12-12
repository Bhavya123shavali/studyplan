# 🦉 StudyPlan

### Your Study Plan. Always Live. Always on Track.

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.10+-blue?logo=python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)" />   \<img src="[https://img.shields.io/badge/FastAPI-Framework-009688?logo=fastapi](https://img.shields.io/badge/FastAPI-Framework-009688?logo=fastapi)" />   \<img src="[https://img.shields.io/badge/MCP-Enabled-purple](https://img.shields.io/badge/MCP-Enabled-purple)" />   \<img src="[https://img.shields.io/badge/Database-SQLite-blue](https://img.shields.io/badge/Database-SQLite-blue)" />   \<img src="[https://img.shields.io/badge/AI%20API%20Cost-$0-brightgreen](https://img.shields.io/badge/AI%20API%20Cost-$0-brightgreen)" />   \<img src="[https://img.shields.io/badge/Status-Prototype-orange](https://img.shields.io/badge/Status-Prototype-orange)" /> \</p>

\<p align="center">   \<b>Claude creates the plan. StudyPlan brings it to life.\</b> \</p>

---

## 🌟 What is StudyPlan?

Imagine a tutor creating a personalized study plan in seconds, a student following it every day, and a parent tracking progress without repeatedly asking for updates.

That's **StudyPlan**.

StudyPlan is a lightweight, MCP-powered study-plan tracker designed for tutors, students, and parents.

It connects Claude to a real, interactive study-planning application. Claude handles the intelligence and plan generation, while StudyPlan handles storage, task management, progress tracking, and sharing.

**The best part? StudyPlan has no AI built into it. No API keys. No AI infrastructure costs.**

The tutor simply connects their own Claude account through the Model Context Protocol (MCP).

---

## 💡 The Big Idea

Traditional study plans are often static documents that students forget to follow.

StudyPlan turns them into living, interactive plans.

| Traditional Study Plan 📄 | StudyPlan 🦉                   |
| ------------------------- | ------------------------------ |
| Static PDF or document    | Interactive study dashboard    |
| Manual progress tracking  | One-click task completion      |
| Difficult to monitor      | Live progress tracking         |
| Updates require rewriting | Edit tasks anytime             |
| No shared progress        | Shareable student link         |
| No connection to AI       | Claude-powered MCP integration |

---

## 🏗️ System Architecture

StudyPlan follows a simple architecture where Claude acts as the intelligent planning assistant and StudyPlan acts as the execution and tracking platform.

```mermaid
flowchart TD
    A["👨‍🏫 Tutor"] --> B["🤖 Claude AI"]
    B --> C["🔌 MCP Protocol"]
    C --> D["🦉 StudyPlan MCP Server"]
    
    D --> E["⚡ FastAPI Backend"]
    E --> F[("🗄️ SQLite Database")]
    
    E --> G["📊 Tutor Dashboard"]
    E --> H["🎓 Student Portal"]
    
    G --> I["Edit & Manage Plans"]
    H --> J["Complete Study Tasks"]
    
    J --> F
    F --> K["📈 Live Progress"]
    K --> D
    D --> B
```

### How the architecture works

1. **Tutor:** Requests a personalized study plan.
2. **Claude:** Understands the request and generates the study schedule.
3. **MCP:** Transfers the generated plan to StudyPlan.
4. **FastAPI:** Processes requests and manages application logic.
5. **SQLite:** Stores student details, plans, tasks and progress.
6. **Dashboard:** Allows tutors to manage and edit plans.
7. **Student Portal:** Allows students and parents to view plans and complete tasks.

---

## 🔄 How StudyPlan Works

```mermaid
sequenceDiagram
    actor Tutor
    participant Claude
    participant MCP
    participant StudyPlan
    participant Database
    actor Student

    Tutor->>Claude: Create a 4-week Maths plan
    Claude->>MCP: create_plan()
    MCP->>StudyPlan: Send study plan
    StudyPlan->>Database: Save plan and tasks
    Database-->>StudyPlan: Plan saved
    StudyPlan-->>Claude: Return student link
    Claude-->>Tutor: Share plan link

    Student->>StudyPlan: Open student link
    Student->>StudyPlan: Mark task completed
    StudyPlan->>Database: Update progress
    Database-->>StudyPlan: Updated status
    StudyPlan-->>Student: Show live progress
```

### Example in Action

**Tutor asks Claude:**

> Create a 4-week Maths revision plan for Class 10 student Aarav. Include algebra, geometry and trigonometry.

**Claude generates the plan and sends it to StudyPlan.**

The tutor receives a student link.

The student opens the link and sees:

| Day          | Subject | Task                  | Status    |
| ------------ | ------- | --------------------- | --------- |
| Week 1 - Mon | Maths   | Algebra basics        | ✅ Done    |
| Week 1 - Tue | Maths   | Linear equations      | ⏳ Pending |
| Week 1 - Wed | Maths   | Geometry fundamentals | ⏳ Pending |
| Week 1 - Thu | Maths   | Practice problems     | ⏳ Pending |
| Week 1 - Fri | Maths   | Weekly revision       | ⏳ Pending |

As Aarav completes tasks, his progress automatically updates.

The tutor can then ask Claude:

**"How is Aarav doing?"**

Claude retrieves the latest progress directly from StudyPlan.

---

## ✨ Key Features

### 👨‍🏫 1. Tutor Dashboard (`/admin`)

A centralized workspace for tutors.

- Create and manage study plans.
- Edit student names and class details.
- Update subjects and tasks.
- Add or delete study activities.
- Monitor student progress.
- Manage multiple study plans.

### 🎓 2. Student & Parent Portal (`/plan/{id}`)

A simple interface designed for students and parents.

- Access plans through a public link.
- View tasks organized by week.
- Mark completed tasks with a single click.
- Track overall completion percentage.
- Monitor learning progress visually.

### 🤖 3. Claude + MCP Integration (`/mcp`)

Connect Claude directly to the StudyPlan application.

Available MCP tools:

| Tool           | Description                                                  |
| -------------- | ------------------------------------------------------------ |
| `create_plan`  | Creates a study plan with student details and tasks.         |
| `list_plans`   | Lists all available plans with progress and student links.   |
| `get_progress` | Retrieves completed and pending tasks for a particular plan. |

### 📈 4. Live Progress Tracking

StudyPlan maintains task completion status in its database.

Students update their progress, tutors monitor it, and Claude can retrieve the latest information.

---

## 🔌 Connecting Claude to StudyPlan

Follow these steps to connect your application.

**Step 1:** Open Claude.

**Step 2:** Navigate to:

`Settings → Connectors`

**Step 3:** Select **Add custom connector**.

**Step 4:** Enter your MCP endpoint:

```text
https://YOUR-APP-URL.onrender.com/mcp
```

**Step 5:** Save the connector.

**Step 6:** Try this prompt:

```text
Create a 4-week Maths study plan for Class 10
student Aarav.

Use day labels like "Week 1 - Mon".

Include revision of:
- Algebra
- Geometry
- Trigonometry
```

**Step 7:** Open your tutor dashboard:

```text
https://YOUR-APP-URL.onrender.com/admin
```

Your newly created study plan should appear there.

---

## 🛠️ Tech Stack

| Technology            | Purpose                   |
| --------------------- | ------------------------- |
| Python                | Core programming language |
| FastAPI               | Backend web framework     |
| SQLite                | Database management       |
| MCP Python SDK        | Claude integration        |
| HTML, CSS, JavaScript | Frontend interface        |
| Uvicorn               | ASGI server               |
| Render                | Cloud deployment          |

### Why MCP?

The Model Context Protocol allows Claude to communicate with external applications through structured tools.

Instead of building an AI chatbot inside StudyPlan, MCP allows Claude to interact directly with the application's functionality.

This keeps the application lightweight and avoids maintaining a separate AI infrastructure.

---

## 📂 Project Structure

```text
StudyPlan/
│
├── main.py                 # FastAPI application
├── requirements.txt        # Project dependencies
├── README.md               # Project documentation
│
├── templates/              # HTML templates
│   ├── admin.html          # Tutor dashboard
│   └── plan.html           # Student portal
│
├── static/                 # CSS, JavaScript and assets
│
└── studyplan.db            # SQLite database
```

*Note: The structure above illustrates the intended organization. Adjust it to match your actual project files.*

---

## 🚀 Getting Started

Want to run StudyPlan locally?

Follow these steps.

### 1. Clone the Repository

```bash
git clone YOUR-GITHUB-REPOSITORY-URL
```

```bash
cd StudyPlan
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**

```bash
venv\Scripts\activate
```

**macOS / Linux:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the Application

```bash
python -m uvicorn main:app --reload
```

### 5. Open StudyPlan

| Page            | URL                                                               |
| --------------- | ----------------------------------------------------------------- |
| Tutor Dashboard | [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin)        |
| Student Portal  | [http://127.0.0.1:8000/plan/{id}](http://127.0.0.1:8000/plan/{id) |
| MCP Endpoint    | [http://127.0.0.1:8000/mcp](http://127.0.0.1:8000/mcp)            |

Your local StudyPlan application is now running! 🎉

---

## ☁️ Deploying on Render

StudyPlan can be deployed using Render.

| Configuration        | Value                                           |
| -------------------- | ----------------------------------------------- |
| Build Command        | `pip install -r requirements.txt`               |
| Start Command        | `uvicorn main:app --host 0.0.0.0 --port $PORT`  |
| Environment Variable | `BASE_URL`                                      |
| Environment Value    | Your deployed Render URL without trailing slash |

After deployment, your application will be accessible through its public URL.

### ⚠️ Important Deployment Note

The free Render plan uses an ephemeral filesystem. SQLite data stored there may disappear when the service restarts or redeploys.

For permanent data storage, consider migrating to PostgreSQL or another persistent database.

---

## 🔐 Current Limitations & Future Improvements

StudyPlan is an initial prototype with room to grow.

| Current Limitation      | Planned Improvement            |
| ----------------------- | ------------------------------ |
| No tutor authentication | Secure login and registration  |
| SQLite storage          | Persistent PostgreSQL database |
| Basic progress tracking | Detailed analytics and reports |
| Public student links    | Secure student access          |
| Basic dashboard         | Advanced tutor dashboard       |

### 🔮 Future Roadmap

- [ ] Tutor authentication and authorization.
- [ ] PostgreSQL database integration.
- [ ] Multiple tutor accounts.
- [ ] Student performance analytics.
- [ ] Parent notification system.
- [ ] Downloadable study progress reports.
- [ ] Calendar and reminder integration.
- [ ] Mobile-friendly experience.

---

## 🎯 Who Is StudyPlan For?

| User             | Benefit                                                |
| ---------------- | ------------------------------------------------------ |
| 👨‍🏫 Tutors     | Create and manage personalized study plans.            |
| 🎓 Students      | Follow daily tasks and track progress.                 |
| 👨‍👩‍👧 Parents | Monitor learning progress without constant follow-ups. |

---

## 💡 What Makes StudyPlan Different?

StudyPlan demonstrates how an AI assistant and a traditional web application can work together without embedding AI into the application itself.

It separates responsibilities:

**Claude = Intelligence**

**MCP = Communication**

**StudyPlan = Execution, Storage & Tracking**

This approach reduces infrastructure complexity while giving tutors the flexibility of AI-powered planning and the reliability of a dedicated tracking application.

---

## 🦉 Final Thought

A study plan should be more than a list of tasks.

It should be something students interact with, tutors can manage, and parents can trust.

With StudyPlan, a conversation with Claude becomes an actionable learning journey.

\<p align="center">
&#x20; \<b>Plan Smarter. Learn Better. Track Every Step.\</b>
&#x20; \<br>\<br>
&#x20; 🦉 Built with Python, FastAPI, SQLite & MCP.
\</p>
