# OpenBiology

**Free, open tools for exploring how genes relate to disease, using public scientific data and NASA's BridgeRNA AI model, with a human researcher in charge at every step.**

> **Research use only.** OpenBiology is not a medical tool. It produces research ideas to be checked, not diagnoses or treatment advice.

📘 **New to biology?** Start with the [plain-language guide and learning resources](docs/NEW_RESEARCHERS.md).
🔬 **Researching a disease?** See the [cross-disease research playbook](docs/DISEASE_RESEARCH.md) — psychiatric, blood, metabolic, rare and other conditions, datasets and benchmark protocols.

🔧 **Developer?** See the [technical reference](docs/TECHNICAL.md) and [contributor rules](AGENTS.md).

## Built on NASA's open research

The AI model at the heart of OpenBiology, **BridgeRNA**, was created and openly released by NASA.

- [NASA AI4LS — original repository](https://github.com/nasa/AI4LS)
- [BridgeRNA model on Hugging Face](https://huggingface.co/nasa-compbio/NASA-BridgeRNA-Foundation-Model)

OpenBiology is an independent project. It is not an official NASA product and is not endorsed by NASA. We use NASA's original model and code unchanged and keep their authorship, licence and notices.

## What it does

![How OpenBiology works: public evidence and gene activity data feed human-reviewed research](docs/assets/openbiology-flow.svg)

*Conceptual picture only, not a claim that the biology has been validated.*

1. **Look up the evidence.** Search trusted public databases for a disease and see which genes, proteins and research papers are linked to it.
2. **Read gene activity.** BridgeRNA turns a tissue sample's gene activity (which genes are switched on, and how strongly) into a compact summary that can be compared across samples.
3. **Test ideas fairly.** Check whether the AI actually helps by comparing it against simple methods on real, independently labelled patient data.
4. **Keep a human in charge.** Researchers decide which leads to follow, reject or set aside, and every decision and data source is recorded.

## Principles

- **Free and private:** runs on your own computer, with no accounts, subscriptions or paid AI services.
- **Honest:** failures and contradicting evidence are recorded, never hidden. Results are labelled as predictions until independently confirmed.
- **Traceable:** every result records where its data came from and when.
- **Lightweight:** plain Python, a small local database and a simple web page.

## Where things stand (December 2026)

| Area | Status |
| --- | --- |
| NASA BridgeRNA model downloads, integrity checks and runs on an ordinary computer | ✅ Working |
| Public evidence search (genes, proteins, literature, disease–gene links) | ✅ Working |
| Local research workspace for recording decisions | ✅ Working (browser testing pending) |
| Finding matching tumor gene-activity and mutation data for pancreatic cancer patients | ✅ Working: 173 tumor samples matched in public NCI data |
| First real biology test: does the AI's view of a pancreatic tumor reflect whether its KRAS gene is mutated? | ⏳ Not started; needs human approval to download the full dataset (about 740 MB) and careful checking of the mutation labels |
| Other diseases and AI-assisted hypothesis generation | ⏳ Planned after the first test |

**Important:** no biological discovery or accuracy has been demonstrated yet. So far the project has tested that the software works correctly, not whether the AI's biology is right.

## Try it

You need Python 3.11 or newer. These steps download the NASA model (about 170 MB) and start the app on your own computer:

```bash
python scripts/download_model.py --source github --destination models/bridgerna-core --download
python -m pip install "nasa-bridgerna @ git+https://github.com/nasa/AI4LS@3158f09ff0a47bbc15a263bcd1b4eed066ee67c4#subdirectory=BridgeRNA"
python -m pip install -r requirements-app.txt
python -m uvicorn local_app:app --app-dir scripts --host 127.0.0.1 --port 8000
```

Then open http://127.0.0.1:8000 in your browser. The app only runs on your own machine and is not visible to others.

More detailed instructions, including the cancer data tools, are in the [technical reference](docs/TECHNICAL.md).

## What NASA's own tests tell us

NASA tested BridgeRNA on public cancer and tissue data. In some tasks, such as identifying cancer type, simpler methods did slightly better. That is why OpenBiology always shows results from simple methods alongside the AI, so a fancy result is only trusted if it beats them.

## What's next

1. Confirm the pancreatic cancer data download and file checks on the project's automated test servers.
2. With human approval, download the matched pancreatic cancer data and carefully review the mutation labels.
3. Run the first fair biology test: BridgeRNA against simple methods, on patients the model was not fitted to.
4. Extend to other diseases and genes, and use AI to suggest testable ideas for human review.

## Data sources

Public, free sources, used without accounts: NCI Genomic Data Commons (TCGA cancer data), Ensembl, UniProt, Europe PMC and Open Targets. No private or patient-identifiable data is stored in this project.

## Licence

OpenBiology's code is released under the Apache-2.0 licence ([LICENSE](LICENSE)). The NASA BridgeRNA model is Apache-2.0, © its NASA authors; see the original repository for details.
