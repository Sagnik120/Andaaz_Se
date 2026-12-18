#!/usr/bin/env bash
# Creates: private S3 bucket (+CORS, +auto-delete after 14 days) and the DynamoDB jobs table.
# Safe to re-run: existing resources are left as they are.
set -euo pipefail
cd "$(dirname "$0")"; source ./env.sh

say "S3 bucket: $BUCKET"
if aws s3api head-bucket --bucket "$BUCKET" 2>/dev/null; then
  ok "already exists"
else
  aws s3api create-bucket --bucket "$BUCKET" --region "$AWS_REGION" \
    --create-bucket-configuration LocationConstraint="$AWS_REGION" >/dev/null
  ok "created"
fi
aws s3api put-public-access-block --bucket "$BUCKET" --public-access-block-configuration \
  BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
ok "public access blocked (app uses presigned URLs)"

ORIGINS_JSON="$(printf '"%s",' ${FRONTEND_ORIGINS//,/ } | sed 's/,$//')"
aws s3api put-bucket-cors --bucket "$BUCKET" --cors-configuration "{
  \"CORSRules\": [{\"AllowedOrigins\": [${ORIGINS_JSON}, \"https://*.amplifyapp.com\"],
    \"AllowedMethods\": [\"GET\",\"PUT\",\"HEAD\"], \"AllowedHeaders\": [\"*\"],
    \"ExposeHeaders\": [\"ETag\"], \"MaxAgeSeconds\": 3000}]}"
ok "CORS set for: $FRONTEND_ORIGINS + *.amplifyapp.com"

aws s3api put-bucket-lifecycle-configuration --bucket "$BUCKET" --lifecycle-configuration '{
  "Rules": [{"ID": "expire-demo-data", "Status": "Enabled", "Filter": {"Prefix": ""},
             "Expiration": {"Days": 14}}]}'
ok "lifecycle: objects auto-delete after 14 days (keeps storage cost ~0)"

say "DynamoDB table: $TABLE"
if aws dynamodb describe-table --table-name "$TABLE" >/dev/null 2>&1; then
  ok "already exists"
else
  aws dynamodb create-table --table-name "$TABLE" \
    --attribute-definitions AttributeName=job_id,AttributeType=S \
    --key-schema AttributeName=job_id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST >/dev/null
  aws dynamodb wait table-exists --table-name "$TABLE"
  ok "created (on-demand billing)"
fi

say "Done. Check in the console: S3 → Buckets → $BUCKET  ·  DynamoDB → Tables → $TABLE"
