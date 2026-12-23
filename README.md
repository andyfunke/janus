# Janus

> So I, the porter of the heavenly court, behold at once both East and West.
> — Ovid, *Fasti* 1.140

Janus lets the operator investigate every live alternative at once on a divergent tree instead of collapsing to one. It holds the open set of timelines, performs the work required by every survivor, and nominates the single observation that most cleanly splits the remainder.

Competing hypotheses are not zero-sum. Several can stay open. The steps that appear in every timeline are executed now. The steps that appear in only some timelines are deferred until a discriminating observation removes the ones that do not require them. The tree stays open until evidence prunes it.

## Example

A newly installed program fails to start. Four divergent timelines exist:

- A: the builder omitted the export
- B: the archive lost it
- C: the launcher points to the wrong target
- D: both A and C

| Evidence | Live timelines | Work required now | Next observation |
|---|---|---|---|
| Start failed | A, B, C, D | Read the contract | Did the builder export? |
| Export confirmed absent | A, D | Read the contract and inspect the producer | Is the target correct? |
| Inventory withdrawn | A, B, C, D | Read the contract | Did the builder export? |

Withdrawing the inventory restores B and C. The shared work and the next probe both change. No timeline is discarded until the observation that eliminates it has been made.

## Operations

The four public calls are `compare`, `consume`, `revise` and `refine`. The caller supplies the timelines, qualifies observations and owns execution. Janus returns the common work, the conditional work, and the highest-value probe (or abstains). The module runs offline.

## Run it

```sh
python -m janus examples/build.json
python -m janus examples/no-export.json
python -m unittest discover -s tests
```

Install with `python -m pip install .` in an isolated environment. The distribution is `andyfunke-janus` and imports as `janus`.

## Related methods

[Triple Hecate](https://github.com/andyfunke/triple-hecate) lists the cases a feature's tests must cover. [Trismegistus](https://github.com/andyfunke/trismegistus) challenges the resulting obligations in both directions. [Supergit](https://github.com/andyfunke/supergit) can preserve the receipts needed to reopen a decision. None is a runtime dependency.

## Specification

Operational doctrine: [`janus.md`](janus.md)  
Packet contract: [`skills/janus/CONTRACT.md`](skills/janus/CONTRACT.md)  
Agent skill: [`skills/janus/SKILL.md`](skills/janus/SKILL.md)

Report defects and propose changes in [this repository](https://github.com/andyfunke/janus/issues). Include a minimal sanitized packet, the revision used, and the expected and observed decisions.
