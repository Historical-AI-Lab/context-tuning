"""Render the Stage 1a system prompts from the codebook, and the per-passage user message.

The discovery system prompt is the user's discovery codebook (sft/discovery-codebook.md),
included verbatim minus its file-title line. It carries the discovery fields and worked
examples itself, so there is no separate addendum. Answer types approved during review
(codebook/codebook.yaml, added_in_batch > 0) are inserted as their own section just before
"## How to apply this codebook". Every render is stamped with a short hash, stored with
each proposal.

    python codebook/render.py          # write rendered prompts to codebook/rendered/

Plan: sft/stage0-1a-plan.md, 3.2.
"""
from __future__ import annotations

import hashlib
import os
import re

import yaml

SFT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODEBOOK_MD = os.path.join(SFT, "discovery-codebook.md")
PRODUCTION_MD = os.path.join(SFT, "production-codebook.md")
QUESTION_MD = os.path.join(SFT, "question-codebook.md")
ADDITIONS_BEFORE = "## How to apply this codebook"
REGISTRY = os.path.join(SFT, "codebook", "codebook.yaml")
PROMPTS = os.path.join(SFT, "prompts")
RENDERED = os.path.join(SFT, "codebook", "rendered")


def load_registry() -> list[dict]:
    with open(REGISTRY) as f:
        return yaml.safe_load(f)["types"]


def approved_types(registry: list[dict] | None = None, production: bool = False
                   ) -> dict[str, str]:
    """name -> mode, for approved types (discovery set unless `production`)."""
    reg = registry if registry is not None else load_registry()
    return {t["name"]: t["mode"] for t in reg if t["status"] == "approved"
            and (production or not t.get("production_only"))}


def codebook_md_types(md: str) -> dict[str, str]:
    """Answer types defined in the prose codebook: **name:** or **name**: with (P) marking
    performance types."""
    out = {}
    sect = md.split("## Answer types", 1)[1].split("\n## ", 1)[0]
    for m in re.finditer(r"^\*\*([^*:]+?):?\*\*:?\s*(\(P\))?", sect, re.M):
        out[m.group(1).strip()] = "performance" if m.group(2) else "answer"
    return out


def _additions(registry: list[dict]) -> str:
    """Approved types added in review (added_in_batch > 0), rendered like the codebook."""
    new = [t for t in registry if t["status"] == "approved" and t.get("added_in_batch", 0) > 0]
    if not new:
        return ""
    lines = ["## Answer types added during discovery", ""]
    for t in new:
        p = " (P)" if t["mode"] == "performance" else ""
        lines.append(f"**{t['name']}:**{p} {t['definition'].strip()}")
        if t.get("include"):
            lines.append("Include: " + "; ".join(t["include"]) + ".")
        if t.get("exclude"):
            lines.append("Exclude: " + "; ".join(t["exclude"]) + ".")
        for ex in t.get("examples", []):
            lines.append(f'For instance, question: "{ex["question"]}" Answer: "{ex["passage"]}"')
        lines.append("")
    return "\n".join(lines) + "\n"


def stamp(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def render_system(blind: bool = False) -> tuple[str, str]:
    """Return (system prompt text, hash)."""
    if blind:
        with open(os.path.join(PROMPTS, "discovery_blind.md")) as f:
            text = f.read().strip() + "\n"
        return text, stamp(text)
    with open(CODEBOOK_MD) as f:
        md = f.read()
    reg = load_registry()
    in_md, in_reg = codebook_md_types(md), {t["name"]: t["mode"] for t in reg
                                             if t.get("added_in_batch", 0) == 0
                                             and not t.get("production_only")}
    if in_md != in_reg:
        raise ValueError(f"codebook.yaml and {os.path.basename(CODEBOOK_MD)} disagree:\n"
                         f"  md only: {sorted(set(in_md.items()) - set(in_reg.items()))}\n"
                         f"  yaml only: {sorted(set(in_reg.items()) - set(in_md.items()))}")
    # The codebook's first line is a file title ("# Discovery-codebook.md"), not instructions.
    body = re.sub(r"\A#[^\n]*\n+", "", md).strip() + "\n"
    if body.count(ADDITIONS_BEFORE) != 1:
        raise ValueError(f"expected one '{ADDITIONS_BEFORE}' heading in {CODEBOOK_MD}")
    text = body.replace(ADDITIONS_BEFORE, _additions(reg) + ADDITIONS_BEFORE)
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    return text, stamp(text)


def render_production() -> tuple[str, str]:
    """The Stage 1d system prompt: production-codebook.md verbatim minus its title line.
    Its answer types must match the registry's full approved set exactly."""
    with open(PRODUCTION_MD) as f:
        md = f.read()
    in_md, in_reg = codebook_md_types(md), approved_types(production=True)
    if in_md != in_reg:
        raise ValueError(f"codebook.yaml and production-codebook.md disagree:\n"
                         f"  md only: {sorted(set(in_md.items()) - set(in_reg.items()))}\n"
                         f"  yaml only: {sorted(set(in_reg.items()) - set(in_md.items()))}")
    text = re.sub(r"\A#[^\n]*\n+", "", md).strip() + "\n"
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    return text, stamp(text)


def render_question() -> tuple[str, str]:
    """The Stage 3c system prompt: question-codebook.md verbatim minus its title line."""
    with open(QUESTION_MD) as f:
        md = f.read()
    text = re.sub(r"\A#[^\n]*\n+", "", md).strip() + "\n"
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    return text, stamp(text)


META_ORDER = [("title", "title"), ("date", "date"), ("gender", "author gender"),
              ("nationality", "author nationality"), ("occupation", "author occupation"),
              ("genre", "genre"), ("audience", "audience")]


def render_user(meta: dict, sentences: list[str], para_breaks: list[int]) -> str:
    """The per-passage message, in the codebook's USER INPUT format. Blank fields are
    omitted. `para_breaks` holds the indexes (0-based) of sentences that start a new
    paragraph after the first."""
    lines = [f"{label}: {meta[k]}" for k, label in META_ORDER if meta.get(k) not in (None, "")]
    lines.append("passage text:")
    lines.append("")
    breaks = set(para_breaks)
    paras, cur = [], []
    for i, s in enumerate(sentences):
        if i in breaks and cur:
            paras.append(" ".join(cur))
            cur = []
        cur.append(f"#{i + 1} {s}")
    if cur:
        paras.append(" ".join(cur))
    return "\n".join(lines) + "\n" + "\n\n".join(paras) + "\n"


def main():
    os.makedirs(RENDERED, exist_ok=True)
    for blind in (False, True):
        text, h = render_system(blind)
        name = f"system_{'blind' if blind else 'discovery'}_{h}.md"
        with open(os.path.join(RENDERED, name), "w") as f:
            f.write(text)
        print(f"{name}  {len(text):,} chars")
    text, h = render_production()
    name = f"system_production_{h}.md"
    with open(os.path.join(RENDERED, name), "w") as f:
        f.write(text)
    print(f"{name}  {len(text):,} chars")
    if os.path.exists(QUESTION_MD):
        text, h = render_question()
        name = f"system_question_{h}.md"
        with open(os.path.join(RENDERED, name), "w") as f:
            f.write(text)
        print(f"{name}  {len(text):,} chars")


if __name__ == "__main__":
    main()
