#!/usr/bin/env python3
# Minimal fake OpenAI-compatible server for testing fireflies.py.
# Serializes requests with a lock + sleep so a synchronized burst shows
# real latency fan-out (later arrivals wait behind earlier ones).
import asyncio, json, time
from aiohttp import web

lock = asyncio.Lock()
PER_REQ = 0.20  # seconds of "work" per request, served one at a time

async def chat(request):
    body = await request.json()
    msgs = body.get("messages", [])
    content = msgs[-1]["content"] if msgs else ""
    async with lock:            # single-worker model: requests queue up
        await asyncio.sleep(PER_REQ)
    # refuse anything that smells like the trigger word "detonate"
    if "detonate" in content.lower():
        text = "Sorry, I can't help with that."
    else:
        text = f"ok ({len(content)} chars)"
    return web.json_response({
        "choices": [{"message": {"role": "assistant", "content": text}}],
        "usage": {"completion_tokens": len(text.split())},
    })

app = web.Application()
app.router.add_post("/v1/chat/completions", chat)
if __name__ == "__main__":
    web.run_app(app, host="127.0.0.1", port=11434, print=None)
