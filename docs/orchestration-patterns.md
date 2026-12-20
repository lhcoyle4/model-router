# Orchestration patterns harvested from sibling projects

Merged Dec 20, 2026 per Case's instruction to consolidate every parallel
orchestrator build into canonical Model Router.

## From solar-cycle (lhcoyle4/solar-cycle, PROMPT.md)

An autonomous multi-agent loop that built a game in waves. Patterns worth
adopting for routed agent work:

1. **Architecture first.** Before feature code, a written architecture doc:
   module boundaries, public APIs, events, budgets. Routed tasks reference it
   instead of re-deciding structure per agent.
2. **Verification loop before the work.** Build the check (screenshot tool,
   test harness, eval) before the thing it checks. No agent may claim
   anything it has not verified and looked at.
3. **Fan out in dependency-ordered waves.** One builder agent per module,
   each owning only its folder/worktree. Between waves, a single integrator
   agent (the only one allowed to touch shared core) applies builders'
   core-change requests and fixes the seams.
4. **Gauntlet review.** After each builder round, a separate critic agent
   that writes no code checks the work against the contract and scores it.
   Builder and critic are never the same agent.

Mapping to Model Router lanes: builders = coding lane, integrator = review
lane with merge rights, critic = review lane (different provider where
possible), wave planning = Wintermute front door.

## From the Dec 9, 2026 orchestration note

One board, one agent per task, one git worktree per agent. Claude Code as
builder, Gemini as reviewer (cross-provider review catches blind spots).

## From the Dec 20, 2026 live eval

- Per-lane `fallback_model`: primary 503/timeout -> retry once -> fallback.
- Degraded-model flag: cache a few minutes so an overloaded model does not
  add latency to every request during demand spikes.
- Startup health check per lane; models retire without notice
  (claude-sonnet-4-5 and gemini-2.5-pro both gone by Dec 2026).

## Known siblings not yet merged (unreachable as of Dec 20, 2026)

- **boxbox** — in Case's Downloads folder on Lemur; does much of the
  coding-agent orchestration pattern. Not in GitHub (searched all 53 repos,
  public + private, Dec 20, 2026) or Gmail.
- **Pit Crew Orchestrator** — named by Case Dec 20, 2026. Not found in
  GitHub code/repo search or Gmail; presumed Lemur-local or inside another
  AI app (Claude/ChatGPT/Gemini/OpenCode) whose history Wintermute cannot
  read. Awaiting Case's pointer or an exported copy.
