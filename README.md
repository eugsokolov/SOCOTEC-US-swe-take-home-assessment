# SOCOTEC US Software Engineer — Take Home Assessment

| | |
|---|---|
| **Duration** | You shouldn't spend more than 4 hours. |
| **Submission** | Private GitHub repository |

---

> **Before you start:** Run the app and use it. The work only makes sense once you've seen the system behave.

---

## Overview of the Codebase

InspectorAI is a prototype tool for querying construction inspection documents using natural language. An inspector uploads a report, asks questions about it, and gets AI-generated answers grounded in that document.

The backend is a FastAPI app backed by SQLite. The frontend is a React + Vite single-page app. They talk over a REST API. An LLM (OpenAI) handles the Q&A.

The system is mostly working. There are **four bugs**, two in the backend, two in the frontend. Some will be obvious once you run the app and exercise it. Others only surface when you test specific scenarios. Find them all, fix them, and explain each one in your submission README.

---

## Setup

**Backend**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add your API key
python -m uvicorn main:app --reload
```

**Seed the database** (optional but recommended — loads three sample inspection documents):

```bash
# from the project root, with the venv active
python seed.py
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
```

The app runs at `http://localhost:5173`. The API runs at `http://localhost:8000`.

---

## Your Tasks

### Part 1 — Find and Fix the Bugs

There are four bugs in this codebase. For each one you find:

1. Implement a fix
2. In your submission README, write a short explanation: what was wrong, what broke as a result, and what you changed

The bugs vary in severity and subtlety. Finding all four requires actually exercising the system, not just reading the code. Think about edge cases and multi-step flows, bugs that only appear when you have more than one document, or more than one conversation.

---

### Part 2 — Add Source Attribution

When the AI answers a question, it should identify which document its answer is drawn from. Specifically:

- The AI response should include the name of the source document
- This attribution should be **stored in the database** alongside the AI message
- The frontend should **display the attribution** below the assistant's response

How you implement this is up to you. The interesting decisions are: how do you get reliable attribution from the LLM, what schema changes do you make, and how do you handle cases where an answer draws from multiple documents or none. Document your approach in your README.

---

## Evaluation

| Priority | Area | What we're looking at |
|:---:|---|---|
| 1 | **Debugging** | Did you find all four bugs? Are the explanations precise — do they show you understood *why* each bug existed, not just what line to change? |
| 2 | **Extension quality** | Does source attribution work reliably? What implementation decisions did you make and why? |
| 3 | **Code quality** | Does your code fit the existing style and structure? Are your changes clean or do they introduce new complexity? |
| 4 | **README** | Clear explanations of bug findings and extension decisions. What would you improve with more time? |

---

## Submission

1. Create a **private** GitHub repository and share access with **anguyen777**
2. Include a README with:
   - Bug findings (what was wrong, what broke, what you fixed)
   - Your source attribution approach and the tradeoffs you considered
   - What you'd change or improve with more time
3. Please note that any AI coding tools you used should be documented and justified.

