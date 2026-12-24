# Experimental FBC impairment analysis

[Spectrum Analyzer](../ui/measurements/spectrum-analyzer/README.md) ·
[Power calculations](spectrum-power.md) ·
[Synthetic results and demo gallery](fbc-validation.md) ·
[Engineering design](../development/features/fbc-spectrum-impairment-detection/design.md)

**Experimental.** RAVEN looks for shapes in a PNN9 full-band capture (FBC).
A finding describes a measured change over a set of original bins. It cannot
establish where a fault is located, what caused it or how likely it is.
Start by comparing the highlighted frequencies to the channel plan. A normal
band edge or an expected tilt can give exactly the same trace as an impairment.

## Theory of operation

1. Decode one capture and reconstruct its bin centers from the acquisition fields.
2. Restrict the analysis to eligible downstream runs. Apply a paired reference
   or expected slope only when the caller supplies that context.
3. Estimate local variation, split sustained level steps, then fit a trend
   and periodic components within each continuous segment.
4. Identify significant remaining excursions. Report the evidence for each
   shape and the union of affected original bins.

The equations below describe **sid-robust-1**, the deterministic Rust implementation.
The thresholds are experimental engineering choices. They are neither DOCSIS
limits nor field-validated alarm criteria. The [research inventory](../development/features/fbc-spectrum-impairment-detection/design.md#research-inventory-and-validation-decisions)
maps the design to CableLabs report CM-GL-SID-V01-240404, sections 4 and 5.
RAVEN uses robust statistics and harmonic fitting. It does not require a
trained model or send a measurement to an AI service.

## From capture to frequency

Let $F$ be the first segment center in Hz, $S$ the segment span in Hz, $N$
the bins per segment and $E$ the encoded equivalent noise bandwidth factor.
For zero-based index $i$, the [acquisition grid](../../crates/core/src/pnm/analysis/common/spectrum/mod.rs)
retains fractional spacing for calculations and floors each center separately
for the integer-Hz report.

```math
\Delta f=\frac{S}{N},\qquad
f_i=\left\lfloor F-\frac{S}{2}+(i+\tfrac12)\Delta f\right\rfloor,\qquad
B_{\mathrm{RBW}}=\Delta f\,\frac{E}{100}.
```

The measured length determines the last index, including a partial last
segment. RBW describes the resolution filter. Use spacing to calculate
sample separation. A reported interval $[a,b]$ contains $b-a+1$ original
bins and has center span $f_b-f_a$. A single bin has zero center span.

**Example.** With $F=300$ MHz, $S=7.5$ MHz, $N=256$ and $E=110$,
spacing is 29,296.875 Hz and RBW is 32,226.5625 Hz. Bin 0 is at
296,264,648 Hz. Bin 5070 is at 444,799,804 Hz. Multiplying an already
rounded spacing by 5070 would shift this location.

## Masks, support and averaging

Unknown, excluded and unavailable positions split the original array.
A mask never renumbers the remaining samples. Without a mask, the entire
capture is scanned provisionally and the report flags unverified direction
and occupancy. Use explicit masks for known gaps and upstream regions.

For requested center span $W$ (default 150 kHz), [preparation](../../crates/core/src/pnm/analysis/downstream/sid.rs)
uses radius $r$ and an odd window of $K$ measured bins.

```math
r=\left\lceil\frac{\max(W,B_{\mathrm{RBW}})}{2\Delta f}\right\rceil,
\qquad K=2r+1.
```

In the example $r=3$ and $K=7$. A run needs at least $\max(K,12)$ bins
for shape analysis. If none qualifies, the status is **insufficient evidence**.
The input limit is 65,536 samples in this analysis.

The separate preparation trace averages mean-square voltage. For level $L_i$
in dBmV and a full window inside one eligible run the smoothed level is

```math
\bar L_i=10\log_{10}\left(\frac{1}{K}
\sum_{j=i-r}^{i+r}10^{L_j/10}\right).
```

Three levels of 0, 10 and 0 dBmV give $10\log_{10}(4)=6.0206$ dBmV.
The output is absent at edges requiring reflected samples. The shape
detector starts from the **original** levels and uses a separate median
filter. Changing the viewer's WindowAvg does not change classification.

## Reference subtraction and noise

Within a run use local index $j$ starting at zero. Let $R_j$ be the paired
level or zero when absent and $s_0$ the expected slope in dB/MHz, default
zero. Subtracting two dBmV levels gives their difference in dB.

```math
x_j=L_j-R_j-s_0j\Delta f/10^6,\qquad d_j=x_{j+1}-x_j.
```

The reference must match device, channel, file version, grid, window, ENBW
and sample count. The caller must also establish time and plan relevance.
A different acquisition can make a reference comparison misleading.

The implementation uses the upper middle order statistic for an even
sample count. Write $M$ for that median and $T_0$ for the configured
minimum change (default 3 dB).

```math
\hat\sigma=\frac{1.4826}{\sqrt2}M\!\left(\left|d_j-M(d)\right|\right),
\qquad T=\max(T_0,5\hat\sigma).
```

The Gaussian scale factor converts median absolute deviation to an estimate
of spread. Differencing independent samples of equal variance doubles the
variance. Correlation, traffic and sharp edges weaken those assumptions.
This threshold is a sensitivity setting, not a probability.

With a reference, a median difference at or below $-T$ and all deviations
strictly below $T/2$ indicate **flat loss**. For example, a change from
−22 to −30 dBmV gives −8 dB. Without a reference the absolute loss is unknown.

## Steps and spectral shapes

The [step detector](../../crates/core/src/pnm/analysis/downstream/impairments/detect.rs)
compares medians of $g=\min(31,\max(3,r))$ bins to either side of a potential
edge. Call their signed difference $D$. Require matching signs,
$|D|\ge T$, $|d_j|\ge T$ and $|d_j|\ge0.6|D|$. Retained edges are separated
by at least $g$ bins. A return step $D'$ pairs with an opposite step if
$|D+D'|<\max(T,0.25|D|)$.

| Observation | Candidate and interpretation |
| --- | --- |
| Paired downward step below 30 dB magnitude | Filter-like attenuation between the steps |
| Smaller unpaired step or a paired upward step without a reference | Adjacency, subject to normal differences between channels |
| Paired rise above a reference region at least $T$ below the reference median | Floor elevation relative to the supplied reference |
| Segment median more than 30 dB below the run median without a reference | Provisional floor context for positive excursions |

The 30 dB separation is a heuristic. Deep transitions may be ordinary gaps.
Classification near a channel boundary needs independent occupancy information.

## Tilt and localized departures

For each sufficiently long segment, filter $x$ with a median of radius
$h=\min(r,15)$, clipping at segment boundaries. Let the result be $y$.
The local threshold adapts to remaining point-to-point scatter.

```math
T_s=\max\left(T_0,\;4M(|y_{j+1}-y_j|),\;0.6T\right).
```

For $n$ samples use full blocks of $w=\lceil n/32\rceil$ samples with block
medians $m_k$. Estimate the trend from the median of all block-pair slopes.
Fit the intercept to all points, including any partial last block.

```math
b=M_{p<q}\left(\frac{m_q-m_p}{(q-p)w}\right),\qquad
a=M_j(y_j-bj),\qquad z_j=y_j-a-bj.
```

Tilt is reported outside floor regions when $|b(n-1)|\ge T_s$.
The signed change is $b(n-1)$ dB and slope is $10^6 b/\Delta f$ dB/MHz.
A rise of 9 dB over 4,095 intervals of 25 kHz spans 102.375 MHz and
corresponds to about 0.08791 dB/MHz. Supplying that expected slope removes
the planned rise before detection.

### Ripple and compound ripple

The [period search](../../crates/core/src/pnm/analysis/downstream/impairments/periodic.rs)
requires at least 24 samples. Average residual levels in complete blocks of
$u=\lceil n/512\rceil$ samples to get $m=\lfloor n/u\rfloor$ values $v_k$.
For integer $q$ from 16 through $m$, evaluate a quarter-cycle grid.

```math
\omega=\frac{2\pi q}{4m},\qquad
P=\frac{2\pi u\Delta f}{\omega},\qquad P\ge4B_{\mathrm{RBW}}.
```

For each half $H$ of the blocks form a two-component projection.
Agreement between the halves helps reject localized peaks.

```math
\mathbf p_H=\sum_{k\in H}v_k(\cos\omega k,\sin\omega k),\qquad
Q=\mathbf p_1\cdot\mathbf p_2,\qquad
(A,B)=\frac{2}{m}(\mathbf p_1+\mathbf p_2).
```

Select the largest positive $Q$. Require amplitude
$C=\sqrt{A^2+B^2}\ge0.4T_s$ and $4\sqrt Q/m\ge0.85C$.
Subtract $A\cos\theta_j+B\sin\theta_j$ at the original positions using
$\theta_j=\omega((j+0.5)/u-0.5)$. Search once more. A second period with
$|P_1/P_2-1|\ge0.12$ yields a compound candidate. The change field reports
the first fitted amplitude in dB, not peak-to-peak level.

A period of 128 bins at 29,296.875 Hz spacing is 3.75 MHz. Finite bandwidth,
blocking and off-grid periods limit precision. The fit describes amplitude
variation along frequency. It cannot recover complex channel phase, impulse
response or distance to a reflection.

### Excursions and original-bin reporting

After removing accepted periodic components, group contiguous same-sign
residuals whose absolute level reaches $T_s/3$. Retain a group of $l$ bins
only when its peak reaches $T_s$, $l\ge\max(2,h)$ and $l\Delta f\ge B_{\mathrm{RBW}}$.
A negative excursion within $r$ bins of the low or high edge gives roll-on
or roll-off respectively. An interior depression gives a suckout. A positive
excursion gives peaking or, in a provisional floor region, possible ingress.
Ranges describe threshold support. A gradual injected taper may extend beyond
the reported range.

The [report](../../crates/core/src/pnm/analysis/downstream/impairments/report.rs)
retains overlapping candidates. It counts the union of their inclusive
ranges once. A tilt over bins 0–99 with a notch over 40–59 gives two
candidates and 100 unique affected bins. A truncated result counts only
the first 128 retained candidates. A negative result is limited to the
reported analysis runs and configured sensitivity.

## Reproduce the checks

From a development checkout with the local Rust toolchain, use a new output
directory. The last command compares the uniform-loss injection to its
matched reference.

```bash
scripts/cargo-local.sh test --locked -p pnm --test test_sid_detection
scripts/cargo-local.sh test --locked -p pnm --example generate_sid
scripts/cargo-local.sh run --locked -p pnm --example generate_sid -- local/sid-theory
scripts/cargo-local.sh run --locked -p pnm --example sid_report -- \
  local/sid-theory/06-flat-loss.bin local/sid-theory/01-clean.bin
```

The expected result is one flat-loss candidate covering bins 0–4095 with
−8 dB change. The 21 controlled cases exercise the algorithm under development.
Cases 06 and 11 require references, 18 uses known boundaries and 19 uses
expected slope. The default scan alone can flag normal steps or tilt.
The 16 measured-background examples include an unchanged reference whose
existing features have no external diagnosis. Neither set establishes
accuracy on independently diagnosed field captures.
