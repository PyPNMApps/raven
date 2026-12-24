# Documentation ownership and placement

[Developer guide](README.md) · [Documentation index](../README.md) ·
[Review and migration map](documentation-review.md)

## Choose the audience and owner

| Primary responsibility | Location |
| --- | --- |
| Install, update or remove by OS | `docs/install/` |
| Use a workspace/control; see actual screenshots | `docs/ui/`, grouped by measurement |
| Run the CLI; inspect complete exported examples | `docs/cli/` |
| Interpret formats, APIs, schemas, units or math | `docs/reference/` |
| Change a component or follow a contributor workflow | `docs/development/` |
| Prepare delivery, packages, versions or release text | `docs/release/` |
| Read a dated investigation or migration record | `docs/history/`, or an explicitly indexed original evidence directory |

Choose the primary responsibility when a guide serves more than one audience.
Link the existing owner instead of copying its calculations, commands or policy.
User controls and developer ownership are complementary guides, not duplicates.
Publication templates deliberately carry self-contained installation text.

## Keep governance and evidence distinct

The only ARC is the original root
[architecture](../../development/architecture.md),
[requirements](../../development/requirements.md) and
[checklist](../../development/checklist.md). Follow the [ARC guide](arc.md);
this page and feature design docs do not create replacement baselines.

Current MERLIN implementation guides and pinned historical review/migration
records have different roles. The [history catalog](../history/README.md)
explains both without moving evidence. Preserve source-bound JSON, scientific
outcomes, vectors, schemas, provenance and actual screenshots. A similar filename
or matching JSON body is insufficient reason to delete a record with a different
task identity. Keep private working evidence explicitly local and unavailable
in clones; do not make it a live public documentation link.

## Store development output

Before saving a file, check whether someone starting with a clean checkout
needs it to read a guide, reproduce a result or verify acceptance. Keep those
inputs in Git. Put working copies in the ignored checkout workspace.

| Output | Location |
| --- | --- |
| Test logs and run reports | `local/validation/` |
| Draft evidence and intermediate comparisons | `local/evidence/intermediate/` |
| Extracted copies of superseded records | `local/evidence/superseded/` |
| Private references and experiments | `local/research/` |
| Benchmark traces, host details and repeated samples | `local/benchmarks/` |
| Working captures of the UI and review checklists | `local/screenshots/` and `local/reviews/` |

Keep established tool-specific directories under `local/` where already in
use. Publish selected screenshots, examples, scientific outcomes and
reproduction instructions with their guides. Keep the checked Sphinx site
and schemas at their existing paths. Never make a local copy the only record
of an accepted check. Current ARC receipts must resolve in a fresh clone.
Archive superseded receipts only after verifying their original bytes and
all consumers. A signed-off result retains its original scope and limitations.

## Make small, justified moves

Inspect content and inbound Markdown, HTML, code, skill and ARC references first.
Record the original/proposed paths, audience, reason and freshness constraints in
a supporting migration map. Keep top-level user-facing directories stable.
Source-bound guides often benefit more from an index than a move.

For a useful move, update active consumers and retain a small old-URL page with
its original section anchors. Put substantive content in one authoritative
destination. Leave protected ARC history untouched; compatibility pages let its
older links continue to resolve. Append historical context instead of silently
rewriting old findings to look current.

## Validate navigation and freshness

Every guide should be discoverable through an audience/topic index. Add new
guides to the relevant index, and keep top-level indexes linked from docs/README.
Documentation tests check local links and fragments, HTML image targets,
index reachability, preserved section URLs and separate MERLIN receipt identity.
Known release-template tokens are checked as template destinations, without
network requests or execution of install examples.

Run the existing ARC and changed-document checks, validate affected skills
through canonical and discovery paths, and run applicable tooling tests. Refresh
an evidence fingerprint only after its relevant checks pass; preserve the
previous attestation and scope. Use the documented Git helper for an authorized
local commit and verify its actual SHA/message. A commit request is separate
from push, tag, merge or publication authorization.

## Review mathematical notation

Identify where readers will see an equation before choosing its notation.
RAVEN publishes repository Markdown on GitHub, which uses MathJax. Use
`$...$` for inline math. For display math, use `$$` delimiters on separate
lines with blank lines around the block, or a fenced `math` block. A fenced
`latex` example shows source to copy. If Markdown consumes a TeX backslash
before punctuation, use a fenced `math` block and inspect the result again.
Other targets, including Sphinx, MkDocs, notebooks and embedded Markdown views,
have their own configuration. When republishing, check the new target's
documentation and enabled extensions, then repeat the visual review there.
[GitHub math syntax](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/writing-mathematical-expressions)

Identify the implementation or specification that owns the calculation. Define
the symbols, constants, units, index bounds, accepted inputs and missing-value
handling where the reader encounters the expression. For an aggregate, state
which samples contribute, the weighting or normalization, and whether the
operation uses linear or logarithmic values.

For example, take an unweighted arithmetic mean of valid samples in linear units.
Number the included samples consecutively after excluding missing values.

$$
\bar{x} = \frac{1}{N}\sum_{i=1}^{N} x_i
$$

Here $x_i$ is the value of included sample $i$, and $N$ is the number of
included samples. The result has the input unit. With zero valid samples the
mean is undefined. Match these choices to the calculation being documented.

Open the complete edited document in the target's preview and inspect the
typeset output beside its surrounding prose. Check fractions, operator grouping,
sum limits, indices, exponents, missing glyphs, literal TeX and clipping at the
intended reading width. If a command fails, identify the expression and renderer
context, substitute equivalent notation and render it again. Preserve precedence,
units and population. A failure in one context does not justify banning a command
such as `\operatorname` elsewhere.

Use the following fields in the review or ARC evidence:

| Record | What to capture |
| --- | --- |
| Target and method | Platform, renderer and available version, document revision and sections, and how the full Markdown and typeset output were inspected. |
| Numerical check | Owning source or specification, example inputs and expected result, and any notation or mathematical correction. |
| Visual result | Which expressions and widths passed, or the exact error, literal source or layout defect observed. |
| Outstanding checks | Mark target inspection **Blocked** or **Pending** when unavailable. Identify any other renderer or syntax check separately. |
