"""Read-only access to KDX-LLM system prompts (no import of KDX-LLM).

KDX-LLM 0.10+ keeps one text file per prompt in ``<ComfyUI user dir>/kdx_llm/system_prompts/``
(``<name>.md`` or ``<name>.txt``). The file holds the
prompt text as written; the file name is the profile name.
"""

from __future__ import annotations

import os

from .engine import StudioError

EXTENSIONS = (".md", ".txt")


def _user_base() -> str:
    try:
        import folder_paths  # type: ignore

        return os.path.join(folder_paths.get_user_directory(), "kdx_llm")
    except Exception:
        return ""


def prompts_dir() -> str:
    base = _user_base()
    return os.path.join(base, "system_prompts") if base else ""


def _files(folder: str) -> dict[str, str]:
    found: dict[str, str] = {}
    try:
        entries = sorted(os.listdir(folder))
    except OSError:
        return found
    for fn in entries:
        stem, ext = os.path.splitext(fn)
        if fn.startswith(".") or not stem or ext.lower() not in EXTENSIONS:
            continue
        path = os.path.join(folder, fn)
        if os.path.isfile(path) and not (stem in found and found[stem].lower().endswith(".md")):
            found[stem] = path
    return found


def names(folder: str | None = None) -> list[str]:
    return sorted(_files(prompts_dir() if folder is None else folder))


def resolve(name: str, folder: str | None = None) -> str:
    """Prompt text of profile ``name``; empty name -> ''. Unknown name -> StudioError."""
    name = (name or "").strip()
    if not name:
        return ""
    folder = prompts_dir() if folder is None else folder
    path = _files(folder).get(name)
    if path:
        with open(path, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
            return f.read()
    raise StudioError(
        f"KDX Wildcard Studio: system prompt '{name}' was not found (KDX-LLM folder {folder or 'kdx_llm/system_prompts'}). "
        "Pick another one in the panel or turn LLM off.")
