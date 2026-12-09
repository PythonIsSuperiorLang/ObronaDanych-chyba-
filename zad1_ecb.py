import sys
from multiprocessing import Pool

from wspolne import (PORCJA, PRACOWNICY, BLOK, wczytaj, sha16, rozne_bloki,
                     offsety, ecb_szyfruj, prac_ecb)


def main():
    sciezka = sys.argv[1] if len(sys.argv) > 1 else "dane.bin"
    dane = wczytaj(sciezka)
    assert len(dane) % BLOK == 0

    # 1. Podzial na porcje 64 KiB i szyfrowanie w puli 4 pracownikow
    porcje = [dane[o:o + PORCJA] for o in offsety(len(dane), PORCJA)]
    with Pool(PRACOWNICY) as pula:
        wyniki = pula.map(prac_ecb, porcje, chunksize=1)   # map zachowuje kolejnosc
    rownolegle = b"".join(wyniki)

    # 2. Sekwencyjnie - jedno wywolanie biblioteki na calym pliku
    sekwencyjnie = ecb_szyfruj(dane)

    # 3. Wyniki
    print(f"Plik: {sciezka}, {len(dane)} B, porcji: {len(porcje)}, pracownikow: {PRACOWNICY}")
    print(f"Rownolegle == sekwencyjnie (bajt po bajcie): {rownolegle == sekwencyjnie}")
    print(f"SHA-256 kryptogramu (16 hex): {sha16(rownolegle)}")
    print(f"Roznych blokow 16 B: {rozne_bloki(rownolegle)} / {len(rownolegle) // BLOK}")


if __name__ == "__main__":
    main()
