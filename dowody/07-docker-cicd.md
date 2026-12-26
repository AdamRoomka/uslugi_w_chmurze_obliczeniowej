# Lab 07 · Docker, GitHub Actions i ECR

- [Pull request ćwiczeniowy](https://github.com/AdamRoomka/uslugi_w_chmurze_obliczeniowej/pull/1).
- [Celowo nieudany test granicy zapasu](https://github.com/AdamRoomka/uslugi_w_chmurze_obliczeniowej/actions/runs/51952416000).
- [Udany CI po poprawieniu testu](https://github.com/AdamRoomka/uslugi_w_chmurze_obliczeniowej/actions/runs/51952559194).
- [Wdrożenie wersji 1.0.0](https://github.com/AdamRoomka/uslugi_w_chmurze_obliczeniowej/actions/runs/51954032461).
- [Przebieg wersji 1.1.0](https://github.com/AdamRoomka/uslugi_w_chmurze_obliczeniowej/actions/runs/51954164759).

Rola OIDC dopuszcza wyłącznie repozytorium i gałąź main w formacie z
identyfikatorami właściciela i repozytorium. Uprawnienia pozwalają
aktualizować kod jednej Lambdy API, potwierdzać stan tej funkcji i
publikować obrazy w jednym prywatnym repozytorium ECR.
[Format zaufania OIDC](https://docs.github.com/en/actions/reference/security/oidc#immutable-subject-claims).

## Obrazy w prywatnym ECR

| Wersja | Tag powiązany z commitem | Digest |
| --- | --- | --- |
| 1.0.0 | `e89cde75e4b98aae01892f80b9559b48c33212ed` | `sha256:24a02d986a1fae7c54693837c29fdc313d8da4a061957c8ab80f2560ff2c0a40` |

| 1.1.0 | `ee2b1ec2803d0ae7d755e644af6955b6d2baacff` | `sha256:962b4fd58803270c414524761ea8a0807c9f5c67961c12476a69b9da2b4cad7c` |

## Odczyt tego samego zlecenia

Przed aktualizacją ścieżka `GET /requests/191eabd4-55f6-4ad1-a95d-544c40841677`
zwróciła 200, COMPLETED, apiVersion 1.0.0 oraz APPROVED, IN_STOCK.

Po wdrożeniu ta sama ścieżka zwróciła 200, COMPLETED, apiVersion 1.1.0,
APPROVED i IN_STOCK. Oba przebiegi wdrożeniowe zakończyły się powodzeniem.
Obrazy obsługują linux/amd64 i linux/arm64.
