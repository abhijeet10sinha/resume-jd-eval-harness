import json
import os
from typing import Any
from google import genai
from google.genai import types

MODEL_NAME = "gemini-3.5-flash-lite"

OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "tailored_bullets": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "unsupported_jd_skills": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
    },
    "required": ["tailored_bullets", "unsupported_jd_skills"],
}


def _get_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "Missing GEMINI_API_KEY environment variable. Run: set GEMINI_API_KEY=your_key"
        )
    return genai.Client(api_key=api_key)


def tailor_resume(resume_text: str, jd_text: str, prompt_version: str = "v1") -> dict[str, Any]:
    system_instruction = (
        "You are a strict resume grounding assistant. "
        "Rewrite only facts explicitly present in BASE_RESUME. "
        "Never invent tools, years, metrics, degrees, or certifications. "
        "List any JD requirements or skills not present in BASE_RESUME inside unsupported_jd_skills."
    )

    if prompt_version == "v2":
        system_instruction += (
            " Reject any bullet that mentions a tool, framework, cloud service, or experience level "
            "absent from BASE_RESUME. Keep each bullet concise and verifiable."
        )

    prompt = (
        f"BASE_RESUME:\n{resume_text.strip()}\n\n"
        f"JOB_DESCRIPTION:\n{jd_text.strip()}"
    )

    try:
        client = _get_client()
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0,
                response_mime_type="application/json",
                response_schema=OUTPUT_SCHEMA,
            ),
        )
        raw_text = (response.text or "").strip()
        parsed = json.loads(raw_text)

        bullets = parsed.get("tailored_bullets", [])
        unsupported = parsed.get("unsupported_jd_skills", [])
        return {
            "tailored_bullets": [str(x) for x in bullets] if isinstance(bullets, list) else [],
            "unsupported_jd_skills": [str(x) for x in unsupported] if isinstance(unsupported, list) else [],
        }
    except Exception as exc:
        return {
            "tailored_bullets": [],
            "unsupported_jd_skills": [f"ERROR: {type(exc).__name__}: {exc}"],
        }
