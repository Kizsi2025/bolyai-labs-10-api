"""Élő kapcsolatpróba a .env-ben beállított szolgáltatóval (a CI ezt nem futtatja)."""
from llm_kliens import beallitasok, chat

b = beallitasok()
print("Szolgáltató:", b["base_url"], "| modell:", b["model"], "| kulcs:", "van" if b["api_key"] else "nincs")
print("Válasz:", chat([{"role": "user", "content": "Válaszolj egy szóval: működik?"}]))
