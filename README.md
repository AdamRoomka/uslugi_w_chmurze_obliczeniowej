# Usługi w chmurze obliczeniowej

Materiały i kod do laboratoriów UWB.

| Etap | Zawartość | Dowód |
| --- | --- | --- |
| 01 · Instalacja | Git, VS Code i Docker Desktop | [Sprawdzenie instalacji](Lab_1/dowody/01-instalacja.md) |
| 02 · LocalStack | Strona S3 i Lambda Function URL | [Raport](Lab_2/dowody/02-s3-lambda.md) i lokalne zrzuty |
| 03 · IAM i S3 | Prywatna próbka zamówień i polityka odczytu | [Szablon dowodu](dowody/03-iam-s3.md) |
| 04 · HTTP API | API Gateway, Lambda i DynamoDB | [Próba lokalna](dowody/04-proba-lokalna.txt) |
| 05 · SQS | Kolejka, konsument i ponowienia | [Próba lokalna](dowody/05-proba-lokalna.txt) |
| 06 · Analiza | Reguły zamówień i analiza próbki | [Próba lokalna](dowody/06-proba-lokalna.txt) |
| 07 · CI/CD | Docker, GitHub Actions i ECR | [Szablon dowodu](dowody/07-docker-cicd.md) |
| 08 · Kubernetes | Deployment, aktualizacja i rollback | [Szablon dowodu](dowody/08-kubernetes-odbior.md) |

Próby lokalne używały emulacji usług AWS. Wyniki wdrożeń w AWS i w lokalnym
Kubernetesie zostaną zebrane w środowisku docelowym.

## Projekt zamówień

SKU-A ma dostępność 5 sztuk, a SKU-B 2. Każde zlecenie jest oceniane względem
tej samej migawki. Decyzje to APPROVED i REJECTED. Kody przyczyn to IN_STOCK,
OUT_OF_STOCK i UNKNOWN_SKU. Przejściowy etap lab. 5 zwraca APPROVED z przyczyną
DEMO. Wiadomość SQS przenosi requestId. Wersja API jest tekstem w rodzaju
1.0.0, a statusUrl ścieżką względną.

[Instrukcja laboratoriów](INSTRUKCJA.md) · [Dostęp do AWS](AWS.md) ·
[Materiały kursu](https://github.com/valdemarcz/UWB)
