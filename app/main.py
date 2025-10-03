from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from .logger import get_logger
import time

log = get_logger()
app = FastAPI(title="Paperly POC")

# In-memory stores
PAPERS: Dict[str, dict] = {}
RANKING: Dict[str, int] = {}

class Paper(BaseModel):
    paper_id: str
    authors: List[str] = Field(default_factory=list)
    abstract: str = ""
    citations: List[str] = Field(default_factory=list)

@app.post("/paper")
def upsert_paper(paper: Paper):
    t0 = time.perf_counter()
    PAPERS[paper.paper_id] = paper.dict()
    # inicializa ranking si no existe
    RANKING.setdefault(paper.paper_id, 0)
    dt = (time.perf_counter() - t0) * 1000
    log.info("paper_upserted", paper_id=paper.paper_id, ms=round(dt, 3))
    return {"ok": True, "ms": dt}

@app.get("/paper/{paper_id}")
def get_paper(paper_id: str):
    if paper_id not in PAPERS:
        raise HTTPException(404, "paper not found")
    log.info("paper_fetched", paper_id=paper_id)
    return PAPERS[paper_id]

@app.post("/rank")
def add_citation(paper_id: str):
    if paper_id not in PAPERS:
        raise HTTPException(404, "paper not found")
    RANKING[paper_id] = RANKING.get(paper_id, 0) + 1
    log.info("paper_cited", paper_id=paper_id, count=RANKING[paper_id])
    return {"paper_id": paper_id, "citations": RANKING[paper_id]}

@app.get("/ranking")
def get_ranking(top: Optional[int] = None):
    ordered = sorted(RANKING.items(), key=lambda kv: kv[1], reverse=True)
    if top:
        ordered = ordered[:top]
    log.info("ranking_fetched", size=len(ordered))
    return [{"paper_id": k, "citations": v} for k, v in ordered]
