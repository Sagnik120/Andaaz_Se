#!/usr/bin/env bash
# Creates the least-privilege policy the BACKEND needs, and an EC2 role (+instance profile)
# that carries it, so the deployed server needs no access keys.
set -euo pipefail
cd "$(dirname "$0")"; source ./env.sh

POLICY_DOC="$(cat <<JSON
{
  "Version": "2012-10-17",
  "Statement": [
    {"Sid": "S3", "Effect": "Allow",
     "Action": ["s3:PutObject", "s3:GetObject", "s3:ListBucket"],
     "Resource": ["arn:aws:s3:::${BUCKET}", "arn:aws:s3:::${BUCKET}/*"]},
    {"Sid": "Transcribe", "Effect": "Allow",
     "Action": ["transcribe:StartTranscriptionJob", "transcribe:GetTranscriptionJob"], "Resource": "*"},
    {"Sid": "DynamoDB", "Effect": "Allow",
     "Action": ["dynamodb:PutItem", "dynamodb:GetItem"],
     "Resource": "arn:aws:dynamodb:${AWS_REGION}:${ACCOUNT_ID}:table/${TABLE}"},
    {"Sid": "Bedrock", "Effect": "Allow",
     "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"], "Resource": "*"}
  ]
}
JSON
)"
POLICY_ARN="arn:aws:iam::${ACCOUNT_ID}:policy/${POLICY_NAME}"

say "IAM policy: $POLICY_NAME"
if aws iam get-policy --policy-arn "$POLICY_ARN" >/dev/null 2>&1; then
  # keep at most 5 versions: delete the oldest non-default one first
  OLD="$(aws iam list-policy-versions --policy-arn "$POLICY_ARN" \
        --query 'Versions[?IsDefaultVersion==`false`].VersionId' --output text | awk '{print $NF}')"
  [[ -n "$OLD" && "$(aws iam list-policy-versions --policy-arn "$POLICY_ARN" --query 'length(Versions)')" -ge 5 ]] \
    && aws iam delete-policy-version --policy-arn "$POLICY_ARN" --version-id "$OLD"
  aws iam create-policy-version --policy-arn "$POLICY_ARN" --policy-document "$POLICY_DOC" --set-as-default >/dev/null
  ok "updated"
else
  aws iam create-policy --policy-name "$POLICY_NAME" --policy-document "$POLICY_DOC" >/dev/null
  ok "created"
fi

say "EC2 role: $ROLE_NAME"
if ! aws iam get-role --role-name "$ROLE_NAME" >/dev/null 2>&1; then
  aws iam create-role --role-name "$ROLE_NAME" --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [{"Effect": "Allow", "Principal": {"Service": "ec2.amazonaws.com"}, "Action": "sts:AssumeRole"}]}' >/dev/null
  ok "created"
else
  ok "already exists"
fi
aws iam attach-role-policy --role-name "$ROLE_NAME" --policy-arn "$POLICY_ARN"
ok "policy attached"
if ! aws iam get-instance-profile --instance-profile-name "$ROLE_NAME" >/dev/null 2>&1; then
  aws iam create-instance-profile --instance-profile-name "$ROLE_NAME" >/dev/null
  aws iam add-role-to-instance-profile --instance-profile-name "$ROLE_NAME" --role-name "$ROLE_NAME"
  ok "instance profile created (pick '$ROLE_NAME' when launching EC2)"
else
  ok "instance profile exists"
fi

say "Done. Check: IAM → Policies → $POLICY_NAME  ·  IAM → Roles → $ROLE_NAME"
