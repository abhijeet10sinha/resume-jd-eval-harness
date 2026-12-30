# Resume-to-JD Factuality & Eval Harness

Local Python + Gemini API evaluation harness (`gemini-3.5-flash-lite`, `temperature=0`, strict JSON schema) that tailors resume bullets strictly from `data/base_resume.txt`, flags unsupported JD skills, and runs deterministic checks across `v1` and `v2` prompts.

## Project Structure
- `tailor.py` — Gemini API resume grounding & unsupported-skill extractor
- `eval.py` — Batch runner comparing `v1` vs `v2` prompts and writing `eval_results.json`
- `data/base_resume.txt` — Ground-truth resume source
- `data/test_jds.json` — 10 test JDs (5 matching/adjacent roles + 5 tricky unmatched roles)
- `RESULTS.md` — Manual factuality audit and automated pass/fail summary

## Quick Run
```cmd
python -m venv .venv
.venv\Scripts\activate
pip install google-genai
set GEMINI_API_KEY=your_key
python eval.py
