"""AI code review with a content-addressed cache.

Cache key = sha256(prompt + every source file). Same code in -> same key ->
the saved review is reused and NO model call is made (no cost).

Set ANTHROPIC_API_KEY for real calls. Without it, MOCK mode is used so the
demo still runs (and still shows the cache hit/miss behaviour).
"""
import hashlib
import json
import os
import pathlib
import sys

CACHE_DIR = pathlib.Path(os.environ.get("REVIEW_CACHE_DIR", ".review-cache"))
SOURCE_GLOB = "app/**/*.py"
MODEL = os.environ.get("REVIEW_MODEL", "claude-haiku-5-5")
PROMPT = "Review this Python code. List real bugs only, max 5 bullets."


def cache_key() -> str:
    h = hashlib.sha256(PROMPT.encode())
    for path in sorted(pathlib.Path(".").glob(SOURCE_GLOB)):
        h.update(path.name.encode())
        h.update(path.read_bytes())
    return h.hexdigest()


def read_sources() -> str:
    parts = []
    for path in sorted(pathlib.Path(".").glob(SOURCE_GLOB)):
        parts.append(f"# {path}\n{path.read_text()}")
    return "\n\n".join(parts)


def call_model(code: str) -> str:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return "[MOCK] No ANTHROPIC_API_KEY set. Pretend review: no bugs found."
    import anthropic  # imported lazily so mock mode needs no install

    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=MODEL,
        max_tokens=400,
        messages=[{"role": "user", "content": f"{PROMPT}\n\n{code}"}],
    )
    return msg.content[0].text


def main() -> int:
    CACHE_DIR.mkdir(exist_ok=True)
    key = cache_key()
    cached = CACHE_DIR / f"{key}.json"

    if cached.exists():
        review = json.loads(cached.read_text())["review"]
        print(f"CACHE HIT  key={key[:12]}  model_calls=0")
    else:
        review = call_model(read_sources())
        cached.write_text(json.dumps({"review": review}))
        print(f"CACHE MISS key={key[:12]}  model_calls=1")

    print("---")
    print(review)
    return 0


if __name__ == "__main__":
    sys.exit(main())
