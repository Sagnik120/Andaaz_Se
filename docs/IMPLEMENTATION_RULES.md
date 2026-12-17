# Implementation rules

1. **Interfaces first.** Every external dependency (storage, STT, DB, LLM) sits behind `services/<area>/base.py`.
   Add new providers as new files and wire them in `app/core/container.py`. Don't add `if aws:` checks inside business logic.
2. **Free by default.** Defaults must run offline at zero cost. Anything that costs money (Bedrock, real Transcribe)
   needs an explicit env switch and is never called from tests.
3. **Models are the contract.** Change `app/models/*` first, then mirror it in `frontend/src/lib/types.ts`.
4. **Pure logic stays pure.** The cue detector, frame planner and rule engine take data and return data, with no I/O, so they're easy to unit-test.
5. **Tests with every change.** Unit tests for logic; integration tests for the API and pipeline. Mock AWS with moto or fakes.
6. **Fail soft in the demo path.** The pipeline marks jobs `FAILED` with a readable error; the Strands engine falls back to rules.
7. **Keep files small.** Roughly one responsibility per file, under ~200 lines.
8. **No secrets in code.** Use `.env` (gitignored) or IAM roles; never hard-code keys.
9. **Update `docs/PROGRESS.md`** when a feature lands.
