# Analysis plan (written before any group comparison was run)

**Question:** how much does the faller / non-faller difference in gait stability depend on analysis choices?

**Data:** PhysioNet LTMM v1.0.0 (ODC-By). Lower-back accelerometer, 100 Hz, 3 days at home.
Groups as released: fallers = 2+ self-reported falls in the past year.

## Walking detection (fixed, not varied)
- 10 s non-overlapping windows. Walking if: SD of vertical acceleration > 0.1 g, and the
  vertical autocorrelation has a step peak at 0.35-0.8 s with height > 0.4.
- Consecutive walking windows form a bout. Stride time from the autocorrelation peak at twice the step lag.
- From each long-enough bout take one segment from its start. At most 30 segments per person,
  evenly spaced over the recording. People with fewer than 5 segments are excluded from that setting.

## Reference setting (closest to the 2011 paper)
Rosenstein algorithm, velocity signal, embedding dimension 5, delay from first minimum of average
mutual information, resampled to 100 points per stride, short fit 0-1 stride, long fit 4-10 strides.

Unavoidable differences: trunk-base sensor, not a C7 marker; velocity integrated from acceleration
(0.2 Hz high-pass); home walking, not a treadmill; 50 strides, not 150.

## Varied settings (full grid)
| Choice | Levels |
|---|---|
| Direction | vertical, mediolateral, anterior-posterior |
| Signal | velocity, acceleration |
| Embedding dimension | 5, 7 |
| Delay | mutual information, fixed 10 samples |
| Segment length | 30, 50 strides |
| Short fit window | 0-0.5, 0-1 stride |
| Long fit window | 2-6, 4-10 strides |

## Outcomes
- Per person: median across segments. Per setting: AUC (fallers vs non-fallers; >0.5 means fallers
  have the LARGER exponent) and AUC after removing linear effects of age and stride time.
- Primary: spread of AUC across settings, and which choice moves it most.
- Chance check: 2000 label shuffles; compare the most extreme observed AUC with the most extreme
  AUC that shuffled labels produce across the same grid.
- Secondary: stride-time variability, and the 1-minute lab walks (short-term exponent only).

## Deviations
Record any change made after this point below.
- 2026-12-24, added before any group result was seen: AUC of the clinical tests in
  ClinicalDemogData_COFL.xlsx (TUG, BERG, DGI, FSST, age) for the same faller split, as a benchmark.
- Release contains 40 non-faller and 31 faller home recordings. Fall columns are retrospective only.

## Follow-up check on Zenodo 20430175 (written before the file was opened)
- Hypothesis from LTMM: long-term mediolateral divergence exponent is HIGHER in fallers.
- One primary test: that measure, averaged over both legs, AUC for 12-month prospective fallers,
  bootstrap 95% CI, Mann-Whitney two-sided p. Confirmed only if AUC > 0.5 and p < 0.05.
- All other directions and short-term values are reported as exploratory.
- Known differences: shank sensors, lab corridor walking, prospective falls (1+), 150 strides.
- Change before any computation: data taken from PLOS ONE 0197091 S1 (Zenodo refused automated download).
  It includes a trunk (L5) sensor, so the primary test uses trunk ltLE_ML. Shank values are exploratory.
  Faller definition unchanged (1+ prospective falls). 2+ falls vs none reported as secondary.
  Disclosure: I had already seen the paper's summary that mediolateral stability plus Tinetti predicted falls.
