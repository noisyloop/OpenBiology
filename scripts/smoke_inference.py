"""Synthetic technical smoke test, not biological validation."""
import argparse
from pathlib import Path

from download_model import verify_bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", required=True, type=Path)
    parser.add_argument('--core', action='store_true')
    args = parser.parse_args()
    verify_bundle(args.bundle, core=args.core)
    import numpy as np
    import torch
    from bridgerna import from_pretrained, extract_embeddings

    torch.set_num_threads(2)
    model = from_pretrained(str(args.bundle.resolve()), device="cpu")
    x = np.random.default_rng(42).uniform(0, 5, (1, 15165)).astype(np.float32)
    with torch.inference_mode():
        embedding = np.asarray(extract_embeddings(model, x, batch_size=1))
    if embedding.shape != (1, 512) or not np.isfinite(embedding).all():
        raise RuntimeError("Invalid embedding shape or nonfinite output")
    print("Native NASA CPU inference passed: finite embedding shape", embedding.shape)


if __name__ == "__main__":
    main()
