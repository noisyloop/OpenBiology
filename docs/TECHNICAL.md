# OpenBiology — technical reference

This is the full technical record moved from the main [README](../README.md). It keeps the commands, workflow links, verified facts, design plan and validation history.

**Developer and AI agent handoff:** [AGENTS.md](../AGENTS.md) · **New to biology?** [Plain-language guide and learning resources](NEW_RESEARCHERS.md)

An open-source, local-first research platform for exploring diseases, genes, drugs and gene-expression data, built around NASA's open-weight **BridgeRNA** foundation model and public scientific databases.

> **Research use only.** This is not a clinical diagnostic or treatment tool. It produces research hypotheses, not medical advice.

**Status (2026-12-03):** NASA BridgeRNA acquisition, full-bundle integrity verification, native CPU inference and GitHub model publishing all passed. Original pretrained core weights are available in GitHub Releases. GitHub-only inference passed. Initial local backend and dashboard implemented; application tests pending. Cohort pilot failure diagnosed (mutation files list tumor and matched normal samples); tumor-sample linkage, payload format inspection and NASA-vocabulary alignment are implemented and were validated locally on one public pair; the [GitHub Actions rerun passed](https://github.com/noisyloop/OpenBiology/actions/runs/47187087565) (download unchecked); the download-enabled rerun and the biological benchmark are pending.

## Original NASA research and attribution

OpenBiology is an independent research application, not an official NASA product. The pretrained BridgeRNA model and its native inference implementation originate from NASA.

- [NASA AI4LS — original repository](https://github.com/nasa/AI4LS)
- [BridgeRNA — pinned upstream source](https://github.com/nasa/AI4LS/tree/3158f09ff0a47bbc15a263bcd1b4eed066ee67c4/BridgeRNA)
- [Original NASA model distribution](https://huggingface.co/nasa-compbio/NASA-BridgeRNA-Foundation-Model)

Retain upstream authorship, license and notices when redistributing the model.

## How OpenBiology works

![OpenBiology architecture: public evidence and expression data feed human-reviewed research](assets/openbiology-flow.svg)

*Conceptual architecture, not a claim of completed biological validation. Human review controls research decisions; evidence retrieval does not require BridgeRNA. The GDC inventory passed; the technical payload pilot fix awaits a GitHub Actions rerun. Original diagram uses no NASA logos or insignia.*

## Download the model

[Download original NASA BridgeRNA core weights (168.88 MB compressed)](https://github.com/noisyloop/OpenBiology/releases/download/bridgerna-r7hnr92k-core-v1/bridgerna-r7hnr92k-core.tar.gz) · [SHA-256 checksum](https://github.com/noisyloop/OpenBiology/releases/download/bridgerna-r7hnr92k-core-v1/bridgerna-r7hnr92k-core.tar.gz.sha256) · [Release notes](https://github.com/noisyloop/OpenBiology/releases/tag/bridgerna-r7hnr92k-core-v1)

Checkpoint r7hnr92k, 45,593,601 parameters, Apache-2.0. The prerelease includes unchanged core files and original attribution. Optional annotation and Hallmark resources are excluded. The included original manifest describes the full upstream bundle; the current full-bundle verifier cannot validate this subset. Dedicated GitHub archive acquisition and subset verification are implemented; [GitHub-only inference passed](https://github.com/noisyloop/OpenBiology/actions/runs/47171515339).

### Reproduce the successful full-bundle smoke test

From the repository root with Python 3.11:

```bash
python -m pip install huggingface_hub==0.36.0
python -m pip install "nasa-bridgerna @ git+https://github.com/nasa/AI4LS@3158f09ff0a47bbc15a263bcd1b4eed066ee67c4#subdirectory=BridgeRNA"
python scripts/download_model.py --destination models/bridgerna --download
python scripts/smoke_inference.py --bundle models/bridgerna
```

### GitHub-only model installation (verified)

```bash
python scripts/download_model.py --source github --destination models/bridgerna-core --download
python -m pip install "nasa-bridgerna @ git+https://github.com/nasa/AI4LS@3158f09ff0a47bbc15a263bcd1b4eed066ee67c4#subdirectory=BridgeRNA"
python scripts/smoke_inference.py --core --bundle models/bridgerna-core
```

Use a new destination. The installer accepts only expected regular archive files and checks each against the pinned upstream manifest. No Hugging Face account or download is required for this path. Run **BridgeRNA GitHub-only inference** in Actions to validate.

## Run the local application (prototype)

Install the GitHub core model and NASA package using the instructions above, then:

```bash
python -m pip install -r requirements-app.txt
python -m uvicorn local_app:app --app-dir scripts --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. The dashboard accepts a JSON array of 15,165 finite nonnegative log1p(TPM) values in NASA canonical order and returns a 512-dimensional embedding. The CPU model loads on demand and stays resident in the single server process. No account required. The prototype also accepts single-sample human CSV files with header `gene,value`, gene symbols or Ensembl IDs, and TPM or log1p(TPM) values. NASA preprocessing aligns genes and reports mapping losses before inference. CSV integration is awaiting validation; raw counts, mouse inputs, scientific database queries and biological validation remain pending. Keep the server bound to localhost.

## Using NASA's BridgeRNA code

We don't copy or rewrite BridgeRNA. We install NASA's package straight from their GitHub repository, pinned to an exact commit:

```bash
pip install "nasa-bridgerna @ git+https://github.com/nasa/AI4LS@3158f09ff0a47bbc15a263bcd1b4eed066ee67c4#subdirectory=BridgeRNA"
```

- Pinning a commit means NASA's updates never change our results silently; we upgrade on purpose.
- The original model weights are now hosted in [OpenBiology GitHub Releases](https://github.com/noisyloop/OpenBiology/releases/tag/bridgerna-r7hnr92k-core-v1). The upstream full bundle remains on Hugging Face (`nasa-compbio/NASA-BridgeRNA-Foundation-Model`, revision `0e5349c…`). Downloads are explicit and integrity checked.
- NASA's code covers the model only. Everything else here (database connectors, disease search, repurposing workflows, dashboard) is this project's own work.

## 1. Verified facts (checked 2026-12-03)

| Item | Finding | Consequence |
| --- | --- | --- |
| BridgeRNA source | Public on `nasa/AI4LS` `main` (identical BridgeRNA code to branch `bridgerna-release`), package `nasa-bridgerna` 0.1.0.dev0, Apache-2.0 | Pin a git commit |
| Pretrained weights | **Released** on HF `nasa-compbio/NASA-BridgeRNA-Foundation-Model`, revision `0e5349c4fa6dd32ec3eead159a4f7c7a62cb7be1`, checkpoint `r7hnr92k`. Files: `model.pt` (state dict only), `config.json`, `canonical_genes.csv`, `preprocessing.json`, ortholog/exon-length tables, optional `frozen_gtex_hallmark_probe.npz`, `manifest.json` (hashes). Apache-2.0 (per model card; successfully acquired and verified in GitHub Actions) | Model download + verification move into M0 |
| ARCHS4 embeddings | NASA also published BridgeRNA sample embeddings of the ARCHS4 reference collection on HF | Enables "find similar public samples" without re-embedding a corpus; verify license and size before download |
| Integrity gap | NASA's `from_pretrained` downloads only 4 files and does not check `manifest.json` hashes | Our provider downloads at the pinned revision, verifies every file against `manifest.json` and a hash pinned in our config, then loads from the local folder |
| Loader | `from_pretrained()` accepts an HF repo ID **or** a local folder with `model.pt`, `config.json`, `canonical_genes.csv`, `preprocessing.json`; strict gene-order and config checks; `weights_only=True` | We code against this interface now; the real bundle is a drop-in later |
| Preprocessing | `prepare_expression()` (counts/TPM/log1p-TPM, human/mouse, Ensembl or symbols) and the 15,165-gene vocabulary ship in the package, no weights needed | Dataset compatibility audits work today |
| Model I/O | Input: 15,165 genes, natural log1p(TPM), mask token -10. Output: imputed expression and 512-d sample embeddings; optional Hallmark head (50 predicted pathway scores) | These are the only model capabilities we expose |
| HF repo state | 187 MB, 17 files incl. `model.pt` (182 MB), `hallmark_head.json`, `NOTICE`, `ANNOTATION_RESOURCES.md`. Latest commit `5465cc7` (model-card rename) is newer than the card's pinned `0e5349c…` | Pin `0e5349c…`; confirm `model.pt` hash is identical at both revisions |
| Disease predictions | Not provided. Requires training a head (`train_prediction_head.py`) with study-disjoint splits | Treated as a later, opt-in research workflow |
| Public APIs (15) | All are real, anonymous-access services. Not yet reachable from the cloud dev container (network allowlist) | Verify from a local machine or after an allowlist change |

## 2. What NASA's own benchmarks tell us

Read from `BridgeRNA/benchmarks/` (saved reports, 2026-12-03):

| Benchmark | Data | Result that matters for us |
| --- | --- | --- |
| Tissue/cancer classification | TCGA, 9,942 patients, 33 cancer types; GTEx v8 | BridgeRNA macro-F1 0.910 on TCGA, **below** PCA (0.938) and raw expression (0.942) in every fold |
| Cancer survival | TCGA, 32 cancers, linear/MLP Cox heads | Supports frozen embeddings + small heads; pretraining exposure limits generalisation claims |
| Drug response | Cell-line expression + IC50, held-out cell lines | Template for a drug-sensitivity workflow |
| Drug discovery | MS, Crohn's, SLE; space conditions (muscle atrophy, bone loss, radiation) with OSDR validation | Integrated-Gradients gene modules vs. differential expression, mapped to ChEMBL 37 targets. Bridge-only genes recurred across studies more often (43.5% vs 11.7%); DE did better on MS and Crohn's. No drug validated |
| Hallmark retrieval | ARCHS4 embeddings, TCGA profiles | Retrieval of related public samples via predicted Hallmark profiles |

Consequences:
- **Cancer is the first disease area**, because it is where the model is most tested and where open data is easiest to get: GDC serves TCGA STAR counts (with TPM) anonymously.
- **Baselines are always shown next to BridgeRNA results** (PCA and raw log1p-TPM, and DE for gene prioritisation). NASA's results show simpler methods can do better.
- **The repurposing workflow follows NASA's drug-discovery protocol:** Bridge vs DE gene modules, with module sizes, permutation tests and BH correction. Then ChEMBL target mapping, with hub-gene sensitivity reported.
- **ARCHS4 pretraining exposure is a recorded variable.** TCGA/GTEx/GEO samples may have been seen during pretraining, so results on them show reproducibility, not unseen generalisation.
- **DisGeNET (used by NASA) now requires registration**, so it is excluded. We use Open Targets associations instead and say so.

## 3. Guiding decisions

1. **Pinned, verified model.** A `ModelProvider` wraps BridgeRNA. States: `not_downloaded` (default; download is an explicit user action showing the size), `verified` (pinned HF revision, all hashes match `manifest.json` and our pinned values), `local_bundle` (user folder, hashes recorded). The UI shows state, revision and hash at all times. Unit tests use a tiny **randomly initialised test model**, clearly named and unreachable from the UI; real-weight tests run behind `pytest -m model`.
2. **Data layer first.** Most of the platform's value (search, targets, drugs, trials, literature) does not need the model. Build that first.
3. **Every record carries provenance**: source, URL/query, retrieval time, source version/release when exposed, license, and an `evidence_type` from a fixed vocabulary: `experimental`, `curated_association`, `clinical`, `computational_prediction`, `text_mined`, `hypothesis`.
4. **Local-first.** One process, SQLite cache on disk, no accounts, no telemetry. Outbound requests only through a single HTTP client that enforces a host allowlist, per-host rate limits, timeouts, size caps and schema validation.
5. **No LLM in v1.** It avoids prompt-injection risk entirely; retrieved text is displayed, never executed or interpreted as instructions.
6. **Scope discipline.** Ship a narrow, correct vertical slice before adding breadth.

## 4. Architecture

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

## 5. Milestones

Each milestone ends with working, tested code. Times assume part-time work.

### M0: Skeleton and guardrails (first session)
> Network note (2026-12-03): from the cloud dev container, huggingface.co and all 15 API hosts are blocked; only GitHub is reachable. Until that changes, M0 builds the offline parts (skeleton, allowlist client with mocked transport, provenance models, NASA package + preprocessing audit, randomly initialised test model). Live source clients and the real-weight download run on a local machine or after an allowlist change.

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
- **Exit:** JSON profiles for two TCGA cancers first (e.g. lung adenocarcinoma, breast carcinoma), then one non-cancer disease to prove the engine is disease-agnostic; every item tagged with source + evidence type; CSV/JSON export.

### M3: Dashboard v1 (frontend)
Search, disease profile, gene/protein page (Mol* viewer), drug page, trial explorer, literature explorer, network graph, export buttons. Provenance and limitations shown inline on every card. Model panel shows revision, hash and device (CPU/CUDA).
- **Exit:** usable app on `localhost`; Playwright smoke tests.

### M4: Expression datasets and model integration
- Import paths: **GDC/TCGA open-access STAR gene counts** (first), OSDR processed counts, GEO supplementary matrices (TPM/counts where available), user-supplied CSV. Every import produces an audit (genes matched out of 15,165, zero-filled count, ortholog losses, input type).
- Heatmaps and differential-expression basics (with FDR) work **without** the model.
- Model outputs: embeddings, masked imputation, Hallmark scores (labelled "predicted GTEx-standardised rank means", not pathway activity), and nearest-neighbour retrieval against the ARCHS4 embedding set. Revision and hashes recorded in every result.
- Show human/mouse calibration caveat and the gene-coverage audit next to every model output.
- **Exit:** one TCGA project (e.g. TCGA-LUAD) and one OSDR mouse study each go from import to embeddings, imputation and similar-sample retrieval, with provenance; `pytest -m model` passes NASA's parity checks.

### M5: Drug repurposing workspace
- Gene prioritisation as in NASA's drug-discovery benchmark: Bridge Integrated-Gradients module vs matched DE module on identical samples, multiple module sizes, permutation nulls, BH-FDR; report Bridge-only / shared / DE-only partitions.
- A hypothesis object: drug, disease, mechanism claim. Gathers: targets and activities (ChEMBL), target-disease association (Open Targets), pathway overlap (Reactome), current indications, trials, safety (openFDA), supporting and **contradicting** literature.
- Evidence is presented as a checklist with types; no composite "efficacy score". Output is a hypothesis report with explicit limitations.
- Expression-signature reversal (LINCS/CMap) deferred; see section 5.
- **Exit:** reproducible report for a known repurposing case (e.g. a documented example) that cites all sources.

### M6: Validation and reproducibility
- Experiment configs (YAML) + run manifests (inputs, source versions, code commit, model hash, seed).
- Study-disjoint splits, baselines (PCA + logistic regression on log1p-TPM vs. BridgeRNA embeddings), permutation tests, Benjamini-Hochberg FDR, bootstrap CIs.
- Reproduce NASA's **TCGA pan-cancer classification** end-to-end from GDC open data (Bridge vs PCA vs raw, identical folds, macro-F1). Success = matching their published numbers within fold variance, including the result that the baselines win.
- Second: a TCGA survival task (one cancer, out-of-fold C-index with bootstrap CI vs a PCA baseline).
- Docs: README, architecture, API (FastAPI OpenAPI), SECURITY.md, model limitations, attribution/NOTICE.

## 6. Deferred / explicitly out of v1

- **Drug-perturbation signatures (LINCS L1000 / CMap):** large downloads and partially registration-gated. Revisit after M5 with a user decision.
- **Disease classifiers on embeddings:** possible via `train_prediction_head.py`, but only as a user-run experiment with study-disjoint validation, never a built-in "prediction".
- **LLM summarisation:** not in v1.
- **Docker:** optional compose file after M3.

## 7. Security checklist (applies from M0)

- Bind to 127.0.0.1 only; CORS limited to the local frontend origin.
- Host allowlist in `config/allowlist.yaml`; all other egress refused in code.
- No secrets in repo; none needed (all sources anonymous). Optional NCBI API key read from env only.
- Pinned dependencies (lockfile) + `pip-audit` / `npm audit` in CI.
- Model loading: `torch.load(weights_only=True)` (already NASA's default), SHA-256 recorded and checked against a user-pinned value.
- Retrieved HTML/text is sanitised before rendering (no `dangerouslySetInnerHTML` with untrusted content).
- No shell execution or dynamic code from user input or retrieved data.
- Large downloads (datasets, weights) require an explicit user action and show size first.

## 8. Open decisions

1. Where development runs: cloud container (needs allowlist for `huggingface.co` + its file CDN and the 15 API hosts) or local machine. The checkpoint is ~180 MB (45.6M float32 params).
2. Which two TCGA cancers to start with (default proposal: LUAD and BRCA, both in NASA's survival config), and which non-cancer disease second (SLE fits, since NASA's benchmark used it).
3. Whether to include the ARCHS4 embedding set in M4 (check size and license first) or defer it.


## Implementation progress and account-free architecture

No mandatory API keys, accounts, subscriptions or paid AI services. FastAPI is a local Python web framework, not a remote service. Public scientific connectors use anonymous access where supported, with rate limits and SQLite caching. Keep the model resident in memory when practical; GPU acceleration is optional. Offline model inference is a goal; uncached scientific queries require internet access.

- Acquisition: [successful run](https://github.com/noisyloop/OpenBiology/actions/runs/47166849989).
- Integrity: PR #5 merged; [full verification passed](https://github.com/noisyloop/OpenBiology/actions/runs/47167367304).
- Native inference: PR #6 merged; [CPU smoke test passed](https://github.com/noisyloop/OpenBiology/actions/runs/47169666084), producing a finite 1 × 512 embedding from 15,165 synthetic inputs. This is technical validation, not biological accuracy validation.
- Hosting: PR #7 merged; [publishing passed](https://github.com/noisyloop/OpenBiology/actions/runs/47169686961). Core archive omits optional resources; subset verification implemented, execution pending.
- Next: local backend, public connectors, disease evidence, dashboard, expression analysis, drug-target hypotheses and validation.


### Lightweight implementation policy

Plain HTML/JavaScript, local Python and SQLite; no frontend build chain, mandatory cloud services or accounts. CSV import uses NASA's existing preprocessing rather than duplicating biological mapping logic.


## Scientific discovery benchmarks (initial implementation)

Four anonymous public connectors: Ensembl human gene lookup, UniProt reviewed human protein search, Europe PMC literature search, and Open Targets disease-associated targets. Responses are cached in SQLite for 24 hours with request and retrieval provenance. The initial PDAC/KRAS benchmark checks retrieval, not causation or model accuracy.

```bash
python scripts/benchmarks.py --output reports/discovery.json
```

Or run **Scientific discovery benchmarks** in GitHub Actions and download the discovery-evidence artifact. Cases are defined in benchmarks/cases.json. The disease target expectation is evaluated after retrieval, while gene and literature queries are explicitly targeted. Failed checks remain in the report. Human review is required and initially marked pending. Live retrieval passed after the disease identifier correction; dashboard integration is implemented. Biological expression validation remains pending.

Benchmark run 47174555141: Ensembl, UniProt and Europe PMC passed; Open Targets returned null for EFO_0002618. Corrected PDAC identifier to MONDO_0005184 ([official profile](https://platform.opentargets.org/disease/MONDO_0005184)); rerun passed. Per-check diagnostics now appear in Actions logs.

## Local scientific research workspace

The corrected PDAC retrieval benchmark passed in [run 47175458481](https://github.com/noisyloop/OpenBiology/actions/runs/47175458481). Start the existing local application and use Scientific discovery to enter a question and a disease ontology ID, retrieve up to 25 associated targets, inspect Ensembl/UniProt/Europe PMC evidence, and record investigate/defer/reject decisions and notes. Sessions retain the original disease response; reviews are append-only in data/workspace.sqlite (override with OPENBIO_WORKSPACE). Candidate detail responses use the existing expiring cache, not permanent session snapshots. The question is stored, not interpreted by AI. Association scores are not causal probabilities. Keep the server on localhost; no authentication or multi-user support. No new dependencies. [Workspace automated tests passed](https://github.com/noisyloop/OpenBiology/actions/runs/47176130861); browser validation pending.


## Biological expression benchmark protocol

The first reusable evaluator compares frozen BridgeRNA embeddings against a raw-expression baseline and majority-class baseline on an independently labeled binary phenotype. Supply canonical human log1p(TPM) expression and a separate sample manifest with sample_id, group_id, label, split (train/test). Groups must not overlap between train and test. Use independent donor labels, not labels inferred from expression. The first proposed real dataset is TCGA-PAAD with independently measured KRAS mutation labels; acquisition, cohort curation, mapping and class balance review are pending. The evaluator reports balanced accuracy and sample counts; no biological success threshold is assumed. Human review remains pending. Synthetic tests verify mechanics only.

```bash
python -m pip install scikit-learn==1.6.1
python scripts/biological_benchmark.py --expression data/expression.npz --manifest data/samples.csv --output reports/biology.json
```

NPZ keys: expression (samples x 15165), sample_ids (Unicode strings), gene_ids (Unicode strings in canonical bundle order). Use the verified GitHub core bundle. No patient identifiers or private data should be committed. This is a local evaluation, not a clinical classifier.


## TCGA-PAAD cohort preparation

Public source candidates: [GDC PanCanAtlas](https://gdc.cancer.gov/about-data/publications/pancanatlas), [GDC MAF limitations](https://docs.gdc.cancer.gov/Data/File_Formats/MAF_Format/), [cBioPortal TCGA GDC PAAD](https://www.cbioportal.org/study/summary?id=paad_tcga_gdc). Acquire expression and independent mutation evidence from a consistent documented release; do not mix releases without reconciliation. Open-access MAF absence alone does not establish wild type. Review coverage and histology, exclude unknowns, and lock donor-separated splits before evaluation. The public study includes heterogeneous pancreatic tumors; PDAC histology must be reviewed.

The local preparer accepts a curated linear TPM TSV (gene_id followed by TCGA primary tumor sample barcode columns) and CSV with sample_id, mutation_status (mutant/wild_type/unknown), coverage_reviewed, histology_reviewed, label_source, split. Both review flags must be yes to include a sample. It strips numeric Ensembl versions, rejects duplicate genes, checks canonical coverage (default 95%, provisional engineering threshold), applies log1p and records missing genes, input hashes and exclusions.

```bash
python scripts/prepare_cohort.py --tpm data/tpm.tsv --labels data/labels.csv --output data/paad
python scripts/biological_benchmark.py --expression data/paad/expression.npz --manifest data/paad/samples.csv --output reports/paad.json
```

Gene identifiers: NASA's bundle `canonical_genes.csv` is keyed by `gene_symbol` (columns `token_id,gene_symbol` at the pinned commit), not Ensembl. The preparer previously searched for an Ensembl column and would have failed on the real bundle; it now maps unversioned Ensembl IDs with NASA's own ortholog table and `prepare_expression` (TPM denominator preserved, log1p applied by NASA code). Input genes whose NASA symbol is outside the 15,165-gene vocabulary are dropped first and counted in the audit, because GENCODE v36 contains a non-vocabulary collision (two IDs → SNORA50A) that NASA's function otherwise rejects. GENCODE `_PAR_Y` rows must be removed beforehand. Output `gene_ids` follow NASA's `gene_symbol` order, which `biological_benchmark.py` accepts. This is a preparation contract, not an automated dataset downloader or a curated cohort. Source acquisition, independent coverage evidence, histology review, pretraining overlap review and end-to-end execution remain pending. No new mandatory dependencies.

## Public cohort acquisition — inventory stage

Run **Public biological cohort inventory** in Actions, or locally run:

```bash
python scripts/acquire_cohort.py --download --output reports/paad-inventory
```

Queries the [NCI GDC files API](https://api.gdc.cancer.gov/files) for open TCGA-PAAD expression and masked somatic mutation files. Saves original JSON responses, source URLs, SHA-256 hashes, file counts and total advertised bytes. This stage downloads metadata only, not expression matrices or mutation payloads. Review workflow versions, sample/aliquot mappings, file sizes and access before downloading payloads. No mutation labels are inferred. cBioPortal's GDC expression transformation maps Ensembl to Entrez and drops unmapped genes ([upstream documentation](https://github.com/cBioPortal/datahub/blob/master/crdc/gdc/read_tcga_gdc/README.md)); direct GDC expression is preferred for preserving canonical Ensembl identifiers. Live inventory validation pending. [PR #15 automated tests passed](https://github.com/noisyloop/OpenBiology/actions/runs/47177022224).

## Verified cohort payload download

[Inventory run 47177899621 passed](https://github.com/noisyloop/OpenBiology/actions/runs/47177899621): 183 expression files (775,631,754 bytes), 180 mutation files (7,814,555 bytes). These are file counts, not unique patients. Download and extract the inventory artifact. Review its JSON records and create approved.json containing only approved file UUIDs. Run locally:

```bash
python scripts/download_cohort.py --inventory reports/paad-inventory --approved approved.json --max-bytes 800000000 --output data/paad-raw --download
```

The byte limit is an example, not automatic approval. Downloads use UUID filenames, verify advertised size and MD5, and record SHA-256 in an incremental JSONL ledger. No mutation labels are assigned. Actual payload retrieval and sample/aliquot curation remain pending. No new dependencies.

### Technical pilot in GitHub Actions

Run **[Public cohort pilot](https://github.com/noisyloop/OpenBiology/actions/workflows/cohort-pilot.yml)** with download unchecked to retrieve a fresh inventory and produce a tumor-sample linkage report (`selection/linkage.csv`, `selection/linkage-summary.json`, also shown in the job summary). With download checked, it downloads one linked Primary Tumor pair up to 20 MB and runs `inspect_payload.py`. The pair is for technical format and integrity testing only. No biological labels or performance metrics are produced.

**Diagnosis of failed runs [47179092038](https://github.com/noisyloop/OpenBiology/actions/runs/47179092038) and [47179432440](https://github.com/noisyloop/OpenBiology/actions/runs/47179432440)** (both on main `55b4063`, before PR #18; PR #18 was never run). Both failed in `plan_cohort.py` with "No unambiguous pilot pair". The artifacts could not be retrieved from the development container, so the same inventory query was reproduced against the live GDC API (Data Release 46.0, 2026-08-10; same file counts and byte totals as the failed runs). Every one of the 180 masked somatic mutation files lists two samples: the tumor and its matched normal (148 Blood Derived Normal, 31 Solid Tissue Normal, 1 Metastatic tumor with blood normal). The planner required exactly one sample per file, so it discarded all mutation files. PR #18 resolved this by dropping biological matching; this change keeps matching instead.

**Tumor-sample linkage.** The inventory now also records GDC `sample_type`, `tissue_type`, case UUID and associated aliquots, plus the GDC data release. `plan_cohort.py` links STAR - Counts files and MAFs by the GDC tumor sample (for example `TCGA-2J-AAB1-01A`), using explicit metadata rather than barcode parsing. Results against Data Release 46.0:

| Linkage status | Tumor samples |
| --- | --- |
| matched (one expression + one mutation file) | 173 (172 Primary Tumor, 1 Metastatic) |
| expression only | 6 |
| mutation only | 7 |
| ambiguous (multiple files per sample) | 0 |

Four Solid Tissue Normal expression files are excluded. One case (TCGA-HZ-A9TJ) has both a primary (01A) and a metastatic (06A) tumor sample, each linked separately; the donor-level split must keep them together. Linked RNA (`-R-`) and DNA (`-D-`) aliquots are different analytes of the same tumor sample, never the same aliquot. These are metadata counts, not an analysis cohort: histology review, mutation-label review and pretraining-overlap review are still pending.

**Local pilot validation (2026-12-03, development container, not GitHub Actions).** The deterministic pilot pair for TCGA-2J-AAB1-01A (expression `b64533e3-8dbd-4e50-8abe-a5cc52266897`, 4,237,068 bytes; MAF `df2ffc90-5551-449a-97ba-d4653a5fb0b1`, 25,544 bytes) downloaded with matching GDC size and MD5. SHA-256 values were `f422628a…843e` and `94b1a553…3aa2`. Observed formats:
- Expression: GDC STAR augmented gene counts (`# gene-model: GENCODE v36`), 4 `N_*` summary rows, 60,660 gene rows including 44 `_PAR_Y` copies (all zero TPM), and linear `tpm_unstranded` summing to 1e6. The file itself contains no sample identifier, so linkage relies on GDC metadata.
- Mutation: GDC MAF `gdc-1.0.0`, `gdc-2.0.0-aliquot-merged-masked`, 140 columns, 68 records. The header tumor/normal aliquot UUIDs and all record barcodes agree with GDC metadata.
- Alignment with NASA's pinned vocabulary: 15,158 of 15,165 canonical genes matched. Seven genes (CAST, FAM174C, H2AC19, HOMEZ, PAXX, PRRC2B, SOD2) are expressed in the file but carry GENCODE v36 Ensembl IDs that differ from those in NASA's mapping table, so they are zero-filled and listed in the audit. Whether to add a symbol fallback is a protocol decision for human review and has not been applied.

```bash
python scripts/acquire_cohort.py --download --output reports/inventory
python scripts/plan_cohort.py --inventory reports/inventory --output reports/selection
python scripts/download_cohort.py --inventory reports/inventory --approved reports/selection/pilot.json --max-bytes 20000000 --output reports/pilot --download
python scripts/inspect_payload.py --inventory reports/inventory --downloads reports/pilot --output reports/pilot-format.json --tpm-tsv reports/pilot-tpm.tsv
```

`inspect_payload.py` re-checks SHA-256 against the download ledger, validates both formats, cross-checks MAF aliquots against GDC metadata and optionally writes a linear TPM TSV (PAR_Y excluded) in the `prepare_cohort.py` input format. It reports MAF records as file content only: no mutation label is assigned, and the absence of a record is not wild type.

**Next human actions.**
1. Rerun the Public cohort pilot with download unchecked, then checked, and compare the job summary with the table above.
2. Decide on PR #18, which this change supersedes.
3. Review the linkage and approve, or decline, a scaled download of the 172 linked Primary Tumor pairs (about 730 MB expression, under 8 MB MAF).
4. Then curate KRAS labels with coverage and histology review before any benchmark.

Not yet done: `prepare_cohort.py` end to end with the real bundle (GitHub release asset downloads are blocked in the development container), KRAS label curation, histology review and the biological benchmark.
