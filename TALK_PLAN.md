# Talk plan: Faster, cheaper pipelines (5 minutes)

Topic: add caching, stop paying for a model call on every push, show before and after.

## Before you submit (Canvas, 24 hours before your session)

- [ ] Push this repo to YOUR GitHub account, public. Put the link on slide 2 (replace `[you]`).
- [ ] Run the before and after workflows. Put your REAL times on slide 2 (replace the two `[__ s]`).
- [ ] Hit a real error while setting up (see "What broke"). Screenshot it, paste on slide 3, write the one-line fix.
- [ ] Redraw slide 1's diagram by hand (paper or tablet), swap it in. The assignment asks for a picture you drew yourself.
- [ ] Submit: slides, demo link, error screenshot, two sources (below).

## Setup (about 15 minutes)

1. Create a new public GitHub repo, `ci-cache-demo`. Upload everything in this folder (keep the `.github/workflows` folder).
2. Optional: repo Settings > Secrets and variables > Actions > add `ANTHROPIC_API_KEY`. Without it the script runs in mock mode (still shows hit/miss). With it, the model call is real and the "cost" story is real.
3. Actions tab > "before-slow-and-costly" > Run workflow. Note the total time.
4. Push a change to `app/calc.py` on `main`. `after-fast-and-cheap` runs (first run is a cache miss, so slow). Run it again with no code change: faster, "CACHE HIT model_calls=0" in the log.
5. Push a README-only change. The after pipeline does not start at all (paths filter).
6. Note: pip cache is only saved after a successful run, so the second run is the one to time.

## Minute by minute (do not read the slides)

| Time | Slide | Say |
|---|---|---|
| 0:00-1:00 | 1 Idea | Every push redoes work that didn't change: reinstalling packages, asking a paid model about identical code. Caching = hash the input; same hash, reuse the result. Walk your hand-drawn picture. |
| 1:00-3:00 | 2 Demo | Show before run time. Push code change: miss, 1 model call. Re-run: hit, 0 calls, faster. Push README change: pipeline skipped. Point at the `key:` line. |
| 3:00-4:00 | 3 What broke | Your real error: what it said, why, the one-line fix. |
| 4:00-5:00 | 4 Question | Ask, take 1-2 answers, then answer. |

## Class question and answer

Q: "I add one space to calc.py. Cache hit or miss?"
A: Miss. The key is a hash of the file's bytes, so any change makes a new key and one new model call. Trade-off: a strict key is never stale but has a lower hit rate; you can format or normalise whitespace before hashing to get more hits.

## What broke: pick YOUR real one

Don't copy one of these, use whatever actually happened. Common ones with this setup:
- `cache: pip` fails when the runner can't find a requirements file (missing file, or not checked out first). Fix: add `actions/checkout` before `setup-python`, and commit `requirements.txt`.
- Cache never hits because the key changes every run (e.g. hashing a file that changes each run). Fix: hash only the stable inputs.
- Workflow doesn't trigger on a docs push (that's the paths filter working, not a bug) or doesn't trigger at all because of branch name: `on.push.branches` doesn't match your branch.
- Secret not available, `ANTHROPIC_API_KEY` empty: script falls back to mock mode. Fix: add the repo secret.

## Likely quick questions from the teacher

- Why hash the code instead of using the commit SHA? A commit SHA changes every push, so it never hits. A content hash only changes when the code does.
- When is a cached review wrong? If the prompt or model changes. Both are in the key: the prompt is hashed in `ai_review.py`; add the model name too if you switch models.
- Difference between this and Anthropic prompt caching? Prompt caching (API side) makes repeated prompt prefixes cheaper per call; this cache avoids the call entirely.
- Why `paths:` filter? A docs-only push can't break the code, so no need to spend minutes (or tokens) on it. Note: a skipped workflow leaves required checks "Pending" in GitHub, so it can block merges if a check is required.
- Cache limits: you can't change an existing cache, you make a new key; caches are scoped by branch.

## Sources (two needed, one must be official docs)

1. GitHub Docs, "Dependency caching reference": https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching
2. Anthropic Docs, "Prompt caching": https://platform.claude.com/docs/build-with-claude/prompt-caching

Optional third: GitHub Docs, "Workflow syntax" (paths filter): https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
