# ci-cache-demo

Before/after demo: faster and cheaper CI by caching, and by not paying for a
model call on every push.

| | before.yml | after.yml |
|---|---|---|
| Install deps | from scratch every run | pip cache (`cache: pip`) |
| Docs-only push | runs the whole pipeline | skipped by `paths:` filter |
| AI review | model call every push | cached by hash of the code |

## Run it locally (no API key needed, uses mock mode)

```bash
python scripts/ai_review.py   # CACHE MISS  model_calls=1
python scripts/ai_review.py   # CACHE HIT   model_calls=0
```

Edit `app/calc.py` and run again: new hash, MISS. Revert it: HIT again.

## Run it on GitHub

1. Push this repo to your own GitHub account.
2. Add a repo secret `ANTHROPIC_API_KEY` (optional; without it the script uses mock mode).
3. Run **before-slow-and-costly** (Actions tab, Run workflow) and note the time.
4. Push a change to `app/` on `main`, then push again with only a README change.
5. Compare run times and the "CACHE HIT / MISS" log lines.

## Sources

- GitHub Docs, Dependency caching reference: https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching
- GitHub Docs, Workflow syntax (paths filter): https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Anthropic Docs, Prompt caching: https://platform.claude.com/docs/build-with-claude/prompt-caching
