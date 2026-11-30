# Engineering notes

Short technical notes on design decisions in the public workbench. These are project summaries, not independent benchmark reports.

## 01 — Keep the recording pipeline native

[ScreenRecorder](https://github.com/priyanshuchawda/screen-recorder) uses platform-native capture and encoding APIs rather than a general-purpose streaming stack. On Windows, that means Windows Graphics Capture, D3D11, Media Foundation and WASAPI. On Fedora, the separate edition uses PipeWire and GStreamer.

The engineering question is not simply whether recording works, but whether capture, encoding, audio and writing remain reliable under limited compute, memory and battery budgets. Any performance comparison needs matched settings, hardware and workloads; hardware acceleration alone is not proof of lower power usage.

## 02 — Give agents explicit boundaries

[CodeAudit MCP](https://github.com/priyanshuchawda/codeaudit) exposes read-only repository inspection and workflow routing instead of unrestricted shell execution. [Google Health MCP](https://github.com/priyanshuchawda/google-health-mcp) models documented operations and schemas rather than assuming all record types can be changed.

These are two examples of an agent-tool design principle: make the allowed operation explicit, constrain the tool's authority and separate observation from mutation.

## 03 — Evaluate the patch, not the demonstration

The [long-context coding benchmark](https://github.com/priyanshuchawda/long-context-coding-benchmark) starts with three upstream Next.js fixes and separates the solver worktree from the evaluation worktree. Hidden tests are applied only in the fresh evaluation environment; the submitted artifact is the solver's final diff.

This is a small pilot, not a general model leaderboard. The useful invariant is that the evaluator and the solver do not share a mutable test environment.

## 04 — Treat citations as a system boundary

[ProofPilot AI](https://github.com/priyanshuchawda/proofpilot-ai) makes retrieval, citation validation, routing and evaluation visible. Its documentation describes hybrid retrieval, workspace-scoped caching, source metadata and refusal when evidence is absent.

A polished response is not proof of grounding. Retrieval quality, citation validity and answer usefulness need distinct checks.
