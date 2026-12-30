import json

import boto3    


def put_visitor_count_handler(event, context):
    dynamodb = boto3.resource("dynamodb")
    table = dynamodb.Table("cloud-resume-challenge-visitorCount-table")
    if table is None:
        return get_response_json(500, "DynamoDB table not found")
    # Update the visitor count in DynamoDB
    response = table.update_item(
        Key={"id": "visitor_count"},
        UpdateExpression="ADD #count :val",
        ExpressionAttributeNames={"#count": "count"},
        ExpressionAttributeValues={":val": 1},
        ReturnValues="UPDATED_NEW"
    )

    return get_response_json(200, "Visitor count updated successfully. \nTotal count: {}".format(response["Attributes"]["count"]))
    

def get_response_json(statusCode, msg):
    return {
        "statusCode": statusCode,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "*",
            "Access-Control-Allow-Headers": "*",
        },
        "body": json.dumps({
            "message": msg
        }),
    }
