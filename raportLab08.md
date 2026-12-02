# Raport - Laboratorium 8

## Zadanie 1 - RSA na małych liczbach
- p = 1048601
- q = 1398107
- d = 1396416556673
- Czas faktoryzacji: ~0.037702 s
- Odszyfrowany tekst: Klucz RSA o długości 41 bitów rozkładasz na czynniki w ułamku sekundy. Bezpieczne RSA ma co najmniej 2048 bitów.
- Przyczyna braku możliwości złamania klucza 2048-bitowego: Dzielenie próbne ma złożoność O(sqrt(n)), co dla klucza 2048-bitowego wymaga około 2^1024 prób, a to przekracza możliwości obliczeniowe obecnej technologii.

## Zadanie 2 - Podpisy RSA-PSS
- Status dokumentów:
  - faktura.txt: BŁĄD
  - protokol.txt: OK
  - regulamin.txt: BŁĄD
  - umowa.txt: OK
- Wynik weryfikacji własnego podpisu przed zmianą: OK
- Wynik weryfikacji własnego podpisu po zmianie 1 bajtu: BŁĄD
- Brak potwierdzenia z niezaufanego źródła: Poprawny podpis potwierdza jedynie spójność danych oraz fakt ich podpisania kluczem odpowiadającym podanemu kluczowi publicznemu, ale nie gwarantuje tożsamości autora ani zaufania do niego.

## Zadanie 3 - Szyfrowanie hybrydowe
- L (paczka.bin): 256
- L (odpowiedz.bin): 384
- Pierwszy wiersz odszyfrowanego tekstu: Gratulacje, paczka odszyfrowana poprawnie.
- Wynik kroku 3: ODRZUCONO (InvalidTag)
- Przyczyna stosowania szyfrowania hybrydowego: Szyfrowanie symetryczne AES jest znacznie wydajniejsze przy szyfrowaniu dużych plików, natomiast RSA pozwala na bezpieczne przekazanie krótkiego klucza symetrycznego bez wcześniejszego ustalania wspólnego sekretu.