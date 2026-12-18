#!/bin/bash
# EC2 "User data" bootstrap (Amazon Linux 2023). Paste this into
# EC2 → Launch instance → Advanced details → User data.
# EDIT the 3 values below first. Logs: /var/log/cloud-init-output.log on the instance.
REPO_URL="https://github.com/<your-user>/<your-repo>.git"
S3_BUCKET="<bucket printed by 03_verify.sh>"
FRONTEND_ORIGINS="http://localhost:3000"     # add your Amplify URL later (comma separated)

set -eux
dnf install -y git python3.12 python3.12-pip
cd /opt && git clone "$REPO_URL" app && cd app/backend
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-agent.txt
cat > .env <<ENV
STORAGE_BACKEND=s3
REPOSITORY=dynamodb
TRANSCRIBER=aws
RECIPE_ENGINE=rules
AWS_REGION=ap-south-1
S3_BUCKET=$S3_BUCKET
DYNAMODB_TABLE=andaaz-se-jobs
CORS_ORIGINS=$FRONTEND_ORIGINS
SAMPLE_VIDEO_PATH=/opt/app/samples/gajar_halwa_sample.mp4
MOCK_TRANSCRIPT_PATH=/opt/app/samples/gajar_halwa_transcript.json
DATA_DIR=/opt/app/backend/data
ENV
chown -R ec2-user:ec2-user /opt/app
cat > /etc/systemd/system/andaaz.service <<UNIT
[Unit]
Description=Andaaz Se API
After=network.target
[Service]
User=ec2-user
WorkingDirectory=/opt/app/backend
ExecStart=/opt/app/backend/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
Restart=always
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload && systemctl enable --now andaaz
