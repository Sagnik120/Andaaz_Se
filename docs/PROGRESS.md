# Progress tracker

_Last updated: 2026-12-18 (Day 2)_

## ✅ Done: basic local pipeline
- [x] Repo structure and docs
- [x] Backend models (Job, Transcript, Cue, Recipe)
- [x] Storage: local and S3 (presigned PUT/GET)
- [x] Repository: local JSON and DynamoDB
- [x] Transcription: Transcribe JSON parser, mock transcriber, AWS Transcribe (multi-language hi-IN/en-IN)
- [x] Cue detector with a Hinglish, Devanagari and English lexicon
- [x] Frame planner and FFmpeg extractor (bundled ffmpeg)
- [x] Recipe engines: rule-based, and Strands + Bedrock with a fallback to rules
- [x] FastAPI routes: create/upload/start/poll/sample, local file serving with Range support
- [x] Sample assets generator (synthetic video and Transcribe-format transcript)
- [x] Frontend: upload, sample button, 4-step tracker, recipe page, clip player, share link
- [x] Tests: 38 backend (unit + integration, AWS mocked with moto), 5 frontend (vitest)

## ⏳ Next: AWS (see docs/aws/AWS_SETUP_GUIDE.md)
- [x] AWS account and zero-spend budget
- [x] AWS CLI installed (v2.44)
- [x] Setup scripts written (`infra/aws/00-04, 99`)
- [x] Admin IAM user and `aws login` (Phase 1)
- [x] S3 bucket, DynamoDB table, IAM role created; verified (all checks pass except Transcribe)
- [x] Fixed: `botocore[crt]` added (needed for `aws login` credentials)
- [x] Added `TRANSCRIBER=whisper`: free local speech-to-text, because the account is on the Free plan (no card for the Paid plan)
- [ ] Phase 5a: run the sample with S3 + DynamoDB
- [ ] Find or record a real Hinglish test video (.mp4, 1-3 min)
- [ ] Run the backend locally against real S3, Transcribe and DynamoDB
- [ ] Bedrock model access, then try `RECIPE_ENGINE=strands`
- [ ] Deploy the backend (EC2 + CloudFront) and the frontend (Amplify)

## 💡 Later improvements
- [ ] Record a real dadi video for the sample (the current one is synthetic colour blocks)
- [ ] Use Bedrock vision to estimate quantities from frames (e.g. "ghee covers the base of the pan → ~2 tbsp")
- [ ] Hindi/English UI toggle; read steps aloud (Amazon Polly)
- [ ] Hand-held "cook mode" (big text, next/prev, timers)
- [ ] Replace in-process background tasks with SQS + worker if needed
- [ ] Demo video (under 3 min) and writeup

## Known limitations
- The mock transcriber returns the same sample transcript for every video. Use `TRANSCRIBER=aws` for real audio.
- The rule engine's instructions are template-based (simple English). Strands gives better text.
- Background tasks run inside the API process, so a restart loses in-flight jobs.
