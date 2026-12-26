import json
import logging
import os

import boto3
from botocore.exceptions import ClientError

from rules import decide, request_id

TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
FULL_RULES = os.environ.get("FULL_RULES", "true") == "true"
LOG = logging.getLogger(__name__)
LOG.setLevel(logging.INFO)


def process(key):
    item = TABLE.get_item(Key={"requestId": key}, ConsistentRead=True).get("Item")
    if item is None:
        raise RuntimeError("Brak rekordu dla komunikatu")
    if item["status"] == "COMPLETED":
        LOG.info("requestId=%s stage=duplicate", key)
        return
    if item["status"] != "PENDING":
        raise RuntimeError("Zlecenie nie jest w stanie PENDING")
    LOG.info("requestId=%s stage=started", key)
    if FULL_RULES and item["scenario"] == "transient_once" and not item.get("retryStarted"):
        try:
            TABLE.update_item(
                Key={"requestId": key}, UpdateExpression="SET retryStarted = :yes",
                ConditionExpression="#status = :pending AND attribute_not_exists(retryStarted)",
                ExpressionAttributeNames={"#status": "status"},
                ExpressionAttributeValues={":yes": True, ":pending": "PENDING"},
            )
        except ClientError as error:
            if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
            # A concurrent delivery claimed the first attempt. Let this delivery retry.
            raise RuntimeError("Równoległa próba przetwarzania") from error
        LOG.warning("requestId=%s stage=transient_failure", key)
        raise RuntimeError("Kontrolowana awaria pierwszej próby")

    result = decide(item["payload"]) if FULL_RULES else {"decision": "APPROVED", "reason": "DEMO"}
    try:
        TABLE.update_item(
            Key={"requestId": key}, UpdateExpression="SET #status = :completed, #result = :result",
            ConditionExpression="#status = :pending",
            ExpressionAttributeNames={"#status": "status", "#result": "result"},
            ExpressionAttributeValues={":pending": "PENDING", ":completed": "COMPLETED", ":result": result},
        )
    except ClientError as error:
        if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
            raise
        LOG.info("requestId=%s stage=duplicate", key)
        return
    LOG.info("requestId=%s stage=completed decision=%s", key, result["decision"])


def handler(event, context):
    failures = []
    for record in event["Records"]:
        key = None
        try:
            key = request_id(json.loads(record["body"])["requestId"])
            process(key)
        except Exception as error:
            LOG.warning("requestId=%s stage=failed error=%s", key, type(error).__name__)
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}
