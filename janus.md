# Janus operating specification · 0.2.1

## Maintenance authority

This file in [andyfunke/janus](https://github.com/andyfunke/janus) governs Janus behavior. The [packet contract](skills/janus/CONTRACT.md) defines the wire format. Maintain the [agent skill](skills/janus/SKILL.md), Python implementation, examples and tests here alongside the specification. For a behavior change, record the intended result, add a test that exposes the difference, update the implementation and verify the complete suite before tagging a release.

Consumers such as RHA record the exact Janus revision they use, their input bindings, and how they handle each return. Resolve historical decisions against the recorded revision. On upgrade, replay affected cases and record any changed obligations before adopting the new revision. File discrepancies here so downstream projects can reference a single resolution.

## Invocation

Invoke Janus when two plausible answers change a duty, its recipient, or the evidence required to act. If the question is settled, perform the authorized work directly. If the difference is a human preference, identify what can proceed and return the smallest unresolved choice to its owner.

The unit of comparison is one decision at one immutable snapshot, called a cut. A world is a set of premises, required steps and predicted answers. Several causes may occupy one world. In the [build example](examples/build.json), A lacks an export, B loses it during packaging, C has the wrong target and D combines a missing export with the wrong target. The host supplies this partition and justifies its scope. Unknown causes require open scope and a named residual.

## Procedure

| Operation | Duty | Return or stop |
|---|---|---|
| Frame | Bind the original words, decision, authority, caller occurrence, receiver, local test and root promise. | Hold a missing binding. |
| Fork | Separate incompatible premises and include compatible combinations that change work. | Explicit worlds and remaining gaps. |
| Project | Freeze exact steps and necessary predictions before inspecting outcomes. | First divergent obligation or indistinguishable cases. |
| Contest | Seek both confirmation and defeat. Check the observer against positive, negative and harmless variants. | An observation rule with yes, no and inconclusive outcomes. |
| Share | Qualify origin, case, cut and applicable conditions. Retain opposing accounts. | Applicable receipts and exclusions. |
| Reconcile | Compare observed answers with necessary predictions. Preserve unmeasured claims. | Per-world support, defeat and conflict. |
| Intersect | Require closed coverage, consistency and at least one survivor. | Common steps and each survivor’s remaining steps. |
| Probe | Rank permitted, affordable checks by the number of live pairs with different work and opposite unseen predictions. | One check, breaking ties by lower cost then ID, or abstention. |
| Bloom | Refine a live case while retaining siblings, parent premises, return address and remaining allowance. | Child proposal or a stop. |
| Reopen | Recompute after a change. Walk earlier and current consumers, rejected alternatives and watched absences. | Restored cases and affected readers. |

The reasoning procedure includes human and host duties. The Python functions operate on already prepared [packets](skills/janus/CONTRACT.md). A check that ranks first is useful for discrimination. Its score carries no probabilistic interpretation.

## Decision rule

For live worlds L and their required step sets W, common work is the intersection of W over L only under bounded status. Conditional work for each world is its own W minus that intersection. Step identity includes receiver, effect, operands, prerequisites, order, authority and recovery. Assign distinct step IDs to repeated occurrences. Preserve indivisible transactions. Sort order of returned IDs conveys no scheduling authority.

| Status | Required handling |
|---|---|
| bounded | Review common work under current grants. Preserve conditional work even for a single survivor. |
| gap | Withhold inferred common work. A check can still distinguish represented cases. |
| conflict | Preserve opposing receipts and resolve their applicability before proceeding. |
| no-survivor | Reopen the partition with its counterexamples. |

Direct duties survive every status. An inconclusive check preserves alternatives. An unknown effect requires reconciliation before retry. Every return carrying an effects field has an empty list.

## Public calls

```python
import json
from pathlib import Path
import janus

def read(name):
    return json.loads(Path("examples", name + ".json").read_text())

q, later = read("build"), read("no-export")
r = janus.compare(q)
assert r["probe"]["check"] == "export"
row = dict(occurrence="call-1", request=q, result=r)
assert janus.consume({"call-1": q}, [row])["call-1"] == r
delta = janus.revise(q, later)
assert delta["current"]["live"] == ["A", "D"]
assert delta["current"]["common"] == ["producer", "trace"]
child = janus.refine(later, "A", "plan-consumed", [], 2)
assert child["siblings"] == ["D"] and child["stop"] is None
```

Keep expected calls separately from returns. Reject duplicate, missing, substituted or unexpected occurrences. Recompute each result before acceptance. Bind a changed packet to a fresh cut. Read the entire current return even when no reader changed. A host with incomplete dependency links must replay the whole affected decision.

Save the returned guard along the current ancestry path. A renamed case label within the world list or a fresh cut alone cannot justify another attempt. Rebuild obsolete guards from original ancestor packets or hold. Stop on conflict, recurrence, depth eight or exhausted allowance. The host enforces cancellation, permissions, expiry and one decreasing budget across branches. Promote a child conclusion only when every covering child entails it. Keep unresolved siblings and the reason to reopen.

## Acceptance

Replay the [crossing tests](tests/test_crossings.py) over nine answer combinations and all 24 world orders. Exercise changed dependencies, evidence withdrawal and guard recurrence with the [revision tests](tests/test_patch.py). In the [retention example](examples/intent.json), a draft format can advance while the duration remains a human decision. No observation can grant consent.

A comparison ends when the caller can account for survivors, exclusions, conditional duties, barriers and the next observation or reason to abstain. The host still owes evidence that any selected action occurred, reached its intended consumer and fulfilled the original promise.
