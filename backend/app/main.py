from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.services import analysis, rules, safety

app = FastAPI(title="Rafiqa API", version="0.1.0")


class Checkin(BaseModel):
    mood: int = Field(ge=1, le=5)
    energy: int = Field(ge=1, le=5)
    sleep_hours: float = Field(ge=0, le=24)
    stress: int | None = Field(default=None, ge=1, le=5)
    loneliness: int | None = Field(default=None, ge=1, le=5)


class PreviewRequest(BaseModel):
    checkins: list[Checkin]  # oldest -> newest


class EpdsRequest(BaseModel):
    answers: list[int]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/recommendations/preview")
def preview(req: PreviewRequest):
    """Stateless demo endpoint so the mobile app can integrate before the database exists."""
    summary = analysis.summarize([c.model_dump() for c in req.checkins])
    recs = rules.recommend(summary, rules.load_catalog())
    return {"summary": summary, "recommendations": recs}


@app.post("/screening/epds")
def epds(req: EpdsRequest):
    return safety.epds_safety_check(req.answers)
