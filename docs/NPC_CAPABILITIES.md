# Extensible NPC capabilities — implementation plan

Status: **phase 1 implemented 2026-11-17 (spec A7, A8): requests understood by meaning.** `data/capabilities.json` is the
registry (menu text, target type, handler, the data words that name it, enabled). The judge reads `request` and `target` from
the menu along with the rest of the line (`prompts/appraisal.json`); `VillageCapabilities::Resolve` (mirror
`tools/village_capabilities.py`) resolves it against real places and items (typos too) and hands it to the handler: the life
rules (`RequestKnown`) or the trade and job rules (`HandleAction`), which decide willingness and outcome. Where the words
already say it they decide (the life requests, then the trade rules on the line or its typo-corrected form, unchanged);
the judge covers what they miss. Measured: `tools/eval_requests.py` 40/40 requests
(phrase lists alone 50%; before typo correction 10%), 0/24 false requests; judge fields unchanged within noise.
**Phase 2 implemented 2026-11-17 (spec V12, A6):** the reply prompt's abilities line (each capability's `can`); a promise guard
(`VillageCapabilities::PromiseMismatches` = `village_prompts.promise_mismatches`: each capability's `promise_verbs` are backed only
while it is committed; `prompts/guard.json` unbackable_verbs never are); a handler registry (`RegisterHandler`, `Dispatch`: the life
rules register "life", the gossip system "gossip"); and pass_message, added by its definition and handler alone: the villager
decides by its share rule with the player's asking counted, keeps the promise in its memory, and passes the player's words on at
its next meeting with that villager.
Design intent is recorded in the design direction (2026-11-16, extensible NPC agency).
The interface below is the plan for A5/A6/V12, revised as it is implemented and tested.

## Intention

Villagers should gain freedom as the world gains features. Their dialogue should express what they can actually attempt
and what they choose to do. General mechanics enforce limits; personality, mood, needs and relationships influence choices.
Adding a feature still requires implementing its world behaviour and tests. It should not require rewriting the generic
conversation pipeline, scripting responses, or teaching a new blacklist which promises to forbid.

## Shared contract

Each capability registers a stable ID, description, typed arguments, valid target lookup, preconditions and an executable
handler. State-dependent availability comes from that handler's checks, not a second hand-maintained prompt list. Values
such as destinations, prices, inventory and quest rewards come from their authoritative subsystems.

1. Build the NPC's available capability descriptions and targets from the registry and current world state.
2. Interpret a request or propose an intention using those descriptions and typed targets. The model may propose an
   action; its text or proposal alone never authorises or performs a state change. Preserve existing deterministic
   mechanics where appropriate rather than moving every decision into an LLM call.
3. Validate the proposal, including actor permissions and real targets. Evaluate willingness separately using personality,
   mood, needs and relationships. Possible does not mean willing; willing does not mean successful.
4. When accepted, create a real commitment backed by the handler before dialogue claims agreement. The handler carries
   it out through the relevant game system. Long activities need progress, cancellation and failure states; agreeing to
   lead the player is not the same as arriving at the destination.
5. Phrase the actual decision and commitment state freely. Output checks compare claims with that same authoritative
   capability/state snapshot. If state changes before execution, revalidate and communicate the resulting failure or
   interruption; do not fabricate success or imply an impossible promise was kept.

Prefer one definition shared by discovery, prompting, execution and grounding. Adding a capability should register its
definition and handler with that contract. No per-villager switches or per-example response branches. Any C++/Python
mechanical contract must remain in parity. The small local model and disabled-model path must remain usable.

## Tests before implementation

- First cover a real vertical slice: accepting an available activity causes observable world behaviour; refusal causes
  none. Rephrased requests and different villagers exercise the same mechanics with different willingness.
- Register varied test capabilities with handlers that have observable effects. Verify discovery, validated parameters,
  acceptance and execution through the unchanged common pipeline. Removing/disabling one must remove its availability.
- Check unknown targets, missing prerequisites, lack of stock/funds, and state changes between acceptance and execution.
  Verify cancellation/failure does not become a success claim. Exercise more than one outstanding activity as appropriate.
- Preserve trade/quest outcomes and the model-off fallback while introducing the interface incrementally.
- Keep deterministic contract tests separate from model interpretation and dialogue evaluations. Grade dialogue against
  independently supplied world facts and expected behaviour ranges, not against the production detector or exact wording.

Existing phrase guards may remain as fallbacks during migration. The previous V12 guard-only proposal is superseded;
do not remove working protection before replacement behaviour has tests and verification.
