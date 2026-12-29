# Keep the S3 bucket private with CloudFront OAC

This step replaces the public S3 website endpoint from
[4_making_secure_with_cloudfront.md](./4_making_secure_with_cloudfront.md).
CloudFront now reads the site from the S3 REST endpoint using Origin Access
Control (OAC), so visitors use CloudFront rather than accessing the bucket
directly.

The relevant resources are in
[`cloud-resume-challenge/template.yaml`](../cloud-resume-challenge/template.yaml).

## What changed and why

- The CloudFront origin changed from the S3 **website endpoint** to the S3
  **regional REST endpoint**. OAC works with an S3 REST origin, not a website
  endpoint.
- An OAC was added to sign CloudFront's S3 requests with SigV4.
- The bucket policy now grants `s3:GetObject` to the CloudFront service
  principal, limited to this distribution. The previous `Principal: '*'`
  statement would make objects publicly readable and is no longer needed.
- All four S3 Block Public Access settings are enabled. The distribution-scoped
  bucket-policy permission is not a public grant.

## S3 bucket settings

The bucket remains the storage location for the site files. Public access is
blocked; CloudFront is authorized separately by the bucket policy below.

```yaml
MyResume:
  Type: AWS::S3::Bucket
  Properties:
    BucketName: resume-website-crc
    PublicAccessBlockConfiguration:
      BlockPublicAcls: true
      BlockPublicPolicy: true
      IgnorePublicAcls: true
      RestrictPublicBuckets: true
```

`WebsiteConfiguration` is still present in the template, but CloudFront no
longer uses the bucket's website endpoint. Do not switch the CloudFront origin
back to that endpoint while using OAC.

## CloudFront REST origin and OAC

The origin uses the bucket's regional REST endpoint. The empty
`OriginAccessIdentity` is intentional: it leaves the legacy OAI unset while
the OAC is attached.

```yaml
Origins:
  - Id: MyResumeOrigin
    DomainName: resume-website-crc.s3.ap-southeast-2.amazonaws.com
    S3OriginConfig:
      OriginAccessIdentity: ""
    OriginAccessControlId: !GetAtt ResumeWebsiteOAC.Id
```

`!GetAtt ResumeWebsiteOAC.Id` resolves to the OAC ID created by CloudFormation.
The OAC configuration tells CloudFront to sign each origin request:

```yaml
ResumeWebsiteOAC:
  Type: AWS::CloudFront::OriginAccessControl
  Properties:
    OriginAccessControlConfig:
      Name: ResumeWebsiteOAC
      Description: OAC for the resume website
      SigningBehavior: always
      SigningProtocol: sigv4
      OriginAccessControlOriginType: s3
```

`SigningBehavior: always` means CloudFront signs requests to S3; `sigv4` is the
signature protocol; and `OriginAccessControlOriginType: s3` identifies the
origin as an S3 bucket.

## Bucket policy: allow only this distribution

The bucket policy allows reads of objects (`bucket-arn/*`) by the CloudFront
service principal. `AWS:SourceArn` narrows that permission to this distribution,
instead of allowing every CloudFront distribution or every AWS principal.

```yaml
MyResumeBucketPolicy:
  Type: AWS::S3::BucketPolicy
  Properties:
    Bucket: !Ref MyResume
    PolicyDocument:
      Version: "2012-10-17"
      Statement:
        - Sid: AllowCloudFrontServicePrincipalReadOnly
          Action: s3:GetObject
          Effect: Allow
          Resource: !Sub '${MyResume.Arn}/*'
          Principal:
            Service: cloudfront.amazonaws.com
          Condition:
            StringEquals:
              AWS:SourceArn: !Sub 'arn:${AWS::Partition}:cloudfront::${AWS::AccountId}:distribution/${MyResumeDistribution}'
```

The bucket ARN plus `/*` covers objects, not the bucket itself. This permission
is read-only: it does not let CloudFront upload, overwrite, or delete files.
Do not restore the old `Principal: '*'` statement; IAM policy statements are
additive, so it would make the objects public even with this restricted
CloudFront statement present.

## Deploy and verify

From the repository root, build and deploy the SAM stack, then sync the site
files as in the previous setup:

```powershell
aws-vault exec crc-usr --no-session -- sam build
aws-vault exec crc-usr --no-session -- sam deploy
aws-vault exec crc-usr --no-session -- aws s3 sync .\portfolio-website s3://resume-website-crc
```

Wait until the CloudFront distribution status is **Deployed**. Then verify:

- The site and its assets load through the CloudFront distribution domain.
- HTTP viewer requests redirect to HTTPS (`ViewerProtocolPolicy:
  redirect-to-https`).
- Direct anonymous access to an S3 object is denied; the CloudFront URL still
  serves it.

The S3 website endpoint is not the CloudFront origin anymore. If the stack
reports an S3 `AccessDenied` through CloudFront, check that the bucket policy's
`AWS:SourceArn` matches the deployed distribution and that the distribution
uses the OAC and S3 REST endpoint shown above.
