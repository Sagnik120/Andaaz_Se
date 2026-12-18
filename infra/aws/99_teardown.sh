#!/usr/bin/env bash
# Deletes everything 01/02 created. Run after judging. EC2/CloudFront/Amplify: delete in console.
set -euo pipefail
cd "$(dirname "$0")"; source ./env.sh
read -r -p "Delete bucket $BUCKET (ALL objects), table $TABLE, role/policy? Type 'delete': " ans
[[ "$ans" == "delete" ]] || { echo "aborted"; exit 1; }
aws s3 rb "s3://$BUCKET" --force && ok "bucket deleted" || warn "bucket"
aws dynamodb delete-table --table-name "$TABLE" >/dev/null && ok "table deleted" || warn "table"
POLICY_ARN="arn:aws:iam::${ACCOUNT_ID}:policy/${POLICY_NAME}"
aws iam remove-role-from-instance-profile --instance-profile-name "$ROLE_NAME" --role-name "$ROLE_NAME" 2>/dev/null || true
aws iam delete-instance-profile --instance-profile-name "$ROLE_NAME" 2>/dev/null || true
aws iam detach-role-policy --role-name "$ROLE_NAME" --policy-arn "$POLICY_ARN" 2>/dev/null || true
aws iam delete-role --role-name "$ROLE_NAME" 2>/dev/null && ok "role deleted" || true
for v in $(aws iam list-policy-versions --policy-arn "$POLICY_ARN" --query 'Versions[?IsDefaultVersion==`false`].VersionId' --output text 2>/dev/null); do
  aws iam delete-policy-version --policy-arn "$POLICY_ARN" --version-id "$v"; done
aws iam delete-policy --policy-arn "$POLICY_ARN" 2>/dev/null && ok "policy deleted" || true
