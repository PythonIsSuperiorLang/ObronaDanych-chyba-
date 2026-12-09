# Dowody - Laboratorium 10 (Gabriel Wasiluk, 337633)

Środowisko: Windows 11 (10.0.26200), 16 rdzeni logicznych, Python 3.13.14, cryptography 46.0.7,
pula procesów `multiprocessing.Pool` (start: spawn).

## Zadanie 1 - ECB

```
> python zad1_ecb.py pliki-dla-studentow/dane.bin
Plik: pliki-dla-studentow/dane.bin, 1048576 B, porcji: 16, pracownikow: 4
Rownolegle == sekwencyjnie (bajt po bajcie): True
SHA-256 kryptogramu (16 hex): 393bf238029cfbf8
Roznych blokow 16 B: 32768 / 65536
```

## Zadanie 2 - CBC

```
> python zad2_cbc.py pliki-dla-studentow/cbc.bin
Plik: pliki-dla-studentow/cbc.bin, 1359856 B kryptogramu, porcji: 21, pracownikow: 4
Rownolegle == sekwencyjnie (bajt po bajcie): True
Dlugosc tekstu: 1359846 B
SHA-256 tekstu (16 hex): 829b2726e1c41c53
Ostatni wiersz: Wiersz 16384: koniec pliku, słowo kontrolne RUBIN-2048.
```


## Zadanie 3 - CTR i pomiar

```
> python zad3_ctr.py pliki-dla-studentow/dane.bin
=== Krok 1: dane.bin, CTR, porcja 64 KiB, pula 4 procesow ===
Rownolegle == sekwencyjnie (bajt po bajcie): True
SHA-256 kryptogramu (16 hex): 49a720d2ee1b6680
Roznych blokow 16 B: 65536 / 65536

=== Krok 2-3: pomiar CTR, 8 MiB losowych danych, 3 powtorzenia, mediana ===
Jezyk: Python 3.13.14, cryptography 46.0.7 (OpenSSL)
Pula: procesow (multiprocessing.Pool), porcja: 1048576 B (1024 KiB), porcji: 8
Rdzenie logiczne (os.cpu_count): 16, system: Windows-11-10.0.26200-SP0
Wszystkie wyniki (3 x sekw., 6 x pula) == sekwencyjny: True

| Wariant | Przetwarzanie [ms] | MiB/s | Calosc [ms] | MiB/s |
|---|---:|---:|---:|---:|
| sekwencyjnie | 16.96 | 472 | - | - |
| pula 1 | 46.82 | 171 | 481.94 | 17 |
| pula 4 | 24.61 | 325 | 640.30 | 12 |

Surowe czasy [ms]:
  sekwencyjnie: przetwarzanie [17.06, 13.29, 16.96]
  pula 1: przetwarzanie [51.33, 39.56, 46.82], calosc [481.94, 461.29, 491.4]
  pula 4: przetwarzanie [24.16, 24.61, 26.69], calosc [712.83, 631.97, 640.3]
```

### Metoda pomiaru

- Każde powtórzenie puli: `t_start` → utworzenie puli → rozgrzewka (zadania wykonane i odebrane,
  aż odpowie każdy z N pracowników) → `t1` → podział + `pool.map` + `b"".join` → `t2` → `close()` + `join()` → `t_koniec`.
- Przetwarzanie = `t2 - t1`, całość = `t_koniec - t_start`; mediana z 3 powtórzeń.
- Losowanie danych (`os.urandom`), wzorzec sekwencyjny i porównania wyników są poza zegarem.
- Przepustowość = 8 MiB / czas [s].
