"""Local research-only application. Run from the repository root."""
import os
from pathlib import Path
from typing import Literal
from threading import Lock

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from download_model import verify_bundle
from expression_import import parse_expression_csv

app = FastAPI(title="OpenBiology", version="0.1.0")
bundle = Path(os.environ.get("OPENBIO_MODEL", "models/bridgerna-core"))
lock = Lock()
model = None


class Expression(BaseModel):
    log1p_tpm: list[float] = Field(min_length=15165, max_length=15165)


class CsvExpression(BaseModel):
    csv: str = Field(max_length=2_000_000)
    input_type: Literal["tpm", "log1p_tpm"] = "tpm"
    gene_id_type: Literal["symbol", "ensembl"] = "symbol"


@app.post("/prepare")
def prepare(data: CsvExpression):
    try:
        genes = parse_expression_csv(data.csv)
        import pandas as pd
        from bridgerna import prepare_expression
        x, audit = prepare_expression(pd.DataFrame([genes]),
                                      input_type=data.input_type,
                                      species="human",
                                      gene_id_type=data.gene_id_type)
        import numpy as np
        from fastapi.encoders import jsonable_encoder
        x = np.asarray(x)
        if x.shape != (1, 15165) or not np.isfinite(x).all():
            raise ValueError("Invalid prepared matrix")
        return {"log1p_tpm": x[0].tolist(), "audit": jsonable_encoder(audit),
                "research_only": True}
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None,
            "bundle_present": (bundle / "model.pt").is_file(),
            "research_only": True}


@app.post("/embed")
def embed(data: Expression):
    global model
    import numpy as np
    x = np.asarray([data.log1p_tpm], dtype=np.float32)
    if not np.isfinite(x).all() or (x < 0).any():
        raise HTTPException(422, "Expected finite nonnegative log1p(TPM)")
    with lock:
        if model is None:
            try:
                verify_bundle(bundle, core=True)
            except (OSError, ValueError, KeyError) as exc:
                raise HTTPException(503, "Install the verified core model first") from exc
            from bridgerna import from_pretrained
            model = from_pretrained(str(bundle.resolve()), device="cpu")
        from bridgerna import extract_embeddings
        import torch
        with torch.inference_mode():
            result = np.asarray(extract_embeddings(model, x, batch_size=1))
        if result.shape != (1, 512) or not np.isfinite(result).all():
            raise HTTPException(500, "Invalid model output")
    return {"embedding": result[0].tolist(), "checkpoint": "r7hnr92k",
            "research_only": True}


@app.get("/", response_class=HTMLResponse)
def home():
    return (Path(__file__).parent / "dashboard.html").read_text(encoding="utf-8")


from discovery import Discovery
from workspace import Workspace


def workspace():
    return Workspace(os.environ.get("OPENBIO_WORKSPACE", "data/workspace.sqlite"))


class ResearchQuestion(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    disease_id: str = Field(pattern=r"^(MONDO|EFO|Orphanet)_[0-9]+$", max_length=40)


class Review(BaseModel):
    gene: str = Field(min_length=1, max_length=80)
    decision: Literal["investigate", "defer", "reject"]
    notes: str = Field(default="", max_length=10000)


@app.get("/research")
def research_list():
    return workspace().list()


@app.post("/research")
def research_create(data: ResearchQuestion):
    try:
        evidence = Discovery().disease_targets(data.disease_id)
        if not evidence["data"]["data"]["disease"]:
            raise HTTPException(404, "Disease identifier not found")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise HTTPException(502, "Disease source unavailable or invalid response") from exc
    return workspace().create(data.question, evidence)


@app.get("/research/{sid}")
def research_get(sid: str):
    try:
        return workspace().get(sid)
    except KeyError as exc:
        raise HTTPException(404, "Session not found") from exc


@app.post("/research/{sid}/review")
def research_review(sid: str, data: Review):
    try:
        return workspace().review(sid, data.gene, data.decision, data.notes)
    except KeyError as exc:
        raise HTTPException(404, "Session not found") from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/research/{sid}/gene/{gene}")
def research_gene(sid: str, gene: str):
    session = research_get(sid)
    disease = session["evidence"]["data"]["data"]["disease"]
    if gene not in [r["target"]["approvedSymbol"] for r in disease["associatedTargets"]["rows"]]:
        raise HTTPException(404, "Candidate not found")
    client = Discovery()
    result = {}
    for name, call in {
        "gene": lambda: client.gene(gene),
        "protein": lambda: client.protein(gene),
        "literature": lambda: client.literature('TITLE_ABS:"' + disease["name"].replace('"', '') + '" AND TITLE_ABS:"' + gene.replace('"', '') + '"'),
    }.items():
        try:
            result[name] = call()
        except (OSError, ValueError, KeyError, TypeError):
            result[name] = {"error": "Source unavailable or invalid response"}
    return result
