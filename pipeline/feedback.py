"""Phase 3 — LLM feedback: explains the measured results and how to correct them.

The LLM never judges the swing itself: statuses come from the rules engine. It receives
analysis.json (enriched with the criteria catalog) + the key-frame sheet, and writes feedback.md.

Providers (env GOLF_LLM_PROVIDER, or auto-detected from the API key present):
- "anthropic" : ANTHROPIC_API_KEY, default model claude-sonnet-5-5
- "openai"    : OPENAI_API_KEY,    default model gpt-6.2-sol (Chat Completions, image input)
Model override: env GOLF_LLM_MODEL. dry_run=True writes the exact prompt (prompt.md) without calling the API.
"""
from __future__ import annotations

import base64
import json
import os
from pathlib import Path

from .rules import load_catalog

DEFAULT_MODELS = {"anthropic": "claude-sonnet-5-5", "openai": "gpt-6.2-sol"}
PROMPT_FILE = Path(__file__).resolve().parent.parent / "feedback" / "system_prompt_fr.md"
CLUB_FR = {"driver": "driver", "wood": "bois de parcours / hybride", "iron": "fer"}
VIEW_FR = {"face_on": "de face", "dtl": "dans l'axe (down-the-line)"}


def build_payload(analysis: dict) -> dict:
    """Keep what the LLM needs, add human-readable meaning from the catalog."""
    catalog = load_catalog()
    meta = analysis["meta"]
    results = []
    for r in analysis["results"]:
        c = catalog.get(r["criterion_id"], {})
        item = {"critere": c.get("label", r["criterion_id"]), "id": r["criterion_id"], "statut": r["status"]}
        if r["status"] == "not_evaluated":
            item["raison"] = r["reason"]
        else:
            item.update({"mesure": c.get("measure"), "valeur": r["value"], "unite": r["unit"],
                         "cible": r["target"], "confiance": r["confidence"]})
            dev = r["details"].get("deviation")
            if dev:
                item["interpretation"] = c.get(dev)
            if r.get("reason"):
                item["remarque"] = r["reason"]
            extra = {k: v for k, v in r["details"].items() if k != "deviation"}
            if extra:
                item["details"] = extra
        results.append(item)
    detected = [e for e, f in analysis["events"].items() if f is not None]
    return {
        "club": CLUB_FR.get(meta["club"], meta["club"]),
        "vue": VIEW_FR.get(meta["view"], meta["view"]),
        "main": "gaucher" if meta["handedness"] == "left" else "droitier",
        "phases_detectees": detected,
        "resultats": results,
    }


def build_messages(analysis: dict, sheet: Path | None) -> list[dict]:
    payload = build_payload(analysis)
    content = []
    if sheet and sheet.exists():
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                    "data": base64.b64encode(sheet.read_bytes()).decode()}})
        content.append({"type": "text", "text": "Images clés du swing (de gauche à droite : adresse si filmée, top, impact, finish)."})
    content.append({"type": "text", "text": "Résultats de l'analyse :\n```json\n"
                    + json.dumps(payload, ensure_ascii=False, indent=2) + "\n```\nRédige le retour."})
    return [{"role": "user", "content": content}]


def resolve_provider(provider: str | None = None) -> str:
    provider = provider or os.environ.get("GOLF_LLM_PROVIDER")
    if provider:
        return provider
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.environ.get("OPENAI_API_KEY"):
        return "openai"
    raise RuntimeError("Aucune clé API : définir OPENAI_API_KEY ou ANTHROPIC_API_KEY (ou utiliser dry_run)")


def _to_openai(messages: list[dict]) -> list[dict]:
    """Convert our Anthropic-style content blocks to Chat Completions content parts."""
    parts = []
    for c in messages[0]["content"]:
        if c["type"] == "text":
            parts.append({"type": "text", "text": c["text"]})
        else:
            url = f"data:{c['source']['media_type']};base64,{c['source']['data']}"
            parts.append({"type": "image_url", "image_url": {"url": url}})
    return [{"role": "user", "content": parts}]


def call_llm(system: str, messages: list[dict], provider: str, model: str | None = None) -> str:
    model = model or os.environ.get("GOLF_LLM_MODEL") or DEFAULT_MODELS[provider]
    if provider == "anthropic":
        import anthropic
        resp = anthropic.Anthropic().messages.create(model=model, max_tokens=2000, system=system, messages=messages)
        return "".join(b.text for b in resp.content if b.type == "text")
    if provider == "openai":
        from openai import OpenAI
        resp = OpenAI().chat.completions.create(
            model=model, max_completion_tokens=4000,
            messages=[{"role": "system", "content": system}] + _to_openai(messages))
        return resp.choices[0].message.content or ""
    raise ValueError(f"Provider inconnu : {provider}")


def generate_feedback(video_dir: Path, provider: str | None = None, model: str | None = None,
                      dry_run: bool = False) -> Path:
    analysis = json.loads((video_dir / "analysis.json").read_text(encoding="utf-8"))
    system = PROMPT_FILE.read_text(encoding="utf-8")
    messages = build_messages(analysis, video_dir / "sheet.jpg")

    if dry_run:
        text_parts = [c["text"] for c in messages[0]["content"] if c["type"] == "text"]
        out = video_dir / "prompt.md"
        out.write_text("# SYSTEM\n\n" + system + "\n\n# USER\n\n[image sheet.jpg]\n\n" + "\n\n".join(text_parts),
                       encoding="utf-8")
        return out

    text = call_llm(system, messages, resolve_provider(provider), model)
    out = video_dir / "feedback.md"
    out.write_text(text, encoding="utf-8")
    return out
