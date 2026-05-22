# Runtime Environments

## Core Rule

Do not mix heavy services into the Director kernel environment.

The Director must remain easy to start, easy to debug, and hard to break.

## Recommended Environments

```text
~/Desktop/director/.venv
  Director kernel only

~/Desktop/director/.venv-langflow
  LangFlow service only

~/Desktop/director/.venv-crewai
  CrewAI service only

~/Desktop/director/.venv-gpu
  Torch/CUDA experiments only

~/langgraph-env
  Existing LangGraph experiments; do not overload it
```

## Director Kernel Env

Allowed dependencies:

- `langgraph`
- `langchain-google-genai`
- `langchain-groq`
- `langchain-openai`
- `requests`
- `secretstorage`
- small utility packages

Disallowed dependencies:

- `torch`
- CUDA runtimes
- full LangFlow stack
- full CrewAI stack
- browser automation stacks unless strictly needed

## LangFlow Env

LangFlow may be large. It should not share the Director env.

Preferred options:

1. Dedicated venv.
2. Docker container.
3. External service.

If LangFlow pulls Torch/CUDA, stop and decide whether that is acceptable.

## CrewAI Env

CrewAI should be isolated because it may require different LangChain/OpenAI versions.

CrewAI should only become mandatory if:

- There is a concrete workflow requiring multi-agent role orchestration.
- The Director can call it through a stable adapter.
- Its dependency set does not break the kernel.

## Disk Safety

Before heavy installs:

- Check free disk.
- Keep at least 10 GB free.
- Prefer dry-run dependency resolution first.
- Use no-cache when installing large packages.
- Do not install Torch/CUDA unless the task explicitly requires GPU execution.

## Dependency Policy

Safe install sequence:

1. Dry-run resolve.
2. Estimate download/install size.
3. Create isolated env.
4. Install.
5. Run dependency check.
6. Run import check.
7. Run health check.
8. Document exact commands.

Never install uncertain heavy dependencies into a working shared env.

