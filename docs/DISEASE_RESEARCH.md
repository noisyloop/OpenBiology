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


## Research playbook for future agents

This is the scientific companion to [AGENTS.md](../AGENTS.md). Read both, the [technical reference](TECHNICAL.md), and the latest benchmark reports before starting. The following is a proposed protocol, not a list of implemented features. No disease is excluded merely because it lacks a known gene or a suitable RNA dataset.

### Extended disease portfolio

| Domain | Additional examples | Relevant evidence and limitations |
| --- | --- | --- |
| Psychiatry | Panic disorder, generalized and social anxiety, phobias, obsessive-compulsive and related disorders, trauma-related disorders, personality disorders, dissociative disorders, psychotic disorders, sleep-wake disorders, addiction, eating disorders | Diagnostic criteria, symptom dimensions, longitudinal outcomes, medication and environment; avoid deterministic genetic explanations |
| Neurodevelopment | Intellectual disability, developmental language disorders, Tourette syndrome, learning disorders | Developmental stage, phenotype definitions, genetic evidence, ascertainment |
| Blood and marrow | B12/folate deficiency, aplastic anemia, hemolytic anemia, G6PD deficiency, myelodysplastic syndromes, platelet disorders, hemophilia, von Willebrand disease, thrombosis | CBC, reticulocytes, iron studies, coagulation assays, variants, marrow/cell composition |
| Immune and inflammatory | Sjögren disease, psoriasis, inflammatory bowel disease, celiac disease, vasculitis, immunodeficiency, allergies, asthma | Immune cell types, inflammation, treatment, flare/remission, tissue |
| Kidney and urinary | Chronic kidney disease, glomerular disorders, polycystic kidney disease | Creatinine, cystatin C, urine albumin, tissue, genotype; avoid outcome-defining lab leakage |
| Liver and digestive | Fatty liver disease, hepatitis, cirrhosis, pancreatitis, irritable bowel syndrome | Liver chemistry, imaging, histology, microbiome, diet and medications |
| Respiratory | COPD, pulmonary fibrosis, pulmonary hypertension, sleep apnea | Lung function, exposure, tissue, oxygenation, sleep studies |
| Cardiovascular | Atherosclerosis, arrhythmias, stroke, inherited cardiomyopathies | Lipids, physiology, imaging, genetic evidence, age and medication |
| Musculoskeletal | Osteoporosis, osteoarthritis, muscular dystrophy, inflammatory myopathy | Imaging, bone density, muscle expression, variants, activity |
| Reproductive and maternal | Endometriosis, infertility, pregnancy-related disorders, menopause-associated conditions | Cycle and pregnancy stage, hormones, tissue, longitudinal context |
| Sensory and dermatologic | Hearing loss, retinal disease, glaucoma, eczema, vitiligo | Tissue-specific evidence, imaging, sensory measurements, exposure |
| Infectious and post-infectious | HIV, tuberculosis, viral hepatitis, post-infectious syndromes | Host-response research using existing public data; distinguish pathogen and host effects |
| Aging and multimorbidity | Frailty, age-related disease combinations, polypharmacy | Longitudinal cohorts, competing risks, medication and survival bias |
| Rare and undiagnosed | Mitochondrial disorders, lysosomal storage disorders, channelopathies, syndromic conditions | Phenotype ontology, variant evidence, small cohorts, family structure |

Use the current disease ontology and accepted clinical terminology, including synonyms and subtypes. Do not force psychiatric, neurodevelopmental or symptom-based conditions into a single molecular mechanism. Include underrepresented populations and understudied conditions when data permit, and record gaps rather than inventing evidence.

### Evidence and dataset resource map

These are candidate resources, not verified connector endpoints or blanket permissions. Check current access, license, API terms, version, citation requirements and dataset-specific consent before use. Public metadata does not imply public individual-level data.

