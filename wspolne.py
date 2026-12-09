import hashlib
import os
import statistics
import threading
import time

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding

KLUCZ = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
IV_CBC = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
NONCE_CTR = bytes.fromhex("f0f1f2f3f4f5f6f7")

BLOK = 16
PORCJA = 64 * 1024          # 65536 B = 4096 blokow AES
PRACOWNICY = 4


# ---------- pomocnicze ----------

def wczytaj(sciezka):
    with open(sciezka, "rb") as f:      # zawsze binarnie
        return f.read()


def sha16(dane):
    """Pierwsze 16 znakow hex SHA-256."""
    return hashlib.sha256(dane).hexdigest()[:16]


def rozne_bloki(dane):
    """Liczba roznych blokow 16 B."""
    assert len(dane) % BLOK == 0
    return len({dane[i:i + BLOK] for i in range(0, len(dane), BLOK)})


def offsety(dlugosc, porcja):
    """Offsety poczatkow porcji: 0, porcja, 2*porcja, ..."""
    return range(0, dlugosc, porcja)


def mediana(czasy):
    return statistics.median(czasy)


def mibs(liczba_bajtow, czas_s):
    return liczba_bajtow / 1048576 / czas_s


# ---------- AES: kazde wywolanie tworzy WLASNY kontekst szyfru ----------

def ecb_szyfruj(dane):
    """AES-256-ECB bez dopelnienia (dane musza byc wielokrotnoscia 16 B)."""
    assert len(dane) % BLOK == 0, "ECB bez paddingu wymaga pelnych blokow"
    enc = Cipher(algorithms.AES(KLUCZ), modes.ECB()).encryptor()
    return enc.update(dane) + enc.finalize()


def cbc_deszyfruj_surowo(dane, iv):
    """AES-256-CBC deszyfrowanie BEZ usuwania dopelnienia."""
    assert len(dane) % BLOK == 0, "CBC wymaga pelnych blokow"
    dec = Cipher(algorithms.AES(KLUCZ), modes.CBC(iv)).decryptor()
    return dec.update(dane) + dec.finalize()


def usun_pkcs7(dane):
    unpadder = padding.PKCS7(128).unpadder()      # 128 bitow = blok AES
    return unpadder.update(dane) + unpadder.finalize()


def blok_licznika(nr_bloku):
    """Blok licznika CTR: nonce (8 B) || numer bloku (8 B, big-endian)."""
    return NONCE_CTR + nr_bloku.to_bytes(8, "big")


def ctr_szyfruj(dane, nr_bloku_startowego=0):
    """AES-256-CTR od podanego numeru bloku (szyfrowanie = deszyfrowanie)."""
    enc = Cipher(algorithms.AES(KLUCZ), modes.CTR(blok_licznika(nr_bloku_startowego))).encryptor()
    return enc.update(dane) + enc.finalize()


# ---------- funkcje pracownikow (poziom modulu -> importowalne) ----------

def prac_ecb(porcja):
    return ecb_szyfruj(porcja)


def prac_cbc(argumenty):
    porcja, iv = argumenty
    return cbc_deszyfruj_surowo(porcja, iv)


def prac_ctr(argumenty):
    porcja, nr_bloku = argumenty
    return ctr_szyfruj(porcja, nr_bloku)


def prac_rozgrzewka(_):
    """Inicjalizuje biblioteke w pracowniku i zwraca jego identyfikator."""
    ctr_szyfruj(bytes(4096), 0)
    time.sleep(0.01)            # zeby kazdy pracownik dostal zadanie
    return os.getpid(), threading.get_ident()
