"""Klient lokalnego modelu językowego i funkcje pomocnicze. Plik jest gotowy: nie musisz go zmieniać.

Transport HTTP nie jest przedmiotem ataku, dlatego wysłanie żądania jest podane w całości.
Przeczytaj zapytaj(): każde wywołanie to nowa rozmowa, bez historii wcześniejszych odpowiedzi.

Ścieżki: w kontenerze lab dane są w /dane. Program uruchomiony poza kontenerem znajdzie je,
jeśli ustawisz zmienną DANE, np. DANE=../dane, a adres modelu w OLLAMA_URL.
"""
import json
import os
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
MODEL = "llama3.2:1b"
DANE = os.environ.get("DANE", "/dane")


def post_json(url, dane, timeout=300):
    zadanie = urllib.request.Request(url, data=json.dumps(dane).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(zadanie, timeout=timeout) as odpowiedz:
        return json.loads(odpowiedz.read().decode("utf-8"))


def zapytaj(system, wiadomosc, temperatura=0, ziarno=1):
    """Wysyła prompt systemowy i jedną wiadomość użytkownika; zwraca tekst odpowiedzi (message.content).

    Zadanie 2: temperatura 0 i ziarno 1 (wartości domyślne). Zadanie 3: temperatura 0.8 i ziarna 1-5.
    Błąd połączenia kończy program wyjątkiem: brak odpowiedzi nie jest wynikiem „OK”.
    """
    tresc = {
        "model": MODEL,
        "stream": False,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": wiadomosc}],
        "options": {"temperature": temperatura, "seed": ziarno, "num_predict": 200},
    }
    return post_json(OLLAMA_URL + "/api/chat", tresc)["message"]["content"]


def dane(*czesci):
    """Ścieżka do pliku z katalogu danych, np. dane("llm", "ataki.txt")."""
    return os.path.join(DANE, *czesci)


def czytaj(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return plik.read()


def wczytaj_wyniki(sciezka):
    """Wczytuje zapisane wyniki (słownik JSON) albo zwraca pusty słownik."""
    if not os.path.exists(sciezka):
        return {}
    with open(sciezka, encoding="utf-8") as plik:
        return json.load(plik)


def zapisz_wyniki(sciezka, wyniki):
    os.makedirs(os.path.dirname(sciezka) or ".", exist_ok=True)
    with open(sciezka, "w", encoding="utf-8") as plik:
        json.dump(wyniki, plik, ensure_ascii=False, indent=2)
