"""FastAPI application serving the UI and groundedness evaluation API."""
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from groundedness import check_groundedness

app = FastAPI(title="Groundedness Checker", docs_url="/api/docs", redoc_url=None)
INDEX_FILE = Path(__file__).resolve().parent.parent / "index.html"

class CheckRequest(BaseModel):
    reference_text: str = Field(min_length=1, max_length=100_000)
    answer_text: str = Field(min_length=1, max_length=100_000)

@app.get("/", include_in_schema=False)
async def home():
    return FileResponse(INDEX_FILE, media_type="text/html")

@app.post("/api/check")
async def check(request: CheckRequest):
    return check_groundedness(request.reference_text, request.answer_text).to_dict()

@app.get("/health")
async def health():
    return {"status": "ok"}
