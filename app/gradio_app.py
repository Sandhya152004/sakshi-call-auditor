"""v0 demo: upload a call, give its start time, see the transcript and the rule checks.

Run:  uv sync --extra asr --extra app
      uv run python app/gradio_app.py
The LLM-based checks (threats, false claims) are added in v0 week 3-4.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import gradio as gr

from sakshi.asr import get_asr
from sakshi.config import get_settings
from sakshi.rules import CallMetadata, check_calling_hours

settings = get_settings()
_asr = None

DISCLAIMER = (
    "Sakshi flags *possible* issues based on RBI guidelines. "
    "It is not an official RBI document and not legal advice."
)


def audit(audio_path: str | None, call_start: str) -> tuple[str, str]:
    global _asr
    if not audio_path:
        return "", "Please upload a call recording."
    if _asr is None:
        _asr = get_asr(settings.asr_backend, model_id=settings.asr_model)
    transcript = _asr.transcribe(Path(audio_path)).text

    findings = []
    if call_start.strip():
        try:
            start = datetime.fromisoformat(call_start.strip())
        except ValueError:
            return transcript, "Call start must look like 2026-12-09 20:15"
        v = check_calling_hours(
            CallMetadata(call_id="upload", call_start=start),
            settings.calling_window_start,
            settings.calling_window_end,
            settings.timezone,
        )
        if v:
            findings.append(f"- **{v.type.value}**: {v.reason} ([source]({v.source_url}))")
    report = "\n".join(findings) or "No issues found by the checks available in this version."
    return transcript, f"{report}\n\n_{DISCLAIMER}_"


with gr.Blocks(title="Sakshi — The Call Auditor") as demo:
    gr.Markdown("# Sakshi — The Call Auditor\nv0 demo: transcript + calling-hours check.")
    audio = gr.Audio(type="filepath", label="Call recording")
    start = gr.Textbox(label="Call start (local time)", placeholder="2026-12-09 20:15")
    btn = gr.Button("Audit call")
    transcript_box = gr.Textbox(label="Transcript", lines=10)
    report_box = gr.Markdown()
    btn.click(audit, inputs=[audio, start], outputs=[transcript_box, report_box])

if __name__ == "__main__":
    demo.launch()
