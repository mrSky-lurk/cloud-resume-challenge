import json
import boto3

# import requests


def get_visitor_count_handler(event, context):

    dynamodb = boto3.resource("dynamodb")
    table = dynamodb.Table("cloud-resume-challenge-visitorCount-table")
    try: table.load() 
    except dynamodb.meta.client.exceptions.ResourceNotFoundException:
        return get_response_json(500, "DynamoDB table not found")
    response = table.get_item(Key={"id": "visitor_count"})
    count = response.get("Item", {}).get("count", 0)
    if "Item" not in response:  
        return get_response_json(404, "Visitor count key not found in the table")
    
    return get_response_json(200, "Visitor count retrieved successfully" , format(count))


def get_response_json(statusCode, msg, count=None):
    return {
        "statusCode": statusCode,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "*",
            "Access-Control-Allow-Headers": "*",
        },
        "body": json.dumps({
            "message": msg,
            "count": count
        }),
    }