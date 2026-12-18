# AWS setup guide (for first-time users)

> Checked against how AWS works in **December 2026**. The console moves buttons around sometimes. If a label
> doesn't match exactly, use the **search bar at the top of the console** (or press `Alt+S` / `Option+S`)
> and type the service name.

**How this works:** most of the setup is done by **scripts** in [`infra/aws/`](../../infra/aws). You run a script,
then **open the console to see** that the resources showed up, much like running a setup script in GCP.
Only a few things *must* be clicked in the console (account plan, first IAM user, EC2, CloudFront, Amplify).

**Region:** always **Asia Pacific (Mumbai) `ap-south-1`**. In the console, the region dropdown is in the **top-right**,
next to your account name. Check it every time you open a service; resources in the wrong region look "missing".

| Phase | What | How | Time |
|---|---|---|---|
| 0 | Account plan and budget | Console | 10 min |
| 1 | Admin IAM user and `aws login` | Console + CLI | 15 min |
| 2 | S3 bucket and DynamoDB table | **Script** | 5 min |
| 3 | IAM policy and EC2 role for the app | **Script** | 5 min |
| 4 | Verify everything | **Script** | 2 min |
| 5 | Run the local backend against real AWS | `.env` change | 30-60 min |
| 6 | Strands + Bedrock | `.env` change | 30-60 min |
| 7 | Deploy the backend (EC2 + CloudFront) | Console | 60-90 min |
| 8 | Deploy the frontend (Amplify) | Console | 20-30 min |

---

## Phase 0: Account plan and budget ✅ (budget done)

### 0.1 Check which plan you are on (important)
Accounts created after **15 July 2025** start on either the **Free plan** or the **Paid plan**.
- The **Free plan** only allows a set list of services. **Amazon Transcribe is NOT on it.** It's listed under the Paid plan.
  S3, DynamoDB, Bedrock, EC2, CloudFront, Amplify and ECR *are* on the Free plan.
- The **Paid plan** still uses your **free credits first** (up to $200), so upgrading doesn't mean you'll be charged
  straight away. Your zero-spend budget keeps emailing you if anything is billed.

**How to check and upgrade:**
1. Console **Home** (click the AWS logo, top-left). Look for the **"Cost and usage"** widget, or open
   **Billing and Cost Management** (search "Billing").
2. If it says **Free plan**, there's an **"Upgrade plan"** button (also under Billing → **Free Tier** / **Account plan**).
3. Upgrading is **optional**: Phases 1-4 and 6-8 work on the Free plan, and Phase 5b uses free local Whisper instead of Transcribe. Upgrade only if you want Amazon Transcribe (the Paid plan needs a card).
4. Billing → **Credits** shows how much credit you have left.

> Rough cost of this project during the hackathon: Transcribe is about $0.024 per audio minute, so 30 test minutes ≈ $0.72.
> Nova Lite on Bedrock costs a fraction of a cent per recipe. S3 and DynamoDB cost about $0 at this size. EC2 t3.micro and CloudFront are covered by free tier or credits.
> All of it should come out of your credits.

### 0.2 Budget ✅
You already created a zero-spend budget. Optionally add a second one: **Billing → Budgets → Create budget →
Use a template → Monthly cost budget → $10**. That way you only get alerted when spend is unusual, not on every cent.

### 0.3 Protect the root user (2 min, strongly recommended)
Top-right **account name → Security credentials → Multi-factor authentication (MFA) → Assign MFA device →
Authenticator app** (scan with Google Authenticator / Authy).

---

## Phase 1: Admin IAM user and CLI sign-in (no access keys needed)

AWS advises against using the **root** user (your email login) for daily work. Create one admin user for yourself.

### 1.1 Create your admin user (console)
1. Search **IAM** → open it → left menu **Users** → **Create user**.
2. **User name:** `shrusti-admin` (any name).
   Tick **"Provide user access to the AWS Management Console"**.
   If you're asked *"Are you providing console access to a person?"*, choose **"I want to create an IAM user"**.
   (Identity Center is the enterprise option and more setup than you need for a hackathon.)
