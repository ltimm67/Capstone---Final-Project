# Capstone Final Submission Manifest

**Course:** FIN 43900: Artificial Intelligence in Financial Practice (Fall 2026)  
**Lead Analyst:** Lucas Timm  
**Integrated Decision Scope:** Marriott International (`MAR`) Corporate Valuation × Meridian Foundation \$100M Reserve Mandate  

---

| Required Item | Final Location |
|---|---|
| **GitHub repository** | [Capstone---Final-Project](https://github.com/ltimm67/Capstone---Final-Project) |
| **App source and launch README** | [README.md](https://github.com/ltimm67/Capstone---Final-Project/blob/master/README.md) |
| **Embedded Generative-AI component (named by file & function)** | `genai_extractor.py :: extract_marriott_downside_shocks()` & `genai_extractor.py :: validate_and_guard_ai_output()` ([source](https://github.com/ltimm67/Capstone---Final-Project/blob/master/genai_extractor.py)) |
| **Visible executed output** | [visible_output.json](https://github.com/ltimm67/Capstone---Final-Project/blob/master/visible_output.json) |
| **Decision memo (`docs/decision-memo.md`)** | [decision-memo.md](https://github.com/ltimm67/Capstone---Final-Project/blob/master/docs/decision-memo.md) |
| **Validation and AI-use record, including Locked Record (`docs/validation-and-ai-use.md`)** | [validation-and-ai-use.md](https://github.com/ltimm67/Capstone---Final-Project/blob/master/docs/validation-and-ai-use.md) |
| **Independent source check (`docs/independent-source-check.md`)** | [independent-source-check.md](https://github.com/ltimm67/Capstone---Final-Project/blob/master/docs/independent-source-check.md) |
| **Launch-post draft (~800 words, `docs/launch-post.md`)** | [launch-post.md](https://github.com/ltimm67/Capstone---Final-Project/blob/master/docs/launch-post.md) |
| **Video recording guide (preparation only; not a transcript)** | [video-recording-notes.md](https://github.com/ltimm67/Capstone---Final-Project/blob/master/docs/video-recording-notes.md) |
| **Video 1 — how you built it with AI (≤6:00)** | [Watch on YouTube](https://youtu.be/1paSGtZrghM) |
| **Video 1 transcript** | [transcript-video-1.docx](https://github.com/ltimm67/Capstone---Final-Project/blob/master/docs/transcript-video-1.docx) |
| **Video 2 — technical overview (≤10:00)** | [Watch on YouTube](https://youtu.be/7aDnIV7Sv_A) |
| **Video 2 transcript** | [transcript-video-2.docx](https://github.com/ltimm67/Capstone---Final-Project/blob/master/docs/transcript-video-2.docx) |
| **Video 3 — committee presentation, opening with live app (≤8:00)** | [Watch on YouTube](https://youtu.be/QtcgBmBWZ10) |
| **Video 3 transcript** | [transcript-video-3.docx](https://github.com/ltimm67/Capstone---Final-Project/blob/master/docs/transcript-video-3.docx) |

---

## Pre-Submission Cold Check Checklist

- [x] Both mandatory opening statements open `README.md`, `docs/decision-memo.md`, `docs/validation-and-ai-use.md`, and `docs/launch-post.md`.
- [x] Corporate component (`corporate_engine.py`) and Investment component (`portfolio_engine.py`) pass material inputs two ways (`integration_engine.py`).
- [x] Load-bearing behind-the-scenes GenAI component (`genai_extractor.py`) runs with Purdue GenAI Studio API + offline Admissible Manual Protocol fallback + deterministic guard.
- [x] Cross-component contradiction test implemented and verified (`tests/test_capstone.py`).
- [x] Independent risk-free-rate source check documented (`docs/independent-source-check.md`); corrected `DGS10` input is used by `wacc.py`.
- [x] `.env` is excluded via `.gitignore`; `.env.example` committed cleanly with zero secrets.
- [x] AI-off prediction committed before the `$155.00/sh` MAR run; post-run result and diagnosis recorded in `docs/validation-and-ai-use.md` (pre-run commit `fd09fe5`).
- [x] Record Videos 1, 2, and 3 and publish the linked YouTube presentations.
- [x] Save Video 1–3 transcript files in `docs/` and link them above.
