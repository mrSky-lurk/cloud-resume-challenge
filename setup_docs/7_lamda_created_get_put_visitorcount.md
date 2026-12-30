# Add the DynamoDB-backed PUT visitor-count Lambda

This step replaces the original `hello_world` Lambda in the visitor-count flow
with two purpose-specific Lambda functions:

- `get_visitor_count` reads the visitor count.
- `put_visitor_count` updates the visitor count.

The relevant files are:

- [`cloud-resume-challenge/get_visitor_count/app.py`](../cloud-resume-challenge/get_visitor_count/app.py)
- [`cloud-resume-challenge/put_visitor_count/app.py`](../cloud-resume-challenge/put_visitor_count/app.py)
- [`cloud-resume-challenge/template.yaml`](../cloud-resume-challenge/template.yaml)
- [`cloud-resume-challenge/portfolio-website/index.html`](../cloud-resume-challenge/portfolio-website/index.html)

## Why separate functions

Separating read and write behavior makes the API easier to understand and
extend. The PUT function now increments and stores the count in DynamoDB. The GET
function is still a placeholder and must be updated to read the persisted value.
The portfolio frontend must also be updated to call both endpoints in the
visitor-count flow.

## SAM template resources

The SAM template now defines `getVisitorCountFunction` and
`putVisitorCountFunction`.

```yaml
getVisitorCountFunction:
  Type: AWS::Serverless::Function
  Properties:
    CodeUri: get_visitor_count/
    Handler: app.get_visitor_count_handler
    Runtime: python3.14
    Architectures:
      - x86_64
    Events:
      getVisitorCount:
        Type: Api
        Properties:
          Path: /get
          Method: GET

putVisitorCountFunction:
  Type: AWS::Serverless::Function
  Properties:
    CodeUri: put_visitor_count/
    Handler: app.put_visitor_count_handler
    Runtime: python3.14
    Architectures:
      - x86_64
    Events:
      putVisitorCount:
        Type: Api
        Properties:
          Path: /put
          Method: GET
```

The GET Lambda uses the `/get` route. The PUT Lambda currently uses the `/put`
route with `Method: GET` in the template. The HTTP method should be changed to
`Method: PUT` once the frontend and verification flow are ready to use a true
HTTP PUT operation.

The template output publishes the GET API endpoint:

```yaml
getVisitorCountApi:
  Description: API Gateway endpoint URL for Prod stage for Get Visitor Count
    function
  Value: !Sub "https://${ServerlessRestApi}.execute-api.${AWS::Region}.${AWS::URLSuffix}/Prod/get/"
```

## GET Lambda

`get_visitor_count/app.py` provides `get_visitor_count_handler`. Its response
includes CORS headers and a fixed count:

```python
return {
    "statusCode": 200,
    "headers": {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "*",
        "Access-Control-Allow-Headers": "*"
    },
    "body": json.dumps({
        "message": "this is a GET request to retrieve the visitor count",
        "count": 2
    }),
}
```

The deployed route is:

```text
https://at48604byj.execute-api.ap-southeast-2.amazonaws.com/Prod/get
```

## DynamoDB table

The SAM template adds an on-demand DynamoDB table named
`cloud-resume-challenge-visitorCount-table`:

```yaml
DynamoDBTable:
  Type: AWS::DynamoDB::Table
  Properties:
    TableName: cloud-resume-challenge-visitorCount-table
    AttributeDefinitions:
      - AttributeName: id
        AttributeType: S
    KeySchema:
      - AttributeName: id
        KeyType: HASH
    BillingMode: PAY_PER_REQUEST
```

The primary key is `id`. The PUT function uses the item key
`{"id": "visitor_count"}` and stores the counter in a `count` attribute.

## PUT Lambda

`put_visitor_count/app.py` creates a DynamoDB resource and obtains the visitor
count table. It atomically increments the `count` attribute:

```python
response = table.update_item(
    Key={"id": "visitor_count"},
    UpdateExpression="ADD #count :val",
    ExpressionAttributeNames={"#count": "count"},
    ExpressionAttributeValues={":val": 1},
    ReturnValues="UPDATED_NEW"
)
```

`ADD #count :val` increments the existing numeric value by `1`. If the item or
`count` attribute does not exist, DynamoDB creates it with the incremented
value. `UPDATED_NEW` returns the new count after the update, avoiding a separate
read/compare/write operation.

