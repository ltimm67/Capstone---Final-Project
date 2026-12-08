r"""Safe Purdue GenAI Studio API connection & behind-the-scenes extractor verifier.
Reads GENAI_API_KEY from .env without EVER printing or logging the secret key.
Run with: ..\.venv\Scripts\python.exe test_genai_connection.py
"""

import json
from genai_extractor import (
    discover_purdue_models,
    extract_marriott_downside_shocks,
    has_live_api_key,
    load_local_env,
)


def main() -> None:
    print("=" * 80)
    print("PURDUE GENAI STUDIO — BEHIND-THE-SCENES RISK EXTRACTOR CHECK")
    print("=" * 80)
    if has_live_api_key():
        cfg = load_local_env()
        models = discover_purdue_models(
            cfg["GENAI_API_KEY"],
            cfg.get("GENAI_BASE_URL", "https://genai.rcac.purdue.edu/api/chat/completions"),
        )
        print(f"[KEY DETECTED] Loaded key safely from .env (length: {len(cfg['GENAI_API_KEY'])} chars; secret hidden).")
        if models:
            print(f"[MODELS AVAILABLE] {', '.join(models[:8])}")
    else:
        print("[NO LIVE KEY YET] .env still has placeholder; testing Admissible Manual Protocol fallback.")

    res = extract_marriott_downside_shocks(prefer_live_api=True)
    print(f"[EXECUTION MODE] {res['execution_mode']}")
    print(f"[GUARD INTERVENTIONS] {res['interventions_count']} flag(s) raised:")
    for flag in res["audit_flags"]:
        print(f"  - {flag}")
    print("\n[GUARDED QUANTITATIVE SHOCKS PASSED TO CORPORATE ENGINE]")
    print(json.dumps(res["guarded_shocks"], indent=2))


if __name__ == "__main__":
    main()
