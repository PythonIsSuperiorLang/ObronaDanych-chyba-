import glob
import os
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

# --- KROK 1: Weryfikacja 4 dokumentów ---
public_key_file = "klucz_podpisu.pem"
results_step1 = {}

if os.path.exists(public_key_file):
    with open(public_key_file, "rb") as f:
        pub_key = serialization.load_pem_public_key(f.read())

    # Pobranie wszystkich plików .txt z katalogu dokumenty
    doc_files = sorted(glob.glob("dokumenty/*.txt"))

    for doc_path in doc_files:
        sig_path = doc_path + ".sig"
        if os.path.exists(sig_path):
            with open(doc_path, "rb") as f_doc:
                data = f_doc.read()
            with open(sig_path, "rb") as f_sig:
                signature = f_sig.read()

            try:
                pub_key.verify(
                    signature,
                    data,
                    padding.PSS(
                        mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=32,
                    ),
                    hashes.SHA256(),
                )
                results_step1[os.path.basename(doc_path)] = "OK"
            except InvalidSignature:
                results_step1[os.path.basename(doc_path)] = "BŁĄD"
            except Exception as e:
                results_step1[os.path.basename(doc_path)] = (
                    f"BŁĄD ({type(e).__name__})"
                )
        else:
            results_step1[os.path.basename(doc_path)] = "BRAK PODPISU (.sig)"
else:
    print(f"Brak pliku {public_key_file} do weryfikacji dokumentów.")

# --- KROK 2: Generowanie własnej pary kluczy i podpisanie podpis.txt ---
github_login = "TwójLoginGitHub"  # Podmień na swój login GitHub
content = f"Laboratorium 8: {github_login}"

# Generowanie klucza RSA 3072 bity
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=3072,
)
my_pub_key = private_key.public_key()

# Zapis klucza publicznego do PEM
with open("moj_klucz_publiczny.pem", "wb") as f:
    f.write(
        my_pub_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )

# Zapis pliku podpis.txt
data_to_sign = content.encode("utf-8")
with open("podpis.txt", "wb") as f:
    f.write(data_to_sign)

# Podpisanie pliku
my_signature = private_key.sign(
    data_to_sign,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=32,
    ),
    hashes.SHA256(),
)

with open("podpis.txt.sig", "wb") as f:
    f.write(my_signature)

# Weryfikacja własnego podpisu (przed zmianą)
try:
    my_pub_key.verify(
        my_signature,
        data_to_sign,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=32,
        ),
        hashes.SHA256(),
    )
    my_verify_before = "OK"
except InvalidSignature:
    my_verify_before = "BŁĄD"

# --- KROK 3: Zmiana jednego bajtu i ponowna weryfikacja ---
# Tworzenie modyfikacji poprzez zmianę pierwszego bajtu
corrupted_data = bytearray(data_to_sign)
corrupted_data[0] ^= 0xFF  # Negacja bitowa pierwszego bajtu

try:
    my_pub_key.verify(
        my_signature,
        bytes(corrupted_data),
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=32,
        ),
        hashes.SHA256(),
    )
    my_verify_after = "OK"
except InvalidSignature:
    my_verify_after = "BŁĄD"

# Wyświetlenie podsumowania do raportu
print("\n--- PODSUMOWANIE ZADANIA 2 ---")
print("Status czterech dokumentów:")
for doc, status in results_step1.items():
    print(f"  - {doc}: {status}")

print(f"Weryfikacja własnego podpisu (przed zmianą): {my_verify_before}")
print(f"Weryfikacja własnego podpisu (po zmianie bajtu): {my_verify_after}")