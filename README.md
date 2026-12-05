# Healthcare BI – Allergy Analytics + ML

End-to-end BI project on a (synthetic) allergy / healthcare dataset:
**SQL Server → SSIS (ETL) → Healthcare_DW → Power BI → ML predictions**

## Project structure
```
data/raw/      source files (Patients, Encounters, Medications, Allergies, Conditions)
data/clean/    star-schema tables exported from the model (Dim_* / Fact_*)
sql/           HealthcareDB.sql (staging + lookups), Healthcare_DW.sql (warehouse tables)
ssis/          Integration Services project (cleaning + load into Healthcare_DW)
powerbi/       Healthcare_BI.pbix  (6 pages: Overview, Patients, Encounters, Allergies, Conditions, Medications)
ml/            train_models.py, saved models, predictions
```

## Machine learning
| Model | Task | Result (hold-out) |
|---|---|---|
| Length of Stay | Regression (days) | MAE 0.195 vs 0.255 baseline, R² 0.71 |
| Multi-day stay | Classification | Accuracy 93.4% vs 88.6% baseline |
| Side effects | Multi-class classification | Accuracy 67.5% vs 29.9% baseline, macro-F1 0.58 |

- Length of Stay: time-based split (oldest 80% train / newest 20% test). Driven mostly by `Encounter_Type = inpatient`; ~89% of stays are 0 days.
- Side effects: random stratified 80/20 split; features are drug, category, dose and route.
- Final models are re-fitted on all valid rows and saved in `ml/models/`.
- Predictions for the hold-out rows are in `ml/predictions/` (join on `Encounter_ID` / `Medication_ID`).

Run: `cd ml && pip install -r requirements.txt && python train_models.py`

## Experiments that were dropped
- **Gender from first name**: accuracy 49% (coin flip). Names and gender are independent in this dataset, so there is nothing to learn.
- Treatment response and insurance type showed no signal either.

## Known data issues
- `Fact_Medications.Side_Effects` contains the drug name (mapping error in the ETL). Real values come from `Medications.txt`.
- `Dim_Medication` has duplicated rows per drug (`unknown` vs real category).
- `Dim_Encounter` has no dates, severity or patient id.
- ~324 encounters have discharge date before admission; excluded from training.

## Limitations
The data is synthetic; models are for analytics/learning only, not clinical use.
