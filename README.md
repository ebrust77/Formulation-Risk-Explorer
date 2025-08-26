
# Formulation Risk Explorer (Prototype)

A lightweight Streamlit app to identify **common formulation risks** and **example mitigations** based on product **modality**,
basic **composition** (pH, buffer, surfactant, excipients), **device/route**, and **storage**.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)
1. Create a public GitHub repo (e.g., `formulation-risk-explorer`).
2. Upload `app.py`, `requirements.txt`, and `README.md` to the repo **root**.
3. Go to Streamlit Community Cloud → **New app** → select the repo → `app.py`.
4. Deploy and copy the URL into your Carrd **Launch Demo →** button.

## Notes
- Scoring uses simple heuristics (RPN = Severity × Likelihood) for illustration.
- Extend rules in `evaluate()` to reflect your team’s risk models and modalities.
- All content is non-confidential and generic; adapt to your program and region.
