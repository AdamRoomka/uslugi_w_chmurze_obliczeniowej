# Lab 05 · SQS i Lambda

Stos AWS w eu-north-1, `Stage=queue`. Przy wyłączonym mapowaniu kolejki
nowe zlecenie zostało przyjęte i czekało w stanie PENDING. Po włączeniu
mapowania konsument zakończył pracę.

| Próba | Odpowiedź dla requestId `03944086-cd04-4a0c-9157-ad176af3ca1e` |
| --- | --- |
| Mapowanie kolejki wyłączone | Disabled |
| POST po wyłączeniu | 202 |
| GET przed wznowieniem | 200, PENDING, apiVersion 1.0.0 |
| Mapowanie kolejki włączone | Enabled |
| GET po wznowieniu | 200, COMPLETED, APPROVED, przyczyna DEMO |
| Powtórzenie POST | 200, COMPLETED, ten sam wynik |

W osobnej próbie wysłano do Lambdy ponownie zdarzenie z tym samym requestId.
Wywołanie zwróciło 200 i pustą listę błędów partii (`{"batchItemFailures":[]}`).
Kolejny odczyt GET nadal zwrócił COMPLETED z decyzją APPROVED i przyczyną DEMO.

~~~text
requestId=03944086-cd04-4a0c-9157-ad176af3ca1e stage=started
requestId=03944086-cd04-4a0c-9157-ad176af3ca1e stage=completed decision=APPROVED
~~~

Po pojawieniu się logów powtórnego wywołania w CloudWatch potwierdzono:

~~~text
requestId=03944086-cd04-4a0c-9157-ad176af3ca1e stage=duplicate
~~~
