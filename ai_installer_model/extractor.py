#!/usr/bin/env python
import argparse, os, sys, csv, hashlib, re, pefile, json
from pathlib import Path

KEYWORDS = {
    "inno": [b"Inno Setup", b"unins000", b"/VERYSILENT"],
    "nsis": [b"Nullsoft Install System", b"NSIS"],
    "msi": [b"MSI", b"Windows Installer"],
    "adobe": [b"Adobe", b"Acrobat", b"Reader"],
    "installshield": [b"InstallShield", b"ISSetup", b"ISSCRIPT"],
    "wix": [b"WiX Toolset", b"Candle", b"Light"],
    "burn": [b"Burn", b"BA Bundle", b"BootstrapperApplicationData"],
    "squirrel": [b"Squirrel", b"RELEASES", b"Update.exe"],
    "qt": [b"Qt Installer Framework"]
}

def sha1sum(path, chunk=65536):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b: break
            h.update(b)
    return h.hexdigest()

def soft_read_strings(path, max_bytes=2_000_000):
    # Read first N bytes and last N/4 bytes to look for telltale strings
    size = os.path.getsize(path)
    head = min(size, max_bytes)
    tail = min(size, max_bytes // 4)
    data = b""
    with open(path, "rb") as f:
        data += f.read(head)
        if tail and size > tail:
            f.seek(size - tail)
            data += f.read(tail)
    # Extract printable ASCII substrings
    text = re.findall(rb"[ -~]{4,}", data)
    # Limit concatenated length to keep features small
    joined = b" ".join(text[:5000])[:2_000_000]
    return joined.decode("latin-1", errors="ignore")

def guess_type_by_keywords(blob: bytes):
    scores = {k:0 for k in KEYWORDS}
    for k, patterns in KEYWORDS.items():
        for p in patterns:
            if p in blob:
                scores[k] += 1
    # Return highest scoring label or 'unknown'
    label = "unknown"
    best = 0
    for k, v in scores.items():
        if v > best:
            best, label = v, k
    return label, best

def pe_metadata(path):
    meta = {
        "num_sections": -1,
        "has_version_info": 0,
        "company": "",
        "product": ""
    }
    try:
        pe = pefile.PE(path, fast_load=True)
        meta["num_sections"] = len(pe.sections) if hasattr(pe, "sections") else -1
        # Version info
        try:
            pe.parse_data_directories(
                directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_RESOURCE"]]
            )
            if hasattr(pe, "FileInfo"):
                meta["has_version_info"] = 1
                for fileinfo in pe.FileInfo or []:
                    if fileinfo.Key == b"StringFileInfo":
                        for st in fileinfo.StringTable or []:
                            for k, v in st.entries.items():
                                k = k.decode("latin-1", "ignore")
                                v = v.decode("latin-1", "ignore")
                                if k.lower() == "companyname": meta["company"] = v
                                if k.lower() == "productname": meta["product"] = v
        except Exception:
            pass
    except Exception:
        pass
    return meta

def load_labels(path):
    labels = {}
    if not path or not os.path.exists(path): return labels
    import pandas as pd
    df = pd.read_csv(path)
    for _, row in df.iterrows():
        labels[str(row["filename"]).strip()] = str(row["label"]).strip().lower()
    return labels

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Folder containing installer files (.exe/.msi)")
    ap.add_argument("--output", required=True, help="Output CSV path for features")
    ap.add_argument("--labels", default="", help="Optional CSV with filename,label")
    args = ap.parse_args()

    labels = load_labels(args.labels)
    out_dir = Path(args.output).parent
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for root, _, files in os.walk(args.input):
        for fn in files:
            if not (fn.lower().endswith(".exe") or fn.lower().endswith(".msi")):
                continue
            path = os.path.join(root, fn)
            try:
                size = os.path.getsize(path)
                sha1 = sha1sum(path)
                strings = soft_read_strings(path)
                meta = pe_metadata(path)
                kw_label, kw_score = guess_type_by_keywords(strings.encode("latin-1", "ignore"))
                label = labels.get(fn, labels.get(os.path.basename(path), "unknown"))
                rows.append({
                    "filename": fn,
                    "path": path,
                    "size": size,
                    "sha1": sha1,
                    "num_sections": meta["num_sections"],
                    "has_version_info": meta["has_version_info"],
                    "company": meta["company"],
                    "product": meta["product"],
                    "kw_guess": kw_label,
                    "kw_score": kw_score,
                    "strings": strings[:200000],  # cap for CSV size
                    "label": label
                })
            except Exception as e:
                print("ERROR reading", path, e, file=sys.stderr)

    import pandas as pd
    df = pd.DataFrame(rows)
    df.to_csv(args.output, index=False, encoding="utf-8")
    print(f"Wrote {len(df)} rows to {args.output}")

if __name__ == "__main__":
    main()
