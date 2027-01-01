# Synthetic / Simulated Datasets Presented as Real Patients Audit

1 January 2027 · [Paper-level evidence, queries and file hashes](synthetic_datasets_audit.json)

**Of 18 PubMed Central papers using six explicitly synthetic Kaggle datasets, 6 disclosed the origin and 12 did not.** Among the 12, one explicitly called the test group real patients, ten used patient, clinical record or cohort language, and one described the benchmark without identifying its origin. The last two groups do not establish an explicit claim of real patients.

This targeted sample measures disclosure. It cannot estimate how often this happens across medical machine learning. The same dataset appears in several papers. Synthetic data can support useful experiments, but a score on generated cases alone cannot tell clinicians how well a model works in patients.

## Three checks on the same file

All three papers identify [El Kharoua’s Alzheimer’s Disease Dataset](https://www.kaggle.com/datasets/rabieelkharoua/alzheimers-disease-dataset). Its creator describes it as synthetic and educational. The [version 1 DOI](https://doi.org/10.34740/KAGGLE/DSV/8668279) and the current download yielded identical CSV contents.

1. **Who was tested?** [Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC13128931/) reports 95.12% accuracy in a “verified independent real patient cohort” of 430. The methods split 2,149 Kaggle rows into 1,719 training and 430 test examples. The paper identifies a separate development simulation. The test rows are synthetic too, so this result leaves performance in real patients unknown.
2. **Were people followed over time?** [The TCBiNet paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC13103099/) describes 30-day sequences for 2,149 patients and interprets changes across days. The CSV contains 2,149 unique IDs in 2,149 rows. None of the 35 fields records a visit date or a series of measurements. Constructing windows cannot recover observed follow-up from this file.
3. **Which label is positive?** [The ensemble study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12333869/) calls the source clinical records and reports 64.6% Alzheimer’s cases. The card defines 1 as yes. The file has 760 ones (35.4%) and 1,389 zeros (64.6%). This reverses the descriptive split. It does not establish which coding the training pipeline used.

## Results by source

Each linked card identifies generated data. Counts refer to papers. Row counts refer to the downloaded files, which can differ from earlier releases.

- [Alzheimer’s Disease](https://www.kaggle.com/datasets/rabieelkharoua/alzheimers-disease-dataset) (v1, 2,149 rows) · **8 papers** · 1 disclosed, 7 omitted.
- [Chronic Kidney Disease](https://www.kaggle.com/datasets/rabieelkharoua/chronic-kidney-disease-dataset-analysis) (v1, 1,659 rows) · **2 papers** · 0 disclosed, 2 omitted.
- [Parkinson’s Disease](https://www.kaggle.com/datasets/rabieelkharoua/parkinsons-disease-dataset-analysis) (v1, 2,105 rows) · **1 paper** · 0 disclosed, 1 omitted.
- [Diabetes Health](https://www.kaggle.com/datasets/rabieelkharoua/diabetes-health-dataset-analysis) (v1, 1,879 rows) · **1 paper** · 0 disclosed, 1 omitted.
- [Sleep Health and Lifestyle](https://www.kaggle.com/datasets/uom190346a/sleep-health-and-lifestyle-dataset) (v2, 374 rows) · **2 papers** · 1 disclosed, 1 omitted.
- [Healthcare Dataset](https://www.kaggle.com/datasets/prasad22/healthcare-dataset) (v2, 55,500 rows) · **4 papers** · 4 disclosed, 0 omitted.

All four studies using Prasad Patil’s Healthcare Dataset disclosed the simulation. The highest number of omissions came from the Alzheimer’s file, with seven in eight papers. A current card establishes the source description available at audit time. It cannot show what an author saw on a particular date.

## Evidence by paper

The links lead to PMC full text and DOI records. The [JSON](synthetic_datasets_audit.json) includes the exact section, a short searchable excerpt and the source link for each classification.

### Explicit real-patient claim

- **Alzheimer’s Disease** · [PMC13128931](https://pmc.ncbi.nlm.nih.gov/articles/PMC13128931/) · [Scientific Reports (2026)](https://doi.org/10.1038/s41598-026-43707-1) · Table 6 reports 95.12% accuracy in 430 real patients. All 430 test examples came from the 2,149 synthetic records. Patient performance remains unknown.

### Patient or cohort language without source disclosure

- **Alzheimer’s Disease** · [PMC13103099](https://pmc.ncbi.nlm.nih.gov/articles/PMC13103099/) · [Scientific Reports (2026)](https://doi.org/10.1038/s41598-026-43382-2) · The model reportedly tracks dementia over 30-day intervals in 2,149 patients. The cited file has one row per ID and no visit dates. It cannot supply observed patient trajectories.
- **Alzheimer’s Disease** · [PMC12333869](https://pmc.ncbi.nlm.nih.gov/articles/PMC12333869/) · [Alzheimer's & Dementia: Diagnosis, Assessment & Disease Monitoring (2025)](https://doi.org/10.1002/dad2.70162) · The paper describes clinical records from 2,149 patients and reports 64.6% positive. The synthetic file codes 760 as positive (35.4%). The 64.6% share is negative. This checks the description only.
- **Alzheimer’s Disease** · [PMC11674285](https://pmc.ncbi.nlm.nih.gov/articles/PMC11674285/) · [Diagnostics (2024)](https://doi.org/10.3390/diagnostics14242770) · The study describes medical data from 2,149 patients. The source rows are simulated. Separate synthetic tests of training time do not explain their origin.
- **Alzheimer’s Disease** · [PMC12680758](https://pmc.ncbi.nlm.nih.gov/articles/PMC12680758/) · [Scientific Reports (2025)](https://doi.org/10.1038/s41598-025-28221-0) · DeepALZNET describes a clinical branch trained on patient records. That branch uses synthetic rows. The MRI sources were outside this check.
- **Alzheimer’s Disease** · [PMC12845566](https://pmc.ncbi.nlm.nih.gov/articles/PMC12845566/) · [Tomography (2025)](https://doi.org/10.3390/tomography12010004) · The clinical dataset is described as 2,149 patients with or without dementia. The counts describe generated labels. This check excludes the imaging dataset.
- **Alzheimer’s Disease** · [PMC13514911](https://pmc.ncbi.nlm.nih.gov/articles/PMC13514911/) · [Life (2026)](https://doi.org/10.3390/life16081324) · The study compares frailty and dementia classification and counts 760 subjects with Alzheimer’s. Those 760 are positive labels in a synthetic table. The frailty data are separate.
- **Chronic Kidney Disease** · [PMC13359756](https://pmc.ncbi.nlm.nih.gov/articles/PMC13359756/) · [Diagnostics (2026)](https://doi.org/10.3390/diagnostics16132000) · The second dataset is described as kidney health records for 1,659 patients. Those rows are simulated. Oversampling is a separate step and the first dataset is outside this check.
- **Chronic Kidney Disease** · [PMC13739112](https://pmc.ncbi.nlm.nih.gov/articles/PMC13739112/) · [PLOS One (2026)](https://doi.org/10.1371/journal.pone.0362320) · The study describes transfer between patient populations, with 90% of the Kaggle target held out. The target is synthetic. Its holdout tests transfer to that simulation. The paper describes the analysis as exploratory.
- **Parkinson’s Disease** · [PMC12383348](https://pmc.ncbi.nlm.nih.gov/articles/PMC12383348/) · [Bioengineering (2025)](https://doi.org/10.3390/bioengineering12080845) · The study contrasts Parkinson’s classifiers with and without overt symptoms in 2,105 patients. Both comparisons use generated rows. Simulating early detection by removing features is a separate operation.
- **Diabetes Health** · [PMC13538591](https://pmc.ncbi.nlm.nih.gov/articles/PMC13538591/) · [Scientific Reports (2026)](https://doi.org/10.1038/s41598-026-57865-9) · The paper describes 1,879 people at a single center. The cited simulation has 752 positive and 1,127 negative rows, matching the paper. It supplies no observed single-center cohort.

### Other omission

- **Sleep Health and Lifestyle** · [PMC11811781](https://pmc.ncbi.nlm.nih.gov/articles/PMC11811781/) · [Frontiers in Artificial Intelligence (2025)](https://doi.org/10.3389/frai.2024.1506770) · The paper proposes a sleep disorder detection tool and describes oversampling. The input already consists of synthetic rows. The reported test alone cannot establish diagnostic performance in people.

### Explicit disclosure

- **Alzheimer’s Disease** · [PMC13253770](https://pmc.ncbi.nlm.nih.gov/articles/PMC13253770/) · [Frontiers in Neuroinformatics (2026)](https://doi.org/10.3389/fninf.2026.1799307) · FUSION-AD identifies its input as synthetic. Its subgroups describe generated records. The paper calls for testing on real-world data.
- **Sleep Health and Lifestyle** · [PMC13827485](https://pmc.ncbi.nlm.nih.gov/articles/PMC13827485/) · [PLOS One (2026)](https://doi.org/10.1371/journal.pone.0362743) · SleepHealth-AI reports exploratory apnea screening on synthetic data. It explicitly limits interpretation because diagnoses were not independently verified.
- **Healthcare Dataset** · [PMC12334758](https://pmc.ncbi.nlm.nih.gov/articles/PMC12334758/) · [Scientific Reports (2025)](https://doi.org/10.1038/s41598-025-14355-8) · The financial risk model uses two sources and identifies the second as synthetic. Patil’s records simulate billing and care. Only this source was checked.
- **Healthcare Dataset** · [PMC12365317](https://pmc.ncbi.nlm.nih.gov/articles/PMC12365317/) · [Scientific Reports (2025)](https://doi.org/10.1038/s41598-025-92575-8) · NeuroShield reports classification on 10,000 synthetic records. The study labels the benchmark as synthetic. Its row count differs from the current release.
- **Healthcare Dataset** · [PMC12668549](https://pmc.ncbi.nlm.nih.gov/articles/PMC12668549/) · [PLOS One (2025)](https://doi.org/10.1371/journal.pone.0337069) · The federated clustering study labels its healthcare benchmark synthetic. Its comparison tests distributed learning on simulated records.
- **Healthcare Dataset** · [PMC12808656](https://pmc.ncbi.nlm.nih.gov/articles/PMC12808656/) · [Scientific Reports (2025)](https://doi.org/10.1038/s41598-025-31698-4) · The security study describes mock records for classification. It explicitly describes simulation, consistent with the linked card.

## Search and decisions

The seven searches below define the sample. We used [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=prasad22&format=json&pageSize=1000) with JSON output and a page size of 1,000. The [search log](synthetic_datasets_audit.json) preserves each result list and every exclusion.

- `prasad22` returned 9 records.
- `uom190346a` returned 5 records.
- `Kaggle AND "healthcare dataset" AND ("billing" OR "admission type")` returned 3 records.
- `rabieelkharoua` returned 14 records.
- `8668279 AND Alzheimer*` returned 3 records.
- `"sleep health and lifestyle dataset"` returned 5 records.
- `Kaggle AND "Diabetes Health Dataset"` returned 2 records.

The 41 hits reduced to 36 unique records after deduplication by PMCID or Europe PMC accession. Two lacked a PMCID. Of 34 PMC records screened, 16 were excluded. Five were unrelated matches, four used student data, three linked to other uploads without independent confirmation of simulation, two discussed other studies, one tested network delay, and one gave an ambiguous Kaggle reference. Matching row counts alone did not qualify.

We counted each published research article in a peer-reviewed journal once if it used a target dataset for health-related machine learning, including benchmarking. We required a matching Kaggle URL or version identifier, a creator statement of synthetic origin and readable full text. We checked article type and journal metadata. We did not audit individual referee reports. Claims concern the named dataset only.

We read the relevant methods, results, tables and data statements in Europe PMC XML and checked mentions of simulation, artificial data, generation and patient origin in context. Disclosure anywhere in the article counted if it described the original rows. Synthetic oversampling, simulated deployment, references to earlier research and separate training simulations did not qualify. A direct assertion of real patients took priority over generic cohort wording. No inference about intent follows from these classifications.

### Verification and limits

- All 18 study DOIs returned HTTP 200 via DOI content negotiation for CSL JSON, the DOI Handle API and Crossref. We matched them to the article identifiers in the XML. All 18 PMC pages and Europe PMC full texts returned HTTP 200. Six publisher HTML destinations returned 403. The full texts used for those decisions were accessible through PMC.
- [OpenAlex Works](https://api.openalex.org/works) returned matching records for all 18 via DOI filters or single-work requests. Keyword searches hit the shared quota (429). PubPeer blocked searches (403). Neither service supplied a negative finding. The sample may miss unindexed links, mirrors, supplements and papers outside PMC.
- We checked current Kaggle cards and CSV files. No model was retrained. We did not verify historical card wording, the contents of private working files or the origin of unrelated datasets in the same papers. No cases were added to the author-confirmation or severity ledgers.

## Related evidence outside the count

- [Roberts et al.](https://doi.org/10.1038/s42256-021-00307-0), [Nature Machine Intelligence (2021)](https://doi.org/10.1038/s42256-021-00307-0). Combining and renaming public COVID-19 image collections can create “Frankenstein” datasets. The same images may then appear in training and testing. The 62 reviewed studies are a separate sample.
- [Gibson et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC13352761/), [BMC Medicine (2026)](https://doi.org/10.1186/s12916-026-04981-y). 125 clinical prediction studies used stroke or diabetes datasets of uncertain provenance. These findings alone cannot establish simulation.
- [Rangaiah et al.](https://europepmc.org/article/MED/42800260), [Computers in Biology and Medicine (2026)](https://doi.org/10.1016/j.compbiomed.2026.111943). For one gradient boosting model, grouping duplicate sleep records reduced reported accuracy from 91.2% to 72.6%. We reproduced the count of 132 distinct rows among 374 after excluding Person ID. We did not rerun the models.
- [Perinatal digital twin](https://pmc.ncbi.nlm.nih.gov/articles/PMC13454054/), [Frontiers in Digital Health (2026)](https://doi.org/10.3389/fdgth.2026.1724029). Synthea records were explicitly simulated for post-training scenarios. They were separate from model evaluation and outside the Kaggle count.

## Recheck the files

With the two named CSVs from the linked downloads in the working directory, this Python check reproduces the label counts and the number of distinct sleep rows. Inspect the printed Alzheimer’s headers for visit or time fields. The JSON lists the SHA-256 digest of each uncompressed CSV.

```python
import csv
from collections import Counter

with open("alzheimers_disease_data.csv", encoding="utf-8-sig", newline="") as source:
    rows = list(csv.DictReader(source))
assert len(rows) == len({r["PatientID"] for r in rows}) == 2149
assert Counter(r["Diagnosis"] for r in rows) == {"0": 1389, "1": 760}
print(list(rows[0]))

with open("Sleep_health_and_lifestyle_dataset.csv", encoding="utf-8-sig", newline="") as source:
    header, *sleep = csv.reader(source)
assert header[0] == "Person ID" and len(sleep) == 374
assert len({tuple(row[1:]) for row in sleep}) == 132
```
