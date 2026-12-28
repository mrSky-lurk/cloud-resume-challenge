# Serve the portfolio over HTTPS with CloudFront

This step builds on the AWS account and SAM setup in 
- [1_Initial-setup.md](./1_Initial-setup.md),
the S3 bucket in 
- [2_setup_SAM_s3.md](./2_setup_SAM_s3.md), and the uploaded site in
- [3_Add_index_page.md](./3_Add_index_page.md).

## CloudFront distribution

`MyResumeDistribution` in
[`cloud-resume-challenge/template.yaml`](../cloud-resume-challenge/template.yaml)
uses the S3 website endpoint as its origin and `index.html` as the default root object.
Its cache behavior redirects viewer requests to HTTPS:

```yaml
ViewerProtocolPolicy: redirect-to-https
DefaultRootObject: index.html
```

The S3 website endpoint only supports HTTP, so the origin is configured with
`OriginProtocolPolicy: http-only`. This means HTTPS protects the visitor-to-CloudFront
connection, but the CloudFront-to-S3 website connection is not encrypted. This is a
common setup for a public static site; lets not use it to serve sensitive content.

The S3 bucket and its public-read object policy remain in place, so the S3 website
endpoint can still be accessed directly. 

## Next step: private S3 origin with OAC

This initial setup uses a public S3 website endpoint. The next step replaces it
with a private S3 REST origin and Origin Access Control (OAC); OAC does not work
with an S3 website endpoint. See
[5_s3_rest_with_OAC.md](./5_s3_rest_with_OAC.md) for the updated configuration
and why each setting is needed.

## Deploy and verify

Deploy the updated template, then upload the site if its files have changed:

```powershell
aws-vault exec crc-usr --no-session -- sam build
aws-vault exec crc-usr --no-session -- sam deploy
aws-vault exec crc-usr --no-session -- aws s3 sync .\portfolio-website s3://resume-website-crc
```

Wait for the CloudFront distribution status to become **Deployed**, then open its
distribution domain over HTTPS. Confirm that HTTP requests redirect to HTTPS and that
the page, stylesheet, and images load. The first deployment or a distribution update
can take several minutes to propagate.
Access it - https://d1vvql131huxjz.cloudfront.net/