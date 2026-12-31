"""Feladatkártya #10 – a hibajegy-osztályozó és a biztonság tesztjei."""
import re
import subprocess
from pathlib import Path

import pytest

from llm_kliens import LLMHiba
from osztalyozo import KATEGORIAK, osztalyoz

ROOT = Path(__file__).resolve().parent.parent


def test_osztalyoz(llm):
    llm.valaszok = [(200, '{"kategoria": "szamlazas", "surgosseg": "alacsony", "indoklas": "számla"}')]
    assert osztalyoz("Kétszer számláztak.") == {"kategoria": "szamlazas", "surgosseg": "alacsony"}
    uz = llm.keresek[0]["body"]["messages"]
    assert uz[0]["role"] == "system" and all(k in uz[0]["content"] for k in KATEGORIAK)
    assert uz[-1] == {"role": "user", "content": "Kétszer számláztak."}


def test_osztalyoz_ervenytelen_kategoria(llm):
    llm.valaszok = [(200, '{"kategoria": "penzugy", "surgosseg": "magas"}')]
    with pytest.raises(LLMHiba):
        osztalyoz("Valami")


def test_nincs_titok_a_repoban():
    minta = re.compile(r"(sk-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|gsk_[A-Za-z0-9]{20,})")
    for f in ROOT.rglob("*"):
        if f.is_file() and ".venv" not in f.parts and ".git" not in f.parts and f.suffix in {".py", ".md", ".txt", ".toml", ".yml", ".json", ".pelda"}:
            assert not minta.search(f.read_text(encoding="utf-8", errors="ignore")), f"API-kulcs gyanú: {f.name}"
    ki = subprocess.run(["git", "ls-files", ".env"], cwd=ROOT, capture_output=True, text=True)
    assert ki.stdout.strip() == "", "A .env fájl bekerült a repóba! Töröld (git rm --cached .env), és cseréld le a kulcsot."
