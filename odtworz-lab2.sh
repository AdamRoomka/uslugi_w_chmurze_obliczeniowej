#!/usr/bin/env bash
# Uruchom z katalogu głównego repozytorium lub z katalogu Lab_2.
set -Eeuo pipefail

if [[ -f Lab_2/compose.yaml ]]; then
    cd Lab_2
fi
if [[ ! -f compose.yaml || ! -f lambda/handler.py || ! -f template.html ]]; then
    printf '%s\n' 'Uruchom skrypt z katalogu projektu UWB lub Lab_2.' >&2
    exit 2
fi
for tool in aws docker python3 curl; do
    command -v "$tool" >/dev/null || { printf 'Brakuje polecenia: %s\n' "$tool" >&2; exit 1; }
done

aws_local() {
    env -u AWS_PROFILE -u AWS_SESSION_TOKEN -u AWS_SECURITY_TOKEN -u AWS_DEFAULT_PROFILE \
        AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_CONFIG_FILE=/dev/null \
        AWS_SHARED_CREDENTIALS_FILE=/dev/null AWS_PAGER= \
        aws --endpoint-url http://127.0.0.1:4566 --region us-east-1 "$@"
}

if ! aws_local s3api list-buckets >/dev/null 2>&1; then
    if [[ ! -f .env && -z ${LOCALSTACK_AUTH_TOKEN:-} ]]; then
        printf '%s\n' 'Utwórz Lab_2/.env i dodaj LOCALSTACK_AUTH_TOKEN z konta LocalStack.' >&2
        exit 1
    fi
    docker compose up -d
    for attempt in {1..30}; do
        if aws_local s3api list-buckets >/dev/null 2>&1; then break; fi
        sleep 2
    done
    aws_local s3api list-buckets >/dev/null
fi

static=raport-koszykow-static
templates=raport-koszykow-templates
function=raport-koszykow-fn
role=uwb-raport-koszykow-reader
for bucket in "$static" "$templates"; do
    if ! aws_local s3api head-bucket --bucket "$bucket" >/dev/null 2>&1; then
        aws_local s3api create-bucket --bucket "$bucket" >/dev/null
    fi
done

aws_local s3api put-public-access-block --bucket "$static" \
    --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=false,RestrictPublicBuckets=false
aws_local s3api put-bucket-policy --bucket "$static" --policy file://bucket-policy.json
aws_local s3 website "s3://$static/" --index-document index.html
aws_local s3 cp www/index.html "s3://$static/index.html" --content-type 'text/html; charset=utf-8'
aws_local s3 cp www/style.css "s3://$static/style.css" --content-type 'text/css; charset=utf-8'
aws_local s3 cp template.html "s3://$templates/template.html"

if ! aws_local lambda get-function --function-name "$function" >/dev/null 2>&1; then
    if ! aws_local iam get-role --role-name "$role" >/dev/null 2>&1; then
        aws_local iam create-role --role-name "$role" --assume-role-policy-document \
            '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
    fi
    aws_local iam put-role-policy --role-name "$role" --policy-name ReadTemplateOnly --policy-document \
        '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"s3:GetObject","Resource":"arn:aws:s3:::raport-koszykow-templates/template.html"}]}'
    role_arn=$(aws_local iam get-role --role-name "$role" --query Role.Arn --output text)
    python3 -m zipfile -c lambda/function.zip lambda/handler.py
    aws_local lambda create-function --function-name "$function" --runtime python3.11 \
        --handler handler.lambda_handler --zip-file fileb://lambda/function.zip --role "$role_arn" \
        --tags '{"_custom_id_":"raport-koszykow"}' \
        --environment 'Variables={AWS_ENDPOINT_URL=http://localstack:4566}' >/dev/null
    aws_local lambda wait function-active-v2 --function-name "$function"
fi

if ! url=$(aws_local lambda get-function-url-config --function-name "$function" --query FunctionUrl --output text 2>/dev/null); then
    url=$(aws_local lambda create-function-url-config --function-name "$function" --auth-type NONE --query FunctionUrl --output text)
fi
case "$url" in
    http://*.localhost.localstack.cloud:4566/*|https://*.localhost.localstack.cloud:*/*) ;;
    *) printf 'Oczekiwano lokalnego URL Lambdy, otrzymano: %s\n' "$url" >&2; exit 1 ;;
esac
url="${url%/}/"
mkdir -p dowody
printf '\nS3: http://%s.s3-website.localhost.localstack.cloud:4566/\nOla: %s?imie=Ola\nJan: %s?imie=Jan\n' "$static" "$url" "$url"
{
    curl -fsSi --max-time 120 "${url}?imie=Ola"
    printf '\n\n'
    curl -fsSi --max-time 120 "${url}?imie=Jan"
    printf '\n\n'
    status=$(curl -sS -i --max-time 30 "$url")
    grep -Eq '^HTTP/[^ ]+ 400( |$)' <<< "$status"
    printf '%s\n\n' "$status"
    aws_local s3 cp "s3://$templates/template.html" - | grep -F '{{IMIE}}'
} > dowody/02-http.txt
printf 'Wynik zapisano w Lab_2/dowody/02-http.txt\n'
