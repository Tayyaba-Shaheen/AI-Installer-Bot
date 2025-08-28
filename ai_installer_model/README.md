# AI Installer Model (Silent Flags Predictor)

This toolkit helps your installer bot:
1) Detect the installer type (Inno, NSIS, MSI, Adobe/InstallShield, WiX/Burn, Squirrel, Qt Installer).
2) Predict the correct silent flags.
3) Provide safe fallbacks if the model is unsure.

## Quick Start

```bash
# 0) Create a virtualenv (recommended)
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

# 1) Install requirements
pip install -r requirements.txt

# 2) Put a few installer EXE/MSI files into ./installers/
#    (Optionally provide labels for training in data/labels.csv; see format below.)

# 3) Extract features (creates data/features.csv)
python extractor.py --input installers --output data/features.csv --labels data/labels.csv

# 4) Train the model (creates model/model.pkl)
python train_model.py --features data/features.csv --outdir model

# 5) Predict flags for a new file
python predict_flags.py --file path/to/Setup.exe
```

## Label Format (data/labels.csv)
```
filename,label
setup_inno.exe,inno
foo_nsis.exe,nsis
bar.msi,msi
adobe_reader.exe,adobe
installshield_app.exe,installshield
wix_tool.exe,wix
burn_bootstrapper.exe,burn
squirrel_setup.exe,squirrel
qt_installer.exe,qt
```
- `label` options used by this project: `inno`, `nsis`, `msi`, `adobe`, `installshield`, `wix`, `burn`, `squirrel`, `qt`, `unknown`.

> Tip: If you don’t have labels yet, extractor will still create features with `label=unknown`. You can label later and retrain.

## Integration (one function)
Import `get_silent_plan` from `predict_flags.py` and call it with a file path.
It returns an ordered list of candidate commands to try silently.

```python
from predict_flags import get_silent_plan

plan = get_silent_plan(r"C:\Downloads\setup.exe")
for cmd in plan:
    # Example: run with subprocess
    # subprocess.run(cmd, shell=True, check=False)
    print("TRY:", cmd)
```

## Notes
- This is a lightweight baseline using classical ML (scikit-learn) on static features.
- Works **offline** (no internet required) once dependencies are installed.
- You can expand feature extraction easily (more strings, PE metadata).
