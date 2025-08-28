#!/usr/bin/env python
import argparse, os, joblib, pandas as pd, numpy as np
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

LABELS = ["inno","nsis","msi","adobe","installshield","wix","burn","squirrel","qt","unknown"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--features", required=True, help="features CSV from extractor.py")
    ap.add_argument("--outdir", required=True, help="output folder (model/)")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)

    df = pd.read_csv(args.features)
    if "label" not in df.columns:
        raise SystemExit("features CSV must contain a 'label' column")

    # Replace empty labels with kw_guess (weak supervision), else keep label
    df["label"] = df["label"].fillna("").replace("", np.nan)
    df["label"] = df["label"].fillna(df["kw_guess"]).fillna("unknown")
    df["label"] = df["label"].str.lower().where(df["label"].str.lower().isin(LABELS), "unknown")

    # Features
    text_col = "strings"
    num_cols = ["size", "num_sections", "has_version_info", "kw_score"]
    X = df[[text_col] + num_cols]
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    pre = ColumnTransformer([
        ("text", TfidfVectorizer(max_features=50000, ngram_range=(1,2), min_df=1), text_col),
        ("num", StandardScaler(with_mean=False), num_cols)
    ])

    clf = RandomForestClassifier(
        n_estimators=300,
        max_depth=None,
        n_jobs=-1,
        class_weight="balanced_subsample",
        random_state=42
    )

    pipe = Pipeline([("pre", pre), ("clf", clf)])
    pipe.fit(X_train, y_train)

    y_pred = pipe.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print("Accuracy:", acc)
    print(classification_report(y_test, y_pred))

    joblib.dump(pipe, os.path.join(args.outdir, "model.pkl"))
    print("Saved model to", os.path.join(args.outdir, "model.pkl"))

if __name__ == "__main__":
    main()
