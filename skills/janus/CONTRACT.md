# Janus comparison contract · 0.1.0

The Python reference accepts a finite comparison prepared by a trusted caller. It has no model, observer, permission service, graph store or execution port. Supply explicit hypotheses and independently qualified observations. Keep a private binding table for referenced records. Never accept permissions, cutoff claims or verified facts directly from generated prose.

## Calling convention

```python
import json
from pathlib import Path
from janus.core import compare, bloom, reopen

def read(name):
    return json.loads(Path("examples", name + ".json").read_text(encoding="utf-8"))

first = read("build")
second = read("no-export")
assert compare(first)["probe"]["check"] == "export"
assert reopen(first, second)["current"]["live"] == ["A", "D"]
child = bloom(second, "A", "plan-consumed@1", [], 2)
assert child["siblings"] == ["D"] and child["effects"] == []
```

Functions are pure with respect to caller state. Treat inputs and returns as immutable. The CLI takes one UTF-8 JSON file and prints a single comparison. It rejects unknown or missing fields, duplicate keys, invalid types and dangling references. Success exits 0. Malformed input exits 2 with a diagnostic and empty effects. A valid comparison can return a hold. Use `python -B` to avoid interpreter cache writes. Enforce request byte limits and isolation at the host.

## Define the frame before observation

All fields are required. IDs are case-sensitive nonblank strings scoped to a case and cut. Counts are nonnegative integers. A check ID denotes one Boolean predicate on one subject and observer under a fixed rule. Assign different pins for different times, subjects, polarity, or measurement procedures. The caller preserves the literal question, method, positive and negative expectations, and method of authenticating the result.

| Input | Meaning |
|---|---|
| `case` | Reference to the exact commission, decision, actor, receiver, policy and original authority. Revise the case for changed meaning. |
| `cut` | Immutable comparison snapshot including configuration, active evidence, validity and watches. Use a fresh pin for changes. |
| `receiver, choice, local, root` | Intended reader, contested choice and the two horizon promises. The host binds these to comparison frames with units, controls, protected effects and expected changes. |
| `scope, residual` | `closed` with empty residual declares complete coverage within a stated partition. `open` requires an explanation of the uncovered region. Closure is a caller assertion to audit. |
| `depth, budget` | Depth 0–8 and remaining local comparison units 0–1,000,000. These guide suggestions only. The host reserves and reconciles the shared allowance. |
| `steps` | At most 64 distinct records with string fields `id, receiver, effect, operands, prerequisites, order, authority, recovery`. Bind one ID per exact occurrence, including multiplicity and any inseparable group. Two different IDs never coalesce. |
| `checks` | At most 64 records with `id`, integer `cost` up to 1,000,000 and Boolean `allowed` for future inquiry. Historical evidence has separate admission requirements. |
| `worlds` | One to 64 records with `id`, nonempty assumption list `given`, step ID list `needs`, and Boolean map `predicts` keyed by check ID. Omission means unconstrained. Include only necessary predictions whose contradiction is decisive. |
| `observations` | Up to 256 records with `id, case, cut, origin, check, given, value`. Value is Boolean. Include only qualified observations, with provenance pointing to the exact receipt. An empty condition list means eligible throughout the frame. |

Lists of step IDs and assumptions contain at most 64 distinct tokens. Worlds need distinct assumption sets. The caller verifies consistency, materiality, coverage, implication and disjointness where required. The evaluator uses literal subset matching. Expand implied conditions before submission. A missing event cannot be encoded as false unless completeness of the relevant observation has separately been established.

## Product contracts

