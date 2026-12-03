# OpenBio Discovery: Implementation Plan

Status: draft v2, 2026-12-03 (updated: weights released). A research platform, not a clinical tool.

## 1. Verified facts (checked 2026-12-03)

| Item | Finding | Consequence |
| --- | --- | --- |
| BridgeRNA source | Public on `nasa/AI4LS` `main` (identical BridgeRNA code to branch `bridgerna-release`), package `nasa-bridgerna` 0.1.0.dev0, Apache-2.0 | Pin a git commit |
| Pretrained weights | **Released** on HF `nasa-compbio/NASA-BridgeRNA-Foundation-Model`, revision `0e5349c4fa6dd32ec3eead159a4f7c7a62cb7be1`, checkpoint `r7hnr92k`. Files: `model.pt` (state dict only), `config.json`, `canonical_genes.csv`, `preprocessing.json`, ortholog/exon-length tables, optional `frozen_gtex_hallmark_probe.npz`, `manifest.json` (hashes). Apache-2.0 (per model card; not yet fetched from the dev container, which blocks huggingface.co) | Model download + verification move into M0 |
| ARCHS4 embeddings | NASA also published BridgeRNA sample embeddings of the ARCHS4 reference collection on HF | Enables "find similar public samples" without re-embedding a corpus; verify license and size before download |
| Integrity gap | NASA's `from_pretrained` downloads only 4 files and does not check `manifest.json` hashes | Our provider downloads at the pinned revision, verifies every file against `manifest.json` and a hash pinned in our config, then loads from the local folder |
| Loader | `from_pretrained()` accepts an HF repo ID **or** a local folder with `model.pt`, `config.json`, `canonical_genes.csv`, `preprocessing.json`; strict gene-order and config checks; `weights_only=True` | We code against this interface now; the real bundle is a drop-in later |
| Preprocessing | `prepare_expression()` (counts/TPM/log1p-TPM, human/mouse, Ensembl or symbols) and the 15,165-gene vocabulary ship in the package, no weights needed | Dataset compatibility audits work today |
| Model I/O | Input: 15,165 genes, natural log1p(TPM), mask token -10. Output: imputed expression and 512-d sample embeddings; optional Hallmark head (50 predicted pathway scores) | These are the only model capabilities we expose |
| Disease predictions | Not provided. Requires training a head (`train_prediction_head.py`) with study-disjoint splits | Treated as a later, opt-in research workflow |
| Public APIs (15) | All are real, anonymous-access services. Not yet reachable from the cloud dev container (network allowlist) | Verify from a local machine or after an allowlist change |

## 2. Guiding decisions

1. **Pinned, verified model.** A `ModelProvider` wraps BridgeRNA. States: `not_downloaded` (default; download is an explicit user action showing the size), `verified` (pinned HF revision, all hashes match `manifest.json` and our pinned values), `local_bundle` (user folder, hashes recorded). The UI shows state, revision and hash at all times. Unit tests use a tiny **randomly initialised test model**, clearly named and unreachable from the UI; real-weight tests run behind `pytest -m model`.
2. **Data layer first.** Most of the platform's value (search, targets, drugs, trials, literature) does not need the model. Build that first.
3. **Every record carries provenance**: source, URL/query, retrieval time, source version/release when exposed, license, and an `evidence_type` from a fixed vocabulary: `experimental`, `curated_association`, `clinical`, `computational_prediction`, `text_mined`, `hypothesis`.
4. **Local-first.** One process, SQLite cache on disk, no accounts, no telemetry. Outbound requests only through a single HTTP client that enforces a host allowlist, per-host rate limits, timeouts, size caps and schema validation.
5. **No LLM in v1.** It avoids prompt-injection risk entirely; retrieved text is displayed, never executed or interpreted as instructions.
6. **Scope discipline.** Ship a narrow, correct vertical slice before adding breadth.

## 3. Architecture

```
frontend/  React + TypeScript (Vite)  ──HTTP (localhost only)──┐
                                                               ▼
backend/openbio/
  api/            FastAPI routers (search, disease, drug, trials, literature, datasets, model, export)
  sources/        one client per public API (pure: request -> validated pydantic model)
  net/            allowlisted HTTP client, rate limiter, cache (SQLite), response validation
  normalize/      ID mapping (Ensembl, HGNC symbol, UniProt, ChEMBL, PubChem CID, EFO/MONDO, Reactome)
  evidence/       Evidence & Provenance models, evidence-type vocabulary
  model/          ModelProvider around nasa-bridgerna; integrity checks; inference jobs
  analysis/       stats (SciPy/statsmodels): tests, FDR, CIs; experiment configs
  reports/        Markdown/HTML report + CSV/JSON export, always including provenance
config/           allowlist.yaml, rate_limits.yaml, experiment configs
tests/            unit (recorded fixtures, no network), contract (opt-in live), security
```

Storage: SQLite for cache and project data. Revisit DuckDB only if expression matrices need SQL analytics; matrices themselves go to Parquet files.

Visual libraries: Plotly (heatmaps, plots), Cytoscape.js (disease-gene-drug graphs), Mol* (AlphaFold/PDB structures).

## 4. Milestones

Each milestone ends with working, tested code. Times assume part-time work.

