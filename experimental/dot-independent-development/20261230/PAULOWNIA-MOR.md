# Paulownia hybrid: three-point bending candidate

**Hold for identity and methods review.** No catalogue rows or coverage credit.
One reported hybrid (Paulownia tomentosa × elongata), three plantation origins,
not three species. Do not match on the epithet alone.

## Experimental evidence

Adapted from M. C. Barbu, K. Buresova, E. M. Tudor and A. Petutschnigg,
[Forests 13 (2022), 1543](https://doi.org/10.3390/f13101543),
21 September 2022, [publisher HTML](https://www.mdpi.com/1999-4907/13/10/1543)
checked 2027-01-02. © 2022 authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Selected and reformatted original experimental rows only; no literature comparators.

Sections 2 and 3.5, Tables 1 and 6. Mostly juvenile sawn wood from trees
aged 5–7 years; conditioned to constant weight at 20 °C and 65% RH for
at least 14 days. Conditioning is not a measured test climate. Three-point
loading to failure on a Zwick Roell Z 250, DIN 52186:1978-06 as cited.
Nominal specimens 20 × 20 × 360 mm; length is not support span.

| Origin | n | MOR mean | SD | Observed min | Observed max |
|---|---:|---:|---:|---:|---:|
| Spain | 12 | 39.77 | 6.98 | 28.96 | 50.5 |
| Bulgaria | 12 | 35.53 | 5.53 | 24.57 | 43.99 |
| Serbia | 12 | 37.54 | 8.54 | 24.84 | 59.48 |

All strength entries in N/mm². SD describes dispersion, not instrument
uncertainty. The highest mean (Spain) and highest observed value (Serbia)
belong to different groups. Neither is a theoretical limit. The second
Bulgarian entry in Table 6 is a citation, not an extra replicate.

## Checks and remaining work

At 4123f523, native Database() and reconcile() returned 7,324 and 7,374
properties respectively. Lowercased JSON of each data object contained
no paulownia, elongata, 泡桐 or f13101543; tomentosa occurred 16 times
per view (Capparis tomentosa in the default catalogue). This lexical
check cannot exclude alternate hybrid names. All three means match §3.5
and fall within their observed ranges. No raw observations reconstructed.

Resolve hybrid naming and parentage before assigning a canonical ID.
Verify support span, loading rate, orientation, moisture at failure and
independent tree counts before comparing cohorts. Do not infer 12 distinct
trees, combine origins, or import the adjacent MOE column as strength.
Independent scientific review has not been performed.

## Companion measure: flexural stiffness, not strength

Same article, licence and conditioning as above; §2 links both outcomes to
the bending test. Table 7, first three experimental rows only (N/mm²):

| Origin | Mean flexural MOE | Parenthetical value | Min | Max |
|---|---:|---:|---:|---:|
| Spain | 4866.49 | 797.84 | 3580 | 5941 |
| Bulgaria | 3714.14 | 588.51 | 2685 | 4899 |
| Serbia | 4532.49 | 900.92 | 2733 | 6492 |

The Spanish mean matches §3.5. The highest observed stiffness is Serbian,
not Spanish. The 2,651–4,917 interval quoted from reference [5] in the
article is **not** a validation range for these specimens: imposing that
upper bound would reject both the Spanish and Serbian maxima. The Spanish
mean of 1,898.75 in the next row is from reference [36], not a fourth
cohort measured here.

Table 1 lists 12 specimens for the bending method. Unlike Tables 6 and 8,
the publisher HTML caption for Table 7 does not explicitly identify the
per-origin valid count or define the parentheses. Preserve the printed
numbers but leave MOE-specific n and dispersion type unconfirmed. Do not
infer specimen pairing, compute MOR–MOE correlations from three means or
treat stiffness as another material identity. No new database records.

## Provenance and density join check

The title and §2 give the same cross label, `Paulownia tomentosa x elongata`.
Keep that raw string. Expanding the second genus for search does not verify
a cultivar, reciprocal cross or clone. Glendor Holding GmbH (Kilb, Austria)
supplied the sawn stock; Austria is not a fourth growing region. Vertical
loading in §2 describes the apparatus, not a wood anatomical axis. The
explicit fibre direction there applies to tension, not bending.

Table 2 and §3.1 of the same source (original groups only; kg/m³):

| Origin | n | Bulk density mean | SD | Min | Max |
|---|---:|---:|---:|---:|---:|
| Spain | 12 | 266 | 22 | 238 | 297 |
| Bulgaria | 12 | 250 | 26 | 198 | 307 |
| Serbia | 12 | 259 | 31 | 201 | 313 |

The equal-count mean of the printed means is 775/3 ≈ 258.33 kg/m³,
consistent with the reported 258 at whole-unit precision. It is not a
fourth observation. Section 2 describes weighing and measuring 20 × 20 ×
10 mm specimens after conditioning and again after 24 h of kiln drying
(ISO 3131:1996 as cited). Table 2 does not specify which mass and volume
basis produced each value. The 12% moisture discussion cites [5], not
measurements of these groups. Leave the basis unresolved.

Matching origins and counts do not establish paired measurements. Do not
divide individual bending extrema by density extrema or attach these
densities to individual bending specimens. No catalogue admission.

## Compression: method conflict blocks automatic import

Same article and licence. Table 8, first three original groups, N/mm²;
the means also agree with the paragraph below the table.

| Origin | n | Mean compressive strength | SD | Min | Max |
|---|---:|---:|---:|---:|---:|
| Spain | 12 | 22.53 | 3.17 | 18.7 | 28.12 |
| Bulgaria | 12 | 18.77 | 1.5 | 16.25 | 21.71 |
| Serbia | 12 | 21.41 | 4.55 | 14.39 | 32.01 |

Preserve both conflicting citations rather than choosing the one nearest
the table:

- §2, Table 1 (20 × 20 × 50 mm) and reference [32] identify DIN
  52185:1976-09 for compression parallel to grain. The §3.6 heading
  agrees at year precision.
- The opening sentence of §3.6 instead cites DIN 52188:1979. Reference
  [33] and §3.7 associate that number with tension, not compression.

Treat 52185 as the better-supported **reported** method, not verified
compliance. Keep the conflict flag until the protocol or a correction
settles it. A check for a plausible range alone would miss this error:
all three means lie between their corresponding extrema. Do not duplicate
these results under tension or infer a measured grain angle. No admission.
