Imie i nazwisko: Gabriel Wasiluk
Numer indeksu: 337633

**Zadanie 1 - Lokalny urzad certyfikacji (CA)**

Wynik weryfikacji certyfikatu serwera: serwer.crt: OK
Issuer certyfikatu serwera: CN = Lab9 CA PythonIsSuperiorLang
Subject certyfikatu serwera: CN = localhost
SAN: DNS:localhost
EKU: TLS Web Server Authentication

Dlaczego certyfikat serwera ma miec CA:FALSE?
Flaga CA:FALSE uniemozliwia uzycie certyfikatu serwera do podpisywania innych certyfikatow, dzieki czemu nikt nie moze uzyc go do tworzenia nowych certyfikatow jako CA.

**Zadanie 2 - HTTPS w Apache**

Proba 1: curl --cacert /pki/ca.crt https://localhost:8443/
Kod HTTP: 200
Opis: Polaczenie udane, CA jest zaufane.

Proba 2: curl https://localhost:8443/
Kod HTTP: 000 (kod bledu curl: 60)
Opis: Blad weryfikacji, brak zaufanego CA.

Proba 3: curl --cacert /pki/ca.crt https://127.0.0.1:8443/
Kod HTTP: 000 (kod bledu curl: 60)
Opis: Blad weryfikacji, adres IP 127.0.0.1 nie zgadza sie z SAN (localhost).

Wynegocjowana wersja TLS: TLSv1.3

Wpis z logu serwera Apache:
[ssl:info] AH02568: Certificate and private key localhost:8443:0 configured from /pki/serwer.crt and /pki/serwer.key

Co sprawdza klient poza poprawnym podpisem certyfikatu?
Klient sprawdza, czy nazwa z ktora sie laczy odpowiada nazwie z pola SAN certyfikatu oraz czy certyfikat jest wciaz wazny.

**Zadanie 3 - Wzajemne uwierzytelnienie mTLS**

Proba 1 (bez certyfikatu klienta):
Kod HTTP: 000 (kod bledu curl: 56)
Opis: Odrzucono, serwer wymaga certyfikatu klienta (tlsv13 alert certificate required).

Proba 2 (z certytikatem klient.crt):
Kod HTTP: 200
Opis: Polaczenie udane, certyfikat jest poprawny i wydany przez zaufane CA.

Proba 3 (z certyfikatem klient-obcy.crt):
Kod HTTP: 000 (kod bledu curl: 56)
Opis: Odrzucono, certyfikat wydany przez nieznane CA (tlsv1 alert unknown ca).

Wpis z logu dla poprawnego certyfikatu klienta:
::1 "GET / HTTP/1.1" 200 TLSv1.3 klient="student-PythonIsSuperiorLang" weryfikacja=SUCCESS
Komunikaty o odrzuconych polaczeniach w logu:
Brak certyfikatu: AH02008: SSL library error 1 in handshake ... peer did not return a certificate
Obce CA: AH02276: Certificate Verification: Error (20): unable to get local issuer certificate

Dlaczego poprawny certyfikat klienta potwierdza tozsamosc, ale nie musi dawac prawa dostepu do zasobu?
Certyfikat potwierdza jedynie to kim jest klient, natomiast o prawie dostepu do konkretnego zasobu decyduja osobne reguly uprawnien na serwerze.