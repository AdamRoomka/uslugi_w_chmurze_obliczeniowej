import importlib
import json
import os
import unittest
from unittest.mock import patch

try:
    from botocore.exceptions import ClientError
except ModuleNotFoundError:
    ClientError = None

KEY = "10000000-0000-4000-8000-000000000001"
PAYLOAD = {"sku": "SKU-A", "quantity": 1}


def dynamo_conflict():
    return ClientError({"Error": {"Code": "ConditionalCheckFailedException"}}, "DynamoDB")


@unittest.skipIf(ClientError is None, "Wymaga boto3")
class AwsHandlerTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"TABLE_NAME": "test", "QUEUE_URL": "test", "FULL_RULES": "true"})
        resource = patch("boto3.resource")
        client = patch("boto3.client")
        env.start()
        self.addCleanup(env.stop)
        self.table = resource.start().return_value.Table.return_value
        self.addCleanup(resource.stop)
        self.queue = client.start().return_value
        self.addCleanup(client.stop)
        self.api = importlib.reload(importlib.import_module("api"))
        self.worker = importlib.reload(importlib.import_module("worker"))

    def post(self, payload=PAYLOAD):
        return self.api.handler({"routeKey": "POST /requests", "body": json.dumps(
            {"requestId": KEY, "scenario": "normal", "payload": payload})}, None)

    def test_draft_repeated_post_conflict_and_get(self):
        self.api.SQS = None
        self.assertEqual(self.post()["statusCode"], 201)
        self.table.put_item.side_effect = dynamo_conflict()
        self.table.get_item.return_value = {"Item": {
            "requestId": KEY, "scenario": "normal", "payload": PAYLOAD, "status": "DRAFT",
        }}
        self.assertEqual(self.post()["statusCode"], 200)
        self.assertEqual(self.post({"sku": "SKU-A", "quantity": 2})["statusCode"], 409)
        response = self.api.handler({"routeKey": "GET /requests/{id}", "pathParameters": {"id": KEY}}, None)
        self.assertEqual(response["statusCode"], 200)
        self.assertEqual(json.loads(response["body"])["status"], "DRAFT")
        self.table.get_item.assert_called_with(Key={"requestId": KEY}, ConsistentRead=True)

    def test_send_failure_can_be_retried_with_same_id(self):
        self.queue.send_message.side_effect = [
            ClientError({"Error": {"Code": "ServiceUnavailable"}}, "SendMessage"),
            {"MessageId": "sent"},
        ]
        self.assertEqual(self.post()["statusCode"], 503)
        self.table.put_item.side_effect = dynamo_conflict()
        self.table.get_item.return_value = {"Item": {"payload": PAYLOAD, "scenario": "normal", "status": "PENDING"}}
        self.assertEqual(self.post()["statusCode"], 202)
        self.assertEqual(self.queue.send_message.call_count, 2)

    def test_existing_completed_result_is_never_rewritten(self):
        event = {"Records": [{"messageId": "message", "body": json.dumps({"requestId": KEY})}]}
        initial = {"payload": PAYLOAD, "scenario": "normal", "status": "PENDING"}
        self.table.get_item.side_effect = [{"Item": initial}, {"Item": {"status": "COMPLETED"}}]
        self.assertEqual(self.worker.handler(event, None), {"batchItemFailures": []})
        self.assertEqual(self.worker.handler(event, None), {"batchItemFailures": []})
        self.table.update_item.assert_called_once()

    def test_transient_failure_is_persisted_before_retry(self):
        event = {"Records": [{"messageId": "message", "body": json.dumps({"requestId": KEY})}]}
        initial = {"payload": PAYLOAD, "scenario": "transient_once", "status": "PENDING"}
        self.table.get_item.side_effect = [{"Item": initial}, {"Item": {**initial, "retryStarted": True}}]
        self.assertEqual(self.worker.handler(event, None), {"batchItemFailures": [{"itemIdentifier": "message"}]})
        self.assertEqual(self.worker.handler(event, None), {"batchItemFailures": []})
        marker, final = self.table.update_item.call_args_list
        self.assertIn("attribute_not_exists(retryStarted)", marker.kwargs["ConditionExpression"])
        self.assertEqual(final.kwargs["ExpressionAttributeValues"][":result"]["decision"], "APPROVED")
