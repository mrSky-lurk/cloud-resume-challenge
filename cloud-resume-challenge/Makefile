build:
	sam build

deploy-infra:
	aws-vault exec crc-usr --no-session -- sam deploy

deploy-site:
	aws-vault exec crc-usr --no-session -- aws s3 sync ./portfolio-website s3://resume-website-crc