### M0: Skeleton and guardrails (first session)
- Python project (`pyproject.toml`, pinned lockfile via `uv`), FastAPI app with `/health`, `/sources`.
- Allowlisted HTTP client + SQLite cache + rate limiter, with tests showing that a non-allowlisted host is refused.
- `Provenance` / `Evidence` models.
- Two source clients end-to-end with recorded fixtures: **Ensembl** (gene lookup) and **UniProt** (protein).
- `nasa-bridgerna` installed (pinned to a commit); `ModelProvider` with explicit download at revision `0e5349c…`, `manifest.json` verification, and a CPU smoke test (embed one sample, NASA's parity check).
- Dataset compatibility check via the `prepare_expression` audit.
- CI: ruff, pytest, pip-audit.
- **Exit:** `pytest` green offline; `openbio gene BRCA1` returns normalised Ensembl+UniProt records with provenance; `openbio model verify` reports matching hashes and produces a 512-d embedding on CPU.

### M1: Data layer, remaining sources
Order chosen so each step unlocks a feature:
1. Open Targets (disease-target associations, disease search via EFO/MONDO)
2. ChEMBL (drugs, mechanisms, activities) + PubChem (compound IDs, properties)
3. ClinicalTrials.gov v2
4. Europe PMC + NCBI E-utilities (PubMed, GEO search)
5. Reactome (pathways) + AlphaFold DB (structure URLs)
6. openFDA (labels, adverse-event counts; **not** incidence rates)
7. NASA OSDR + GDC (expression dataset discovery)

Per source: documented endpoints, license/attribution note in `docs/SOURCES.md`, response schema, fixtures, an opt-in live contract test.
- **Exit:** every source returns validated, provenance-tagged records; live contract tests pass from a local machine.

### M2: Disease research engine (backend)
- Universal search: disease name -> EFO/MONDO; gene symbol/Ensembl ID; Reactome pathway.
- Disease profile: associated genes (with Open Targets score and datatype breakdown), proteins, pathways, approved and investigational drugs, trials, literature.
- Cross-database joins via standard IDs only; unmapped items listed, not guessed.
- **Exit:** JSON profile for e.g. "amyotrophic lateral sclerosis", with every item tagged with source + evidence type; CSV/JSON export.

### M3: Dashboard v1 (frontend)
Search, disease profile, gene/protein page (Mol* viewer), drug page, trial explorer, literature explorer, network graph, export buttons. Provenance and limitations shown inline on every card. Model panel shows revision, hash and device (CPU/CUDA).
- **Exit:** usable app on `localhost`; Playwright smoke tests.

### M4: Expression datasets and model integration
- Import paths: OSDR processed counts, GEO supplementary matrices (TPM/counts where available), user-supplied CSV. Every import produces an audit (genes matched out of 15,165, zero-filled count, ortholog losses, input type).
- Heatmaps and differential-expression basics (with FDR) work **without** the model.
- Model outputs: embeddings, masked imputation, Hallmark scores (labelled "predicted GTEx-standardised rank means", not pathway activity), and nearest-neighbour retrieval against the ARCHS4 embedding set. Revision and hashes recorded in every result.
- Show human/mouse calibration caveat and the gene-coverage audit next to every model output.
- **Exit:** an OSDR mouse study and a GEO human study each go from import to embeddings, imputation and similar-sample retrieval, with provenance; `pytest -m model` passes NASA's parity checks.

### M5: Drug repurposing workspace
- A hypothesis object: drug, disease, mechanism claim. Gathers: targets and activities (ChEMBL), target-disease association (Open Targets), pathway overlap (Reactome), current indications, trials, safety (openFDA), supporting and **contradicting** literature.
- Evidence is presented as a checklist with types; no composite "efficacy score". Output is a hypothesis report with explicit limitations.
- Expression-signature reversal (LINCS/CMap) deferred; see section 5.
- **Exit:** reproducible report for a known repurposing case (e.g. a documented example) that cites all sources.

### M6: Validation and reproducibility
- Experiment configs (YAML) + run manifests (inputs, source versions, code commit, model hash, seed).
- Study-disjoint splits, baselines (PCA + logistic regression on log1p-TPM vs. BridgeRNA embeddings), permutation tests, Benjamini-Hochberg FDR, bootstrap CIs.
- One public benchmark reproduced end-to-end, chosen from NASA's benchmark suite.
- Docs: README, architecture, API (FastAPI OpenAPI), SECURITY.md, model limitations, attribution/NOTICE.

## 5. Deferred / explicitly out of v1

- **Drug-perturbation signatures (LINCS L1000 / CMap):** large downloads and partially registration-gated. Revisit after M5 with a user decision.
- **Disease classifiers on embeddings:** possible via `train_prediction_head.py`, but only as a user-run experiment with study-disjoint validation, never a built-in "prediction".
- **LLM summarisation:** not in v1.
- **Docker:** optional compose file after M3.

## 6. Security checklist (applies from M0)

- Bind to 127.0.0.1 only; CORS limited to the local frontend origin.
- Host allowlist in `config/allowlist.yaml`; all other egress refused in code.
- No secrets in repo; none needed (all sources anonymous). Optional NCBI API key read from env only.
- Pinned dependencies (lockfile) + `pip-audit` / `npm audit` in CI.
- Model loading: `torch.load(weights_only=True)` (already NASA's default), SHA-256 recorded and checked against a user-pinned value.
- Retrieved HTML/text is sanitised before rendering (no `dangerouslySetInnerHTML` with untrusted content).
- No shell execution or dynamic code from user input or retrieved data.
- Large downloads (datasets, weights) require an explicit user action and show size first.

## 7. Open decisions

1. Where development runs: cloud container (needs allowlist for `huggingface.co` + its file CDN and the 15 API hosts) or local machine. The checkpoint is ~180 MB (45.6M float32 params).
2. First showcase disease for M2 (ALS, type 2 diabetes, lupus, or a cancer).
3. Whether to include the ARCHS4 embedding set in M4 (check size and license first) or defer it.
