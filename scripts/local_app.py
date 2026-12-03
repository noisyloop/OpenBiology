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
