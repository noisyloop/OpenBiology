"""Local research-only application. Run from the repository root."""
import os
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from download_model import verify_bundle

app = FastAPI(title="OpenBiology", version="0.1.0")
bundle = Path(os.environ.get("OPENBIO_MODEL", "models/bridgerna-core"))
lock = Lock()
model = None


class Expression(BaseModel):
    log1p_tpm: list[float] = Field(min_length=15165, max_length=15165)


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
