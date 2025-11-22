# OCIF_Project

Lightweight educational repository for steganography and crypto primitives used in OCIF examples.

This README explains how to set up a development environment, run the test-suite, and use the included GitHub Actions workflow to run tests in CI.

## Quick status
- Crypto unit tests (`AES`, `ChaCha20`, `RSA`) and tamper detection tests pass locally when run from the package folder.
- Image/PDF features require `Pillow` and `pikepdf` which may need extra system libraries on Windows (see notes).

## Local setup (Windows PowerShell)

1. Create and activate a virtual environment (use `py` if `python` is not on PATH):

```powershell
cd 'c:\Users\Saadet\Desktop\OCIF_Project\OCIF_Project'
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
```

2. Upgrade packaging tools and install dependencies (may fail for some platform-specific packages):

```powershell
python -m pip install --upgrade pip setuptools wheel
pip install -r ..\requirements.txt
```

If `pip install -r ..\requirements.txt` fails on `Pillow` or `pikepdf`, see the "Windows build vs CI" notes below.

3. Run tests from the package directory (this ensures package imports resolve correctly):

```powershell
cd 'c:\Users\Saadet\Desktop\OCIF_Project\OCIF_Project'
python -m pytest -q
```

## Recommended local alternative: WSL (Ubuntu)

Running the test-suite in WSL often avoids Windows build headaches for `Pillow` / `pikepdf`.

```bash
# inside WSL Ubuntu
sudo apt update
sudo apt install -y build-essential libjpeg-dev zlib1g-dev libfreetype6-dev liblcms2-dev libwebp-dev libopenjp2-7-dev libtiff5-dev libqpdf-dev
python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
python -m pytest -q
```

## CI (GitHub Actions)

A GitHub Actions workflow is included at `.github/workflows/python-tests.yml`. It runs on Ubuntu and installs dependencies from `OCIF_Project/requirements.txt` before running `pytest`.

To run the workflow, push your branch to GitHub and create a Pull Request. CI will run automatically.

## Notes & Security
- The crypto implementations (`core_crypto/`) are educational and not intended for production use. They lack padding schemes and side-channel mitigations. For real security use established libraries like `cryptography`.
- `pikepdf` requires the `qpdf` development headers to build from source on Windows. On Ubuntu the `libqpdf-dev` package is sufficient.

## Create a branch and PR (suggested commands)

```powershell
# create a branch and commit locally
cd 'c:\Users\Saadet\Desktop\OCIF_Project'
git checkout -b prepare/readme-ci
git add .
git commit -m "docs: add README with setup, testing and CI instructions"

# push to origin and create a PR (replace 'origin' with your remote name)
git push -u origin prepare/readme-ci

# then open a PR on GitHub via the website or use the GitHub CLI if installed:
# gh pr create --fill --title "Add README and CI" --body "Add README with setup and CI instructions"
```

## If you want me to push
If you'd like, I can prepare the branch and commit locally (done for you) and — if you provide permission or push access — I can push and create the PR. Otherwise follow the commands above to push and open the PR from your machine.

## Contact / Next steps
- I can: add a short CONTRIBUTING.md, pin alternative dependency versions for Windows, or try creating the PR for you. Tell me which you prefer.

---
Generated automatically by the project maintainer assistant.
