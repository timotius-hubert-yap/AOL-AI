"""Melatih model deteksi penipuan (TF-IDF kata + karakter -> Logistic Regression) dan mengevaluasinya."""
import re, sys, os, json
import pandas as pd, joblib
from textprep import normalize
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, precision_recall_fscore_support

def build():
    feats=FeatureUnion([
        ("w",TfidfVectorizer(preprocessor=normalize,ngram_range=(1,2),min_df=2,sublinear_tf=True)),
        ("c",TfidfVectorizer(preprocessor=normalize,analyzer="char_wb",ngram_range=(3,5),min_df=3,sublinear_tf=True)),
    ])
    return Pipeline([("f",feats),("clf",LogisticRegression(max_iter=2000,C=4,class_weight="balanced"))])

def metrics(y,p):
    pr,rc,f1,_=precision_recall_fscore_support(y,p,average="binary",zero_division=0)
    return {"accuracy":round(accuracy_score(y,p),4),"precision":round(pr,4),"recall":round(rc,4),"f1":round(f1,4)}

if __name__=="__main__":
    frames=[pd.read_csv("data/dataset.csv")]
    if os.path.exists("data/dataset_real.csv"):
        frames.append(pd.read_csv("data/dataset_real.csv")); print("Memakai data nyata: data/dataset_real.csv")
    df=pd.concat(frames).drop_duplicates("text").reset_index(drop=True)
    X_tr,X_te,y_tr,y_te=train_test_split(df.text,df.label,test_size=0.2,stratify=df.label,random_state=42)
    m=build().fit(X_tr,y_tr)
    pred=m.predict(X_te)
    res={"n_train":len(X_tr),"n_test":len(X_te),"holdout":metrics(y_te,pred),
         "cv5_accuracy_mean":round(cross_val_score(build(),df.text,df.label,cv=5).mean(),4),
         "confusion_matrix":confusion_matrix(y_te,pred).tolist()}
    print("== Hold-out (80/20) ==");print(classification_report(y_te,pred,target_names=["sah","penipuan"],digits=3))
    print("Confusion matrix [[TN,FP],[FN,TP]]:",res["confusion_matrix"]); print("CV 5-fold accuracy:",res["cv5_accuracy_mean"])
    hard=pd.read_csv("data/hard_test.csv"); hp=m.predict(hard.text)
    res["hard_test"]=metrics(hard.label,hp); res["hard_test_n"]=len(hard)
    print("\n== Uji tulisan tangan (gaya beda dari data latih) ==",res["hard_test"])
    for t,l,p in zip(hard.text,hard.label,hp):
        if l!=p: print("  SALAH ->",("penipuan" if l else "sah"),"diprediksi",("penipuan" if p else "sah"),":",t[:80])
    m=build().fit(df.text,df.label)   # model final dilatih dengan seluruh data
    os.makedirs("model",exist_ok=True); joblib.dump(m,"model/scam_model.joblib")
    json.dump(res,open("model/metrics.json","w"),indent=2); print("\nModel disimpan ke model/scam_model.joblib")