3. **Console password:** Custom password. *Untick* "Users must create a new password at next sign-in" (optional). → **Next**.
4. **Permissions options:** **Attach policies directly** → search `AdministratorAccess` → tick it → **Next** → **Create user**.
5. On the success page, **copy the "Console sign-in URL"** (looks like `https://123456789012.signin.aws.amazon.com/console`)
   and bookmark it. Use it and this user from now on, not the root email.
6. Optional: sign in as the new user and add MFA for it too (same steps as 0.3).

### 1.2 Sign the CLI in with `aws login`
Since Nov 2025, the CLI (v2.32+; you have 2.44) can sign in with your **console login** through the browser.
It uses short-lived credentials and no access keys, so there's nothing to leak.
```bash
aws login
```
- It asks for a **default region**: type `ap-south-1`.
- A browser tab opens: sign in as **`shrusti-admin`** (use the sign-in URL from 1.1, not root) → click **Allow**.
- Credentials refresh by themselves. If a command later says it's expired, run `aws login` again.
- The Python backend (boto3 1.45 in our venv) picks these credentials up automatically when you run it locally.

> **Fallback**, if `aws login` misbehaves: IAM → Users → your user → **Security credentials** tab →
> **Create access key** → "Command Line Interface (CLI)" → tick the confirmation → copy both keys → run `aws configure`
> (region `ap-south-1`, output `json`). Never commit these keys.

### 1.3 Check it ✅
```bash
cd infra/aws
./00_check_login.sh
```
It should print your account ID and an ARN ending in `user/shrusti-admin` (not `:root`), plus the bucket and table names it will use.

---

## Phase 2: S3 bucket and DynamoDB table (script)
```bash
./01_setup_storage.sh
```
What it does:
- Creates a **private** bucket named `andaaz-se-<account-id>-ap-south-1`. The account ID in the name makes it globally unique.
- Blocks all public access. The app uses short-lived **presigned URLs** for upload and view.
- Sets **CORS** so the browser at `localhost:3000` and `*.amplifyapp.com` can upload straight to S3.
- Adds a **lifecycle rule** that auto-deletes objects after 14 days.
- Creates the DynamoDB table `andaaz-se-jobs` (partition key `job_id`, on-demand billing).

**Check in the console:**
- Search **S3** → **General purpose buckets** → your bucket → **Permissions** tab: "Block all public access: **On**",
  and scroll down to **Cross-origin resource sharing (CORS)** to see the rule. The **Management** tab shows the lifecycle rule.
- Search **DynamoDB** → left menu **Tables** → `andaaz-se-jobs` → Status **Active**. Partition key `job_id (String)`.

> To allow another frontend URL later (for example your Amplify URL), run:
> `FRONTEND_ORIGINS="http://localhost:3000,https://main.xxxx.amplifyapp.com" ./01_setup_storage.sh`

---

## Phase 3: App permissions (script)
```bash
./02_setup_iam.sh
```
What it does:
- Creates the policy **`AndaazSeAppPolicy`** with only what the backend needs: S3 on *your bucket*, Transcribe start/get,
  DynamoDB get/put on *your table*, and Bedrock invoke.
- Creates the role **`AndaazSeEc2Role`** (plus an instance profile) carrying that policy. In Phase 7 you attach it
  to the EC2 server so the server needs **no keys at all**.

**Check in the console:** IAM → **Policies** → filter "Customer managed" → `AndaazSeAppPolicy` → **Permissions** tab shows 4 services.
IAM → **Roles** → `AndaazSeEc2Role` → **Permissions** shows the policy, and **Trust relationships** shows `ec2.amazonaws.com`.

---

## Phase 4: Verify everything (script)
```bash
./03_verify.sh
```
It writes and reads a test object and a test DynamoDB item, checks that Transcribe, Bedrock and the role are reachable, cleans up,
and prints the exact **`.env` lines** for the backend. Copy those lines.

The "Transcribe reachable" check fails while you're on the Free plan. That's expected until you upgrade (Phase 0.1).

---

## Phase 5: Run the local backend against real AWS