| Resource | Research use |
| --- | --- |
| [MONDO](https://mondo.monarchinitiative.org/) / [OLS](https://www.ebi.ac.uk/ols4/) | Disease identity, synonyms, hierarchy |
| [Human Phenotype Ontology](https://hpo.jax.org/) | Standardized phenotype descriptions |
| [Monarch Initiative](https://monarchinitiative.org/) / [Orphanet](https://www.orpha.net/) | Rare disease and phenotype evidence |
| [ClinGen](https://clinicalgenome.org/) / [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/) | Curated gene-disease and variant evidence, including conflicting assertions |
| [gnomAD](https://gnomad.broadinstitute.org/) | Population variant frequencies; not a disease-free control cohort |
| [GTEx](https://gtexportal.org/) / [Human Protein Atlas](https://www.proteinatlas.org/) | Tissue context and reference expression; check access and comparability |
| [CELLxGENE](https://cellxgene.cziscience.com/) / [Human Cell Atlas](https://www.humancellatlas.org/) | Cell-type expression; not automatically compatible with bulk BridgeRNA |
| [AMP-AD Knowledge Portal](https://adknowledgeportal.synapse.org/) / [ADNI](https://adni.loni.usc.edu/) | Neurodegeneration; registration or approved access may be required |
| [NIMH Data Archive](https://nda.nih.gov/) | Psychiatric and neurodevelopmental cohorts; many data require approval |
| [CDC NHANES](https://www.cdc.gov/nchs/nhanes/) | Public-use laboratory, questionnaire and examination data |
| [CDC NHIS](https://www.cdc.gov/nchs/nhis/) / [MEPS](https://meps.ahrq.gov/) | Population health and healthcare surveys; not expression datasets |
| [LOINC](https://loinc.org/) / [UCUM](https://ucum.org/) | Laboratory observation identifiers and units; check terms |
| [Reactome](https://reactome.org/) / [Gene Ontology](https://geneontology.org/) | Pathways and functional annotations |
| [ChEMBL](https://www.ebi.ac.uk/chembl/) / [ClinicalTrials.gov](https://clinicaltrials.gov/) | Compound-target and trial evidence; not proof of efficacy |
| [PubMed](https://pubmed.ncbi.nlm.nih.gov/) / [Europe PMC](https://europepmc.org/) | Literature, study design, conflicting findings and corrections |

Do not make restricted sources mandatory. Prefer open summary statistics and public-use releases; document when a research question cannot be answered without approved access.

### Agent workflow: from question to reviewed result

1. **Scope:** record disease identifier, subtype, population, tissue, research question and intended outcome. Specify whether the goal is evidence retrieval, association, prediction or replication.
2. **Evidence:** collect supporting and conflicting studies, primary sources, identifiers, retrieval dates, effect estimates and limitations. Distinguish human studies from animal or cell models and computational predictions.
3. **Feasibility:** inventory candidate datasets and access conditions. Verify sample size, independent labels, assay, units, donor identifiers, cohort provenance and overlap with model pretraining. Stop if essential metadata are missing.
4. **Protocol:** predefine inclusion/exclusion, confounders, baseline, split, primary metric, uncertainty, multiple-testing correction and success criteria before examining held-out results.
5. **Human gate:** obtain approval of protocol and download budget. Use small verified pilots before bulk acquisition.
6. **Execution:** preserve raw hashes and source versions; validate schemas; fit transformations on training data only; retain failures and logs.
7. **Evaluation:** compare simple baselines and relevant models on held-out donors; report confidence intervals, class balance, missingness, subgroup limitations and negative results. Use independent cohorts where possible.
8. **Review:** human marks investigate, defer or reject with rationale. Record alternative explanations, replication requirements and next experiment. Do not call a candidate a discovery solely because an AI suggested it.

### Benchmark ladder and proposed starter cases

| Level | Purpose | Example |
| --- | --- | --- |
| 0 | Connector and ontology correctness | Resolve disease and gene identifiers; retrieve provenance |
| 1 | Known evidence retrieval | Sickle cell disease/HBB; cystic fibrosis/CFTR; schizophrenia/CACNA1C association |
| 2 | Dataset and preprocessing integrity | Verify public expression files and laboratory units |
| 3 | Within-cohort biological evaluation | Donor-separated expression benchmark with independent labels |
| 4 | External replication | Repeat on a distinct cohort/site/platform with comparable phenotype |
| 5 | Hypothesis prioritization | Rank candidates using convergent and contradictory evidence; human review |
| 6 | Independent validation | Appropriate external research evidence; no automatic clinical translation |

Additional candidate retrieval cases: G6PD deficiency/G6PD, hereditary hemochromatosis/HFE, familial hypercholesterolemia/LDLR, Huntington disease/HTT, polycystic kidney disease/PKD1, and bipolar disorder/CACNA1C association. These are proposed controls, not executed benchmarks; verify subtype, inheritance, ontology IDs and evidence before adding fixtures. Include negative controls and distinguish causal variants from statistical associations.

### Laboratory research rules

Preserve analyte, specimen, unit, assay, collection timing, fasting status, detection limits and reference metadata. Do not merge incompatible measurements or treat reference intervals as universal. Use survey weights, strata and clusters when required by the source design. Avoid circular labels: a hemoglobin-defined anemia outcome cannot be a meaningful independent prediction target if hemoglobin itself is an input. Routine blood work is not a psychiatric diagnostic test. Do not accept personal identifiable laboratory records into the public repository.

### Psychiatric research rules

Distinguish diagnoses, symptom scales, severity, longitudinal course and treatment exposure. Record diagnostic criteria and ascertainment, medication, comorbidity, substance exposure, sleep, socioeconomic/environmental context and tissue-specific limitations when available. Avoid stigmatizing language, genetic determinism and unsupported causal interpretations. Never use a research embedding to diagnose, predict an individual's behavior or recommend psychiatric medication.

### Reusable research proposal template

Copy this into a new research proposal or machine-readable manifest when a schema is implemented. Unknown fields remain explicitly unknown; do not invent IDs or accessions.

```yaml
research_id: null
status: proposed
disease:
  name: null
  ontology_id: null
  subtype: null
question: null
hypothesis: null
modality: null
population: null
tissue_or_specimen: null
datasets: []
access_and_license_review: pending
independent_label_definition: null
inclusion_exclusion: null
confounders: []
pretraining_overlap: unknown
split_strategy: null
baselines: []
primary_metric: null
uncertainty_method: null
success_criteria: null
download_budget_bytes: null
provenance: []
supporting_evidence: []
contradictory_evidence: []
limitations: []
human_review:
  decision: pending
  rationale: null
next_experiment: null
```

### Handoff and definition of done

For each research track, future agents should maintain a versioned protocol, source inventory, reproducible commands, input hashes, test logs, results (including negative results), limitations and human review record. Keep documentation synchronized with actual implementation. Do not add a disease-specific dependency when a reusable modality adapter suffices. Do not claim a source has been integrated or a disease benchmark passed until verified. Preserve the existing TCGA work; parallel documentation and public evidence research may proceed without disrupting it.