The Lambda returns a JSON Lambda proxy response with CORS headers. The successful
body includes the updated total in the message:

```json
{
  "message": "Visitor count updated successfully. \nTotal count: 1"
}
```

The implementation also has a basic table lookup check and returns HTTP `500`
with `"DynamoDB table not found"` if the table resource cannot be obtained.

## DynamoDB IAM policy

The PUT Lambda receives `DynamoDBCrudPolicy` for the table:

```yaml
PutVisitorCountFunction:
  Type: AWS::Serverless::Function
  Properties:
    CodeUri: put_visitor_count/
    Handler: app.put_visitor_count_handler
    Runtime: python3.14
    Policies:
      - DynamoDBCrudPolicy:
          TableName: !Ref DynamoDBTable
```

This policy grants the Lambda permission to perform the DynamoDB operations
required by the visitor-counter table.

## API route

At the current stage, the `/put` API Gateway event is configured as `GET`:

```yaml
Events:
  putVisitorCount:
    Type: Api
    Properties:
      Path: /put
      Method: GET
```

The deployed route can therefore be invoked for testing with a browser or
`curl.exe`:

```text
https://at48604byj.execute-api.ap-southeast-2.amazonaws.com/Prod/put
```

Although the Lambda is named for a PUT operation, it is still exposed through a
GET route. Change `Method: GET` to `Method: PUT` when the endpoint is ready to
represent the update operation correctly.

## Why CORS headers are required

The portfolio is hosted through CloudFront, while the API is hosted through API
Gateway. They are different origins, so browsers apply the Cross-Origin Resource
Sharing (CORS) rules before JavaScript is allowed to read the API response.

`Access-Control-Allow-Origin: "*"` permits the browser to use the public API
response from any website origin. The other headers identify the JSON content
and allowed methods and request headers.

If the CORS header is absent, the API may still return a successful response,
but the browser blocks JavaScript from reading it. The visitor count will not
update, and the browser console will report a CORS error. CORS protects browser
access to the response; it does not prevent the API Gateway endpoint from
receiving a request.

## Frontend change

The portfolio now calls the `/get` endpoint instead of the old `/hello` endpoint:

```javascript
fetch("https://at48604byj.execute-api.ap-southeast-2.amazonaws.com/Prod/get")
  .then(response => response.json())
  .then(data => {
    document.getElementById("profile-visitor-count").innerText = data.count,
    document.getElementById("profile-visitor-message").innerText = data.message
  })
```

The first statement updates the existing `profile-visitor-count` span. The
second statement attempts to update an element with ID
`profile-visitor-message`. That element is not currently present in the page,
so it should be added or removed from the JavaScript before deployment.

## Build and deploy

From the repository root, build and deploy the SAM stack:

```powershell
aws-vault exec crc-usr --no-session -- sam build
aws-vault exec crc-usr --no-session -- sam deploy
```

Upload the updated portfolio files to S3:

```powershell
aws-vault exec crc-usr --no-session -- aws s3 sync .\portfolio-website s3://resume-website-crc
```

## Verify the two endpoints

Test both API routes directly:

```powershell
curl.exe "https://at48604byj.execute-api.ap-southeast-2.amazonaws.com/Prod/get"
curl.exe "https://at48604byj.execute-api.ap-southeast-2.amazonaws.com/Prod/put"
```

The GET response should contain:

```json
{
  "message": "this is a GET request to retrieve the visitor count",
  "count": 2
}
```

The PUT route currently returns a response similar to:

```json
{
  "message": "Visitor count updated successfully. \nTotal count: 1"
}
```

The exact total will depend on the number of successful increments already
stored in DynamoDB.

## Pending changes

The DynamoDB-backed PUT implementation is complete, but the visitor-count flow
is not yet finished:

- update `get_visitor_count/app.py` to read `count` from the DynamoDB table;
- grant the GET Lambda read-only DynamoDB access;
- change the `/put` API Gateway event from `Method: GET` to `Method: PUT`;
- update `index.html` to call the PUT endpoint for incrementing and the GET
  endpoint for retrieving the persisted count;
- remove or add the `profile-visitor-message` element consistently;
- decide whether the API response should return `count` as a separate field
  instead of embedding the total only in `message`.