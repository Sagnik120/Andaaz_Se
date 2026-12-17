# Git & commit guide

> The hackathon checks that repo history matches the event dates, so commit **often** during Dec 17-20.

## Format (Conventional Commits)
```
<type>(<scope>): <short imperative summary, ≤ 72 chars>

<optional body: what and why, wrapped at 72>
```
**Types:** `feat` new feature · `fix` bug fix · `docs` · `test` · `refactor` · `chore` (deps/config) · `style` (UI only) · `perf` · `ci`
**Scopes:** `backend`, `frontend`, `pipeline`, `transcribe`, `agent`, `frames`, `cues`, `aws`, `docs`

## Examples
```
feat(pipeline): add timestamped cue detection for Hinglish phrases
feat(frontend): show keyframe and 5s clip on each step card
fix(frames): clamp frame timestamps to video duration
test(backend): cover DynamoDB repository with moto
docs(aws): add S3 CORS setup steps
chore(backend): pin boto3 and add requirements-agent.txt
```

## Workflow
1. `git status` and `git diff` to review the change.
2. Run the tests (`pytest -q`, `npm test`) before committing.
3. Stage related files together (`git add backend/app/services/cues`). One logical change per commit.
4. Never commit `.env`, `.env.local`, `backend/data/`, `node_modules/` or AWS keys (they're in `.gitignore`).
5. Push at least at the end of each work session.

## Suggested first commits
```
chore: scaffold backend, frontend and docs structure
feat(backend): local pipeline with mock transcribe, ffmpeg frames, rule engine
feat(frontend): upload, progress tracker and recipe page
test: unit and integration tests for pipeline and API
docs: architecture, progress and AWS setup guide
```
