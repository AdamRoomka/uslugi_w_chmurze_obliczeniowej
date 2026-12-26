# Dostęp do AWS na potrzeby projektu

Jeśli prowadzący dopuszcza własne konto AWS, pracuj w wybranym regionie
na własnych zasobach z uzgodnionym prefiksem. Sprawdź najpierw plan konta,
dostępność usług oraz zasady kursu. Strona z laboratorium 02 działa w
LocalStack. Jej polityka publicznej strony dotyczy lokalnego emulatora.
Dane zamówień z etapu 03 mają pozostać w prywatnym S3.

1. Zaloguj się do [konsoli AWS](https://console.aws.amazon.com/) i otwórz
   CloudShell z górnego paska. AWS CLI w CloudShell korzysta z uprawnień
   bieżącej sesji.
2. Sprawdź tożsamość i region poleceniami poniżej. Identyfikator konta
   i ARN roli pozostaw w sesji AWS.
3. Ustal, czy konto pozwala użyć CloudFormation, IAM, API Gateway,
   Lambda, DynamoDB, SQS, S3, CloudWatch Logs oraz ECR. Tworzenie
   zasobów rozpocznij od prywatnego S3 zgodnie z instrukcją etapu 03.
4. Użyj kodu z podlinkowanego repozytorium i kontynuuj według
   [instrukcji laboratoriów](INSTRUKCJA.md). CloudShell zastępuje
   lokalny terminal do obsługi AWS. Docker i Kubernetes z etapu 08
   uruchom w lokalnym środowisku odpowiednim dla Twojej architektury.

~~~bash
aws sts get-caller-identity
aws configure get region
printf '%s\n' "${AWS_REGION:-${AWS_DEFAULT_REGION:-}}"
~~~

[Dokumentacja CloudShell](https://docs.aws.amazon.com/cloudshell/latest/userguide/welcome.html) ·
[Plany kont AWS](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html)
