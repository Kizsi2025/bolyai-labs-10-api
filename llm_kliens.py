"""Bolyai Labs – kis LLM-kliens OpenAI-kompatibilis Chat Completions API-hoz.

Bármelyik szolgáltatóval működik, amelyik ezt a REST-felületet tudja (OpenAI, Gemini OpenAI-kompatibilis
végpontja, helyi Ollama, intézményi proxy). A beállítások környezeti változókból (vagy a .env fájlból) jönnek:
    LLM_BASE_URL  például http://localhost:11434/v1
    LLM_API_KEY   a kulcs (Ollamánál üres is lehet) – SOHA ne írd a kódba!
    LLM_MODEL     a modell neve
"""
import json
import os
import time

import requests
from dotenv import load_dotenv

UJRAPROBALHATO = {429, 500, 502, 503, 504}
MAX_PROBALKOZAS = 3
IDOKORLAT_MP = 30


class LLMHiba(Exception):
    """Az LLM-hívás végleg nem sikerült, vagy a válasz nem használható."""


def beallitasok() -> dict:
    """A kapcsolat beállításai a környezetből; hiányzó cím vagy modell esetén RuntimeError."""
    load_dotenv()
    ...  # TODO: LLM_BASE_URL (a végéről a / levágva), LLM_API_KEY (lehet üres), LLM_MODEL beolvasása;
    #        ha a cím vagy a modell hiányzik: raise RuntimeError(...); visszatérés: {"base_url", "api_key", "model"}


def chat(uzenetek: list[dict], homerseklet: float = 0.0, json_mod: bool = False) -> str:
    """Egy Chat Completions hívás; átmeneti hibánál (429, 5xx) várakozással újrapróbál."""
    b = beallitasok()
    ...  # TODO 1: kérés törzse: model, messages, temperature; json_mod esetén response_format = {"type": "json_object"}
    ...  # TODO 2: fejléc: Authorization: Bearer <kulcs>
    ...  # TODO 3: legfeljebb MAX_PROBALKOZAS-szor: requests.post(f"{base_url}/chat/completions", json=..., headers=..., timeout=IDOKORLAT_MP)
    #          200 → a válasz choices[0].message.content mezője
    #          UJRAPROBALHATO státusz → time.sleep(2 ** probalkozas), és újra
    #          más státusz → raise LLMHiba(...) azonnal
    #          ha elfogytak a próbálkozások → raise LLMHiba(...)


def json_kinyer(szoveg: str) -> dict:
    """Szótár a válaszból; a ```json … ``` keretet levágja. Hibás JSON-ra ValueError."""
    ...  # TODO: strip; ha ``` kerettel kezdődik, vágd le (és a "json" szót); json.loads; ha nem dict → ValueError


def json_valasz(uzenetek: list[dict], kotelezo_kulcsok: list[str], probalkozas: int = 3) -> dict:
    """JSON-objektumot kér; ha a válasz hibás, visszaküldi a hibát a modellnek, és újra kéri."""
    beszelgetes = list(uzenetek)
    ...  # TODO: legfeljebb `probalkozas`-szor: chat(beszelgetes, json_mod=True) → json_kinyer → kötelező kulcsok ellenőrzése.
    #        Ha jó: return. Ha nem: fűzd a beszélgetéshez a modell válaszát (assistant) és egy javító kérést (user),
    #        amely megmondja, mi volt a baj. A végén: raise LLMHiba(...)