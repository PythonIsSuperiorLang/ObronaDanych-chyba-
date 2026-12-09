import sys
from multiprocessing import Pool

from wspolne import (PORCJA, PRACOWNICY, BLOK, IV_CBC, wczytaj, sha16, offsety,
                     cbc_deszyfruj_surowo, usun_pkcs7, prac_cbc)


def main():
    sciezka = sys.argv[1] if len(sys.argv) > 1 else "cbc.bin"
    kryptogram = wczytaj(sciezka)
    assert len(kryptogram) % BLOK == 0

    # 1. Porcja 0 -> IV z czesci wspolnej; porcja o > 0 -> ostatni blok
    #    POPRZEDNIEJ porcji KRYPTOGRAMU, czyli kryptogram[o-16:o]
    zadania = []
    for o in offsety(len(kryptogram), PORCJA):
        iv = IV_CBC if o == 0 else kryptogram[o - BLOK:o]
        zadania.append((kryptogram[o:o + PORCJA], iv))

    with Pool(PRACOWNICY) as pula:
        wyniki = pula.map(prac_cbc, zadania, chunksize=1)

    # 2. Zlaczenie i JEDNOKROTNE usuniecie paddingu na koncu
    rownolegle = usun_pkcs7(b"".join(wyniki))
    sekwencyjnie = usun_pkcs7(cbc_deszyfruj_surowo(kryptogram, IV_CBC))

    # 3. Wyniki
    tekst = rownolegle.decode("utf-8")
    wiersze = tekst.splitlines()
    print(f"Plik: {sciezka}, {len(kryptogram)} B kryptogramu, porcji: {len(zadania)}, pracownikow: {PRACOWNICY}")
    print(f"Rownolegle == sekwencyjnie (bajt po bajcie): {rownolegle == sekwencyjnie}")
    print(f"Dlugosc tekstu: {len(rownolegle)} B")
    print(f"SHA-256 tekstu (16 hex): {sha16(rownolegle)}")
    print(f"Ostatni wiersz: {wiersze[-1] if wiersze else ''}")


if __name__ == "__main__":
    main()
