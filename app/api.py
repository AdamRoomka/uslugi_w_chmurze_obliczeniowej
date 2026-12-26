import base64
import binascii
import json
import logging
import os

import boto3
from boto3.dynamodb.types import TypeSerializer
from botocore.exceptions import BotoCoreError, ClientError

from rules import order, request_id
from version import VERSION

TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
QUEUE_URL = os.environ.get("QUEUE_URL", "")
SQS = boto3.client("sqs") if QUEUE_URL else None
LOG = logging.getLogger(__name__)
LOG.setLevel(logging.INFO)


def reply(code, body):
    return {"statusCode": code, "headers": {"content-type": "application/json"},
            "body": json.dumps(body, ensure_ascii=False)}


def lookup(key):
    return TABLE.get_item(Key={"requestId": key}, ConsistentRead=True).get("Item")


def snapshot(item):
    result = {"requestId": item["requestId"], "status": item["status"], "apiVersion": VERSION}
    if item["status"] == "COMPLETED":
        result["result"] = item["result"]
    return result


def conditional_failed(error):
    return error.response["Error"]["Code"] == "ConditionalCheckFailedException"


def submit(event):
    try:
        body = event.get("body")
        if event.get("isBase64Encoded"):
            body = base64.b64decode(body, validate=True)
        data = json.loads(body)
        if not isinstance(data, dict):
            raise ValueError("Oczekiwano obiektu JSON")
        key = request_id(data.get("requestId"))
        payload = order(data.get("payload"))
        scenario = data.get("scenario")
        if scenario not in ("normal", "transient_once"):
            raise ValueError("Niepoprawny scenario")
        TypeSerializer().serialize(payload)
    except (TypeError, ValueError, UnicodeError, binascii.Error, ArithmeticError) as error:
        return reply(400, {"error": str(error) or "Niepoprawne dane zlecenia"})

    status_url = f"/requests/{key}"
    accepted = {"requestId": key, "statusUrl": status_url}
    state = "PENDING" if SQS else "DRAFT"
    item = {"requestId": key, "payload": payload, "scenario": scenario, "status": state}
    try:
        TABLE.put_item(Item=item, ConditionExpression="attribute_not_exists(requestId)")
        LOG.info("requestId=%s stage=stored status=%s", key, state)
    except ClientError as error:
        if not conditional_failed(error):
            raise
        item = lookup(key)
        if item["payload"] != payload or item["scenario"] != scenario:
            LOG.info("requestId=%s stage=conflict", key)
            return reply(409, {"error": "Identyfikator jest już użyty dla innych danych"})
        if item["status"] == "COMPLETED" or not SQS:
            return reply(200, {**accepted, **snapshot(item)})
        if item["status"] == "DRAFT":
            try:
                TABLE.update_item(
                    Key={"requestId": key}, UpdateExpression="SET #status = :pending",
                    ConditionExpression="#status = :draft",
                    ExpressionAttributeNames={"#status": "status"},
                    ExpressionAttributeValues={":pending": "PENDING", ":draft": "DRAFT"},
                )
            except ClientError as update_error:
                if not conditional_failed(update_error):
                    raise
                item = lookup(key)
                if item["status"] == "COMPLETED":
                    return reply(200, {**accepted, **snapshot(item)})

    if not SQS:
        return reply(201, accepted)
    try:
        sent = SQS.send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps({"requestId": key}))
        if not sent.get("MessageId"):
            LOG.warning("requestId=%s stage=queue_unconfirmed", key)
            return reply(503, {"error": "Ponów operację z tym samym ID"})
    except (ClientError, BotoCoreError):
        LOG.warning("requestId=%s stage=queue_unconfirmed", key)
        return reply(503, {"error": "Ponów operację z tym samym ID"})
    LOG.info("requestId=%s stage=queued", key)
    return reply(202, accepted)


def handler(event, context):
    route = event.get("routeKey")
    if route == "POST /requests":
        return submit(event)
    if route == "GET /requests/{id}":
        try:
            key = request_id((event.get("pathParameters") or {}).get("id"))
        except ValueError as error:
            return reply(400, {"error": str(error)})
        item = lookup(key)
        if item is None:
            return reply(404, {"error": "Brak zlecenia"})
        LOG.info("requestId=%s stage=read status=%s", key, item["status"])
        return reply(200, snapshot(item))
    return reply(404, {"error": "Nieznana trasa"})
