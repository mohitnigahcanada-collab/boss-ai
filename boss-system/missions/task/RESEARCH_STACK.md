# Research Stack

## BuilderBrain First

Every serious task starts with BuilderBrain:

1. Check `http://127.0.0.1:8765/status`.
2. Request a context pack if the endpoint is available.
3. Include useful context in `research.md`.
4. If BuilderBrain is down or endpoints fail, record the failure and continue.

Use BuilderBrain for:

- local memory
- project lessons
- repo context
- previous failures
- current system state

## Brave API

Use Brave for:

- current docs
- recent tool behavior
- API changes
- external research
- library status
- security warnings

Endpoint:

```text
https://api.search.brave.com/res/v1/web/search
```

Header:

```text
X-Subscription-Token: <from GNOME Keyring>
```

Do not write the key into mission files.

## GNOME Seahorse Models

Use keys through existing helpers:

- Gemini
- Groq
- NVIDIA
- Brave

Provider roles:

- Gemini: broad reasoning and synthesis.
- Groq: fast critique and summary.
- NVIDIA: alternate technical review.
- Brave: source discovery and recency.

## Research Output

Write compact research into `research.md`:

- task context
- relevant local facts
- sources used
- model opinions
- risks
- final recommendation

Do not paste huge raw dumps.

