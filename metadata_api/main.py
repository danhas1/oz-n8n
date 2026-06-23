from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, List
from docx import Document
import uuid
import datetime

app = FastAPI()


class GeminiResult(BaseModel):
    summary: str
    classification: str
    sentiment: str
    confidence_score: float
    entities: Dict[str, List[str]]


class DocxRequest(BaseModel):
    file_path: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/categories")
def categories():
    return {
        "categories": [
            "research-paper",
            "literature-review",
            "thesis",
            "technical-report",
            "other"
        ]
    }


@app.post("/extract-docx")
def extract_docx(data: DocxRequest):

    doc = Document(data.file_path)

    text = "\n".join(
        paragraph.text
        for paragraph in doc.paragraphs
        if paragraph.text.strip()
    )

    return {
        "text": text
    }


@app.post("/sensitivity")
def sensitivity(data: GeminiResult):

    entities_text = str(data.entities).lower()

    confidential_keywords = [
        "salary",
        "budget",
        "ssn",
        "passport",
        "confidential"
    ]

    for keyword in confidential_keywords:
        if keyword in entities_text:
            return {"sensitivity": "confidential"}

    return {"sensitivity": "internal"}


@app.post("/enrich")
def enrich(data: GeminiResult):

    dept_map = {
        "research-paper": "Research",
        "literature-review": "Research",
        "thesis": "Academic",
        "technical-report": "Engineering",
        "other": "General",
        "Computer Science Research": "Research"
    }

    department = dept_map.get(
        data.classification,
        "General"
    )

    entities_text = str(data.entities).lower()

    sensitivity = "internal"

    confidential_keywords = [
        "salary",
        "budget",
        "ssn",
        "passport",
        "confidential"
    ]

    for keyword in confidential_keywords:
        if keyword in entities_text:
            sensitivity = "confidential"

    routing_tag = (
        "needs-review"
        if data.confidence_score < 0.7
        else "auto-approved"
    )

    return {
        "document_id": str(uuid.uuid4()),
        "processed_at": datetime.datetime.utcnow().isoformat(),
        "summary": data.summary,
        "classification": data.classification,
        "sentiment": data.sentiment,
        "confidence_score": data.confidence_score,
        "department": department,
        "sensitivity": sensitivity,
        "routing_tag": routing_tag
    }