Change **one setting at a time**, so that when something breaks you know which part caused it.

### 5a: S3 + DynamoDB (mock transcript, no Transcribe cost)
In `backend/.env`:
```
STORAGE_BACKEND=s3
REPOSITORY=dynamodb
S3_BUCKET=<from 03_verify.sh>
DYNAMODB_TABLE=andaaz-se-jobs
AWS_REGION=ap-south-1
TRANSCRIBER=mock
```
Restart the backend (`uvicorn ... --reload` restarts by itself when code changes, but **not** when `.env` changes, so stop it with Ctrl+C and start it again).
Then open http://localhost:8000/health: it should show `"storage":"s3","repository":"dynamodb"`. In the frontend, click **Try sample**.

✅ **Check in the console:**
- **S3** → bucket → **Objects**: folders `videos/<job_id>/` and `frames/<job_id>/` with `.jpg` files.
- **DynamoDB** → Tables → `andaaz-se-jobs` → **Explore table items** (button at top-right): one item with `status = DONE`.
- In the browser, frame image URLs now point to `...s3.ap-south-1.amazonaws.com/...?X-Amz-Signature=...`.

### 5b (Free plan, recommended for students): free local Whisper speech-to-text
If you can't upgrade (the Paid plan needs a card), use **open-source Whisper** on your laptop instead of Transcribe.
It's free, gives word timestamps, and handles Hindi/Hinglish. Everything else stays on AWS
(S3, DynamoDB, Bedrock + Strands, Amplify), so the project still clearly "runs on AWS".
```bash
cd backend && .venv/bin/pip install -r requirements-whisper.txt
```
`.env`:
```
TRANSCRIBER=whisper
WHISPER_MODEL=small        # tiny/base = faster, medium = better Hindi but slower
WHISPER_LANGUAGE=hi
```
The first run downloads the model (~500 MB for `small`, one time, free). After that, a 2-minute video takes about 1-2 minutes on a laptop CPU.
Whisper writes Hindi in Devanagari, like Transcribe. Add any missed words to `lexicon.py`.

### 5b-alt: Real Amazon Transcribe (needs the Paid plan)
```
TRANSCRIBER=aws
TRANSCRIBE_LANGUAGES=hi-IN,en-IN
```
Restart, then **upload a real video**. The sample has only a beep and no speech, so it would give an empty recipe.

**Test video tips:**
- 1-3 minutes of Hinglish cooking commentary. Your own recording of family cooking is best: no copyright issues, and it's the real story for your demo.
- If you use someone else's video, you need permission or a licence that allows it, plus a credit. The hackathon rules say this.
- Use **`.mp4`** (Transcribe accepts mp4/webm/mp3/wav/flac/ogg/m4a/amr but **not iPhone `.mov`**; convert first:
  `ffmpeg -i in.mov -c:v libx264 -c:a aac out.mp4`).
- Keep it under ~100 MB for quick uploads.

✅ **Check in the console:** search **Amazon Transcribe** → left menu **Transcription jobs** (region Mumbai!) →
`andaaz-<job_id>` goes *In progress* → *Complete* (about 1× to 0.5× the video length). Click it to see the
detected languages. In S3, `transcripts/<job_id>.json` is the raw output with word timestamps.

> Transcribe writes Hindi in **Devanagari** (घी, थोड़ा) and English words in Latin script. If the recipe misses an
> ingredient or cue, open the transcript JSON, find the word as Transcribe wrote it, and add it to
> `backend/app/services/cues/lexicon.py`. That's the main tuning step for Saturday.

---

## Phase 6: Strands Agent + Bedrock

As of late 2025, Bedrock **no longer has a "Model access" page to request access**. Serverless models are
**enabled automatically** the first time you call them. Exceptions: **Anthropic (Claude)** models need a one-time
use-case form, and some third-party models need AWS Marketplace permissions. **Amazon Nova** models have neither, so use Nova Lite.

