#!/usr/bin/env bash
set -Eeuo pipefail

if [[ $# != 2 ]]; then
    echo "Użycie: bash scripts/kubernetes-proof.sh OBRAZ_V1 OBRAZ_V2" >&2
    exit 2
fi

for tool in docker kubectl kind curl python3; do
    command -v "$tool" >/dev/null || { echo "Brakuje polecenia: $tool" >&2; exit 1; }
done

cd "$(dirname "$0")/.."
cluster=uwb
context=kind-uwb
if kind get clusters | grep -Fxq "$cluster"; then
    echo "Klaster kind o nazwie uwb już istnieje. Użyj świeżego klastra do udokumentowania próby." >&2
    exit 1
fi

docker pull "$1"
docker pull "$2"
docker tag "$1" uwb-orders:lab8-v1
docker tag "$2" uwb-orders:lab8-v2
kind create cluster --name "$cluster"
kind load docker-image --name "$cluster" uwb-orders:lab8-v1 uwb-orders:lab8-v2
kubectl --context "$context" apply -f k8s/app.yaml

port=18081
forward_pid=
cleanup_forward() {
    if [[ -n $forward_pid ]]; then
        kill "$forward_pid" 2>/dev/null || true
        wait "$forward_pid" 2>/dev/null || true
        forward_pid=
    fi
}
trap cleanup_forward EXIT

probe() {
    local expected=$1 response
    kubectl --context "$context" rollout status deployment/orders --timeout=120s
    kubectl --context "$context" port-forward --address 127.0.0.1 service/orders "$port:8080" >/dev/null 2>&1 &
    forward_pid=$!
    response=$(curl -fsS --retry 10 --retry-connrefused --retry-delay 1 --max-time 10         -H 'Content-Type: application/json'         -d '{"sku":"SKU-A","quantity":5}' "http://127.0.0.1:$port/decide")
    printf '%s\n' "$response"
    python3 -c 'import json,sys; p=json.loads(sys.argv[1]); assert p["apiVersion"] == sys.argv[2] and p["decision"] == "APPROVED", p'         "$response" "$expected"
    cleanup_forward
}

probe 1.0.0
kubectl --context "$context" set image deployment/orders orders=uwb-orders:lab8-v2
probe 1.1.0
kubectl --context "$context" rollout undo deployment/orders
probe 1.0.0
kubectl --context "$context" rollout history deployment/orders
printf 'Wynik: 1.0.0 -> 1.1.0 -> 1.0.0, każda odpowiedź APPROVED.\n'
