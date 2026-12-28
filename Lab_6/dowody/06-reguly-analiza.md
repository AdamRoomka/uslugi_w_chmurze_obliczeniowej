# Lab 06 · Reguły i analiza wyników AWS

Pobrano prywatny plik S3 i wysłano 12 zleceń do działającego API w AWS.
Każdy wiersz dostał własny requestId. [Wyniki i mapowanie](06-wyniki-aws.csv).

| Grupa | Zakończone | Odrzucone | Odsetek |
| --- | ---: | ---: | ---: |
| standard | 4 | 1 | 25% |
| limit | 4 | 3 | 75% |
| retry | 4 | 0 | 0% |

Najwyższy odsetek miała grupa limit. Dwa jej wiersze przekroczyły zapas,
a jeden zawierał nieznane SKU. Wiersz O06 zamawiał 6 sztuk SKU-A przy
dostępności 5, co daje REJECTED, OUT_OF_STOCK. Ponowienia w grupie retry
zakończyły się normalnie, a odsetek uwzględnia jedną decyzję na UUID.

## Kontrolowana awaria

Dla osobnej próby `transient_once` CloudWatch zarejestrował:

~~~text
13:10:35 requestId=3358a9c7-26ea-4880-ae90-847eac567817 stage=started
13:10:35 requestId=3358a9c7-26ea-4880-ae90-847eac567817 stage=transient_failure
13:10:35 requestId=3358a9c7-26ea-4880-ae90-847eac567817 stage=failed error=RuntimeError
13:11:20 requestId=3358a9c7-26ea-4880-ae90-847eac567817 stage=started
13:11:20 requestId=3358a9c7-26ea-4880-ae90-847eac567817 stage=completed decision=APPROVED
~~~

GET zwrócił 200, COMPLETED, apiVersion 1.0.0 oraz APPROVED, IN_STOCK dla
tego samego identyfikatora. Osobne przypadki kontrolne potwierdziły
APPROVED dla 5 sztuk SKU-A i REJECTED dla 6 sztuk.
