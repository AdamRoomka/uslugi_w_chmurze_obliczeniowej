import argparse
import csv
import json
import time
import uuid
from collections import defaultdict
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest


class Client:
    def __init__(self, base_url, region):
        self.base_url = base_url.rstrip("/")
        self.region = region
        self.credentials = boto3.Session().get_credentials()
        if self.credentials is None:
            raise SystemExit("Skonfiguruj profil AWS przed wywołaniem API")

    def send(self, method, path, body=None):
        data = body.encode() if body is not None else None
        headers = {"Content-Type": "application/json"} if data is not None else {}
        signed = AWSRequest(method=method, url=self.base_url + path, data=data, headers=headers)
        SigV4Auth(self.credentials.get_frozen_credentials(), "execute-api", self.region).add_auth(signed)
        request = Request(signed.url, data=data, headers=dict(signed.headers), method=method)
        try:
            response = urlopen(request, timeout=20)
        except HTTPError as error:
            response = error
        with response:
            status = response.code
            payload = json.loads(response.read())
        print(f"{method} {path} → {status} {json.dumps(payload, ensure_ascii=False)}", flush=True)
        return status, payload


def analyze(client, sample, directory):
    directory.mkdir(parents=True, exist_ok=True)
    with sample.open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    with (directory / "mapping.csv").open("x", newline="", encoding="utf-8") as target:
        mapping = csv.writer(target)
        mapping.writerow(["caseId", "group", "requestId"])
        for row in rows:
            row["requestId"] = str(uuid.uuid4())
            mapping.writerow([row["caseId"], row["group"], row["requestId"]])
    for row in rows:
        body = {"requestId": row["requestId"], "scenario": row["scenario"],
                "payload": {"sku": row["sku"], "quantity": int(row["quantity"])}}
        for attempt in range(3):
            code, _ = client.send("POST", "/requests", json.dumps(body))
            if code != 503:
                break
            if attempt < 2:
                time.sleep(2)
        if code not in (200, 202):
            raise SystemExit(f"Zgłoszenie {row['caseId']} zakończyło się HTTP {code}")

    pending = {row["requestId"]: row for row in rows}
    deadline = time.monotonic() + 240
    groups = defaultdict(list)
    with (directory / "results.csv").open("x", newline="", encoding="utf-8") as target:
        results = csv.writer(target)
        results.writerow(["caseId", "group", "requestId", "decision", "reason"])
        while pending and time.monotonic() < deadline:
            for key, row in list(pending.items()):
                code, payload = client.send("GET", f"/requests/{key}")
                if code != 200:
                    raise SystemExit(f"Odczyt {key} zakończył się HTTP {code}")
                if payload["status"] == "COMPLETED":
                    result = payload["result"]
                    results.writerow([row["caseId"], row["group"], key, result["decision"], result["reason"]])
                    target.flush()
                    groups[row["group"]].append(result["decision"])
                    del pending[key]
            if pending:
                time.sleep(5)
    if pending:
        raise SystemExit("Brak wyników dla: " + ", ".join(pending))

    report = ["| Grupa | Zakończone | Odrzucone | Odsetek |", "| --- | ---: | ---: | ---: |"]
    for group in sorted(groups):
        decisions = groups[group]
        rejected = decisions.count("REJECTED")
        report.append(f"| {group} | {len(decisions)} | {rejected} | {rejected / len(decisions):.0%} |")
    table = "\n".join(report) + "\n"
    (directory / "summary.md").write_text(table, encoding="utf-8")
    print(table)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--region", required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("post").add_argument("json")
    commands.add_parser("get").add_argument("id")
    batch = commands.add_parser("analyze")
    batch.add_argument("sample", type=Path)
    batch.add_argument("directory", type=Path)
    args = parser.parse_args()
    client = Client(args.url, args.region)
    if args.command == "analyze":
        analyze(client, args.sample, args.directory)
    elif args.command == "post":
        client.send("POST", "/requests", args.json)
    else:
        client.send("GET", f"/requests/{args.id}")


if __name__ == "__main__":
    main()
