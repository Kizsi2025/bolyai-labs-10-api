# Bolyai Labs – 10. blokk: API-kapu (LLM-hívások és JSON-kimenet)

## Feladatkártya #10 – API integrációs labor

> Ügyfélszolgálati vezetőként szeretném, ha a 6. blokk hibajegy-osztályozója valódi programként futna: API-n hívja a nyelvi modellt, mindig érvényes JSON-t ad vissza, és nem omlik össze, ha a szolgáltató épp túlterhelt.

| Fájl | Feladat |
| --- | --- |
| `llm_kliens.py` | `beallitasok`, `chat` (REST-hívás, újrapróbálás, időkorlát), `json_kinyer`, `json_valasz` (JSON mód és javító kör) |
| `osztalyozo.py` | `osztalyoz`: a hibajegy kategóriája és sürgőssége, ellenőrzött értékekkel |
| `kapcsolat_teszt.py` | élő próba a saját szolgáltatóddal (a CI nem futtatja) |

- [ ] saját repó ebből a sablonból (pl. `api-13b-07`, Public), klónozva VS Code-ba
- [ ] a TODO-k kitöltve, `python -m pytest` zöld helyben és az Actions fülön (**Feladatkártya 10**)
- [ ] `.env` kitöltve (a `.env.pelda` alapján), `python kapcsolat_teszt.py` és `python osztalyozo.py "..."` működik élőben
- [ ] a `.env` NEM került a repóba
- [ ] commitüzenet: `feat: LLM-kliens és osztályozó API-n (feladatkártya #10)`, repólink a Teams-feladatba

**Érték:** 5 sprintpont. **Határidő:** a 2. óra vége.

## A titkok szabálya

Az API-kulcs pénz és felelősség. **Soha** ne írd a kódba, ne commitold, ne másold chatbe. A kulcs a `.env` fájlban van, ezt a `.gitignore` kizárja. A CI-ben egy teszt figyeli, nem került-e kulcs a repóba. Ha mégis felkerült: azonnal szólj, és a kulcsot a szolgáltatónál le kell tiltani.

## Hogyan teszteli a CI a kódot kulcs nélkül?

A `tests/conftest.py` elindít egy **ál-LLM-szervert**, amely ugyanúgy válaszol, mint egy OpenAI-kompatibilis API, csak előre megírt válaszokkal – köztük hibákkal (429, 503, 401) és rossz JSON-nal. Így ellenőrizhető, hogy a kliensed jó kérést küld, újrapróbál, és kezeli a hibás válaszokat.

## Indulás

```bash
git clone https://github.com/<felhasznalonev>/api-13b-07.git
cd api-13b-07
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest
copy .env.pelda .env          # macOS/Linux: cp .env.pelda .env – aztán töltsd ki
python kapcsolat_teszt.py
```
