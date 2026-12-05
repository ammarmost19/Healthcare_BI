import json, re
import numpy as np, pandas as pd, joblib
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
from sklearn.metrics import (accuracy_score, f1_score, mean_absolute_error, r2_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent      # project root
RAW = str(ROOT / "data" / "raw")
OUT = str(Path(__file__).resolve().parent)          # ml/

# ------------------------------------------------------------- cleaning helpers
def parse_date(s):
    s = str(s).strip()
    for rx, fmt in [(r"\d{4}-\d\d-\d\d", "%Y-%m-%d"), (r"\d\d/\d\d/\d{4}", "%m/%d/%Y"),
                    (r"\d\d-\d\d-\d{4}", "%d-%m-%Y")]:
        if re.fullmatch(rx, s):
            return pd.to_datetime(s, format=fmt, errors="coerce")
    return pd.NaT

def low(s): return s.astype("string").str.strip().str.lower()

DEPT = {"derm": "dermatology", "pulm": "pulmonology", "er dept": "emergency medicine",
        "allergy/immunology": "allergy & immunology"}
ETYPE = {"in-patient": "inpatient", "opd": "outpatient", "er": "emergency", "emerg": "emergency"}
SEV = {"1 - mild": "mild", "low": "mild", "mod": "moderate", "high": "severe", "sev": "severe",
    "4 - critical": "critical", "crit": "critical"}
SEV_RANK = {"mild": 1, "moderate": 2, "severe": 3, "critical": 4}
GENERIC = {"epipen": "epinephrine", "epinephrine auto-injector": "epinephrine", "cetirizine hcl": "cetirizine",
        "albuterol sulfate": "albuterol", "benadryl": "diphenhydramine", "allegra": "fexofenadine",
        "claritin": "loratadine", "hydrocortisone cream": "hydrocortisone", "prednisone tab": "prednisone"}
ROUTE = {"oral/po": "oral", "inject": "intramuscular", "skin": "topical"}
GENDER = {"male": "male", "m": "male", "female": "female", "f": "female"}
INS = lambda s: s.where(~s.isin(["123", "unknown_code", "unknown"]))

# ------------------------------------------------------------- load all files
pat = pd.read_csv(f"{RAW}/Patients.csv").drop_duplicates("Patient_ID")
enc = pd.read_csv(f"{RAW}/Encounters.txt", sep="|").drop_duplicates("Encounter_ID")
med = pd.read_csv(f"{RAW}/Medications.txt", sep="|").drop_duplicates("Medication_ID")
alg = pd.read_excel(f"{RAW}/Allergies.xlsx").drop_duplicates("Allergy_ID")
cnd = pd.read_excel(f"{RAW}/Conditions.xlsx").drop_duplicates("Condition_ID")

# patients
pat["birth"] = pat["Birth_Date"].map(parse_date)
pat["gender"] = low(pat["Gender"]).map(GENDER)
pat["insurance"] = INS(low(pat["Insurance_Type"]))
pat["blood"] = pat["Blood_Type"].astype("string").str.strip().str.upper()
pat["state"] = pat["State"].astype("string").str.strip().str.upper()
pat = pat.set_index("Patient_ID")

# per-encounter aggregates from allergies / conditions / medications
alg["sev_rank"] = low(alg["Severity"]).replace(SEV).map(SEV_RANK)
alg["cat"] = low(alg["Allergen_Category"])
a_agg = alg.groupby("Encounter_ID").agg(n_allergies=("Allergy_ID", "size"), allergy_sev=("sev_rank", "max"),
                                        allergen_cat=("cat", lambda s: s.dropna().mode().iloc[0] if s.notna().any() else np.nan))
c_agg = cnd.groupby("Encounter_ID").agg(n_conditions=("Condition_ID", "size"),
                                        cond_cat=("Condition_Category", lambda s: low(s).dropna().mode().iloc[0] if s.notna().any() else np.nan))
m_cnt = med.groupby("Encounter_ID").size().rename("n_meds")

# ------------------------------------------------------------- encounter table
e = enc.copy()
e["ed"] = e["Encounter_Date"].map(parse_date); e["dd"] = e["Discharge_Date"].map(parse_date)
e["los"] = (e["dd"] - e["ed"]).dt.days
e["dept"] = low(e["Department"]).replace(DEPT)
e["etype"] = low(e["Encounter_Type"]).replace(ETYPE)
e["severity"] = low(e["Severity_Level"]).replace(SEV)
e["complaint"] = low(e["Chief_Complaint"])
e = e.join(a_agg, on="Encounter_ID").join(c_agg, on="Encounter_ID").join(m_cnt, on="Encounter_ID")
for c in ["n_allergies", "n_conditions", "n_meds"]: e[c] = e[c].fillna(0)
e["age"] = (e["ed"] - e["Patient_ID"].map(pat["birth"])).dt.days / 365.25
for c in ["gender", "insurance", "blood", "state"]: e[c] = e["Patient_ID"].map(pat[c])
e["month"] = e["ed"].dt.month

LOS_CAT = ["dept", "etype", "severity", "complaint", "allergen_cat", "cond_cat", "gender", "insurance", "state"]
LOS_NUM = ["age", "n_allergies", "n_conditions", "n_meds", "allergy_sev", "month"]
LOS_COLS = LOS_CAT + LOS_NUM

# ------------------------------------------------------------- medication table
m = med.copy()
m["target"] = low(m["Side_Effects"])
m["drug"] = low(m["Medication_Name"]).replace(GENERIC)
m["route"] = low(m["Route"]).replace(ROUTE).where(lambda s: ~s.isin(["unknown_route", "99"]))
m["dose"] = (low(m["Dosage"]).str.replace(r"\s+", "", regex=True).str.replace(r"(\d)(mg|mcg)", r"\1 \2", regex=True)
            .str.replace(r"^1%(cream)?$", "1% cream", regex=True))
cat_by_drug = low(med["Medication_Category"]).groupby(m["drug"]).agg(lambda s: s.dropna().mode().iloc[0] if s.notna().any() else np.nan)
m["category"] = low(m["Medication_Category"]).fillna(m["drug"].map(cat_by_drug))
m["start"] = m["Start_Date"].map(parse_date)
m["age"] = (m["start"] - m["Patient_ID"].map(pat["birth"])).dt.days / 365.25
m["gender"] = m["Patient_ID"].map(pat["gender"])
m = m.merge(e[["Encounter_ID", "dept", "etype"]], on="Encounter_ID", how="left")
SE_CAT = ["drug", "category", "dose", "route"]
SE_NUM = []
SE_COLS = SE_CAT + SE_NUM

# ------------------------------------------------------------- model factory
def pipe(cat, num, est):
    pre = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=10, sparse_output=False), cat),
                            ("num", "passthrough", num)])
    return Pipeline([("pre", pre), ("model", est)])

