# Lab Study Agent

A small AI study assistant for our campus lab. Ask it where the lab is, what to bring, or how to get ready when you arrive just before the loan desk closes, and it answers from three local lab records instead of guessing. It can also remember a reminder for you and keep it after a restart.

- **Live walkthrough:** https://htr001.github.io/lab-study-agent/
- **Source:** https://github.com/htr001/lab-study-agent
- **Homepage:** https://htr001.github.io/

The walkthrough page above is a static page on GitHub Pages, because the real app needs a local Python backend and a private API key. The page shows the screens, the steps, and what happens in the code behind each step.

## The problem

Students in my course keep asking the same three questions before a lab session: which room is it, what do I bring, and is the loan desk still open if I arrive at 14:55. The answers sit in three tiny text files that nobody wants to open. A general chatbot answers these badly, because it does not know our room number or our closing time and will happily invent one.

So the useful version is a small agent that (1) decides which record a question needs, (2) reads only that record, and (3) gives the model the record instead of trusting its memory. That is what this project does.

## What it does

| Behaviour | How it works |
|---|---|
| Routes a question | A tiny router prompt must return exactly one word: `room`, `checklist`, `prepare` or `answer` |
| Reads a record | Python checks the word against an allow-list, then reads only the matching file(s) |
| Compares times | The `prepare` route reads the room, the checklist and the loan desk closing time, and asks the model to compare them with the arrival time |
| Saves a reminder | `Remind me to ...` only *proposes* a reminder; it is written to `reminders.txt` after you reply `yes` |
| Keeps reminders | Reminders are reloaded from `reminders.txt` on start, so they survive a restart |
| Serves a chat page | `server.py` is a standard-library HTTP server; the API key stays in the server's environment and never reaches the browser |

If a record file is missing or empty, the app answers "I can't verify the answer. Missing record: ..." instead of guessing.

## Run it

Requires Python 3.10+ and a temporary API key for GBU AILab.

```powershell
cd chatbot
python -m pip install -r requirements.txt
$env:OPENAI_BASE_URL = "https://ailab.gbu.edu.cn/v1"
$env:OPENAI_API_KEY = "YOUR_API_KEY"
$env:OPENAI_MODEL = "deepseek-v4-flash"
python server.py
```

Open **http://localhost:8000/** and try:

```text
Where is the lab?
What should I bring?
How should I get ready for lab if I arrive at 14:55?
Remind me to bring a charger
yes
show reminders
```

Terminal-only versions run with `python python_chatbot.py`, `python agent_v5.py`, `python agent_v6.py` or `python agent_v7.py`.

Never commit your key. The app reads it from the environment, and `reminders.txt` is created locally and is not part of this repository.

## Project structure

| Path | Purpose |
|---|---|
| `chatbot/server.py` | Local web server: serves the page and `POST /api/chat` |
| `chatbot/index.html` | The chat page (plain HTML, CSS and JavaScript, no build step) |
| `chatbot/agent_v7.py` | The final agent: router, allow-listed file reads, reminders |
| `chatbot/agent_v5.py`, `agent_v6.py` | Earlier steps: in-memory reminders, then saved reminders |
| `chatbot/python_chatbot.py` | First working chat loop with a study-coach system message |
| `chatbot/*.txt` | The three lab records the agent is allowed to read |
| `index.html` | Static walkthrough page published with GitHub Pages |

## How it works

1. The page sends `{ "message": ... }` to `POST /api/chat`.
2. `chat_reply()` handles local commands first (`show reminders`, `Remind me to ...`, `yes` / `no`).
3. Everything else goes through the router prompt, which returns one word.
4. Python validates that word against `lab_records`, reads the allowed files, and calls the model again with the record text.
5. The reply is returned as JSON and appended to the conversation, so later turns keep their history.

## What I checked

- Started `server.py` and loaded the page; sent a room question, a checklist question and a `prepare` question with an arrival time.
- Replied `no` to a proposed reminder and confirmed `reminders.txt` was unchanged, then replied `yes` and confirmed the file was updated and the reminder survived a restart.
- Read the earlier versions against the final one to confirm the router allow-list is what actually blocks an unknown route.

## What I would improve

- Add a small test file that runs the router allow-list and the reminder flow without calling the API.
- Show the retrieved record in the UI, so the user can see which file answered the question.
- Support several labs instead of hard-coded single records.
- Replace the fixed closing time with a real schedule file.

## Credits and reuse

- The starting skeleton for the agent came from the course's Week 10 sample file. That starter file is **not** included in this repository; the versions here are the ones I extended.
- Uses the [openai](https://pypi.org/project/openai/) Python SDK (Apache-2.0) against GBU AILab's OpenAI-compatible endpoint (`https://ailab.gbu.edu.cn/v1`). No API key is included; bring your own temporary key.
- The three lab records are my own short notes for this exercise.

## AI assistance disclosure

Built during the course's Week 10 homework, with the Trae IDE agent (DeepSeek-V4.1-Flash) helping to write and explain code. I ran the program, tested the reminder flow, and wrote the records myself. This page and the walkthrough were prepared with AI assistance and reviewed by me.
