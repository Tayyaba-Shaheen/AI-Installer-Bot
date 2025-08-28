#!/usr/bin/env python
import argparse, os, joblib, json, subprocess, shlex, sys
import pandas as pd
from extractor import soft_read_strings, pe_metadata, guess_type_by_keywords
from pathlib import Path

DEFAULT_MAP = {
    "inno": ["/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-"],
    "nsis": ["/S"],
    "msi": ["/qn", "/norestart"],
    "adobe": ["/sAll", "/rs", "/rps", "/l"],
    "installshield": ["/s", "/v\"/qn REBOOT=ReallySuppress\""],
    "wix": ["/quiet", "/norestart"],
    "burn": ["/quiet", "/norestart"],
    "squirrel": ["--silent"],
    "qt": ["--silent"],
    "unknown": ["/?", "/h", "/help"]
}

def load_model(path="model/model.pkl"):
    return joblib.load(path)

def load_flags_map(path="flags_map.json"):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_MAP

def extract_features_for_file(path):
    size = os.path.getsize(path)
    strings = soft_read_strings(path)
    meta = pe_metadata(path)
    kw_label, kw_score = guess_type_by_keywords(strings.encode("latin-1", "ignore"))
    row = {
        "strings": strings[:200000],
        "size": size,
        "num_sections": meta["num_sections"],
        "has_version_info": meta["has_version_info"],
        "kw_score": kw_score
    }
    return row, kw_label

def predict_type(model, feat_row):
    import pandas as pd
    X = pd.DataFrame([feat_row])
    pred = model.predict(X)[0]
    # Try proba if available
    try:
        proba = max(model.predict_proba(X)[0])
    except Exception:
        proba = 0.0
    return pred, float(proba)

def build_command_plan(installer_path, label, proba, flags_map):
    fpath = Path(installer_path)
    is_msi = fpath.suffix.lower() == ".msi" or "msi" in label
    plan = []
    # Primary guess
    flags = flags_map.get(label, flags_map["unknown"])
    if is_msi:
        cmd = f"msiexec /i \"{installer_path}\" {' '.join(flags_map.get('msi', ['/qn']))}"
        plan.append(cmd)
    else:
        cmd = f"\"{installer_path}\" {' '.join(flags)}"
        plan.append(cmd)
    # If low confidence, add safe fallbacks
    if proba < 0.55:
        candidates = ["nsis","inno","wix","burn","installshield","adobe","squirrel","qt"]
        for c in candidates:
            if c == label: continue
            f = flags_map.get(c, [])
            if c == "msi":
                plan.append(f"msiexec /i \"{installer_path}\" {' '.join(f)}")
            else:
                plan.append(f"\"{installer_path}\" {' '.join(f)}")
    # Always end with help to capture syntax
    plan.append(f"\"{installer_path}\" /?")
    return plan

def get_silent_plan(installer_path, model_path="model/model.pkl", flags_map_path="flags_map.json"):
    flags_map = load_flags_map(flags_map_path)
    # If model not found, rely on keywords detection only
    model = None
    if os.path.exists(model_path):
        try:
            model = load_model(model_path)
        except Exception:
            model = None

    feat_row, kw_guess = extract_features_for_file(installer_path)
    label, proba = kw_guess, 0.0
    if model is not None:
        label, proba = predict_type(model, feat_row)

    plan = build_command_plan(installer_path, label, proba, flags_map)
    return plan, label, proba

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="Path to installer (.exe/.msi)")
    ap.add_argument("--model", default="model/model.pkl", help="Model path")
    ap.add_argument("--flags", default="flags_map.json", help="Flags map JSON")
    args = ap.parse_args()

    plan, label, proba = get_silent_plan(args.file, args.model, args.flags)
    print("Predicted type:", label, "conf:", round(proba, 3))
    print("Plan (in order):")
    for i, cmd in enumerate(plan, 1):
        print(f"{i:02d}. {cmd}")

if __name__ == "__main__":
    main()
