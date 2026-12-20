import json, uuid, boto3
from datetime import datetime, timezone
from botocore.exceptions import ClientError

table = boto3.resource("dynamodb").Table("GearSwap")

def reply(code, body):
    return {"statusCode": code,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(body)}

def clean(value, limit):
    return str(value or "").strip()[:limit]

def lambda_handler(event, context):
    http = event["requestContext"]["http"]
    method, path = http["method"], http["path"]

    # List items (never reveal contact details here)
    if method == "GET":
        items = table.scan().get("Items", [])
        public = [{"id": i["id"], "title": i["title"], "area": i["area"],
                   "status": i["status"], "createdAt": i["createdAt"]}
                  for i in items]
        public.sort(key=lambda i: i["createdAt"], reverse=True)
        return reply(200, {"items": public})

    body = json.loads(event.get("body") or "{}")

    # Post a new item
    if method == "POST" and path.endswith("/claim") is False:
        title = clean(body.get("title"), 80)
        area = clean(body.get("area"), 80)
        contact = clean(body.get("contact"), 80)
        if not title or not contact:
            return reply(400, {"error": "Title and contact are required"})
        table.put_item(Item={
            "id": uuid.uuid4().hex[:10],
            "title": title, "area": area, "contact": contact,
            "status": "available",
            "createdAt": datetime.now(timezone.utc).isoformat()})
        return reply(200, {"ok": True})

    # Claim an item (only one person can win)
    if method == "POST" and path.endswith("/claim"):
        item_id = clean(body.get("id"), 50)
        who = clean(body.get("name"), 40)
        if not item_id or not who:
            return reply(400, {"error": "Item and your name are required"})
        try:
            res = table.update_item(
                Key={"id": item_id},
                UpdateExpression="SET #s = :claimed, claimedBy = :who",
                ConditionExpression="attribute_exists(id) AND #s = :avail",
                ExpressionAttributeNames={"#s": "status"},
                ExpressionAttributeValues={":claimed": "claimed",
                                           ":who": who,
                                           ":avail": "available"},
                ReturnValues="ALL_NEW")
            return reply(200, {"title": res["Attributes"]["title"],
                               "contact": res["Attributes"]["contact"]})
        except ClientError as e:
            if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
                return reply(409, {"error": "Sorry, someone just claimed this one"})
            raise

    return reply(404, {"error": "Not found"})