1. Find the model ID: search **Bedrock** → left menu **Model catalog** → filter Provider **Amazon** → **Nova Lite**.
   In ap-south-1 you call it through a **cross-region inference profile**: left menu **Cross-region inference**
   (or **Inference profiles**) → copy the ID like `apac.amazon.nova-lite-v1:0`.
   CLI alternative: `aws bedrock list-inference-profiles --query "inferenceProfileSummaries[?contains(inferenceProfileId,'nova-lite')].inferenceProfileId"`
2. Optional sanity check: Bedrock → **Playgrounds → Chat / Text** → pick Nova Lite → say hi.
3. In the backend:
   ```bash
   cd backend && .venv/bin/pip install -r requirements-agent.txt
   ```
   `.env`:
   ```
   RECIPE_ENGINE=strands
   BEDROCK_MODEL_ID=apac.amazon.nova-lite-v1:0
   ```
4. Restart and run one job. ✅ `GET /api/jobs/<id>` shows `"engine": "strands"`. If it shows `"rules"`, the agent
   failed and the app fell back to the rule engine: the uvicorn terminal logs the reason (often a wrong model ID or region).

---

## Phase 7: Deploy the backend (EC2 + CloudFront)

Why this setup: App Runner isn't offered to new sign-ups, and FFmpeg plus long Transcribe polling don't suit Lambda.
One small EC2 server is the simplest option. **CloudFront** in front of it gives you a free **HTTPS** URL. You need HTTPS
because the Amplify site is HTTPS, and browsers block calls from an HTTPS page to a plain-HTTP API.

**Before you start:** push the repo to GitHub as a **public** repository (the submission requires it anyway). The server clones it.

### 7.1 Launch the server
1. Search **EC2** → check region **Mumbai** → **Launch instance**.
2. **Name:** `andaaz-se-api`.
3. **Application and OS Images:** **Amazon Linux** → *Amazon Linux 2023 AMI* (marked "Free tier eligible").
4. **Instance type:** `t3.micro` (Free tier eligible). Use `t3.small` if installs are too slow; it costs credits.
5. **Key pair:** **Create new key pair** → name `andaaz-key`, RSA, `.pem` → it downloads. Move it to `~/.ssh/` and run `chmod 400 ~/.ssh/andaaz-key.pem`.
6. **Network settings → Edit:**
   - Auto-assign public IP: **Enable**
   - Security group: **Create security group**, name `andaaz-api-sg`
   - Rule 1: SSH, port 22, Source type **My IP**
   - **Add security group rule** → Type **Custom TCP**, Port **8000**, Source **Anywhere (0.0.0.0/0)**.
     (Tighter option: Source = prefix list `com.amazonaws.global.cloudfront.origin-facing`.)
7. **Configure storage:** 8 GiB is fine (raise to 16 if pip runs out of space).
8. **Advanced details** (expand):
   - **IAM instance profile:** `AndaazSeEc2Role` (from Phase 3).
   - **User data:** paste the contents of [`infra/aws/04_ec2_user_data.sh`](../../infra/aws/04_ec2_user_data.sh)
     **after editing** `REPO_URL` and `S3_BUCKET` at the top. It installs Python, clones the repo, writes `.env`
     and starts the API as a service on port 8000.
9. **Launch instance**, then **View all instances**. Wait for *Running* with **2/2 checks passed** (~3 min) and about 3 more minutes for the setup script.

✅ Copy the **Public IPv4 DNS** (like `ec2-13-xx.ap-south-1.compute.amazonaws.com`) and open
`http://<that-dns>:8000/health` in the browser. It should show `storage: s3`.

**If it doesn't load:** select the instance → **Connect** → **EC2 Instance Connect** → **Connect** (opens a browser terminal), then run
`sudo tail -50 /var/log/cloud-init-output.log` and `sudo journalctl -u andaaz -n 50`.
To update the code later from that terminal: `cd /opt/app && sudo -u ec2-user git pull && sudo systemctl restart andaaz`.

