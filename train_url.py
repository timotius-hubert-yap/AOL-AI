"""Melatih model URL phishing (Random Forest di atas fitur leksikal) dan mengevaluasinya."""
import os, json, joblib, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix
from urlfeat import extract, FEATURE_NAMES
from train import metrics

def X_of(urls): return [extract(u) for u in urls]
rf = lambda: RandomForestClassifier(n_estimators=250, random_state=42, class_weight="balanced", n_jobs=-1)

if __name__ == "__main__":
    frames = [pd.read_csv("data/url_dataset.csv")]
    if os.path.exists("data/url_real.csv"): frames.append(pd.read_csv("data/url_real.csv")); print("Memakai data nyata: data/url_real.csv")
    df = pd.concat(frames).drop_duplicates("url").reset_index(drop=True)
    X = X_of(df.url)
    Xtr, Xte, ytr, yte = train_test_split(X, df.label, test_size=0.2, stratify=df.label, random_state=42)
    m = rf().fit(Xtr, ytr); p = m.predict(Xte)
    res = {"n_train": len(Xtr), "n_test": len(Xte), "holdout": metrics(yte, p), "confusion_matrix": confusion_matrix(yte, p).tolist(),
           "cv5_accuracy_mean": round(cross_val_score(rf(), X, df.label, cv=5).mean(), 4)}
    print("== Hold-out (80/20) =="); print(classification_report(yte, p, target_names=["sah","phishing"], digits=3))
    print("CV 5-fold accuracy:", res["cv5_accuracy_mean"])
    hard = pd.read_csv("data/url_hard_test.csv"); hp = m.predict(X_of(hard.url))
    res["hard_test"] = metrics(hard.label, hp); res["hard_test_n"] = len(hard)
    print("\n== Uji tulisan tangan ==", res["hard_test"])
    for u, l, q in zip(hard.url, hard.label, hp):
        if l != q: print("  SALAH ->", "phishing" if l else "sah", "diprediksi", "phishing" if q else "sah", ":", u)
    imp = sorted(zip(FEATURE_NAMES, m.feature_importances_), key=lambda x: -x[1])[:8]
    print("\nFitur terpenting:", [(n, round(v, 3)) for n, v in imp]); res["top_features"] = [(n, round(float(v), 4)) for n, v in imp]
    m = rf().fit(X, df.label); os.makedirs("model", exist_ok=True)
    joblib.dump(m, "model/url_model.joblib"); json.dump(res, open("model/metrics_url.json", "w"), indent=2)
    print("\nModel disimpan ke model/url_model.joblib")
