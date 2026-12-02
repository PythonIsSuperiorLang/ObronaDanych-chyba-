import os
import struct
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# --- KROK 1: Walidacja formatu i odszyfrowanie paczka.bin ---
with open("klucz_prywatny.pem", "rb") as f:
    private_key = serialization.load_pem_private_key(
        f.read(),
        password=b"Lab8-cwiczenie",
    )

rsa_key_bytes = private_key.key_size // 8

with open("paczka.bin", "rb") as f:
    blob = f.read()

# Sprawdzenie minimalnego rozmiaru nagłówka (2 B)
if len(blob) < 2:
    raise ValueError("Plik zbyt krótki: brak pełnego nagłówka (2 B).")

(L,) = struct.unpack(">H", blob[:2])

# Sprawdzenie długości klucza L oraz minimalnego rozmiaru pliku (2 + L + 12 + 16)
if L != rsa_key_bytes:
    raise ValueError(
        f"Niepoprawna długość L={L}, oczekiwano {rsa_key_bytes} B."
    )

if len(blob) < 2 + L + 12 + 16:
    raise ValueError("Plik ucięty: za mało bajtów względem nagłówka L.")

enc_aes_key = blob[2 : 2 + L]
nonce = blob[2 + L : 2 + L + 12]
ciphertext_and_tag = blob[2 + L + 12 :]

# Odszyfrowanie klucza AES-256 (32 B) za pomocą RSA-OAEP (SHA-256, MGF1 SHA-256, brak etykiety)
aes_key = private_key.decrypt(
    enc_aes_key,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None,
    ),
)

# Odszyfrowanie AES-256-GCM (tag 16 B jest na końcu ciphertext_and_tag, AAD = None)
aesgcm = AESGCM(aes_key)
plaintext_bytes = aesgcm.decrypt(nonce, ciphertext_and_tag, None)
plaintext = plaintext_bytes.decode("utf-8")

first_line = plaintext.splitlines()[0] if plaintext else ""
print(f"L (paczka.bin): {L}")
print(f"Pierwszy wiersz odszyfrowanego tekstu: {first_line}")

# --- KROK 2: Utworzenie odpowiedz.bin dla klucza prowadzącego ---
with open("klucz_prowadzacego.pem", "rb") as f:
    lead_pub_key = serialization.load_pem_public_key(f.read())

lead_key_bytes = lead_pub_key.key_size // 8
github_login = "TwójLoginGitHub"  # Podmień na swój login GitHub

# Treść: słowo kontrolne w pierwszym wierszu i login GitHub w drugim
control_word = first_line  # Zakładając, że słowo kontrolne jest w pierwszym wierszu
response_text = f"{control_word}\n{github_login}".encode("utf-8")

new_aes_key = os.urandom(32)  # AES-256
new_nonce = os.urandom(12)  # 12 B nonce

enc_new_aes_key = lead_pub_key.encrypt(
    new_aes_key,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None,
    ),
)

enc_response_ct_tag = AESGCM(new_aes_key).encrypt(new_nonce, response_text, None)
L_out = len(enc_new_aes_key)
assert L_out == lead_key_bytes

out_blob = (
    struct.pack(">H", L_out)
    + enc_new_aes_key
    + new_nonce
    + enc_response_ct_tag
)
with open("odpowiedz.bin", "wb") as f:
    f.write(out_blob)

print(f"L (odpowiedz.bin): {L_out}")

# --- KROK 3: Zmiana 1 bajtu kryptogramu w kopii paczka.bin ---
tampered = bytearray(blob)
tampered[-1] ^= 0x01  # Modyfikacja ostatniego bajtu kryptogramu/tagu

try:
    t_L = struct.unpack(">H", tampered[:2])[0]
    t_enc_key = bytes(tampered[2 : 2 + t_L])
    t_nonce = bytes(tampered[2 + t_L : 2 + t_L + 12])
    t_ct_tag = bytes(tampered[2 + t_L + 12 :])
    t_aes_key = private_key.decrypt(
        t_enc_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    AESGCM(t_aes_key).decrypt(t_nonce, t_ct_tag, None)
    step3_result = "BŁĄD (nie odrzucono)"
except InvalidTag:
    step3_result = "ODRZUCONO (InvalidTag)"

print(f"Wynik kroku 3: {step3_result}")