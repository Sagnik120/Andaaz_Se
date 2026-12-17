# AWS setup guide (step by step)

Do these in order. Each phase ends with a **✅ check**. Region throughout: **ap-south-1 (Mumbai)**.
Rough cost for the hackathon: close to ₹0 on Free Tier or credits. Transcribe and Bedrock are the only paid parts, at a few cents per demo run.

---
## Phase 0: Account safety (10 min)
1. Create or sign in to your AWS account. Turn on **MFA** for root (IAM → Security credentials).
2. **Billing → Budgets → Create budget → "Zero spend budget"** (or a monthly cost budget of $5) with your email. *Do this first.*
3. Check Billing → Credits to see your free credits.

## Phase 1: CLI and an IAM user (15 min)
1. Install the AWS CLI: `brew install awscli` (check with `aws --version`).
2. IAM → Users → **Create user** `andaaz-dev` → Attach policies directly → **Create policy** → JSON tab → paste
   [`iam-policy.json`](iam-policy.json) with `REPLACE_BUCKET` changed to your bucket name (Phase 2) → name it `AndaazSePolicy`.
3. User → Security credentials → **Create access key** (CLI) → then:
   ```bash
   aws configure          # key, secret, region ap-south-1, output json
   aws sts get-caller-identity
   ```
✅ The `get-caller-identity` command prints your account ID.

## Phase 2: S3 bucket (10 min)
```bash
export BUCKET=andaaz-se-<yourname>-2026      # must be globally unique, lowercase
aws s3api create-bucket --bucket $BUCKET --region ap-south-1 \
  --create-bucket-configuration LocationConstraint=ap-south-1
aws s3api put-bucket-cors --bucket $BUCKET --cors-configuration file://docs/aws/s3-cors.json
```
Keep "Block all public access" **ON**. The app uses presigned URLs, so the bucket never needs to be public.
Optional: add a lifecycle rule that deletes `videos/` after 7 days.

✅ `aws s3 ls s3://$BUCKET` runs without an error.

## Phase 3: DynamoDB table (5 min)
```bash
aws dynamodb create-table --table-name andaaz-se-jobs \
  --attribute-definitions AttributeName=job_id,AttributeType=S \
  --key-schema AttributeName=job_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST --region ap-south-1
```
✅ `aws dynamodb describe-table --table-name andaaz-se-jobs --query Table.TableStatus` prints `"ACTIVE"`.

## Phase 4: Run the local backend against real AWS (20 min)
Change the switches one at a time so you know which one breaks:
```bash
cd backend && cp .env.example .env
# edit .env:
STORAGE_BACKEND=s3
S3_BUCKET=<your bucket>
REPOSITORY=dynamodb
```
Restart uvicorn → click **Try sample** → the recipe appears, frames load from `...s3.ap-south-1.amazonaws.com` URLs,
and the item shows up in DynamoDB → Tables → andaaz-se-jobs → Explore items.

Then turn on real transcription:
```
TRANSCRIBER=aws
TRANSCRIBE_LANGUAGES=hi-IN,en-IN
```
Upload a **real** short (30-60 s) Hinglish cooking clip; the synthetic sample has no speech.
Watch Amazon Transcribe → Transcription jobs in the console. A job takes about 30-90 s.

✅ The recipe reflects what was actually said in your video.

> Note: Transcribe writes Hindi in **Devanagari**. The cue lexicon has Devanagari entries, but add more words
> to `backend/app/services/cues/lexicon.py` if your video uses words it misses.

## Phase 5: Strands Agent and Bedrock (15 min)
1. Bedrock console (ap-south-1) → **Model access** → request **Amazon Nova Lite** (and Nova Pro / Claude if you like).
   Check the exact model / inference-profile ID on the model page, e.g. `apac.amazon.nova-lite-v1:0`.
2. Install and switch:
   ```bash
   .venv/bin/pip install -r requirements-agent.txt
   # .env
   RECIPE_ENGINE=strands
   BEDROCK_MODEL_ID=<id from step 1>
   ```
3. Run one job. If Bedrock errors, the app falls back to the rule engine; check the uvicorn logs for the reason.

✅ `recipe.engine` is `"strands"` in the `GET /api/jobs/{id}` response.

## Phase 6: Deploy the backend (45-60 min). Pick ONE.
**Option A: EC2 (simplest to debug, free-tier t3.micro)**
1. EC2 → Launch instance: Amazon Linux 2023, t3.micro, new key pair, security group allowing inbound 22 (your IP) and 8000.
2. Create an IAM **role** for EC2 with `AndaazSePolicy` attached and select it on the instance, so no keys are needed on the server.
3. SSH in:
   ```bash
   sudo dnf install -y python3.12 git
   git clone <your repo> && cd <repo>/backend
   python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-agent.txt
   cp .env.example .env   # set the AWS switches, CORS_ORIGINS=https://<amplify-domain>, PUBLIC_BASE_URL=http://<ec2-ip>:8000
   nohup .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 &
   ```
4. Amplify serves the frontend over HTTPS, and browsers block calls from an HTTPS page to a plain-HTTP API (mixed content).
   Put the API behind HTTPS: either **CloudFront** in front of EC2, or use Option B, which gives you HTTPS automatically.

**Option B: App Runner (HTTPS automatically, container)**
1. Build and push `backend/Dockerfile` to ECR (`aws ecr create-repository --repository-name andaaz-se-api`, then docker build/tag/push).
2. App Runner → Create service → from ECR → port 8000 → set the env vars → instance role with `AndaazSePolicy`.
3. Use the `https://xxxx.ap-south-1.awsapprunner.com` URL as `NEXT_PUBLIC_API_URL`.

✅ `curl https://<api>/health` shows `storage: s3`, `transcriber: aws`.

## Phase 7: Frontend on Amplify (20 min)
1. Push the repo to GitHub (public, as the submission requires).
2. Amplify → **Create new app** → GitHub → pick the repo and branch → set **app root** = `frontend` (monorepo).
3. Environment variables: `NEXT_PUBLIC_API_URL=https://<your api>`.
4. Deploy. Add the Amplify domain to the backend `CORS_ORIGINS` and the S3 CORS `AllowedOrigins`.

✅ Open the Amplify URL → Try sample → you get a recipe, with the job visible in DynamoDB.

## Demo-video checklist (AWS must be *shown*)
- The S3 console with the `videos/` and `frames/` objects
- The Transcribe console with the completed job (open the transcript JSON to show the word timestamps)
- The DynamoDB item with status DONE
- The Strands agent logs (the `look_at_frame` tool calls) and the Bedrock model
- The Amplify URL in the browser

## Clean-up after judging
Empty and delete the bucket, delete the table, App Runner service, EC2 instance and Amplify app, and deactivate the access keys.
