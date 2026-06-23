# Intelligent Cloud Document Analyst

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-Workflow-EA4B71?style=for-the-badge&logo=n8n&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-AI-4285F4?style=for-the-badge&logo=google&logoColor=white)
![Google Sheets](https://img.shields.io/badge/Google_Sheets-Storage-34A853?style=for-the-badge&logo=googlesheets&logoColor=white)
![Gmail](https://img.shields.io/badge/Gmail-Notifications-EA4335?style=for-the-badge&logo=gmail&logoColor=white)
> An automated, AI-powered document processing pipeline that ingests files, extracts text, performs deep analysis via Google Gemini, enriches metadata through a custom FastAPI service, and delivers structured reports — all without manual intervention.

---

## Supported File Types

| Format | Extension | Extraction Method |
|---|---|---|
| Plain Text | `.txt` | Read directly |
| PDF | `.pdf` | PDF text parser |
| Word Document | `.docx` | FastAPI `/extract-docx` endpoint |

---

## Table of Contents

- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Workflow Pipeline](#workflow-pipeline)
- [FastAPI Endpoints](#fastapi-endpoints)
- [Installation](#installation)
- [Running the Project](#running-the-project)
- [Sample Output](#sample-output)
- [Project Structure](#project-structure)
- [Screenshots](#screenshots)
- [Future Improvements](#future-improvements)

---

## Project Overview

The **Intelligent Cloud Document Analyst** is a fully automated, cloud-integrated document processing system built as a university capstone project. It combines no-code workflow automation (n8n), large language model analysis (Google Gemini), and a custom REST API (FastAPI) to create an end-to-end intelligent document pipeline.

Users simply drop a document into a watched folder. The system automatically:

- Detects and reads the file
- Extracts raw text from TXT, PDF, or DOCX formats
- Submits the content to Google Gemini for AI-powered analysis
- Enriches the results through a FastAPI metadata service
- Persists structured results to Google Sheets
- Sends an email notification via Gmail
- Exports `result.json` and `result.md` report files

This project demonstrates real-world integration of automation, AI APIs, and cloud services in a production-style pipeline.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        n8n Workflow Engine                          │
│                                                                     │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────────────┐  │
│  │  File Watch  │───▶│ Text Extract │───▶│   Gemini AI API      │  │
│  │ incoming_docs│    │ TXT/PDF/DOCX │    │  (Analysis & NLP)    │  │
│  └──────────────┘    └──────────────┘    └──────────┬───────────┘  │
│                                                     │              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────▼───────────┐  │
│  │  Gmail Send  │◀───│ Google Sheets│◀───│  FastAPI /enrich     │  │
│  │ Notification │    │   Storage    │    │  Metadata Service    │  │
│  └──────────────┘    └──────────────┘    └──────────────────────┘  │
│                                                     │              │
│                            ┌────────────────────────▼───────────┐  │
│                            │  result.json  +  result.md export  │  │
│                            └────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

**Data Flow Summary:**

1. n8n monitors `incoming_docs/` for new files
2. Text is extracted based on file type
3. Extracted text is sent to the Google Gemini API
4. Gemini returns structured analysis (summary, classification, sentiment, entities, action items, confidence score)
5. Results are posted to the FastAPI `/enrich` endpoint for metadata enrichment
6. Enriched data is written to Google Sheets
7. A Gmail notification is dispatched
8. `result.json` and `result.md` are saved to `incoming_docs/output_docs/`

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Workflow Automation | [n8n](https://n8n.io) | Orchestrates the full pipeline with a visual workflow |
| AI Analysis | [Google Gemini API](https://ai.google.dev) | NLP analysis — summary, sentiment, entities, classification |
| Metadata API | [FastAPI](https://fastapi.tiangolo.com) | Custom REST service for enrichment, sensitivity, and routing |
| Data Model | [Pydantic](https://docs.pydantic.dev) | Request/response validation for the FastAPI service |
| Cloud Storage | [Google Sheets](https://sheets.google.com) | Persistent, queryable storage of all document records |
| Notifications | [Gmail](https://gmail.com) | Email alerts on successful document processing |
| Document Parsing | Python (`python-docx`, `PyPDF2`) | Text extraction from DOCX and PDF files |
| Runtime | Python 3.11+ | Core scripting and API runtime |

---

## Workflow Pipeline

The n8n workflow executes the following steps in sequence:

```
Step 1 — File Trigger
  └── Watches incoming_docs/ for new TXT, PDF, or DOCX files

Step 2 — Text Extraction
  ├── TXT  → read file contents directly
  ├── PDF  → extract text via PDF parser
  └── DOCX → POST to FastAPI /extract-docx endpoint

Step 3 — Gemini AI Analysis
  └── Send extracted text to Gemini with structured prompt
      Returns:
        • summary          — concise document summary
        • classification   — document category
        • sentiment        — positive / neutral / negative
        • entities         — people, organizations, dates, amounts
        • action_items     — tasks or decisions identified
        • confidence_score — model confidence (0.0 – 1.0)

Step 4 — Metadata Enrichment
  └── POST Gemini results to FastAPI /enrich
      Adds:
        • document_id      — unique UUID
        • processed_at     — UTC timestamp
        • department       — mapped from classification
        • sensitivity      — internal / confidential
        • routing_tag      — auto-approved / needs-review

Step 5 — Google Sheets Storage
  └── Append enriched record as a new row

Step 6 — Gmail Notification
  └── Send formatted email with key analysis results

Step 7 — Report Export
  └── Write result.json and result.md to incoming_docs/output_docs/
```

---

## FastAPI Endpoints

The metadata enrichment service runs at `http://localhost:8000`.

### `GET /health`
Health check for the API service.

```json
// Response
{ "status": "ok" }
```

---

### `GET /categories`
Returns the list of valid document classification categories.

```json
// Response
{
  "categories": [
    "research-paper",
    "literature-review",
    "thesis",
    "technical-report",
    "other"
  ]
}
```

---

### `POST /extract-docx`
Extracts plain text from a `.docx` file on disk.

```json
// Request
{ "file_path": "/path/to/document.docx" }

// Response
{ "text": "Extracted paragraph text..." }
```

---

### `POST /sensitivity`
Evaluates sensitivity level based on entity content.

```json
// Request
{
  "summary": "...",
  "classification": "technical-report",
  "sentiment": "neutral",
  "confidence_score": 0.91,
  "entities": { "keywords": ["budget", "Q4"] }
}

// Response
{ "sensitivity": "confidential" }
```

Flagged keywords: `salary`, `budget`, `ssn`, `passport`, `confidential`

---

### `POST /enrich`
Core enrichment endpoint — returns the full enriched metadata record.

```json
// Request
{
  "summary": "This paper explores...",
  "classification": "research-paper",
  "sentiment": "positive",
  "confidence_score": 0.87,
  "entities": {
    "people": ["Dr. Smith"],
    "organizations": ["MIT"],
    "dates": ["2024"],
    "amounts": []
  }
}

// Response
{
  "document_id": "a3f2c1d4-...",
  "processed_at": "2026-06-23T18:45:00.000000",
  "summary": "This paper explores...",
  "classification": "research-paper",
  "sentiment": "positive",
  "confidence_score": 0.87,
  "department": "Research",
  "sensitivity": "internal",
  "routing_tag": "auto-approved"
}
```

**Routing Logic:**

| Confidence Score | Routing Tag |
|---|---|
| ≥ 0.70 | `auto-approved` |
| < 0.70 | `needs-review` |

**Department Mapping:**

| Classification | Department |
|---|---|
| `research-paper` | Research |
| `literature-review` | Research |
| `thesis` | Academic |
| `technical-report` | Engineering |
| `other` | General |

---

## Installation

### Prerequisites

- Python 3.11+
- [n8n](https://docs.n8n.io/hosting/installation/npm/) (self-hosted or cloud)
- A Google Cloud project with:
  - Gemini API key enabled
  - Google Sheets API enabled
  - Gmail API / OAuth credentials configured

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/intelligent-document-analyst.git
cd intelligent-document-analyst
```

### 2. Install Python Dependencies

```bash
pip install -r incoming_docs/requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_google_gemini_api_key
GOOGLE_SHEETS_ID=your_google_sheet_id
GMAIL_SENDER=your_email@gmail.com
GMAIL_RECIPIENT=recipient@gmail.com
```

### 4. Import the n8n Workflow

1. Open your n8n instance
2. Go to **Workflows → Import from File**
3. Select `My workflow 5 (1).json`
4. Connect your Google Sheets, Gmail, and HTTP credentials inside n8n

---

## Running the Project

### Start the FastAPI Metadata Service

```bash
cd metadata_api
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.  
Interactive docs: `http://localhost:8000/docs`

### Activate the n8n Workflow

1. Open n8n and navigate to the imported workflow
2. Toggle the workflow to **Active**
3. n8n will now watch `incoming_docs/` for new files

### Process a Document

```bash
# Drop any supported file into the watched folder
cp my_document.pdf incoming_docs/incoming_docs/
```

The pipeline runs automatically. Check `incoming_docs/output_docs/` for the generated reports.

---

## Sample Output

### `result.json`

The output is an array — one entry per processed document.

```json
[
  {
    "mimeType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "fileName": "report.docx",
    "fileExtension": "docx",
    "fileSize": "13.2 kB",
    "document_id": "9d5b2cf7-23e0-4b85-837f-e7136e17e745",
    "processed_at": "2026-06-23T16:10:29.915263",
    "summary": "Microsoft announced the launch of a new AI platform in 2026 and projected significant growth for its cloud services division.",
    "classification": "Business/Technology Announcement",
    "sentiment": "Positive",
    "confidence_score": 0.95,
    "department": "General",
    "sensitivity": "internal",
    "routing_tag": "auto-approved",
    "entities": {
      "people": [],
      "organizations": ["Microsoft"],
      "dates": ["2026"],
      "amounts": []
    },
    "action_items": [
      "Monitor upcoming details regarding the 2026 AI platform launch.",
      "Analyze the potential impact of cloud service growth on investment strategies."
    ]
  }
]
```

### `result.md`

One section per processed document.

```markdown
# Document Analysis Report

## report.docx

Classification: Business/Technology Announcement
Department: General
Sensitivity: internal
Sentiment: Positive

### Summary

Microsoft announced the launch of a new AI platform in 2026 and projected
significant growth for its cloud services division.

### Action Items

- Monitor upcoming details regarding the 2026 AI platform launch.
- Analyze the potential impact of cloud service growth on investment strategies.
```

### Gmail Notification

```
Subject: [Document Analyst] New Document Processed ✓

Document successfully analysed.

Classification : research-paper
Department     : Research
Sentiment      : positive
Confidence     : 93%
Routing        : auto-approved

View full results in Google Sheets.
```

---

## Project Structure

```
intelligent-document-analyst/
│
├── My workflow 5 (1).json       # n8n workflow definition (import into n8n)
├── README.md
│
├── incoming_docs/               # File processing root
│   ├── requirements.txt         # Python dependencies
│   ├── test.pdf                 # Sample PDF for testing
│   ├── test.txt                 # Sample TXT for testing
│   │
│   ├── incoming_docs/           # Drop documents here — watched by n8n
│   │   ├── test.docx
│   │   ├── test.pdf
│   │   └── test.txt
│   │
│   └── output_docs/             # Generated reports (written by n8n)
│       ├── result.json
│       └── result.md
│
├── metadata_api/                # FastAPI metadata enrichment service
│   └── main.py                  # /health /categories /extract-docx /sensitivity /enrich
│
└── screenshots/                 # Project screenshots for documentation
    ├── Screenshot 2026-06-23 at 20.52.02.png
    ├── Screenshot 2026-06-23 at 20.53.06.png
    └── Screenshot 2026-06-23 at 20.53.41.png
```

---

## Screenshots

### n8n Workflow Overview
![n8n Workflow](screenshots/Screenshot%202026-06-23%20at%2020.52.02.png)

### FastAPI Interactive Docs
![FastAPI Docs](screenshots/Screenshot%202026-06-23%20at%2020.53.06.png)

### Google Sheets Output
![Google Sheets](screenshots/Screenshot%202026-06-23%20at%2020.53.41.png)

---

## Future Improvements

| # | Improvement | Description |
|---|---|---|
| 1 | **Web Dashboard** | Build a React or Streamlit dashboard to visualise document analytics in real time |
| 2 | **Multi-language Support** | Extend Gemini prompts to detect and analyse documents in non-English languages |
| 3 | **OCR Integration** | Add Tesseract OCR support to process scanned image-based PDFs |
| 4 | **Vector Search** | Store document embeddings in a vector database (e.g. Pinecone) for semantic similarity search |
| 5 | **Authentication** | Secure the FastAPI service with OAuth2 / JWT token-based authentication |
| 6 | **Batch Processing** | Support bulk upload and parallel processing of multiple documents simultaneously |
| 7 | **Audit Trail** | Add a full audit log of every pipeline execution with timestamps and status codes |
| 8 | **Docker Deployment** | Containerise the FastAPI service and n8n with Docker Compose for portable deployment |
| 9 | **Slack Integration** | Add a Slack node to n8n for team-channel notifications alongside Gmail |
| 10 | **CI/CD Pipeline** | Integrate GitHub Actions for automated testing and deployment of the API service |

---

<div align="center">

Built with Python · FastAPI · n8n · Google Gemini · Google Sheets · Gmail

*Intelligent Cloud Document Analyst — University Capstone Project*

</div>
