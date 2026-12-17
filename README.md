# cloud-resume-challenge
This repo is to implement the basic cloud services through the Cloud Resume Challenge

A hands-on implementation of the Cloud Resume Challenge, documenting my journey of building and deploying a cloud-hosted resume using AWS services. This repository tracks the progress, code, architecture, and learnings as I explore cloud infrastructure, automation, serverless technologies, and CI/CD.

The Challenge instructions are located here - https://cloudresumechallenge.dev/docs/the-challenge/aws/

## Setup the AWS account
1. I am using the existing aws account associated to abhisekchowdhury.av@gmail.com
2. Created a IAM user for this challege - resume-challenge-user
3. Set up Budget for $0.01 & $1.00
4. Assigned permission for -
    - `AmazonS3FullAccess` — Create buckets, upload your HTML/CSS/JS resume files, and configure bucket policies.
    - `CloudFrontFullAccess` — Create distributions, configure HTTPS/SSL behavior, and run cache invalidations during deployment.
    - `AWSLambda_FullAccess` — Create, update, and test your Python visitor-counter function.
    - `AmazonDynamoDBFullAccess` — Create your visitor-count table and read/write items.
    - `AmazonAPIGatewayAdministrator` — Create the HTTP/REST API endpoint that connects your frontend JavaScript to Lambda.
    - `IAMFullAccess` (or a scoped IAM policy) — Needed so your deployment tool (Terraform, AWS SAM, or CloudFormation) can create the execution role that Lambda uses to talk to DynamoDB and CloudWatch.
    - `CloudWatchLogsFullAccess` — View Lambda execution logs and debug errors.

5. Set up AWS vault
    - Repo: https://github.com/99designs/aws-vault
    - AWS vault is used to create and store users in local computer heystore in order to login and use for the aws CLI
    - Install - `winget install ByteNess.aws-vault`
    - Validate - `aws-vault --version`
    - ### Store AWS credentials for the "jonsmith" profile
        . $ aws-vault add jonsmith
        . Enter Access Key Id: ABDCDEFDASDASF
        . Enter Secret Key: %%%
