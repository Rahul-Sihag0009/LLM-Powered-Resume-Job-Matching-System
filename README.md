## LLM-Powered Resume ↔ Job Matching Platform

An end-to-end, production-grade Resume ↔ Job Matching system that uses LLMs, semantic embeddings, and a vector database to match candidates to roles with explainable reasoning and skill-gap analysis.

### Problem Statement

Recruiting pipelines still rely heavily on keyword-based search and manual resume screening. This leads to:

- **Low recall**: Great candidates are missed because they use different wording.
- **Low precision**: Keyword-stuffed resumes surface even when experience is not relevant.
- **No explainability**: Recruiters get a score but not a clear “why”.

This project implements a **semantic, explainable matching engine** where both resumes and job descriptions are embedded into a shared vector space, matched via FAISS, and enriched with structured features like skills and experience.

### Why Keyword Matching Fails

- **Synonyms and paraphrasing**: “Distributed systems” vs “scalable backend services”.
- **Context ignorance**: “Python” in a course vs 5 years of production use.
- **Gaming the system**: Candidates can stuff keywords without true expertise.

Semantic embeddings + structured skill extraction overcome these limitations by:

- Capturing **meaning**, not just exact token overlap.
- Combining **skills, experience, and education** into a unified profile.
- Providing **LLM-generated explanations** and **skill-gap analysis**.

### System Architecture (High-Level)

Text diagram of the core flow:

```text
           +--------------------------+
           |        Resume (PDF)      |
           +--------------------------+
                        |
                        v
           +--------------------------+
           |  Parsing & Normalization |
           +--------------------------+
                        |
                        v
           +--------------------------+
           |  NLP Skill Extraction    |
           +--------------------------+
                        |
                        v
           +--------------------------+        +------------------------+
           |  Embedding Generation    |        |   Job Description      |
           | (SentenceTransformers)   |<-------|  Parsing + Embedding   |
           +--------------------------+        +------------------------+
                        |
                        v
           +--------------------------+        +------------------------+
           |   Metadata (PostgreSQL)  |        | Vector Store (FAISS)   |
           +--------------------------+        +------------------------+
                        |                                  |
                        +--------------+-------------------+
                                       v
                          +---------------------------+
                          | Matching & Scoring       |
                          | - Semantic similarity    |
                          | - Skill overlap          |
                          | - Experience relevance   |
                          +---------------------------+
                                       |
                                       v
                          +---------------------------+
                          | Explainability Service    |
                          | - LLM-based reasoning     |
                          | - Skill gaps & strengths  |
                          +---------------------------+
                                       |
                                       v
                          +---------------------------+
                          |   REST API (FastAPI)      |
                          +---------------------------+
```

### Tech Stack

- **Backend**: Python 3.10+, FastAPI, Pydantic, SQLAlchemy
- **LLM & NLP**:
  - SentenceTransformers (or OpenAI embeddings)
  - spaCy for skill extraction and NER
  - Optional: OpenAI / local LLM for natural language explanations
- **Storage**:
  - PostgreSQL for metadata and match logs
  - FAISS for vector similarity search
- **MLOps**:
  - MLflow for experiment tracking and model/version management
  - Structured logging
  - Config-driven architecture via environment variables and YAML
- **Frontend (optional)**:
  - Streamlit app for interactive matching and demo
- **Deployment**:
  - Docker for containerization
  - `docker-compose` for local stack (API + Postgres)

### Project Structure

```text
app/
  api/
    __init__.py
    routes_resume.py
    routes_job.py
    routes_match.py
    routes_health.py
  services/
    __init__.py
    resume_service.py
    job_service.py
    match_service.py
    explanation_service.py
    embedding_service.py
    evaluation_service.py
  models/
    __init__.py
    schemas.py         # Pydantic models
  db/
    __init__.py
    base.py
    session.py
    models.py          # SQLAlchemy ORM models
    repositories.py
  utils/
    __init__.py
    config.py
    logging.py
    parsers.py         # PDF/DOCX parsing
    skills.py          # skill taxonomy & extraction
    faiss_store.py
    mlflow_utils.py
config/
  config.yaml
  logging.yaml
docker/
  Dockerfile
  docker-compose.yml
tests/
  __init__.py
  test_health.py
  test_matching_flow.py
.env.example
requirements.txt
main.py
README.md
```

### Core Features (Implemented in Code)

- **Resume Parsing**
  - Accepts PDF/DOCX/text
  - Normalizes text (encoding, whitespace, page breaks)
- **Skill Extraction**
  - spaCy-based entity and phrase extraction
  - Skill taxonomy + synonym handling
- **Embedding Generation**
  - SentenceTransformers or OpenAI embeddings
  - Embedding versioning stored in metadata
- **Vector Search (FAISS)**
  - Per-entity embedding indexes (resumes, jobs)
  - Top-K similarity search with configurable distance
- **Match Scoring**
  - Composite score from:
    - Semantic similarity
    - Skill overlap (Jaccard / weighted overlap)
    - Experience relevance (years + recency)
- **Explainability**
  - LLM-generated natural language explanation per resume–job pair
  - Highlight matching skills, missing skills, and strengths
- **Evaluation**
  - Offline evaluation module with:
    - Precision@K
    - NDCG@K
  - Comparison of keyword-based vs semantic-only vs hybrid scoring

### API Endpoints

- **POST `/upload_resume`**
  - Accepts file upload (PDF/DOCX/text)
  - Parses, extracts skills, generates embeddings, stores in DB + FAISS
  - Returns `resume_id` and structured summary

- **POST `/upload_job`**
  - Accepts JSON or file with job description
  - Extracts skills, generates embeddings, stores in DB + FAISS
  - Returns `job_id` and structured summary

- **GET `/match/{job_id}`**
  - Returns top-K candidate resumes for a given job
  - Includes scores, skill overlap, and metadata

- **GET `/explain_match/{resume_id}/{job_id}`**
  - Uses LLM to generate a natural language explanation
  - Includes missing skills and suggested improvements

- **GET `/health`**
  - Returns health status of API, DB, FAISS index, and embedding backend

Concrete request/response examples are provided later in this README after the implementation notes.

### Setup Instructions (High-Level)

1. **Clone the repository**
2. **Create and activate a Python 3.10+ virtual environment**
3. **Install dependencies**:
   - `pip install -r requirements.txt`
4. **Set environment variables**:
   - Copy `.env.example` to `.env` and update values
5. **Start services**:
   - With Docker: `docker-compose up --build`
   - Or locally:
     - Start PostgreSQL
     - Run DB migrations (or auto-create tables on first run)
     - `uvicorn main:app --reload`

Detailed instructions, including configuration options and MLflow usage, are included after the code sections.

### Evaluation & Results (Placeholder)

The `evaluation_service` and companion scripts support:

- Loading a labeled dataset of (resume, job, label) tuples
- Running:
  - Keyword-based baseline
  - Semantic-only model
  - Hybrid score (semantic + skills + experience)
- Computing Precision@K and NDCG@K

When you integrate your own data, you can log experiments and metrics to MLflow. Example result tables and plots can be added here once you run the evaluation pipeline.

### Future Improvements

- Add recruiter and candidate dashboards (Streamlit/React).
- Online learning from recruiter feedback (re-rank based on actions).
- Multi-language support with language detection and translation.
- Bias and fairness analysis across demographic groups.
- Active learning loop to curate skill taxonomy and synonyms automatically.


