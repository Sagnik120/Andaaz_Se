#!/usr/bin/env bash
# Shared settings for all setup scripts. Override any value before running, e.g.
#   AWS_REGION=ap-south-1 ./01_setup_storage.sh
export AWS_REGION="${AWS_REGION:-ap-south-1}"
export AWS_DEFAULT_REGION="$AWS_REGION"
export PROJECT="andaaz-se"

ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text 2>/dev/null)" || {
  echo "❌ AWS CLI is not signed in. Run: aws login   (then re-run this script)"; exit 1; }
export ACCOUNT_ID

export BUCKET="${BUCKET:-${PROJECT}-${ACCOUNT_ID}-${AWS_REGION}}"   # globally unique by construction
export TABLE="${TABLE:-${PROJECT}-jobs}"
export POLICY_NAME="AndaazSeAppPolicy"
export ROLE_NAME="AndaazSeEc2Role"
export FRONTEND_ORIGINS="${FRONTEND_ORIGINS:-http://localhost:3000}"   # add Amplify URL later

say()  { printf "\n\033[1;33m▶ %s\033[0m\n" "$*"; }
ok()   { printf "  \033[1;32m✓\033[0m %s\n" "$*"; }
warn() { printf "  \033[1;31m!\033[0m %s\n" "$*"; }
