# Testing

| Suite | Where | Runs | Cost |
|---|---|---|---|
| Backend unit | `backend/tests/unit` | parser, cue detector, frame planner, rule engine, storage/repo, AWS adapters (moto + fakes), Strands engine (fake agent) | free |
| Backend integration | `backend/tests/integration` | real ffmpeg on the sample video, full pipeline, HTTP API flow (create → PUT upload → start → poll → frames) | free |
| Frontend unit | `frontend/tests` | time format, tracker state logic | free |

```bash
cd backend && .venv/bin/python -m pytest -q            # everything
.venv/bin/python -m pytest -q -m "not integration"     # fast unit only
.venv/bin/python -m pytest -q tests/unit/test_cue_detector.py -k devanagari
cd frontend && npm test && npm run lint && npm run build
```

Rules: tests never touch real AWS or LLM APIs. Use `moto` for S3/DynamoDB and inject fakes (`client=`, `agent_factory=`).
