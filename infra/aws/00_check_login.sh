#!/usr/bin/env bash
# Step 0: confirm the CLI is signed in, and as WHICH identity (should be your admin IAM user, not root).
set -euo pipefail
cd "$(dirname "$0")"; source ./env.sh
say "Signed in as"
aws sts get-caller-identity --output table
ARN="$(aws sts get-caller-identity --query Arn --output text)"
[[ "$ARN" == *":root" ]] && warn "You are using the ROOT user. Prefer the admin IAM user (see guide Phase 1)." || ok "Not root, good"
ok "Region: $AWS_REGION   Bucket will be: $BUCKET   Table: $TABLE"
