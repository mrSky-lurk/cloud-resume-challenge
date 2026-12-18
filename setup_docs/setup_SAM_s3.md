## Setting up S3
1. __What is SAM ?__
    - The AWS Serverless Application Model (AWS SAM) is an open-source framework (under the Apache 2.0 license) that simplifies building, testing, and deploying serverless applications on Amazon Web Services
2. `sam init` - to create a template. choose a simple pre defined one e.g. 'HelloWorld'
    - It create the folder structure with 'template.yaml'
3. `sam build` - compiles the template
4. Deploy SAM
    - `aws-vault exec crc-usr --no-session -- sam deploy --guided`
    - make rollback enabled
    - if some issue occurs check the yaml file and IAM user permissions.
    - `sam build` and `sam deploy`
    - to delete a cloud formation stack - `aws-vault exec crc-usr --no-session -- aws cloudformation delete-stack --stack-name cloud-resume-challenge --region ap-southeast-2`
5. launch an s3 bucket which will have the static website
```
MyResume:
    Type   : AWS::S3::Bucket
    Properties:
      BucketName: resume-website-crc  
```  
- verify the bucket displayed - `aws-vault exec crc-usr -- aws s3 ls`