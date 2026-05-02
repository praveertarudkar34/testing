# ResumifyAi — AI Resume Analyzer

A full-stack resume analyzer with a **Python/Flask** backend and a polished **Vanilla JavaScript** frontend.

## Tech Stack
- **Backend**: Python 3 + Flask
- **Frontend**: Vanilla JS + CSS (no build step)
- **Analysis**: local resume parsing and heuristic scoring (no external AI API required)

## Setup & Run

### 1. Install dependencies
```bash
python -m pip install -r requirement.txt
```

### 2. Run the server
```bash
python app.py
```

### 3. Open in browser
```bash
http://localhost:5050
```

## Deploy
- For simple deployment, use a WSGI server like Gunicorn:
  ```bash
gunicorn app:app --bind 0.0.0.0:8000
```
- On Windows, use a process manager, or deploy to a Linux host/container with the same command.
- To deploy on platforms such as Railway, Render, or Heroku, point the service to `app.py` and install `requirements.txt`.

## Project Structure
```
AI-Resume-Analyzer/
├── app.py              # Flask backend — local resume analyzer
├── index.html          # Frontend — HTML + CSS + JS
└── requirement.txt     # Python dependencies
```

## Features
- 📄 Upload `.pdf`, `.docx`, or paste resume text directly
- 📋 Optional job description for tailored analysis
- 📊 Overall score + ATS compatibility score
- 🔍 Section scoring with targeted notes
- 🏷️ Skills detected + skill gap highlights
- 🔑 Keyword match / missing keyword feedback
- 💡 Improvement suggestions and local report download
- ✨ Clean, responsive UI with local analysis engine
