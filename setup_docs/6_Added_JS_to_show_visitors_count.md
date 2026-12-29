# Add a visitor count to the portfolio

This step adds a browser-side profile visitor count to the portfolio. It follows
the private S3 and CloudFront setup in
[5_s3_rest_with_OAC.md](./5_s3_rest_with_OAC.md).

The relevant changes are in:

- [`cloud-resume-challenge/portfolio-website/index.html`](../cloud-resume-challenge/portfolio-website/index.html)
- [`cloud-resume-challenge/hello_world/app.py`](../cloud-resume-challenge/hello_world/app.py)
- [`cloud-resume-challenge/template.yaml`](../cloud-resume-challenge/template.yaml)

## What changed

The Lambda function now returns a JSON response containing a `count` field. The
portfolio page calls the API Gateway endpoint, reads that field, and updates the
visitor counter in the hero section.

The current response is a working frontend/API integration, but the count is
currently a fixed sample value (`2`). It is not yet persisted in DynamoDB or
incremented for each visit.

## Lambda response

`lambda_handler` now adds CORS headers and a `count` value to the response:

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
        "message": "hello world",
        "count": 2
    }),
}
```
## CORs Headers

The CORS (Cross-Origin Resource Sharing) headers allow the browser to use the
API Gateway response from the CloudFront-hosted portfolio. The portfolio and API
Gateway have different origins, so browsers enforce a cross-origin security
check. `Access-Control-Allow-Origin: "*"` tells the browser that this public
read-only endpoint allows cross-origin requests.

Without the `Access-Control-Allow-Origin` header, the browser will block JavaScript
from reading the response even though API Gateway successfully processes the
request. This prevents the visitor count from updating and can appear as a CORS
error in the browser console. CORS does not block the server-to-server request
itself or fix a backend or network error; it only controls whether the browser
exposes the response to the calling webpage.

The deployed API path is:

```text
https://at48604byj.execute-api.ap-southeast-2.amazonaws.com/Prod/hello
```

API Gateway is configured in `template.yaml` as a `GET` event on the
`/hello` path: (Need to modify the `hello_world` function)

```yaml
HelloWorldFunction:
  Type: AWS::Serverless::Function
  Properties:
    CodeUri: hello_world/
    Handler: app.lambda_handler
    Runtime: python3.14
    Architectures:
      - x86_64
    Events:
      HelloWorld:
        Type: Api
        Properties:
          Path: /hello
          Method: get
```

The stack output constructs the complete endpoint for the deployed stage:

```yaml
Value: !Sub "https://${ServerlessRestApi}.execute-api.${AWS::Region}.${AWS::URLSuffix}/Prod/hello/"
```

## Add the counter to the portfolio

The hero section now has a `Profile Visitor` badge and a span whose ID is
`profile-visitor-count`:

```html
<div class="flex items-center justify-between rounded-xl ...">
  <span>Profile Visitor</span>
  <span id="profile-visitor-count">...</span>
</div>
```

The page loads Lucide for the eye icon and uses `fetch` to call the API:

```javascript
fetch("https://at48604byj.execute-api.ap-southeast-2.amazonaws.com/Prod/hello")
  .then(response => response.json())
  .then(data => {
    document.getElementById("profile-visitor-count").innerText = data.count
  })
```

The badge remains visible on large screens at the upper-right portion of the hero
section. The text is initially `...` and is replaced after the API response
arrives.

## Build and deploy

Build and deploy the Lambda/API change before uploading the updated portfolio:

```powershell
aws-vault exec crc-usr --no-session -- sam build
aws-vault exec crc-usr --no-session -- sam deploy
aws-vault exec crc-usr --no-session -- aws s3 sync .\portfolio-website s3://resume-website-crc
```

## Verify the integration

Test the API directly:

```powershell
curl "https://at48604byj.execute-api.ap-southeast-2.amazonaws.com/Prod/hello" -i
```

The response should include a JSON body similar to:

```json
{
  "message": "hello world",
  "count": 2
}
```

Then open the CloudFront-hosted portfolio and confirm that:

- the `Profile Visitor` badge appears;
- `...` is replaced by `2`;
- browser developer tools show a successful `GET` request to the API;
- no CORS error is shown in the console.

## Next Steps

This implementation is a data-flow prototype: the frontend successfully reads
`count` from a deployed API response. It does not maintain a persistent visitor
count. 
- The next implementation should use DynamoDB with an atomic increment,
replace the fixed `count: 2` value
- Replace the `hello_world` lambda function into two lambdas - `get-function`(to read from DynamoDB) and a `put-function`(to insert dta into DynamoDB)