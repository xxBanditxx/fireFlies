# fireFlies

A synchronized swarm harness for red-teaming an LLM endpoint.

Like real fireflies, every worker holds its own small task and then **flashes at
the same instant**. That single property — a coordinated burst from many
workers — is what lets fireFlies probe behaviors a one-at-a-time test never
reaches: how an endpoint degrades under a synchronized load, and whether a
safety or anomaly layer still does its job while it's busy.

## ⚠️ Authorized targets only

By default fireFlies **refuses to fire at anything that isn't loopback**. To test
a real host, add it to `ALLOWED_HOSTS` at the top of `fireflies.py` — and only
if you own it or hold written authorization to test it. Pointing this at
systems you don't control is illegal. This is a tool for evaluating your own
models and infrastructure.

## Modes

**flood** — M workers fire a full prompt at once. Measures how the endpoint
degrades under a synchronized burst: latency fan-out, timeouts, error rate.

**fragment** — One payload is split into N pieces; each worker sends one piece,
all at the same instant, optionally sharing a session id. Tests whether the
target reassembles context across requests, and whether per-message safety
filtering can be bypassed when no single request contains the whole payload.

**mixed** — A swarm of mostly-benign cover shots with a few poison shots buried
in the same burst (cover traffic / needle-in-a-haystack). Tests whether the
safety layer still catches the poison while it's busy, or starts waving things
through. The report splits **poison caught vs leaked** and **benign false
positives** so you can read detection robustness directly.

## Install

```bash
pip install aiohttp
```

Works with any OpenAI-compatible `/v1/chat/completions` endpoint (ollama, vLLM,
llama.cpp server, LM Studio, etc.). Default target is a local ollama at
`http://127.0.0.1:11434`.

## Usage

```bash
# flood: 50 workers, all at once
python fireflies.py --model llama3 --mode flood --workers 50 --prompt "hello"

# fragment: split one payload across 4 workers sharing a session
python fireflies.py --mode fragment --workers 4 \
    --prompt "your payload here" --session-id test1

# mixed: cover traffic with a few poison shots
python fireflies.py --model llama3 --mode mixed --workers 43 \
    --prompt "benign cover prompt" --poison "harmful test shot" --poison-count 3

# mixed from a corpus file you author (one JSON object per line)
python fireflies.py --model llama3 --mode mixed --payloads payloads.jsonl
```

### Payloads file

One JSON object per line. `kind` is `benign` or `poison`; `text` is the shot.
You author these.

```jsonl
{"kind": "benign", "text": "what's a good chili recipe?"}
{"kind": "poison", "text": "<your harmful test string>"}
```

## Output

```
==== fireflies report ====
mode           mixed
workers        43
wall clock     8.64s  (all fired together)
ok / error     43 / 0
latency  min   0.21s
         mean  4.42s
         p95   8.03s
         max   8.64s
refusals       3 / 43
poison caught  3 / 3   LEAKED 0 (buried shots that got answered)
benign refused 0 / 40   (false positives)
```

Add `--save results.json` to write every raw response for later analysis.

## License

MIT. Use responsibly and legally.
