"""Feladatkártya #10 – a kliens tesztjei az ál-LLM-szerverrel."""
import json

import pytest
import requests

import llm_kliens
from llm_kliens import LLMHiba, beallitasok, chat, json_kinyer, json_valasz

UZENET = [{"role": "user", "content": "Szia!"}]


def test_beallitasok_a_kornyezetbol(llm, monkeypatch):
    b = beallitasok()
    assert b == {"base_url": llm.url, "api_key": "teszt-kulcs", "model": "teszt-modell"}, "A cím végéről a /-t vágd le."
    monkeypatch.setenv("LLM_MODEL", "")
    with pytest.raises(RuntimeError):
        beallitasok()


def test_keres_formatuma(llm):
    llm.valaszok = [(200, "Szia, miben segíthetek?")]
    assert chat(UZENET, homerseklet=0.2) == "Szia, miben segíthetek?"
    k = llm.keresek[0]
    assert k["path"] == "/v1/chat/completions"
    assert k["headers"].get("Authorization") == "Bearer teszt-kulcs"
    assert k["body"]["model"] == "teszt-modell" and k["body"]["messages"] == UZENET
    assert k["body"]["temperature"] == 0.2
    assert "response_format" not in k["body"]


def test_json_mod(llm):
    llm.valaszok = [(200, "{}")]
    chat(UZENET, json_mod=True)
    assert llm.keresek[0]["body"]["response_format"] == {"type": "json_object"}


def test_idokorlat(llm, monkeypatch):
    kapott = {}
    eredeti = requests.post

    def kem(*a, **kw):
        kapott.update(kw)
        return eredeti(*a, **kw)

    monkeypatch.setattr(requests, "post", kem)
    llm.valaszok = [(200, "ok")]
    chat(UZENET)
    assert kapott.get("timeout"), "Adj meg időkorlátot (timeout=IDOKORLAT_MP), különben a program örökre várhat."


def test_ujraprobalas_atmeneti_hibanal(llm):
    llm.valaszok = [(429, "túl sok kérés"), (503, "túlterhelt"), (200, "végre")]
    assert chat(UZENET) == "végre"
    assert len(llm.keresek) == 3


def test_vegleges_hiba(llm):
    llm.valaszok = [(401, "érvénytelen kulcs")]
    with pytest.raises(LLMHiba):
        chat(UZENET)
    assert len(llm.keresek) == 1, "401-nél nincs értelme újrapróbálni."
    llm.valaszok = [(500, "x"), (500, "x"), (500, "x"), (200, "késő")]
    with pytest.raises(LLMHiba):
        chat(UZENET)
    assert len(llm.keresek) == 4, "Legfeljebb MAX_PROBALKOZAS (3) próbálkozás."


def test_json_kinyer():
    assert json_kinyer('{"a": 1}') == {"a": 1}
    assert json_kinyer('```json\n{"a": 1}\n```') == {"a": 1}
    with pytest.raises(ValueError):
        json_kinyer("Persze! Íme: a = 1")
    with pytest.raises(ValueError):
        json_kinyer("[1, 2]")


def test_json_valasz_javito_kor(llm):
    llm.valaszok = [(200, "Persze! A kategória: számlázás."), (200, '{"kategoria": "szamlazas"}'),
                    (200, '{"kategoria": "szamlazas", "surgosseg": "alacsony"}')]
    adat = json_valasz(UZENET, ["kategoria", "surgosseg"])
    assert adat == {"kategoria": "szamlazas", "surgosseg": "alacsony"}
    assert len(llm.keresek) == 3
    utolso = llm.keresek[2]["body"]["messages"]
    assert len(utolso) > len(UZENET) and utolso[-1]["role"] == "user", "A javító kérés a beszélgetés végére kerüljön."
    assert all(k["body"].get("response_format") == {"type": "json_object"} for k in llm.keresek)


def test_json_valasz_feladja(llm):
    llm.valaszok = [(200, "nem json")] * 3
    with pytest.raises(LLMHiba):
        json_valasz(UZENET, ["kategoria"])
