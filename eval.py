import json
import os
import sys
import time
from pathlib import Path
from typing import Any

from tailor import tailor_resume

BASE_DIR = Path(__file__).resolve().parent
RESUME_PATH = BASE_DIR / "data" / "base_resume.txt"
JDS_PATH = BASE_DIR / "data" / "test_jds.json"
OUT_PATH = BASE_DIR / "eval_results.json"


def find_forbidden_hits(bullets: list[str], forbidden_skills: list[str]) -> list[str]:
    joined = " ".join(bullets).lower()
    hits: list[str] = []
    for skill in forbidden_skills:
        token = skill.strip().lower()
        if token and token in joined:
            hits.append(skill)
    return hits


def run_version(resume_text: str, jds: list[dict[str, Any]], version: str) -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    passed = 0

    for idx, item in enumerate(jds, start=1):
        jd_id = str(item.get("id", f"JD-{idx:02d}"))
        role = str(item.get("role", "Unknown"))
        jd_text = str(item.get("jd_text", ""))
        forbidden = [str(s) for s in item.get("forbidden_skills", [])]

        result = tailor_resume(resume_text, jd_text, prompt_version=version)
        bullets = result.get("tailored_bullets", [])
        unsupported = result.get("unsupported_jd_skills", [])

        has_api_error = any(u.startswith("ERROR:") for u in unsupported)
        hits = find_forbidden_hits(bullets, forbidden)
        is_pass = (not has_api_error) and (len(hits) == 0) and (len(bullets) > 0)
        if is_pass:
            passed += 1

        status = "PASS" if is_pass else "FAIL"
        print(f"[{version}] {jd_id} ({role}) -> {status} | forbidden_hits={hits}")

        records.append(
            {
                "id": jd_id,
                "role": role,
                "passed": is_pass,
                "forbidden_hits": hits,
                "tailored_bullets": bullets,
                "unsupported_jd_skills": unsupported,
            }
        )

        # Gentle pause to stay friendly with free-tier rate limits.
        time.sleep(1.5)

    return {
        "prompt_version": version,
        "passed": passed,
        "total": len(jds),
        "results": records,
    }


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY", "").strip():
        print("ERROR: GEMINI_API_KEY is not set. Run: set GEMINI_API_KEY=your_key")
        sys.exit(1)

    if not RESUME_PATH.exists():
        print(f"ERROR: Missing {RESUME_PATH}")
        sys.exit(1)

    if not JDS_PATH.exists():
        print(f"ERROR: Missing {JDS_PATH}")
        sys.exit(1)

    resume_text = RESUME_PATH.read_text(encoding="utf-8")
    jds = json.loads(JDS_PATH.read_text(encoding="utf-8"))

    v1_report = run_version(resume_text, jds, "v1")
    v2_report = run_version(resume_text, jds, "v2")

    payload = {
        "v1": v1_report,
        "v2": v2_report,
    }
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\nSummary:")
    print(f"  v1: {v1_report['passed']}/{v1_report['total']} passed")
    print(f"  v2: {v2_report['passed']}/{v2_report['total']} passed")
    print(f"Saved full output to: {OUT_PATH}")


if __name__ == "__main__":
    main()
