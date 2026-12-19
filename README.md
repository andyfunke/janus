# Janus

> So I, the porter of the heavenly court, behold at once both East and West.
> — Ovid, *Fasti* 1.140

Janus answers two questions when several explanations survive. **What must we do whichever one is true? What could we observe that would change what we do next?**

Suppose a newly installed program fails to start. The builder may have omitted its export. The archive may have lost it. The launcher may point to the wrong target. Two faults can coexist.

An inventory proves the builder produced no export. Inspecting the producer is now necessary in every surviving case. The launcher question stays open. Withdraw the inventory receipt and the archive explanation comes back.

| Evidence | Surviving cases | Shared work | Next observation |
|---|---|---|---|
| Start failed | A, B, C, D | Read the contract | Did the builder export? |
| Export confirmed absent | A, D | Read the contract and inspect the producer | Is the target correct? |
| Inventory withdrawn | A, B, C, D | Read the contract | Did the builder export? |

A missing inventory leaves the question unanswered. That single distinction changes the repair.

## Maintenance

The [operating specification](janus.md) is the source of truth for Janus. Report defects and propose changes in [this repository](https://github.com/andyfunke/janus/issues). Include a minimal sanitized packet, the revision used, and the expected and observed decisions.

## Run it

From a checkout with Python 3.10+ and the standard library, run

```sh
python -m janus examples/build.json
python -m janus examples/no-export.json
python -m unittest discover -s tests
```

For library use install with `python -m pip install .` in an isolated environment. The distribution is `andyfunke-janus` and imports as `janus`. Avoid combining it with unrelated packages that use the same import name.

Read the [operating specification](janus.md), [agent skill](skills/janus/SKILL.md) and [packet contract](skills/janus/CONTRACT.md). The four public operations are compare, consume, revise and refine. The caller supplies the cases, qualifies observations and owns execution. The module runs offline.

## Related methods

[Triple Hecate](https://github.com/andyfunke/triple-hecate) can expand the alternatives. [Trismegistus](https://github.com/andyfunke/trismegistus) can challenge the resulting obligations in both directions. [Supergit](https://github.com/andyfunke/supergit) can preserve the evidence needed to reopen a decision. None is a runtime dependency.

The operating conventions draw on Andy Funke’s [Triple Hecate](https://github.com/andyfunke/triple-hecate) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), adapted here for conditional comparison. This standalone edition packages the Janus 0.2.1 comparison logic with generic examples and executable checks.
