# Lab 08 · Odbiór AWS i Kubernetes

## Pokaz AWS

Po [wdrożeniu wersji 1.1.0](https://github.com/AdamRoomka/uslugi_w_chmurze_obliczeniowej/actions/runs/51954164759)
wysłano nowe zlecenie w regionie eu-north-1.

~~~text
POST /requests → 202 {"requestId": "dacc0f47-60ce-4c7e-8c26-ebed5e5d2bc2", "statusUrl": "/requests/dacc0f47-60ce-4c7e-8c26-ebed5e5d2bc2"}
GET /requests/dacc0f47-60ce-4c7e-8c26-ebed5e5d2bc2 → 200 {"requestId": "dacc0f47-60ce-4c7e-8c26-ebed5e5d2bc2", "status": "COMPLETED", "apiVersion": "1.1.0", "result": {"decision": "APPROVED", "reason": "IN_STOCK"}}
POST z tą samą treścią i ID → 200, COMPLETED, 1.1.0, APPROVED, IN_STOCK

13:26:59 requestId=dacc0f47-60ce-4c7e-8c26-ebed5e5d2bc2 stage=started
13:26:59 requestId=dacc0f47-60ce-4c7e-8c26-ebed5e5d2bc2 stage=completed decision=APPROVED
~~~

Rola Lambdy API wysyła do SQS komunikat z requestId. Rola konsumenta
odbiera go i warunkowo zapisuje wynik w DynamoDB. Gdy wysyłka do SQS
pozostaje niepotwierdzona, API zwraca 503. Ponowienie z tym samym ID
i tą samą treścią kontynuuje wcześniejsze zlecenie. Test
`test_send_failure_can_be_retried_with_same_id` sprawdza taki przypadek.
W [próbce z Lab 6](../../Lab_6/dowody/06-reguly-analiza.md) grupa limit miała 75% odrzuceń.

## Kubernetes do wykonania na komputerze z Dockerem

Oba zweryfikowane obrazy są w prywatnym ECR. Tagi i digesty zestawiono
w [raporcie CI/CD](../../Lab_7/dowody/07-docker-cicd.md). Na komputerze docelowym użyj
[skryptu Kubernetes](../../scripts/kubernetes-proof.sh) i dodaj
`08-rollback.txt` z trzema rzeczywistymi odpowiedziami HTTP.
Oczekiwany przebieg to 1.0.0 → 1.1.0 → 1.0.0 przy decyzji APPROVED.


## Kubernetes – wykonanie lokalne na Windows

Utworzono lokalny klaster Kubernetes za pomocą kind
i Docker Desktop. Obrazy aplikacji zbudowano lokalnie,
bez pobierania ich z AWS ECR. Wersję 1.0.0 odtworzono
z obecnego kodu poprzez zmianę numeru wersji.

### Wyniki testów

| Etap | Wersja API | Decyzja | Powód |
|---|---|---|---|
| Wdrożenie | 1.0.0 | APPROVED | IN_STOCK |
| Rollout | 1.1.0 | APPROVED | IN_STOCK |
| Rollback | 1.0.0 | APPROVED | IN_STOCK |

Wszystkie testy zakończyły się pomyślnie.

![Klaster Kubernetes](08-kubernetes.png)

![Wynik rollbacku](08-rollback-local.png)

[Pełny zapis terminala](08-rollback-local.txt)
