# A plain-language guide for new researchers

This guide explains the biology and data terms used in OpenBiology, and points to free resources for learning more. It assumes no biology background.

> **Research use only.** Nothing here or in OpenBiology is medical advice. If you have questions about your own health, talk to a clinician or a genetic counselor.

Original BridgeRNA research: [NASA AI4LS](https://github.com/nasa/AI4LS). OpenBiology is independent and not endorsed by NASA.

---

## 1. The basics in five sentences

1. **DNA** is the instruction book inside almost every cell. The same book is in nearly every cell of your body.
2. A **gene** is one chapter of that book, usually the recipe for one **protein** (a molecular machine, such as an enzyme or a receptor).
3. To use a recipe, the cell copies the gene into **RNA**, a working copy. How many RNA copies a cell makes is that gene's **expression**.
4. Different cells use different recipes. A liver cell and a skin cell share the same DNA but express different genes, so measuring RNA tells you what a cell is *doing*.
5. A **mutation** is a change in the DNA text. Some mutations break or over-activate a protein, and some of those contribute to disease.

## 2. Terms you will see in this project

### Genes and their names

| Term | Plain meaning |
| --- | --- |
| **Gene symbol** | A short human-readable name, e.g. `KRAS`, `SOD2`. Assigned by [HGNC](https://www.genenames.org/). Symbols sometimes change over time. |
| **Ensembl ID** | A stable database code for a gene, e.g. `ENSG00000133703` (KRAS). The `.13` in `ENSG00000133703.13` is a **version** that changes when the gene's annotation is updated. |
| **GENCODE v36** | A specific edition of the human gene catalogue. GDC expression files use v36. Different editions can give the same gene different IDs. That is why 7 genes in our pilot did not map. |
| **PAR_Y** | Some genes sit in regions shared by the X and Y chromosomes ("pseudoautosomal regions"). GENCODE lists a separate Y copy with `_PAR_Y` appended. We remove these copies to avoid counting a gene twice. |
| **Canonical genes / vocabulary** | The fixed list of 15,165 genes that BridgeRNA was trained on, in a fixed order. Input data must be lined up to this list. |

### Measuring expression

| Term | Plain meaning |
| --- | --- |
| **RNA-seq** | A lab method that reads millions of RNA fragments and counts which gene each came from. |
| **Counts** | The raw number of fragments per gene. Longer genes and deeper sequencing produce more counts, so raw counts are hard to compare. |
| **TPM** (transcripts per million) | Counts adjusted for gene length and sequencing depth, so every sample sums to 1,000,000. This makes samples comparable. |
| **log1p(TPM)** | `log(1 + TPM)`. It compresses huge values so that a few very active genes do not dominate. BridgeRNA expects this. |
| **STAR - Counts** | The GDC pipeline that produced our expression files. It names the software (STAR) that matched RNA reads to genes. |

### Samples and patients (TCGA)

| Term | Plain meaning |
| --- | --- |
| **TCGA** | The Cancer Genome Atlas, a large public project that profiled tumors from about 11,000 patients across 33 cancer types. |
| **TCGA-PAAD** | The TCGA pancreatic adenocarcinoma project. |
| **PDAC** | Pancreatic ductal adenocarcinoma, the most common pancreatic cancer. Not every tumor in TCGA-PAAD is PDAC, so histology (microscope review) matters. |
| **GDC** | NCI's Genomic Data Commons, which hosts TCGA data. "Open access" files need no login; "controlled access" files need approval and are never used here. |
| **Case / donor** | One patient. |
| **Sample** | One piece of tissue from a patient (e.g. the tumor, or blood as a normal comparison). |
| **Aliquot** | A tube of DNA or RNA extracted from a sample. DNA and RNA from the same tumor are different aliquots. |
| **Data release** | GDC updates its data periodically. We record the release (e.g. 46.0) so results can be reproduced. |

**Reading a TCGA barcode:** `TCGA-2J-AAB1-01A-11R-A41B-07`

| Part | Meaning |
| --- | --- |
| `TCGA` | Project |
| `2J` | Tissue source site (the hospital or lab) |
| `AAB1` | Participant (the patient, de-identified) |
| `01` | Sample type: `01` primary tumor, `06` metastatic, `10` blood normal, `11` solid tissue normal |
| `A` | Vial |
| `11` | Portion |
| `R` | Analyte: `R` = RNA, `D` = DNA |
| `A41B` | Plate |
| `07` | Sequencing center |

Full reference: [GDC TCGA barcode documentation](https://docs.gdc.cancer.gov/Encyclopedia/pages/TCGA_Barcode/).

### Mutations

| Term | Plain meaning |
| --- | --- |
| **Somatic mutation** | A DNA change acquired in the tumor, not inherited. Found by comparing tumor DNA to the same person's normal DNA (the **matched normal**). |
| **Germline variant** | A DNA difference a person was born with. |
| **MAF file** | Mutation Annotation Format: a table listing one mutation per row. |
| **Masked** | Open-access MAFs have possible germline variants removed to protect privacy. |
| **Wild type** | No mutation in the gene. **Important:** a gene missing from a MAF does *not* prove wild type. The region may not have been sequenced well enough to detect a mutation. |
| **Missense mutation** | One DNA letter change that swaps one amino acid in the protein. |
| **p.G12R** | Protein notation: position 12 changed from glycine (G) to arginine (R). |

## 3. The genes mentioned so far

Short descriptions only. Follow the links for authoritative summaries.

| Gene | What it does (simplified) | Why it appears here |
| --- | --- | --- |
| **KRAS** | A molecular on/off switch that relays "grow" signals inside cells. Some mutations jam it in the "on" position. | KRAS mutations are found in most pancreatic cancers, often at position 12 (G12D, G12V, G12R). Our first benchmark asks whether expression data reflects independently measured KRAS mutation status. |
| **SOD2** | An enzyme in mitochondria that neutralizes harmful oxygen by-products (superoxide). | One of 7 genes not mapped because of an ID difference between gene catalogue editions. |
| **CAST** | Calpastatin, which restrains calpain enzymes that cut other proteins. | Same mapping issue. |
| **PAXX** | Helps repair breaks in both DNA strands (non-homologous end joining). | Same mapping issue. |
| **H2AC19** | One of many genes for histone H2A, a protein that DNA wraps around. | Same mapping issue. |
| **HOMEZ, PRRC2B, FAM174C** | Less well-characterized genes. `FAM` names mean "family with sequence similarity", a placeholder used until a function is known. | Same mapping issue. |
| **SNORA50A** | A small nucleolar RNA, which helps chemically modify other RNAs. It does not make a protein. | Two IDs map to it, which caused a technical collision. It is not in BridgeRNA's vocabulary. |

Look up any gene: [NCBI Gene](https://www.ncbi.nlm.nih.gov/gene), [Ensembl](https://www.ensembl.org/), [GeneCards](https://www.genecards.org/), [UniProt](https://www.uniprot.org/) (proteins), [MedlinePlus Genetics](https://medlineplus.gov/genetics/) (plain language).

## 4. The machine-learning ideas

| Term | Plain meaning |
| --- | --- |
| **Foundation model** | A large model pretrained on many datasets so it can be reused for many tasks. |
| **BridgeRNA** | NASA's RNA-expression foundation model. It turns one sample's 15,165 gene values into a 512-number summary. |
| **Embedding** | That 512-number summary. Similar samples should get similar embeddings. It is a representation, not a diagnosis. |
| **Label** | The answer we are trying to predict (e.g. KRAS mutant vs not). Labels must come from **independent** evidence, here DNA sequencing, not from the expression data itself. |
| **Train/test split** | Fit on one group of patients and evaluate on different patients. Splitting by **donor** prevents the same patient appearing on both sides (leakage). |
| **Baseline** | A simple comparison method, e.g. raw expression with logistic regression, or always guessing the most common class. A fancy model is only interesting if it beats the baselines. NASA's own benchmarks found simple baselines sometimes win. |
| **Balanced accuracy** | Accuracy averaged over classes, so a model cannot look good by always guessing the majority class. |
| **Pretraining overlap** | If test samples were in the model's training data, a good score shows memory, not generalization. |
| **Negative result** | "It didn't work" is a valid, useful finding and is recorded. |

## 5. Free learning resources

### Biology foundations
- [NHGRI Talking Glossary of Genomic and Genetic Terms](https://www.genome.gov/genetics-glossary): short definitions with diagrams.
- [Khan Academy: Biology](https://www.khanacademy.org/science/biology): DNA, gene expression and cell biology from scratch.
- [MedlinePlus Genetics: Help Me Understand Genetics](https://medlineplus.gov/genetics/understanding/): plain-language primer.
- [NCI Dictionary of Cancer Terms](https://www.cancer.gov/publications/dictionaries/cancer-terms).
- [EMBL-EBI Training](https://www.ebi.ac.uk/training/): free online bioinformatics courses.

### Data and analysis
- [GDC Documentation](https://docs.gdc.cancer.gov/) and the [GDC Data Portal](https://portal.gdc.cancer.gov/).
- [cBioPortal](https://www.cbioportal.org/): explore cancer mutations and expression interactively, no coding needed.
- [GTEx Portal](https://gtexportal.org/): normal tissue expression, useful as a healthy reference.
- [Human Protein Atlas](https://www.proteinatlas.org/): where genes and proteins are expressed in tissues and cancers.
- [Bioconductor tutorials](https://bioconductor.org/help/course-materials/) (R) and [scikit-learn user guide](https://scikit-learn.org/stable/user_guide.html) (Python ML).

### Literature
- [PubMed](https://pubmed.ncbi.nlm.nih.gov/) and [Europe PMC](https://europepmc.org/) (many full texts free). Look for review articles when starting a new topic.

## 6. Researching other diseases

See the [cross-disease research roadmap](DISEASE_RESEARCH.md) for psychiatric, hematology, laboratory-data and other research tracks, with proposed benchmarks and access safeguards.

The same workflow applies: define the question, find independent labels, find public expression data, compare against baselines, and record limitations.

| Need | Resources |
| --- | --- |
| **Disease ↔ gene evidence** | [Open Targets Platform](https://platform.opentargets.org/) (used by OpenBiology), [Monarch Initiative](https://monarchinitiative.org/), [GWAS Catalog](https://www.ebi.ac.uk/gwas/) (common diseases) |
| **Disease names and IDs** | [EBI Ontology Lookup Service](https://www.ebi.ac.uk/ols4/) for MONDO and EFO identifiers, which OpenBiology uses |
| **Inherited and rare diseases** | [OMIM](https://www.omim.org/), [Orphanet](https://www.orpha.net/), [NIH GARD](https://rarediseases.info.nih.gov/), [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/) (variant interpretations) |
| **Population genetic variation** | [gnomAD](https://gnomad.broadinstitute.org/) (how common a variant is in the general population) |
| **Other cancers** | GDC and cBioPortal cover TCGA's 33 cancer types plus other studies; [NCI cancer types](https://www.cancer.gov/types) for plain-language background |
| **Public expression datasets for any disease** | [NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/), [ArrayExpress / BioStudies](https://www.ebi.ac.uk/biostudies/arrayexpress), [ARCHS4](https://maayanlab.cloud/archs4/) (uniformly processed GEO data; note BridgeRNA may have been pretrained on it) |
| **Space biology** | [NASA Open Science Data Repository (OSDR)](https://osdr.nasa.gov/bio/) |
| **Pathways (what genes work together)** | [Reactome](https://reactome.org/) |
| **Drugs and targets** | [ChEMBL](https://www.ebi.ac.uk/chembl/), [PubChem](https://pubchem.ncbi.nlm.nih.gov/), [ClinicalTrials.gov](https://clinicaltrials.gov/), [openFDA](https://open.fda.gov/) |

Some resources (e.g. DisGeNET, COSMIC, DrugBank) require registration or have licence restrictions. OpenBiology avoids mandatory accounts, so check terms before using them.

## 7. Good habits

- Write down where every number came from (source, release, date, file hash). OpenBiology does this automatically for its own downloads.
- Treat database associations as **evidence to check**, not proof of cause.
- Look for evidence that *contradicts* your idea, not only evidence that supports it.
- A computational result is a hypothesis until confirmed by independent experiments.
- Never upload private or patient-identifiable data to the repository.
- Ask for review. In OpenBiology, a human decides which hypotheses to pursue.

See [AGENTS.md](../AGENTS.md) for the project's scientific rules and [README.md](../README.md) for current status.
