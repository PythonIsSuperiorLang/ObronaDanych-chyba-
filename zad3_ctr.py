import argparse
import os
import platform
import time
from multiprocessing import Pool
from multiprocessing.pool import ThreadPool
import cryptography

from wspolne import (PORCJA, PRACOWNICY, BLOK, wczytaj, sha16, rozne_bloki, offsety,
                     ctr_szyfruj, prac_ctr, prac_rozgrzewka, mediana, mibs)

ROZMIAR_POMIARU = 8 * 1024 * 1024     # 8 MiB
POWTORZENIA = 3


def ctr_w_puli(pula, dane, porcja):
    """Podzial, przeslanie do pracownikow, zlaczenie wynikow (to mierzymy jako 'przetwarzanie')."""
    zadania = [(dane[o:o + porcja], o // BLOK) for o in offsety(len(dane), porcja)]
    return b"".join(pula.map(prac_ctr, zadania, chunksize=1))


def rozgrzej(pula, n):
    """Wykonuje i odbiera zadania rozgrzewajace az odpowie wszystkich n pracownikow."""
    for _ in range(20):
        ids = set(pula.map(prac_rozgrzewka, range(4 * n), chunksize=1))
        if len(ids) == n:
            return
    raise RuntimeError("Nie udalo sie rozgrzac wszystkich pracownikow")


def krok1(sciezka):
    dane = wczytaj(sciezka)
    with Pool(PRACOWNICY) as pula:
        rownolegle = ctr_w_puli(pula, dane, PORCJA)
    sekwencyjnie = ctr_szyfruj(dane, 0)
    print("=== Krok 1: dane.bin, CTR, porcja 64 KiB, pula 4 procesow ===")
    print(f"Rownolegle == sekwencyjnie (bajt po bajcie): {rownolegle == sekwencyjnie}")
    print(f"SHA-256 kryptogramu (16 hex): {sha16(rownolegle)}")
    print(f"Roznych blokow 16 B: {rozne_bloki(rownolegle)} / {len(rownolegle) // BLOK}")
    print()


def pomiar(porcja, uzyj_watkow):
    assert porcja % BLOK == 0, "porcja musi byc wielokrotnoscia 16 B"
    KlasaPuli = ThreadPool if uzyj_watkow else Pool
    rodzaj = "watkow (ThreadPool)" if uzyj_watkow else "procesow (multiprocessing.Pool)"

    # Poza pomiarem: losowanie danych i wzorzec do porownan
    dane = os.urandom(ROZMIAR_POMIARU)
    ctr_szyfruj(bytes(4096), 0)                  # rozgrzanie biblioteki w procesie glownym
    wzorzec = ctr_szyfruj(dane, 0)

    wiersze = []
    zgodne = True                                # czy KAZDY wynik == wzorzec

    # --- sekwencyjnie ---
    czasy = []
    for _ in range(POWTORZENIA):
        t0 = time.perf_counter()
        wynik = ctr_szyfruj(dane, 0)
        czasy.append(time.perf_counter() - t0)
        zgodne &= (wynik == wzorzec)             # poza zegarem
    wiersze.append(("sekwencyjnie", mediana(czasy), None, czasy, None))

    # --- pula 1 i 4 ---
    for n in (1, PRACOWNICY):
        czasy_przetw, czasy_calosci = [], []
        for _ in range(POWTORZENIA):
            t_start = time.perf_counter()
            pula = KlasaPuli(n)                  # start
            rozgrzej(pula, n)                    # rozgrzanie (zadania wykonane i odebrane)
            t1 = time.perf_counter()
            wynik = ctr_w_puli(pula, dane, porcja)   # przetwarzanie w gotowej puli
            t2 = time.perf_counter()
            pula.close()                         # zamkniecie
            pula.join()
            t_koniec = time.perf_counter()
            czasy_przetw.append(t2 - t1)
            czasy_calosci.append(t_koniec - t_start)
            zgodne &= (wynik == wzorzec)         # poza zegarem
        wiersze.append((f"pula {n}", mediana(czasy_przetw), mediana(czasy_calosci),
                        czasy_przetw, czasy_calosci))

    # --- raport ---
    print(f"=== Krok 2-3: pomiar CTR, 8 MiB losowych danych, {POWTORZENIA} powtorzenia, mediana ===")
    print(f"Jezyk: Python {platform.python_version()}, cryptography {cryptography.__version__} (OpenSSL)")
    print(f"Pula: {rodzaj}, porcja: {porcja} B ({porcja // 1024} KiB), porcji: {len(range(0, ROZMIAR_POMIARU, porcja))}")
    print(f"Rdzenie logiczne (os.cpu_count): {os.cpu_count()}, system: {platform.platform()}")
    print(f"Wszystkie wyniki ({POWTORZENIA} x sekw., {2 * POWTORZENIA} x pula) == sekwencyjny: {zgodne}")
    print()
    print("| Wariant | Przetwarzanie [ms] | MiB/s | Calosc [ms] | MiB/s |")
    print("|---|---:|---:|---:|---:|")
    for nazwa, przetw, calosc, _, _ in wiersze:
        if calosc is None:
            print(f"| {nazwa} | {przetw*1000:.2f} | {mibs(ROZMIAR_POMIARU, przetw):.0f} | - | - |")
        else:
            print(f"| {nazwa} | {przetw*1000:.2f} | {mibs(ROZMIAR_POMIARU, przetw):.0f} "
                  f"| {calosc*1000:.2f} | {mibs(ROZMIAR_POMIARU, calosc):.0f} |")
    print()
    print("Surowe czasy [ms]:")
    for nazwa, _, _, cp, cc in wiersze:
        txt = f"  {nazwa}: przetwarzanie {[round(c*1000, 2) for c in cp]}"
        if cc is not None:
            txt += f", calosc {[round(c*1000, 2) for c in cc]}"
        print(txt)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dane", nargs="?", default="dane.bin")
    p.add_argument("--porcja", type=int, default=1024 * 1024)
    p.add_argument("--watki", action="store_true")
    a = p.parse_args()
    krok1(a.dane)
    pomiar(a.porcja, a.watki)


if __name__ == "__main__":
    main()
