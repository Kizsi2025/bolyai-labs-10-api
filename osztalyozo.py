"""Hibajegy-osztályozó: a 6. blokk promptja, most Python-programból, API-n keresztül.

Használat: python osztalyozo.py "A bot 40 másodperc után sem válaszol."
"""
import json
import sys

from llm_kliens import LLMHiba, json_valasz

KATEGORIAK = ["lassu_valasz", "hibas_valasz", "szamlazas", "egyeb"]
SURGOSSEGEK = ["alacsony", "magas"]
RENDSZER = (
    "Te a Bolyai Labs ügyfélszolgálatának hibajegy-osztályozója vagy. Minden hibajegyet sorolj be pontosan "
    "egy kategóriába: lassu_valasz (lassú vagy időtúllépéses válasz), hibas_valasz (rossz, értelmetlen vagy "
    "kitalált válasz), szamlazas (díjak, számlák, előfizetés), egyeb (minden más). A sürgősség magas, ha az "
    "ügyfél munkája leállt vagy sok felhasználót érint, különben alacsony. Csak egy JSON-objektummal válaszolj: "
    '{"kategoria": "...", "surgosseg": "alacsony" vagy "magas"}'
)


def osztalyoz(jegy: str) -> dict:
    """A hibajegy kategóriája és sürgőssége; érvénytelen értékre LLMHiba."""
    ...  # TODO: üzenetek (system: RENDSZER, user: jegy) → json_valasz(..., ["kategoria", "surgosseg"]);
    #        ha a kategória vagy a sürgősség nem érvényes → raise LLMHiba(...); visszatérés: csak a két kulcs


if __name__ == "__main__":
    print(json.dumps(osztalyoz(" ".join(sys.argv[1:]) or "Fél perce nem jön válasz."), ensure_ascii=False))