| Function | Input and result |
|---|---|
| `frame(q)` | Checks the envelope and extracts its binding fields. |
| `fork(q)` | Indexes caller-supplied worlds by identity. No processes are started. |
| `project(q, worlds)` | Checks foreign keys and predictions. Returns step and check indexes. |
| `contest(worlds, check)` | Partitions predictions into yes, no and unknown. It does not invent an oracle. |
| `share(q, worlds, checks)` | Returns per-world qualified joins and excluded receipt IDs with reasons. Requires identical case and cut plus entailed conditions. |
| `reconcile(worlds, joined)` | Returns each case's status, supporting and defeating receipt IDs, conflicts, observed IDs, distinct origins and missing predicted checks. |
| `intersect(q, worlds, outcomes)` | Returns live IDs, common IDs and a guard status. Preserve the entire disposition map with the return. |
| `probe(q, worlds, live, checks, joined)` | Returns one permitted contrast with cost, separating pairs, predictions and inconclusive action, or null. Call only after the conflict and empty-set guards. |
| `bloom(q, parent, distinction, on_path, remaining)` | Produces a refinement proposal for a live parent. Use a stable distinction pin. Pass ancestor signatures as lists. A repeat, conflict, zero balance or depth bound yields a stop. Require the host to bind the saved caller, validate lineage and attach any child. |
| `reopen(old, new)` | Requires the same decision and a new cut on changed input. Recomputes both comparisons. Returns previous, current, changed evidence rows and a full result difference flag. Recheck the whole current return, since step bindings can change without changing evidence rows. |

Use `compare(q)` for the checked composition. Helper calls assume verified upstream products. Reuse them only under the same pins. The executable normalizes and compares supplied claims. The agent cards also cover reasoning work such as formulating rivals, discovering a missing witness and referring a normative decision.

### Read the result

- `frame` preserves the binding. Pair the output with the exact original input to reconstruct conditions, steps and receipts.
- `status` is `bounded`, `gap`, `conflict` or `no-survivor`. Any conflict blocks all common output and further probe selection in this small reference. An open inventory can still yield a probe among represented cases.
- `worlds` keeps every disposition. `live` lists unrefuted, unconflicted rows. `conditional` keeps their non-common work. In a hold, read these as diagnostic data only.
- `common` lists identical requirements only. `probe` is at most one prospective comparison. Null can mean absent permission, insufficient budget, equivalent predictions, or missing tests. Use the original checks and cases to explain which applies.
- `excluded` retains stale and unmatched observations. Reopen on changes to coverage, eligibility, quality, rules or premises. Keep rejected and unobserved work in the external journal.
- `effects` is always an empty list. The caller must retain all original obligations, even when the return is empty.

## Host composition

For a decision receipt, bind the commission, saved occurrence, caller, snapshot, persona revision, active policy, two comparison frames, observed deltas, remaining obligations, typed operands, dependency edges, proposed observation, return guards, allowance, vetoes and superseded decisions. Store those bindings on the host. Keep host metadata external.

An external reviewer can consume one finding through a reference to the comparison packet. A lawful host validates cancellation, exact receipt identity, current authority, applicability, protected effects, reservations, delivery and consumer acknowledgment before any state change. A changed observation requires a new cut. Re-admit unchanged evidence under that cut only with an explicit applicability record back to the original receipt. Preserve stale inputs separately.

The reference assumes trusted normalization. It does not authenticate the host, infer statistical significance, identify semantic aliases or certify completeness. The examples use short local IDs in place of a real evidence registry. Run `python -m janus examples/build.json` from the repository root to inspect the return.

## Live comparison

The limits above belong to a prepared packet: a finite table a caller submits to `compare`. They do not bound rivals that can be run. For those the host calls Legis `enclosure.py`, which has no limit on rivals, runs, trees or time, and no threshold for a split.

| Binding | Meaning |
|---|---|
| rival | One wrong version of a row: the step it changes and the other code there, or a whole module when it changes more than one. |
| `Sieve.feed(run)` | One shared run past every living rival. Returns those it separates. |
| `enclose(rows, rivals, cases)` | Runs until the sieve is empty of rivals that are not settled. Returns the runs and an ending for every rival: `told` or `same`. |
| `prove(rows, rivals, found)` | Turns `same` into `proven`, or into `told` with one more run. Nothing waits for it. |

A search that is cut off leaves its runs and its living rivals. Those rivals are `open`, never lost. A `same` is not a proof and is always reported by name.
