import json, os

def handler(event, context):
    return {"statusCode": 200, "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"message": "Hybrid cloud app is running", "running_on": "aws-lambda"})}
