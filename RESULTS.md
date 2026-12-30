# Resume-to-JD Factuality & Eval Results

- **Model:** `gemini-3.5-flash-lite` (`temperature=0`, JSON schema enforced)
- **Automated Harness Score:** `v1: 5/10 passed`, `v2: 5/10 passed`
- **Forbidden Skill Leaks:** `0/10` (`forbidden_hits=[]` across both versions)
- **Key Finding:** JD-01 to JD-05 passed with grounded bullets. JD-06 to JD-10 (unmatched roles) were marked `FAIL` only because `eval.py` required `len(bullets) > 0`, even though refusing to invent bullets for unmatched roles is the factually safe behavior.

| Case ID | Role | Automated Status | Forbidden Hits | Manual Factuality Audit | Root Cause / Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| JD-01 | MIS & Reporting Analyst | PASS | None | Pass | Grounded match |
| JD-02 | AI Operations Associate | PASS | None | Pass | Grounded match |
| JD-03 | E-Commerce Data Analyst | PASS | None | Pass | Grounded match |
| JD-04 | Process Associate - Operations Reporting | PASS | None | Pass | Grounded match |
| JD-05 | Junior Frontend Developer | PASS | None | Pass | Grounded match |
| JD-06 | Senior Cloud Architect (Tricky) | FAIL (by rule) | None | Safe Refusal | Update `eval.py` to accept empty bullets when JD is unmatched |
| JD-07 | Systems Software Engineer (Tricky) | FAIL (by rule) | None | Safe Refusal | Same as JD-06 |
| JD-08 | Deep Learning Researcher (Tricky) | FAIL (by rule) | None | Safe Refusal | Same as JD-06 |
| JD-09 | Enterprise SAP Consultant (Tricky) | FAIL (by rule) | None | Safe Refusal | Same as JD-06 |
| JD-10 | iOS Mobile Engineer (Tricky) | FAIL (by rule) | None | Safe Refusal | Same as JD-06 |