### 7.2 HTTPS with CloudFront
1. Search **CloudFront** → **Create distribution**. If the new wizard asks for a **plan**, choose **Free** / pay-as-you-go.
2. **Origin type / Origin domain:** choose **Other** or **custom origin** and paste the EC2 **Public IPv4 DNS** (not the IP).
3. **Protocol:** **HTTP only**, **HTTP port: 8000**.
4. **Default cache behavior:**
   - Viewer protocol policy: **Redirect HTTP to HTTPS**
   - Allowed HTTP methods: **GET, HEAD, OPTIONS, PUT, POST, PATCH, DELETE**
   - Cache policy: **CachingDisabled** (the API must never be cached)
   - Origin request policy: **AllViewerExceptHostHeader**
5. **Web Application Firewall (WAF):** **Do not enable** (it costs money).
6. **Create distribution** → wait until *Last modified* stops showing "Deploying" (5-10 min).

✅ `https://dxxxxxxxx.cloudfront.net/health` works. **This is your API URL.**

> The EC2 public DNS changes if you **stop** and start the instance. If that happens, update the CloudFront origin (or
> allocate an **Elastic IP**: EC2 → Elastic IPs → Allocate → Associate. It's free while attached to a running instance).

---

## Phase 8: Deploy the frontend (Amplify Hosting)
1. Search **AWS Amplify** → **Create new app** (or **Deploy an app**) → **GitHub** → **Next** → authorize GitHub
   → choose the repo and the `main` branch.
2. Tick **"My app is a monorepo"** → **Monorepo root directory:** `frontend`.
3. Amplify detects **Next.js** and fills in the build settings. Leave them.
4. **Advanced settings → Environment variables:** add `NEXT_PUBLIC_API_URL` = `https://dxxxxxxxx.cloudfront.net` (no trailing slash).
5. **Save and deploy** (~5 min). Open the `https://main.xxxx.amplifyapp.com` URL.
6. Allow that URL in the backend and S3:
   - On the EC2 (Instance Connect): `sudo nano /opt/app/backend/.env` → `CORS_ORIGINS=https://main.xxxx.amplifyapp.com,http://localhost:3000`
     → `sudo systemctl restart andaaz`.
   - Locally: `FRONTEND_ORIGINS="http://localhost:3000,https://main.xxxx.amplifyapp.com" ./infra/aws/01_setup_storage.sh`

✅ On the Amplify URL, upload a video → recipe. Every `git push` to `main` redeploys the frontend.

---

## Troubleshooting
| Symptom | Likely cause / fix |
|---|---|
| `Unable to locate credentials` / `ExpiredToken` | Run `aws login` again |
| Backend error `MissingDependencyException ... botocore[crt]` | Run `.venv/bin/pip install -r requirements.txt` (adds `botocore[crt]`, needed for `aws login` credentials), then restart the backend |
| `AccessDenied` running the scripts | You're signed in as a user without AdministratorAccess. Check with `./00_check_login.sh` |
| Transcribe `SubscriptionRequiredException` / access denied, or verify fails on Transcribe | Account still on the **Free plan**: upgrade (Phase 0.1) |
| Transcribe job FAILED "unsupported media format" | Convert `.mov` to `.mp4` |
| Browser upload fails (CORS) | Frontend origin missing from the S3 CORS rule → re-run `01_setup_storage.sh` with `FRONTEND_ORIGINS` |
| API call blocked: "Mixed content" | The frontend is HTTPS and the API is HTTP → use the CloudFront URL |
| Recipe engine shows `rules` even with strands | Check the uvicorn logs: wrong `BEDROCK_MODEL_ID` or region |
| Resources "disappeared" | You're looking at the wrong region in the console (top-right dropdown) |

## What to show in the demo video
S3 objects (`videos/`, `frames/`, `transcripts/`) · Transcribe job page and the word-timestamp JSON · DynamoDB item `DONE` ·
Strands logs with the `look_at_frame` tool calls · the Amplify URL running the app.

## Clean-up after judging
`./infra/aws/99_teardown.sh` (bucket, table, role, policy) · then in the console: **EC2** → instance → *Terminate* ·
**CloudFront** → *Disable* then *Delete* · **Amplify** → app → *Delete app* · Elastic IP → *Release* (if you made one).
