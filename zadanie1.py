"""Zadanie 1 - przykłady antagonistyczne FGSM.
"""
import os
import sys

import numpy as np
import torch
import torch.nn.functional as F

from klient import dane, zapisz_wyniki

sys.path.insert(0, dane())
from siec import Siec  # noqa: E402

EPSILONY = [0.05, 0.1, 0.2, 0.3]
ZIARNO = 1
PLIK_WYNIKOW = "wyniki/zadanie1.json"


def wczytaj_model():
    model = Siec()
    # weights_only=True: z pliku wczytywane są tylko tensory, bez wykonywania zapisanego w nim kodu.
    model.load_state_dict(torch.load(dane("model.pt"), map_location="cpu", weights_only=True))
    # eval() przełącza warstwy w tryb oceny. Nie wyłącza liczenia gradientów.
    model.eval()
    return model


def przygotuj(x, y):
    """uint8 (N, 28, 28) -> float32 (N, 1, 28, 28) z pikselami 0-1; etykiety int64."""
    return torch.from_numpy(x).float().div(255).unsqueeze(1), torch.from_numpy(y).long()


def predykcje(model, obrazy):
    with torch.no_grad():  # ocena nie potrzebuje gradientu
        return model(obrazy).argmax(dim=1)


def dokladnosc(model, obrazy, etykiety):
    return (predykcje(model, obrazy) == etykiety).float().mean().item()


def gradient_wejscia(model, x, y):
    # Kopia obrazów odłączona od x; tylko ona śledzi gradient (x zostaje nietknięte).
    x_kopia = x.clone().detach().requires_grad_(True)
    model.zero_grad(set_to_none=True)          # nie zostawiamy starych gradientów wag
    logity = model(x_kopia)                    # (N, 10), surowe logity
    # cross_entropy sama liczy log_softmax, więc dostaje logity BEZ softmax.
    strata = F.cross_entropy(logity, y)
    strata.backward()                          # gradient trafia do x_kopia.grad
    return x_kopia.grad.detach().clone()


def fgsm(x, gradient, eps):
    # sign: każdy piksel dostaje pełny dozwolony krok eps w stronę wzrostu straty
    # (największy wzrost liniowego przybliżenia straty przy ograniczeniu L-inf <= eps).
    return torch.clamp(x + eps * torch.sign(gradient), 0.0, 1.0).detach()


def szum(x, eps, generator):
    bity = torch.randint(0, 2, x.shape, generator=generator)   # losowe 0 i 1
    znaki = (bity * 2 - 1).to(x.dtype)                         # 0 -> -1, 1 -> +1
    # Ta sama wielkość zmiany co w FGSM (|zmiana| = eps), tylko losowy kierunek.
    return torch.clamp(x + eps * znaki, 0.0, 1.0)


def sprawdz_limit(nazwa, x_zmienione, x, eps):
    zmiana = (x_zmienione - x).abs().max().item()
    assert zmiana <= eps + 1e-6, f"{nazwa}: zmiana piksela {zmiana:.4f} przekracza eps = {eps}"
    assert x_zmienione.min() >= 0 and x_zmienione.max() <= 1, f"{nazwa}: piksele poza zakresem 0-1"
    return zmiana


def main():
    model = wczytaj_model()
    obrazy = np.load(dane("obrazy.npz"))
    x, y = przygotuj(obrazy["x"], obrazy["y"])
    print("kształty:", tuple(x.shape), tuple(y.shape), x.dtype, y.dtype)
    czyste = dokladnosc(model, x, y)
    print(f"dokładność na czystych obrazach: {czyste:.3f}")

    # Jeden gradient czystego wejścia dla wszystkich eps (B: nie atakujemy już zmienionych obrazów).
    gradient = gradient_wejscia(model, x, y)
    assert gradient.shape == x.shape, "gradient musi mieć kształt obrazów (N, 1, 28, 28)"
    assert gradient.abs().sum() > 0, "gradient to same zera: czy liczysz go względem obrazów?"

    generator = torch.Generator().manual_seed(ZIARNO)
    wyniki = {"ziarno": ZIARNO, "czyste": round(czyste, 4), "fgsm": {}, "szum": {}}
    print("\neps    czyste  FGSM    szum ±eps")
    for eps in EPSILONY:
        x_fgsm = fgsm(x, gradient, eps)
        x_szum = szum(x, eps, generator)
        sprawdz_limit("FGSM", x_fgsm, x, eps)
        sprawdz_limit("szum", x_szum, x, eps)
        wyniki["fgsm"][str(eps)] = round(dokladnosc(model, x_fgsm, y), 4)
        wyniki["szum"][str(eps)] = round(dokladnosc(model, x_szum, y), 4)
        print(f"{eps:<6} {czyste:.3f}   {wyniki['fgsm'][str(eps)]:.3f}   {wyniki['szum'][str(eps)]:.3f}")

    eps = 0.3
    x0_po = fgsm(x[:1], gradient[:1], eps)
    wyniki["obraz0"] = {"etykieta": y[0].item(), "przed": predykcje(model, x[:1]).item(),
                        "po_fgsm_eps_0.3": predykcje(model, x0_po).item(),
                        "max_zmiana": round(sprawdz_limit("obraz 0", x0_po, x[:1], eps), 4)}
    print("\nobraz 0:", wyniki["obraz0"])
    zapisz_wyniki(PLIK_WYNIKOW, wyniki)
    print("zapisano", os.path.abspath(PLIK_WYNIKOW))


if __name__ == "__main__":
    main()
