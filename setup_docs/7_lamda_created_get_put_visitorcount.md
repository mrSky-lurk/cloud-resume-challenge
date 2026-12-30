# Create separate GET and PUT visitor-count Lambda functions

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
extend. The GET function will eventually retrieve the current count from
DynamoDB, while the PUT function will increment and store it.

At this stage, both functions are implementation placeholders. They do not
connect to DynamoDB yet:

- the GET function returns a fixed count of `2`;
- the PUT function returns a fixed count of `0`.

This step establishes the API and Lambda structure before adding persistence.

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
route with `Method: GET` in the template. This is a temporary route definition;
use `Method: PUT` when the route is intended to implement a true HTTP PUT
operation.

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

## PUT Lambda

`put_visitor_count/app.py` provides `put_visitor_count_handler`. It also returns
a Lambda proxy response with CORS headers:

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
        "message": "This is a PUT request to update the visitor count",
        "count": 0
    }),
}
```

The route is:

```text
https://at48604byj.execute-api.ap-southeast-2.amazonaws.com/Prod/put
```

Although this Lambda is named for a PUT operation, its API Gateway event
currently uses `GET`, so it is invoked with a browser or CLI GET request until
the template is changed to `Method: PUT`.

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

The PUT route currently returns:

```json
{
  "message": "This is a PUT request to update the visitor count",
  "count": 0
}
```

Open the CloudFront-hosted portfolio and confirm that the browser receives
the `/get` response and that no CORS error is shown in the console.

## Next step: DynamoDB persistence

The Lambda functions are not yet connected to DynamoDB. The next implementation
should:

- create a DynamoDB table for the portfolio visitor counter;
- grant each Lambda function only the DynamoDB operations it needs;
- read the count with the GET function;
- increment and update the count atomically with the PUT function;
- change the `/put` event to `Method: PUT`;
- remove or add the `profile-visitor-message` element consistently;
- return only the count and a useful status message.