# Add the portfolio website to S3

This step follows the AWS account and SAM setup in [1_Initial-setup.md](./1_Initial-setup.md)
and the bucket creation and deployment in [2_setup_SAM_s3.md](./2_setup_SAM_s3.md).

## Website files

The portfolio site was added under
`cloud-resume-challenge/portfolio-website/`. The folder contains the HTML entry page,
styles, and image assets:

- `index.html` — the resume and portfolio page, with sections for experience, skills,
  certifications, projects, and education. It includes a dark/light theme toggle.
- `style.css` — custom styling and visual effects.
- `profile.png` and `Abhi_ico.png` — image assets used by the page.

Keep the files together when uploading so the relative stylesheet and image references
in `index.html` continue to work.

## S3 website configuration and bucket policy

The `MyResume` resource in
[`cloud-resume-challenge/template.yaml`](../cloud-resume-challenge/template.yaml)
configures the `resume-website-crc` bucket for static website hosting:

```yaml
WebsiteConfiguration:
  IndexDocument: index.html
  ErrorDocument: error.html
```
```yaml
MyResumeBucketPolicy:
    Type: AWS::S3::BucketPolicy
    Properties:
      Bucket: !Ref MyResume
      PolicyDocument:
        Id: PublicReadBucketPolicyForMyResumeBucket
        Version: '2012-10-17'
        Statement:
          - Action: 's3:GetObject'
            Effect: Allow
            Resource: !Sub '${MyResume.Arn}/*'
            Principal: '*'
```

The template also adds `MyResumeBucketPolicy`, which allows `s3:GetObject` on objects
in this bucket to any principal. This lets visitors read the website files without
AWS credentials. The account's S3 Block Public Access settings must permit this
public-read policy.

## Upload and verify

After deploying the SAM/CloudFormation stack, upload the website folder contents to
the bucket root:

```powershell
aws-vault exec crc-usr --no-session -- aws s3 sync .\cloud-resume-challenge\portfolio-website s3://resume-website-crc
```

The S3 static website is up and running over **HTTP** at its regional S3 website
endpoint. For the `ap-southeast-2` region, the endpoint is:

```text
http://resume-website-crc.s3-website-ap-southeast-2.amazonaws.com/
```

S3 website endpoints do not provide HTTPS. A CloudFront distribution is needed to
serve the site over HTTPS. The template currently names `error.html` as the error
document; add that file to the website folder if a custom error page is required.