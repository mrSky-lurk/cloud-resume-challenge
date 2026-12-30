import json

# import requests


def get_visitor_count_handler(event, context):
    
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "*",
            "Access-Control-Allow-Headers": "*"
        },
        "body": json.dumps(
            {
            "message": "this is a GET request to retrieve the visitor count",
            "count": 2
            # "location": ip.text.replace("\n", "")
            }
        ),
    }
