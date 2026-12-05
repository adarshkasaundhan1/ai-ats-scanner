# AI ATS Scanner & Resume Optimizer

A full-stack AI-powered Applicant Tracking System (ATS) analyzer that evaluates resumes against target job descriptions using semantic matching and Google Gemini, identifies skill gaps, rewrites weak bullet points, and generates downloadable ATS-optimized PDF resumes.

**Live Demo:** [https://ai-ats-scanner.onrender.com](https://ai-ats-scanner.onrender.com)  
**API Docs (Swagger):** [https://ai-ats-scanner.onrender.com/docs](https://ai-ats-scanner.onrender.com/docs)

---

## Features

- **Semantic ATS Match Score:** Extracts text from uploaded PDF resumes and computes cosine similarity against the target job description.
- **Missing Keywords & Action Plan:** Uses the Gemini API to pinpoint missing technical skills and generate a tailored improvement roadmap.
- **Magic AI Bullet Rewriter:** Transforms weak resume bullet points into three stronger, keyword-rich variations.
- **One-Click Optimized PDF Resume:** Rewrites the full resume to organically integrate missing ATS keywords and exports a clean, single-column PDF via `html2pdf.js`.
- **SHA-256 Request Caching:** Hashes `(resume, job_description)` pairs in memory to return repeat scans instantaneously without redundant LLM calls.
- **Database Persistence:** Logs scan results (scores, missing keywords, and action plans) to PostgreSQL on Supabase via SQLAlchemy.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python, FastAPI, Uvicorn, SQLAlchemy, `pg8000` |
| **AI & NLP** | Google Gemini API, Semantic Embeddings (Cosine Similarity), PDF Text Extraction |
| **Frontend** | HTML5, Tailwind CSS, Vanilla JavaScript, `html2pdf.js` |
| **Database** | PostgreSQL (Supabase) |
| **Deployment** | Render |

---

## Project Structure

```text
ai-ats-scanner/
├── frontend/
│   └── index.html          # Single-page UI (drag-and-drop PDF preview, results, PDF export)
├── services/
│   ├── pdf_parser.py       # PDF text extraction
│   ├── matcher.py          # Semantic similarity scoring
│   └── llm_analyzer.py     # Gemini skill-gap analysis, bullet rewriting, resume generation
├── database.py             # SQLAlchemy engine & Supabase session setup
├── models.py               # Database ORM models (ScanRecord)
├── schemas.py              # Pydantic request/response schemas
├── main.py                 # FastAPI routes, caching, and frontend serving
└── requirements.txt        # Python dependencies
