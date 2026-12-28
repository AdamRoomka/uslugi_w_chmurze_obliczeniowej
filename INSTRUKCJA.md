# Wykonanie laboratoriów krok po kroku

Numeracja poniżej odpowiada nazwom plików kursu. Karta HTTP API ma mylący
tytuł „Laboratorium 3” w samym pliku. Jest to etap 04 po IAM/S3.
Po każdym etapie uzupełnij dowody, zrób commit i zachowaj link do niego.
Pracuj w katalogu zawierającym ten plik.

## 1. Instalacja i własne repozytorium

1. Na macOS zainstaluj Git, VS Code, rozszerzenie Dev Containers i
   Docker Desktop. W Windows wykonaj najpierw kroki dla WSL2. Sprawdź
   cztery polecenia z karty: git --version, code --version, docker --version
   i docker run hello-world. Zrób jeden zrzut terminala. Wyślij go z tematem
   [Chmura] Lab 1 – Imię Nazwisko – Grupa A/B na adres potwierdzony przez
   prowadzącego. Karta instalacji zawiera pole zastępcze na adres.
   [Karta instalacyjna](https://github.com/valdemarcz/UWB/blob/main/INSTALACJA.md)
2. Uruchom Docker Desktop. Sprawdź narzędzia poniższymi poleceniami. Zachowaj
   wyniki w dowodach. Przed etapem 03 doinstaluj AWS CLI i SAM CLI.
   Przed etapem 08 doinstaluj kind oraz kubectl.
3. Na swoim GitHubie utwórz puste repozytorium. Rozpakuj paczkę i przejdź w
   terminalu do katalogu UWB. Zamień OWNER/REPO na nazwę swojego repozytorium.

~~~bash
git --version
docker --version
docker compose version
docker run --rm hello-world
code --version
code --list-extensions | grep ms-vscode-remote.remote-containers
aws --version
sam --version
kubectl version --client
kind version

git init -b main
git add .
git commit -m "Przygotuj projekt laboratoriów UWB"
git remote add origin https://github.com/OWNER/REPO.git
git push -u origin main
~~~

## 2. LocalStack, strona S3 i Lambda Function URL

Zachowany projekt i wyniki wcześniejszych prób znajdują się w katalogu
[Lab_2](Lab_2). Raport zawiera Compose, polecenia wdrożeniowe, zrzuty,
kody HTTP 200 i 400 oraz odczyt znacznika z S3. Zrzuty przedstawiają
Daniela i Tadeusza. Aktualna karta prosi konkretnie o Olę i Jana, dlatego
do pełnego zestawu dowodów wykonaj dwie dodatkowe próby z tymi parametrami.
[Raport](Lab_2/dowody/02-s3-lambda.md) ·
[Karta LAB2](https://github.com/valdemarcz/UWB/blob/main/LAB2.md)

## 3. IAM i prywatna próbka S3

Najpierw ustal z prowadzącym region, prefiks, bucket oraz przydzielony profil
i zakres operacji. Potwierdź zgodę na CloudFormation/SAM lub użyj ręcznej
konfiguracji zasobów według infra/template.yaml i kart kursu. Jeżeli kurs
przydziela bucket, użyj go zgodnie z zasadami konta i poproś o klucz do
wydzielonego obiektu kontrolnego. Dla własnego bucketu pozostaw włączone
wszystkie cztery opcje Block Public Access. Konto wdrażające przygotowuje
dane. Profil czytający powinien mieć wyłącznie odczyt kluczy pod PREFIX/input/
w wybranym buckecie. Plik infra/s3-read-policy.json zawiera wzór tej polityki.
Zamień w nim BUCKET i PREFIX na przydzielone wartości.

~~~bash
export AWS_PROFILE=profil-wdrozeniowy
export AWS_REGION=region-kursu
export PREFIX=przydzielony-prefiks
export BUCKET=przydzielony-bucket
export CONTROL_KEY=przydzielony-klucz-kontrolny
export READER_PROFILE=profil-odczytowy
export STACK="${PREFIX}-orders"
aws sts get-caller-identity
mkdir -p build
aws s3api get-public-access-block --bucket "$BUCKET"
aws s3 cp data/orders.csv "s3://$BUCKET/$PREFIX/input/orders.csv"
aws s3api head-object --bucket "$BUCKET" --key "$CONTROL_KEY"

aws sts get-caller-identity --profile "$READER_PROFILE"
aws s3api get-object --profile "$READER_PROFILE" --bucket "$BUCKET" \
  --key "$PREFIX/input/orders.csv" build/orders.csv
wc -l build/orders.csv
aws s3api get-object --profile "$READER_PROFILE" --bucket "$BUCKET" \
  --key "$CONTROL_KEY" build/control.txt
~~~

Jeżeli masz własny bucket i możesz utworzyć obiekt kontrolny, ustaw
CONTROL_KEY na np. `kontrola/proba.txt`, zapisz prosty plik testowy w build/
i prześlij go jako profil wdrożeniowy przed sprawdzaniem. Oczekuj 13 linii w
CSV i AccessDenied dla istniejącego obiektu kontrolnego. W raporcie
zanonimizuj konto oraz identyfikatory ról, zachowując rozróżnienie między rolami.
[Karta IAM i S3](https://github.com/valdemarcz/UWB/blob/main/lab-03-iam-s3.md)

## 4. API i DynamoDB

Profil wywołujący API musi mieć uprawnienia execute-api:Invoke do obu
tras. Profil wdrażający musi móc tworzyć wymagane zasoby lub korzystać
z uzgodnionej roli CloudFormation. CAPABILITY_IAM potwierdza, że stos tworzy
role wykonawcze. W tym etapie utrzymaj Stage=draft, żeby uzyskać dowód stanu
DRAFT przed włączeniem kolejki.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
PYTHONPATH=app python -m unittest discover -s tests -v
sam validate --template-file infra/template.yaml --region "$AWS_REGION"

deploy_stage() {
  sam deploy --template-file infra/template.yaml --stack-name "$STACK" \
    --region "$AWS_REGION" --resolve-s3 --capabilities CAPABILITY_IAM \
    --parameter-overrides "Stage=$1" "ConsumerEnabled=$2"
}
stack_output() {
  aws cloudformation describe-stacks --stack-name "$STACK" --region "$AWS_REGION" \
    --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue | [0]" --output text
}
deploy_stage draft true
export API_URL=$(stack_output ApiUrl)
export API_FUNCTION=$(stack_output ApiFunctionName)
api() { python scripts/client.py --url "$API_URL" --region "$AWS_REGION" "$@"; }
new_id() { python -c 'import uuid; print(uuid.uuid4())'; }
make_order() {
  python -c 'import json,sys; print(json.dumps(dict(requestId=sys.argv[1], scenario=sys.argv[2], payload=dict(sku="SKU-A", quantity=int(sys.argv[3])))))' "$@"
}
ID=$(new_id)
api post "$(make_order "$ID" normal 1)"  # 201
api get "$ID"                         # 200, DRAFT
api post "$(make_order "$ID" normal 1)"  # 200
api post "$(make_order "$ID" normal 2)"  # 409
api post '{'                          # 400
api get "$(new_id)"                   # 404
aws logs tail "/aws/lambda/$API_FUNCTION" --since 15m --filter-pattern "\"$ID\""
~~~

Jeśli dostęp do API i wdrażanie mają różne profile, dodaj właściwy AWS_PROFILE
tylko przed wywołaniami funkcji `api`. Zachowaj odpowiedzi i log.
[Karta HTTP API i DynamoDB](https://github.com/valdemarcz/UWB/blob/main/lab-04-api-dynamodb.md)

## 5. SQS i druga Lambda

Użyj tego samego stosu. Poniższe dwa wdrożenia ustawiają stan mapowania.
Jeżeli CloudFormation zakończy pracę wcześniej, sprawdź stan powiązania
poleceniem list-event-source-mappings i zaczekaj na Disabled lub Enabled.

~~~bash
deploy_stage queue false
export WORKER_FUNCTION=$(stack_output WorkerFunctionName)
aws lambda list-event-source-mappings --function-name "$WORKER_FUNCTION" --query 'EventSourceMappings[].State'
ID=$(new_id)
BODY=$(make_order "$ID" normal 1)
api post "$BODY"       # 202
api get "$ID"          # 200, PENDING
deploy_stage queue true
aws lambda list-event-source-mappings --function-name "$WORKER_FUNCTION" --query 'EventSourceMappings[].State'
api get "$ID"          # powtarzaj co kilka sekund do COMPLETED
api post "$BODY"       # 200, ten sam wynik
api post "$(make_order "$ID" normal 2)"  # 409
aws logs tail "/aws/lambda/$WORKER_FUNCTION" --since 20m --filter-pattern "\"$ID\""
PYTHONPATH=app python -m unittest discover -s tests -p test_aws.py -v
~~~

Test powtórnego dostarczenia uruchamia konsumenta dwa razy i sprawdza,
że końcowy zapis nastąpił raz. Osobny test przeprowadza nieudaną wysyłkę
i potwierdzoną próbę z tym samym requestId. Timeout Lambdy wynosi 7 s,
a visibility timeout kolejki 45 s. Zapisz odpowiedzi PENDING i COMPLETED
oraz wynik testu konsumenta.
[Karta SQS i Lambda](https://github.com/valdemarcz/UWB/blob/main/lab-05-sqs-lambda.md)

## 6. Reguły, kontrolowana awaria i analiza

~~~bash
deploy_stage rules true
APPROVED_ID=$(new_id)
REJECTED_ID=$(new_id)
RETRY_ID=$(new_id)
api post "$(make_order "$APPROVED_ID" normal 5)"
api post "$(make_order "$REJECTED_ID" normal 6)"
api post "$(make_order "$RETRY_ID" transient_once 1)"
api get "$APPROVED_ID"
api get "$REJECTED_ID"
api get "$RETRY_ID"
aws logs tail "/aws/lambda/$WORKER_FUNCTION" --since 20m --filter-pattern "\"$RETRY_ID\""
aws s3 cp --profile "$READER_PROFILE" "s3://$BUCKET/$PREFIX/input/orders.csv" build/orders.csv
api analyze build/orders.csv Lab_6/dowody/06-wyniki
~~~

Powtarzaj GET co kilka sekund do COMPLETED. W przypadku ponowienia konsument
powinien najpierw zapisać marker w DynamoDB i zgłosić błąd. Po upływie
visibility timeout kolejne dostarczenie stosuje zwykłe reguły. Skrypt
zapisuje mapę 12 UUID, wyniki i tabelę. Przed ponowną analizą podaj inny
katalog wynikowy. Porównaj z oczekiwanymi odsetkami 25%, 75% i 0%.
Ręczny przykład O06 ma 6 sztuk SKU-A przy dostępności 5, więc jego wynik to
REJECTED i OUT_OF_STOCK.
[Karta reguł i analizy](https://github.com/valdemarcz/UWB/blob/main/lab-06-reguly-analiza.md)

## 7. Docker, GitHub Actions i ECR

1. Lokalnie zbuduj obraz i sprawdź decyzję dla SKU-A i 5 sztuk. Powinna
   odpowiadać wynikowi testu granicy dostępności.

~~~bash
docker build -t uwb-orders:local .
docker run --rm -p 127.0.0.1:8080:8080 uwb-orders:local
# W osobnym terminalu
curl -fsS -H 'Content-Type: application/json' \
  -d '{"sku":"SKU-A","quantity":5}' http://127.0.0.1:8080/decide
~~~

2. W osobnej gałęzi utwórz pull request z celowo błędną asercją testu.
   Zapisz link do nieudanego przebiegu, popraw asercję następnym commitem
   i sprawdź zielony przebieg. Dopiero wtedy scal poprawioną gałąź.
3. Na koncie AWS utwórz prywatne repozytorium ECR albo użyj przydzielonego.
   Poproś o rolę OIDC lub skonfiguruj ją zgodnie z uprawnieniami konta.
   W szablonach w infra/ zamień ACCOUNT_ID, REGION, API_FUNCTION,
   ECR_REPOSITORY oraz OIDC_SUBJECT na własne wartości. Dla tej konfiguracji
   OIDC_SUBJECT to `repo:AdamRoomka@59770104/uslugi_w_chmurze_obliczeniowej@1512482512:ref:refs/heads/main`.
   [Format OIDC dla nowych repozytoriów](https://docs.github.com/en/actions/reference/security/oidc)
   Jeśli dostawca
   OIDC już istnieje na koncie, użyj istniejącego. Jego URL to
   https://token.actions.githubusercontent.com, a audience to sts.amazonaws.com.
   [Konfiguracja OIDC](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)
4. W GitHub przejdź do **Settings → Secrets and variables → Actions →
   Variables** i ustaw AWS_REGION, API_FUNCTION, AWS_DEPLOY_ROLE_ARN,
   ECR_REPOSITORY oraz IMAGE_PLATFORM. W IMAGE_PLATFORM wpisz
   linux/amd64,linux/arm64 dla obrazu obsługującego klaster x86-64 i Apple Silicon. Na koniec ustaw AWS_DEPLOY_ENABLED na true.
5. Odczytaj z AWS zakończone zlecenie poleceniem `api get "$APPROVED_ID"`.
   Jeżeli zmienna z poprzedniego laboratorium wygasła, odtwórz ją z dowodu.
   Zrób pierwszą zmianę na main z wersją 1.0.0 i zapisz SHA pierwszego
   obrazu. Następnie zmień w app/version.py wersję na 1.1.0, przetestuj i
   wprowadź zmianę na main. Zapisz SHA drugiego obrazu i link do przebiegu.
6. Odczytaj to samo zlecenie pod tym samym adresem. Sprawdź zmianę
   apiVersion na 1.1.0 i zachowaną decyzję. GitHub Actions aktualizuje kod
   istniejącej Lambdy API i publikuje kontener z tej samej wersji źródeł.
   [Karta Docker i CI/CD](https://github.com/valdemarcz/UWB/blob/main/lab-07-docker-cicd.md)

## 8. Kubernetes, rollback i pokaz AWS

Zapisz w zmiennych REGISTRY domenę ECR, ECR_REPOSITORY nazwę repozytorium,
a SHA1 i SHA2 pełne SHA z dwóch udanych przebiegów. Pobierz oba obrazy i
załaduj je do lokalnego klastra. Profil używany do pobrania obrazów musi mieć
dostęp do ECR. Flaga --context wskazuje utworzony klaster przy każdym
poleceniu.

~~~bash
aws ecr get-login-password --region "$AWS_REGION" |
  docker login --username AWS --password-stdin "$REGISTRY"
docker pull "$REGISTRY/$ECR_REPOSITORY:$SHA1"
docker pull "$REGISTRY/$ECR_REPOSITORY:$SHA2"
docker tag "$REGISTRY/$ECR_REPOSITORY:$SHA1" uwb-orders:lab8-v1
docker tag "$REGISTRY/$ECR_REPOSITORY:$SHA2" uwb-orders:lab8-v2

kind create cluster --name uwb
kubectl config current-context
kind load docker-image --name uwb uwb-orders:lab8-v1 uwb-orders:lab8-v2
k() { kubectl --context kind-uwb "$@"; }
k apply -f k8s/app.yaml
k rollout status deployment/orders --timeout=90s
~~~

Za każdym razem uruchom w osobnym terminalu przekierowanie portu. Jeżeli
zakończy się przy wymianie poda, uruchom je ponownie przed próbą HTTP.

~~~bash
kubectl --context kind-uwb port-forward service/orders 8080:8080
~~~

~~~bash
probe() {
  curl -fsS -H 'Content-Type: application/json' \
    -d '{"sku":"SKU-A","quantity":5}' http://127.0.0.1:8080/decide
  printf '\n'
}
probe
k set image deployment/orders orders=uwb-orders:lab8-v2
k rollout status deployment/orders --timeout=90s
probe
k rollout undo deployment/orders
k rollout status deployment/orders --timeout=90s
k rollout history deployment/orders
probe
~~~

Zapisz trzy odpowiedzi. Oczekuj sekwencji 1.0.0 → 1.1.0 → 1.0.0 przy tej
samej decyzji APPROVED. Następnie pokaż działające API na AWS.

~~~bash
DEMO_ID=$(new_id)
DEMO_BODY=$(make_order "$DEMO_ID" normal 1)
api post "$DEMO_BODY"
api get "$DEMO_ID"   # powtórz do COMPLETED
api post "$DEMO_BODY"
aws logs tail "/aws/lambda/$WORKER_FUNCTION" --since 15m --filter-pattern "\"$DEMO_ID\""
~~~

Na odbiorze wskaż rolę API wysyłającą do SQS, rolę konsumenta zapisującą
wynik do DynamoDB, link do ostatniego wdrożenia, tabelę analizy i jeden test.
Wyjaśnij, że po niepotwierdzonej wysyłce API zwraca 503 i klient może wysłać
to samo ID z tymi samymi danymi. Po akceptacji przez SQS powtórne dostarczenie
jest bezpieczne dzięki warunkowemu zapisowi wyniku. Stan PENDING możesz
pokazać na dowodzie z etapu 05.
[Karta Kubernetes i odbiór](https://github.com/valdemarcz/UWB/blob/main/lab-08-kubernetes-odbior.md)

### Po odbiorze

Wyłącz wdrożenia z GitHub Actions, zakończ wywołania API i wyłącz mapowanie
zdarzeń. Zachowaj dowody. Usuń własny klaster `kind delete cluster --name uwb`.
Dla samodzielnie utworzonego stosu użyj `sam delete --stack-name "$STACK"
--region "$AWS_REGION"` po sprawdzeniu, jakie zasoby obejmuje stos. Usuń
własne obiekty testowe, obrazy, role i pozostałe zasoby według zasad konta.
Przy zasobach współdzielonych ogranicz działania do przydzielonego zakresu.
