"""The node pack takes no settings from environment variables (folders come from the panel or ComfyUI)."""

import pathlib
import re

from kdx_console import profiles, store, wildcards

PACK = pathlib.Path(__file__).resolve().parents[1]


def test_package_does_not_read_the_environment():
    sources = [PACK / "__init__.py", *(PACK / "kdx_console").rglob("*.py")]
    pattern = re.compile(r"\benviron\b|\bgetenv\b")
    assert [p.name for p in sources if pattern.search(p.read_text(encoding="utf-8"))] == []


def test_former_variables_are_ignored(tmp_path, monkeypatch):
    for name in ("KDX_WILDCARD_STUDIO_DIR", "KDX_CONSOLE_WILDCARD_DIRS",
                 "KDX_LLM_PROMPTS_DIR", "KDX_LLM_PROMPTS_FILE"):
        monkeypatch.setenv(name, str(tmp_path / name))
    monkeypatch.setattr(wildcards, "_dirs_provider", lambda: [])
    base = str(tmp_path / "kdx_llm")
    monkeypatch.setattr(profiles, "_user_base", lambda: base)
    assert str(tmp_path / "KDX_") not in store.default_root()
    assert wildcards.resolve_dirs()[1] == "auto"
    assert profiles.prompts_dir().startswith(base)
    assert profiles.legacy_path().startswith(base)
