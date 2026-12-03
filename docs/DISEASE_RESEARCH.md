# Disease research expansion

OpenBiology is intended to support research across human diseases, not only cancer. This roadmap complements [the new researcher guide](NEW_RESEARCHERS.md) and the existing pancreatic cancer benchmark. It is a proposed research portfolio, not a claim of validated disease coverage.

## Research tracks

| Track | Example conditions | Initial research question |
| --- | --- | --- |
| Psychiatric | Major depression, bipolar disorder, schizophrenia, anxiety, OCD, PTSD, eating disorders, substance use disorders | Are independently replicated expression or genetic associations detectable after accounting for confounders? |
| Neurodevelopmental | ADHD, autism | Which molecular associations replicate across independent cohorts and relevant developmental stages? |
| Hematology | Sickle cell disease, thalassemia, iron deficiency anemia, other anemias, clotting disorders, leukemia | Can known gene associations or independently measured laboratory phenotypes be recovered? |
| Metabolic and endocrine | Diabetes, obesity, thyroid disease, adrenal disorders, PCOS | Which expression and laboratory associations replicate? |
| Autoimmune | Lupus, rheumatoid arthritis, multiple sclerosis | Can immune expression signatures generalize across cohorts? |
| Neurological | Alzheimer's, Parkinson's, epilepsy, ALS | Can tissue-appropriate molecular signatures replicate? |
| Chronic illness | Long COVID, ME/CFS, fibromyalgia | Which proposed molecular associations survive independent validation? |
| Cardiovascular | Hypertension, heart failure, cardiomyopathy | Can molecular and physiological associations be independently reproduced? |
| Rare and inherited | Cystic fibrosis and other monogenic or understudied conditions | Can known disease-gene relationships be recovered without conflating genotype and expression? |
| Cancer | Pancreatic and other cancers | Continue the existing TCGA benchmark and expand after validation. |

The list is illustrative and extensible. Use stable MONDO/EFO identifiers verified against source ontologies rather than hard-coded guesses.

## Data sources and access

| Resource | Role | Access considerations |
| --- | --- | --- |
| [NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/) | Cross-disease expression studies | Check study-level metadata, units, terms and availability |
| [ArrayExpress](https://www.ebi.ac.uk/biostudies/arrayexpress) | Functional genomics | Check individual study access |
| [PsychENCODE](https://www.psychencode.org/data) | Brain and psychiatric molecular studies | Public processed resources; many individual-level collections require approval |
| [Psychiatric Genomics Consortium](https://www.med.unc.edu/pgc/) | Psychiatric genetic association evidence | Check dataset-specific terms and access |
| [NHANES](https://www.cdc.gov/nchs/nhanes/) | Population laboratory and health measurements | Public-use releases; some variables restricted; account for survey design |
| [TOPMed](https://topmed.nhlbi.nih.gov/) | Heart, lung, blood and sleep multi-omics | Individual-level data generally require approved access |
| [GWAS Catalog](https://www.ebi.ac.uk/gwas/) | Published genetic associations | Check summary-statistic terms |
| [Open Targets](https://platform.opentargets.org/) | Disease-target evidence | Existing connector |
| [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/) | Variant interpretation evidence | Review assertion status and conflicting interpretations |

Prioritize public, permitted, de-identified datasets without mandatory accounts. Do not bypass controlled access. No new connector or download is implemented by this document.

## Separate analytical modalities

- RNA expression: BridgeRNA only after compatible gene mapping, units and preprocessing; compare against simple baselines.
- Laboratory measurements: a separate tabular research pipeline with units, assay methods, missingness, reference metadata and cohort design. CBC, chemistry, ferritin and HbA1c are not RNA expression inputs.
- Genetic variants and GWAS: separate evidence with ancestry, effect sizes, uncertainty and replication. Expression is not a substitute for genotyping.
- Literature and pathways: existing evidence retrieval, provenance and human review.

Psychiatric diagnoses are heterogeneous and cannot be inferred from a single gene or routine blood test. Consider medication, age, sex, ancestry, smoking, comorbidities, tissue, cell composition, batch, postmortem interval and ascertainment. Blood and brain expression are not interchangeable. For laboratory studies, consider fasting, collection time, assay differences, medication, survey weights and label leakage (e.g. predicting anemia defined by the same hemoglobin measurement). Do not use the platform for individual diagnosis or treatment.

## Proposed implementation order

1. Finish the existing TCGA benchmark and record actual results.
2. Add an extensible disease registry with verified ontology IDs, evidence questions, source/access metadata and review status.
3. Add cross-disease retrieval benchmarks: sickle cell disease/HBB, cystic fibrosis/CFTR, and a psychiatric association such as schizophrenia/CACNA1C (association, not a deterministic cause). Verify expected evidence and identifiers before enabling cases.
4. Add a public expression dataset discovery and curation workflow, initially GEO. Select a psychiatric and a hematology cohort with independent labels, compatible expression and donor-separated evaluation.
5. Add a separate public laboratory-data benchmark, initially NHANES, with an independently defined outcome, appropriate survey methods and leakage checks.
6. Compare across diseases and cohorts; record negative results and uncertainty. Require human review before new hypotheses or drug-repurposing work.

Every proposed benchmark needs a question, dataset accession/release, license/access review, label definition, tissue/modality, confounder plan, baseline, evaluation split, metrics, input hashes and human approval. No performance or biological discovery is claimed here.

Original BridgeRNA research: [NASA AI4LS](https://github.com/nasa/AI4LS). OpenBiology is independent and research-only.