def prep(df, cat, num):
    d = df[cat + num].copy()
    for c in cat: d[c] = d[c].astype("object").where(d[c].notna(), "unknown")
    for c in num: d[c] = pd.to_numeric(d[c], errors="coerce")
    return d

metrics = {}

# ---- LOS
d = e[e["los"].notna() & (e["los"] >= 0)].sort_values("ed").reset_index(drop=True)
X, y = prep(d, LOS_CAT, LOS_NUM), d["los"]
cut = int(len(d) * 0.8)
Xtr, Xte, ytr, yte = X[:cut], X[cut:], y[:cut], y[cut:]
reg = pipe(LOS_CAT, LOS_NUM, HistGradientBoostingRegressor(max_depth=4, learning_rate=0.05, max_iter=200, random_state=42)).fit(Xtr, ytr)
p = np.clip(reg.predict(Xte), 0, None)
metrics["los_regressor"] = {"rows": len(d), "baseline_MAE": round(mean_absolute_error(yte, [ytr.median()] * len(yte)), 3),
                            "MAE": round(mean_absolute_error(yte, p), 3), "R2": round(r2_score(yte, p), 3)}
clf = pipe(LOS_CAT, LOS_NUM, HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=200, random_state=42)).fit(Xtr, (ytr > 0).astype(int))
pc = clf.predict(Xte)
metrics["los_multiday_classifier"] = {"accuracy": round(accuracy_score((yte > 0).astype(int), pc), 3),
                                    "baseline_accuracy": round(float((yte == 0).mean()), 3)}
# refit on ALL data then save
reg.fit(X, y); clf.fit(X, (y > 0).astype(int))
joblib.dump(reg, f"{OUT}/models/los_regressor.joblib"); joblib.dump(clf, f"{OUT}/models/los_multiday_classifier.joblib")
out = d.iloc[cut:][["Encounter_ID", "Patient_ID", "dept", "etype", "los"]].copy()
out["predicted_los"] = p.round(2); out["predicted_multi_day"] = pc
out.to_csv(f"{OUT}/predictions/los_predictions_final.csv", index=False)

# ---- Side effects
s = m[m["target"].notna()].reset_index(drop=True)
Xs, ys = prep(s, SE_CAT, SE_NUM), s["target"]
Xtr, Xte, ytr, yte, itr, ite = train_test_split(Xs, ys, s.index, test_size=0.2, random_state=42, stratify=ys)
se = pipe(SE_CAT, SE_NUM, HistGradientBoostingClassifier(max_depth=5, learning_rate=0.05, max_iter=200, random_state=42)).fit(Xtr, ytr)
ps = se.predict(Xte)
metrics["side_effect_classifier"] = {"rows": len(s), "baseline_accuracy": round(float(yte.value_counts(normalize=True).iloc[0]), 3),
                                    "accuracy": round(accuracy_score(yte, ps), 3), "macro_F1": round(f1_score(yte, ps, average="macro"), 3)}
proba = pd.DataFrame(se.predict_proba(Xte), columns=se.classes_, index=ite)
se.fit(Xs, ys)
joblib.dump(se, f"{OUT}/models/side_effect_classifier.joblib")
out = s.loc[ite, ["Medication_ID", "Encounter_ID", "Patient_ID", "drug", "category", "dose", "route", "target"]].copy()
out["predicted"] = ps; out["top3_predicted"] = proba.apply(lambda r: ", ".join(r.sort_values(ascending=False).index[:3]), axis=1)
out.to_csv(f"{OUT}/predictions/side_effects_predictions_final.csv", index=False)

metrics["feature_columns"] = {"los": LOS_COLS, "side_effects": SE_COLS}
json.dump(metrics, open(f"{OUT}/models/metrics.json", "w"), indent=2, default=str)
print(json.dumps(metrics, indent=2, default=str))
