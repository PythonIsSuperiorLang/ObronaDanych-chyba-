import math
import time


# 1. Szybkie potęgowanie modularne (metoda kwadratów i mnożeń)
def power_mod(base, exp, mod):
    if mod == 1:
        return 0
    res = 1
    base = base % mod
    while exp > 0:
        if exp % 2 == 1:
            res = (res * base) % mod
        base = (base * base) % mod
        exp //= 2
    return res


# Testy wymagane w treści zadania:
assert power_mod(4, 13, 497) == 445
assert power_mod(5, 0, 7) == 1

# Dane z pliku male_rsa.txt
n = 1466056398307
e = 65537
c_list = [
    1276399951879,
    106940793212,
    684046625666,
    960092665163,
    364786929191,
    1264904338683,
    166227478096,
    35014330973,
    1420987870609,
    499336535119,
    227818277782,
    1130954112845,
    190462688288,
    63550420202,
    369305189176,
    623354059250,
    1179166008663,
    944014363107,
    214643169131,
    726491477478,
    22133939293,
    330565705661,
    1400101629899,
    755925812857,
    713851579523,
    1191852064143,
    514596226329,
    491636820274,
    255288661822,
    317915037793,
]

# 2. Faktoryzacja przez dzielenie próbne
start_time = time.perf_counter()
p = None
q = None

# Przeszukujemy liczby nieparzyste do sqrt(n)
limit = math.isqrt(n)
for i in range(3, limit + 1, 2):
    if n % i == 0:
        p = i
        q = n // i
        break

end_time = time.perf_counter()
elapsed_time = end_time - start_time

# 3. Wyznaczenie klucza prywatnego d i odszyfrowanie
phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)

# Weryfikacja: (e * d) mod phi == 1
assert (e * d) % phi == 1

# Odszyfrowanie bloków
decrypted_bytes = bytearray()
for c in c_list:
    m = power_mod(c, d, n)
    # Zamiana liczby m (big-endian) na 4 bajty
    decrypted_bytes.extend(m.to_bytes(4, byteorder="big"))

# Zdekodowanie UTF-8
decrypted_text = decrypted_bytes.decode("utf-8")

print(f"p = {p}")
print(f"q = {q}")
print(f"d = {d}")
print(f"Czas faktoryzacji: {elapsed_time:.6f} s")
print(f"Odszyfrowany tekst: {decrypted_text}")