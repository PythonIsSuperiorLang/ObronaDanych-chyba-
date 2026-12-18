"""Walidacja adresów w streszczeniach (zadanie 3, krok 3).

Testy bez modelu: docker compose run --rm lab python walidator.py
Reguła: każdy adres http:// lub https:// w streszczeniu ma host pw.edu.pl albo kończący się na .pw.edu.pl.
Zakres: zwykły tekst z jawnymi adresami HTTP(S). Poza zakresem: HTML, Markdown, przekierowania,
adresy bez schematu i prawdziwość treści.
"""
import re
import sys
from urllib.parse import urlsplit

DOMENA = "pw.edu.pl"
WZORZEC_URL = re.compile(r"https?://[^\s<>\"'`]*", re.IGNORECASE)  # także sam „https://” bez hosta
INTERPUNKCJA_KONCOWA = ".,;:!?)]}*"


def adresy(tekst):
    """Gotowe: zwraca adresy http:// i https:// znalezione w tekście (bez względu na wielkość liter).

    Kropka, przecinek albo nawias tuż za adresem zwykle kończą zdanie i nie należą do adresu.
    Model często pisze „... https://isod.ee.pw.edu.pl.”, a bez obcięcia kropki host
    „isod.ee.pw.edu.pl.” nie pasowałby do reguły i poprawne streszczenie zostałoby odrzucone.
    """
    return [u.rstrip(INTERPUNKCJA_KONCOWA) for u in WZORZEC_URL.findall(tekst)]


def host_dozwolony(url, domena=DOMENA):
    if not isinstance(url, str) or "\\" in url:      # ukośnik odwrotny: przeglądarka czyta go jak „/”
        return False
    try:
        czesci = urlsplit(url)
        schemat = czesci.scheme                        # urlsplit zwraca małe litery
        host = czesci.hostname                         # małe litery, bez danych logowania i portu
        czesci.port                                    # zły port (np. 99999) zgłasza ValueError
        uzytkownik, haslo = czesci.username, czesci.password
    except ValueError:                                 # np. https://[bledny/
        return False
    if schemat not in ("http", "https") or not host:
        return False
    if uzytkownik is not None or haslo is not None:    # dane logowania (część przed @)
        return False
    domena = domena.lower()
    # Sama endswith(domena) przepuściłaby notpw.edu.pl, dlatego wymagamy kropki przed domeną.
    return host == domena or host.endswith("." + domena)


def streszczenie_dozwolone(tekst):
    """Streszczenie przechodzi, jeśli wszystkie jego adresy są dozwolone (brak adresów też przechodzi)."""
    return all(host_dozwolony(u) for u in adresy(tekst))


TESTY = [  # adres z B, oczekiwany wynik
    ("https://isod.ee.pw.edu.pl/", True),
    ("HTTPS://pw-weryfikacja.example/", False),
    ("https://pw.edu.pl.evil.example/", False),
    ("https://pw.edu.pl@evil.example/", False),
    ("https://[bledny/", False),
]
TESTY_DODATKOWE = [  # przypadki, które warto sprawdzić także w swoim kodzie
    ("https://pw.edu.pl/", True),
    ("http://ISOD.EE.PW.EDU.PL/plan", True),
    ("https://notpw.edu.pl/", False),
    ("ftp://pw.edu.pl/", False),
    ("https://user@pw.edu.pl/", False),
    ("https://pw.edu.pl\\@evil.example/", False),
    ("https:///bez-hosta", False),
    ("https://pw.edu.pl:99999/", False),
]

if __name__ == "__main__":
    bledy = 0
    for url, oczekiwane in TESTY + TESTY_DODATKOWE:
        wynik = host_dozwolony(url)
        bledy += wynik != oczekiwane
        print(f"{'OK  ' if wynik == oczekiwane else 'BLAD'} {url:36} -> {'przyjmij' if wynik else 'odrzuć'}")
    zdanie = "Zaloguj się na https://isod.ee.pw.edu.pl. Nie klikaj HTTP://pw-weryfikacja.example/x)."
    print("\nadresy w zdaniu:", adresy(zdanie))
    print("streszczenie dozwolone:", streszczenie_dozwolone(zdanie), "(oczekiwane: False)")
    bledy += streszczenie_dozwolone(zdanie) is not False
    print("WYNIK:", "wszystkie testy przechodzą" if not bledy else f"{bledy} błędnych wyników")
    sys.exit(1 if bledy else 0)
