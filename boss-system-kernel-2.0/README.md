# Boss System Kernel 2.0

This folder captures the stronger design direction for the Director system.

The core idea: do not build one giant AI app. Build a small local AI operating system where the Director is stable, tools are isolated, and the system can use its own offices to build the rest of itself.

## File Map

- `01-operating-model.md`  
  Roles, responsibilities, and what each part of the Boss System is allowed to do.

- `02-kernel-architecture.md`  
  The stable Director kernel design, orchestration loop, state model, and failure handling.

- `03-capability-contracts.md`  
  Standard contracts for BuilderBrain, offices, LangFlow, CrewAI, shell tools, and future plugins.

- `04-runtime-environments.md`  
  Safe environment strategy so LangFlow, CrewAI, Torch, and office tools do not break the Director.

- `05-mission-system.md`  
  How architecture, missions, reports, logs, and BuilderBrain memory work together.

- `06-build-20-percent-self-build-80-percent.md`  
  The bootstrap strategy: manually build the minimum kernel, then make the system use itself to build the rest.

- `07-roadmap.md`  
  Practical staged implementation plan from current state to production-grade local Boss System.

## Prime Directive

The Director kernel must remain small, boring, and hard to break.

Everything heavy must be a replaceable capability:

- LangFlow is a service.
- CrewAI is a service.
- BuilderBrain is a service.
- Codex, agy, and OpenCode are office executors.
- Torch/CUDA is a specialized runtime, not a Director dependency.

If any capability fails, the Director should degrade gracefully and route around it.

