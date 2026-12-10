
import json
import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("DataRedundancyDB")


def lambda_handler(event, context):

    body = event

    if isinstance(event, dict) and "body" in event:
        body = event["body"]
        if isinstance(body, str):
            body = json.loads(body)

    if not isinstance(body, dict):
        return {
            "statusCode": 400,
            "body": json.dumps({
                "status": "ERROR",
                "message": "Invalid request"
            })
        }

    data_id = str(body.get("dataId", "")).strip()
    name = str(body.get("name", "")).strip()
    email = str(body.get("email", "")).strip()
    city = str(body.get("city", "")).strip()

    if not all([data_id, name, email, city]):
        return {
            "statusCode": 400,
            "body": json.dumps({
                "status": "ERROR",
                "message": "All fields are required"
            })
        }

    try:
        response = table.get_item(
            Key={"dataId": data_id}
        )

        if "Item" in response:

            existing = response["Item"]

            same_details = (
                existing.get("name", "").strip().lower() == name.lower()
                and existing.get("email", "").strip().lower() == email.lower()
                and existing.get("city", "").strip().lower() == city.lower()
            )

            if same_details:
                status = "DUPLICATE"
                message = "Confirmed duplicate record."

            else:
                status = "FALSE_POSITIVE"
                message = "Different details detected. Not a confirmed duplicate."

            return {
                "statusCode": 200,
                "body": json.dumps({
                    "status": status,
                    "message": message,
                    "existingData": existing,
                    "submittedData": {
                        "dataId": data_id,
                        "name": name,
                        "email": email,
                        "city": city
                    }
                })
            }

        table.put_item(
            Item={
                "dataId": data_id,
                "name": name,
                "email": email,
                "city": city,
                "status": "UNIQUE"
            },
            ConditionExpression="attribute_not_exists(dataId)"
        )

        return {
            "statusCode": 200,
            "body": json.dumps({
                "status": "UNIQUE",
                "message": "New unique record added."
            })
        }

    except ClientError as e:
        return {
            "statusCode": 500,
            "body": json.dumps({
                "status": "ERROR",
                "message": str(e)
            })
        }

    except (ValueError, TypeError) as e:
        return {
            "statusCode": 400,
            "body": json.dumps({
                "status": "ERROR",
                "message": str(e)
            })
        }
