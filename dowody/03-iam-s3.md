# Lab 03 · Prywatne S3 i ograniczony odczyt

Próba wykonana w AWS w regionie eu-north-1. Próbkę zamówień umieszczono pod
kluczem `uwb-orders/input/orders.csv`. Obiekt kontrolny znajdował się pod
`kontrola/proba.txt` w tym samym buckecie. Sprawdzono cztery aktywne opcje
Block Public Access. Istnienie pliku kontrolnego potwierdzono operacją
HeadObject na roli wdrażającej.

Obie próby GetObject wykonano w tej samej sesji roli czytającej
`uwb-lab3`. Polityka `ReadSampleOnly` zezwalała wyłącznie na
`s3:GetObject` pod `uwb-orders/input/*`.

~~~text
Control object bytes: 31
Lab 3 reader session: True
Sample bytes: 379
CSV lines: 13
Control object HTTP error: AccessDenied
~~~

CSV zawierał nagłówek i 12 rekordów. Próba odczytu istniejącego obiektu
pod innym prefiksem zakończyła się odmową.
