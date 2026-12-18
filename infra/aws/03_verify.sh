#!/usr/bin/env bash
# Smoke-tests every AWS piece the app uses. Costs ~nothing (no Transcribe/Bedrock job is started).
set -uo pipefail
cd "$(dirname "$0")"; source ./env.sh
FAIL=0
check() { local name="$1"; shift; if "$@" >/dev/null 2>&1; then ok "$name"; else warn "$name  FAILED"; FAIL=1; fi; }

say "Checking AWS setup in $AWS_REGION"
TMP="$(mktemp)"; echo "andaaz-se verify $(date)" > "$TMP"
check "S3 bucket exists"            aws s3api head-bucket --bucket "$BUCKET"
check "S3 write"                    aws s3 cp "$TMP" "s3://$BUCKET/verify/hello.txt"
check "S3 read"                     aws s3 cp "s3://$BUCKET/verify/hello.txt" -
check "S3 CORS configured"          aws s3api get-bucket-cors --bucket "$BUCKET"
check "DynamoDB table ACTIVE"       bash -c "[[ \$(aws dynamodb describe-table --table-name $TABLE --query Table.TableStatus --output text) == ACTIVE ]]"
check "DynamoDB write"              aws dynamodb put-item --table-name "$TABLE" --item '{"job_id":{"S":"verify"},"status":{"S":"VERIFY"},"payload":{"S":"{}"}}'
check "DynamoDB read"               aws dynamodb get-item --table-name "$TABLE" --key '{"job_id":{"S":"verify"}}'
check "Transcribe reachable (Paid plan only; optional if TRANSCRIBER=whisper)" aws transcribe list-transcription-jobs --max-results 1
check "Bedrock reachable"           aws bedrock list-inference-profiles --max-results 1
check "IAM role $ROLE_NAME"         aws iam get-role --role-name "$ROLE_NAME"
aws dynamodb delete-item --table-name "$TABLE" --key '{"job_id":{"S":"verify"}}' >/dev/null 2>&1
aws s3 rm "s3://$BUCKET/verify/hello.txt" >/dev/null 2>&1; rm -f "$TMP"

say "Backend .env values for AWS mode:"
cat <<ENV
STORAGE_BACKEND=s3
REPOSITORY=dynamodb
TRANSCRIBER=aws
AWS_REGION=$AWS_REGION
S3_BUCKET=$BUCKET
DYNAMODB_TABLE=$TABLE
ENV
[[ $FAIL == 0 ]] && say "All good ✅" || { say "Some checks failed: see the guide's troubleshooting table"; exit 1; }
