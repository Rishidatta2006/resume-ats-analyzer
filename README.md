# Resume ATS Analyzer

An AI-powered web application that analyzes resumes for Applicant Tracking System (ATS) compatibility and delivers actionable feedback to help job seekers improve their chances of passing automated screening.

Built with **Flask**, **spaCy**, and **scikit-learn**, the app provides user authentication, resume upload, scoring, and a dashboard to track analysis history over time.

---

## Features

- **User accounts** — Register, log in, and manage your analysis history
- **Resume upload** — Supports PDF and DOCX files (up to 16 MB)
- **ATS scoring** — Weighted score based on:
  - Format quality (30%)
  - Keyword matching (40%)
  - Section structure (20%)
  - Language and grammar (10%)
- **Job description matching** — Optional job description for targeted keyword analysis
- **Detailed feedback** — Format issues, missing sections, language problems, and recommendations
- **Dashboard** — View recent analyses, statistics, and a 30-day score chart
- **Analysis management** — View and delete past analyses
- **Streamlit demo** — Standalone `app.py` for quick testing without authentication

---

## Prerequisites

- **Python 3.9+**
- **pip** (Python package manager)
- **Java 8+** (optional, required for LanguageTool grammar checking)

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/resume-ats-analyzer.git
cd resume-ats-analyzer
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate   # macOS / Linux
# .venv\Scripts\activate    # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the spaCy language model

```bash
python -m spacy download en_core_web_sm
```

### 5. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set a secure `SECRET_KEY`:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Paste the output as your `SECRET_KEY` value in `.env`.

> **Never commit `.env` to version control.** It is listed in `.gitignore`.

### 6. Run the application

**Option A — startup script (recommended):**

```bash
chmod +x start.sh
./start.sh
```

**Option B — manual:**

```bash
python run.py
```

Open **http://127.0.0.1:5000** in your browser.

---

## Usage

### Web application

1. **Register** a new account at `/register`
2. **Log in** at `/login`
3. **Upload a resume** from the dashboard (PDF or DOCX)
4. Optionally paste a **job description** for keyword matching
5. Review your **ATS score** and detailed feedback
6. Track progress on the **dashboard** over time

### Streamlit demo (no login required)

```bash
pip install streamlit
streamlit run app.py
```

---

## Project Structure

```
.
├── app/
│   ├── __init__.py          # Flask application factory
│   ├── models/              # SQLAlchemy models (User, Analysis)
│   ├── routes/              # Blueprints (auth, analysis, dashboard)
│   ├── templates/           # Jinja2 HTML templates
│   └── utils/               # Resume analysis pipeline
├── resume_analyzer/         # Shared analysis modules (Streamlit demo)
├── migrations/              # Alembic database migrations
├── uploads/                 # User-uploaded resumes (gitignored)
├── config.py                # Application configuration
├── run.py                   # Flask entry point
├── start.sh                 # Setup and run script
├── requirements.txt         # Python dependencies
└── .env.example             # Environment variable template
```

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | Yes (production) | Flask session signing key |
| `DATABASE_URL` | No | Database URI (default: SQLite) |
| `UPLOAD_FOLDER` | No | Resume upload directory (default: `uploads/`) |
| `MAIL_*` | No | SMTP settings for password reset emails |
| `AWS_*` | No | S3 storage (optional, not used by default) |

See `.env.example` for the full list.

---

## Development

### Reset the database

```bash
python reset_db.py
```

### Run tests

```bash
python test_text_extractor.py
python test.py
```

---

## Security Notes

- Set a strong, unique `SECRET_KEY` before deploying to production
- Keep `.env` out of version control
- User uploads and local databases are excluded via `.gitignore`
- Do not commit real resume files or personal data

---

## License

This project is licensed under the [MIT License](LICENSE).

---

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.
