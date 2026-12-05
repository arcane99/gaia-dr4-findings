# Gaia DR4 findings: public list

A list of results from an independent search of Gaia Data Release 4 (released 2 December 2026). Every entry here is
already public: each has a Zenodo record, with a DOI, that holds the data and code that regenerate its numbers.
Entries are **candidates and predictions, not confirmed discoveries**. Read each record's caveats before using it.

Machine-readable list: [`findings.csv`](findings.csv) (one row per entry, with the positions, other names and key
numbers below). Every number, date, position and name in the tables is read from the published Zenodo packages by
[`gen_tables.py`](gen_tables.py), which also writes [`values.json`](values.json), with the source file of each value.

If you use an entry, please cite its Zenodo DOI (and the RNAAS note once it is published). GitHub's "Cite this
repository" box gives a citation for this list ([`CITATION.cff`](CITATION.cff)).

More Gaia DR4 results are in preparation.

## Candidate dark companions (astrometric orbits, Gaia DR4)

Each star has an unseen companion of about 1.3 to 1.4 solar masses, a compact-object candidate: a neutron star, an
ultramassive white dwarf, or a close pair that includes a white dwarf.

**Identifiers.** Positions are ICRS at epoch J2017.5, the Gaia DR4 reference epoch (`findings.csv` also gives
J2000.0). G is the Gaia G magnitude as the notes print it.

<!-- BEGIN dark-ids -->
| Gaia DR4 source_id | RA, Dec (deg) | RA, Dec (h:m:s, d:m:s) | G | Other names |
|---|---|---|---|---|
| 3798169910636154368 | 169.9466523, 0.6952142 | 11:19:47.20 +00:41:42.77 | 13.3 | EPIC 201511294; TIC 363477914; 2MASS J11194717+0041451; UCAC4 454-049823; LAMOST J111947.18+004145.0 |
| 2092824730262458496 | 284.8131948, 35.6460616 | 18:59:15.167 +35:38:45.82 | 13.1 | Gaia DR3 2092824730262458496; Gaia DR2 2092824730262458496; TIC 20823917; 2MASS J18591517+3538460; UCAC4 629-062568; WISE J185915.17+353845.9; APASS 49948023 |
| 3557553645007308800 | 163.8381387, -15.3733442 | 10:55:21.15 -15:22:24.0 | 13.9 | Gaia DR3 3557553645007308800; Gaia DR2 3557553645007308800; HE 1052-1506; TIC 305600763; 2MASS J10552111-1522233; UCAC4 374-060361; WISE J105521.12-152223.8 |
<!-- END dark-ids -->

**Key numbers.** M2 is the companion mass for a dark companion; the interval is the 68 % range.

<!-- BEGIN dark-key -->
| Gaia DR4 source_id | Companion mass M2 (Msun; 68 % range) | M2 at 2 sigma | Orbital period | Host star | Main caveat | Status | Papers |
|---|---|---|---|---|---|---|---|
| 3798169910636154368 | 1.37 (1.32-1.42) | above 1.23, allowing extra LAMOST error | 48.612 ± 0.007 d; joint fit of Gaia epoch astrometry and radial velocities | metal-poor halo dwarf, [Fe/H] = -1.6 (LAMOST), M1 = 0.60 ± 0.03 Msun | the companion is not detected; K1's precision rests on five LAMOST spectra; a 3 mmag scan-angle signal in G is unexplained | submitted | [Zenodo](https://doi.org/10.5281/zenodo.24812906) · RNAAS: - |
| 2092824730262458496 | 1.42 (1.37-1.47), bias-corrected parallax; 1.47 with the raw parallax | above 1.32 (raw parallax: above 1.36) | 7.6 yr (2761 ± 49 d); Gaia DR4 catalogue orbit | G dwarf at 342 pc, M1 = 0.75-0.92 Msun | no spectrum yet, and M1 is the largest systematic; the Gaia radial-velocity test is only a marginal pass | submitted | [Zenodo](https://doi.org/10.5281/zenodo.24824526) · RNAAS: - |
| 3557553645007308800 | 1.34 (1.29-1.39), bias-corrected parallax | above 1.25 | 2.79 yr (1019 ± 2 d); fit of Gaia DR4 epoch astrometry | metal-poor dwarf at about 690 pc, M1 = 0.70-0.82 Msun | astrometry alone: no radial velocity supports it yet; the mass lies at the white-dwarf / neutron-star boundary | submitted | [Zenodo](https://doi.org/10.5281/zenodo.24825014) · RNAAS: - |
<!-- END dark-key -->

<!-- BEGIN dark-figs -->
**Gaia DR4 3798169910636154368.** The Gaia DR4 single-lined spectroscopic orbit with the LAMOST and DESI DR1 radial velocities. Figure from the Zenodo record [10.5281/zenodo.24812906](https://doi.org/10.5281/zenodo.24812906) (CC BY 4.0).

![Gaia DR4 3798169910636154368](figures/fig_3798.png)

**Gaia DR4 2092824730262458496.** Left: the photocentre orbit from the Gaia DR4 epoch astrometry (DPAC's orbit dashed). Right: the Gaia epoch radial velocities, the joint fit and the dark-companion model. Figure from the Zenodo record [10.5281/zenodo.24824526](https://doi.org/10.5281/zenodo.24824526) (CC BY 4.0).

![Gaia DR4 2092824730262458496](figures/fig_2092.png)

**Gaia DR4 3557553645007308800.** Left: the photocentre orbit from the Gaia DR4 epoch astrometry (DPAC's orbit dashed). Right: the radial-velocity change predicted for a dark companion (median and band). Figure from the Zenodo record [10.5281/zenodo.24825014](https://doi.org/10.5281/zenodo.24825014) (CC BY 4.0).

![Gaia DR4 3557553645007308800](figures/fig_3557.png)
<!-- END dark-figs -->

## Predicted astrometric microlensing events (from Gaia DR4 astrometry)

Four events that none of the 17 compared published prediction lists holds. These are predictions of future events,
to be observed, and not detections. Details, Monte Carlo bands and shift curves (`shift_vs_time.csv`, per event and
month over ±5 yr): [10.5281/zenodo.24843133](https://doi.org/10.5281/zenodo.24843133). The record has no figure.

**Identifiers.** Positions are ICRS at epoch J2017.5, the Gaia DR4 reference epoch: propagate them with the Gaia
DR4 proper motions before pointing. Each lens has the same source_id in Gaia DR3 and DR4.

<!-- BEGIN event-ids -->
| Event | Lens (Gaia DR4) | Lens RA, Dec (deg) | Lens G | Source (Gaia DR4) | Source RA, Dec (deg) | Source G | Other names (lens) |
|---|---|---|---|---|---|---|---|
| A | 5969940116940360192 | 252.3900663, -39.6262889 | 18.34 | 5969940116940360320 | 252.3896482, -39.6266179 | 17.67 | Gaia DR3 5969940116940360192 |
| B | 4474081489674847360 | 266.8006604, 5.7774531 | 18.35 | 4474081485384332416 | 266.7999898, 5.7785637 | 20.26 | Gaia DR3 4474081489674847360; LSPM J1747+0546 |
| C | 5856715196952262784 | 188.6728649, -67.7272586 | 20.62 | 5856715196952266624 | 188.6711984, -67.7269944 | 18.79 | Gaia DR3 5856715196952262784 |
| D | 5887910884494098432 | 228.8997215, -53.8204118 | 15.21 | 5887910884442172800 | 228.8994040, -53.8207901 | 16.23 | Gaia DR3 5887910884494098432 |
<!-- END event-ids -->

**Key numbers.** d_min is the lens-source separation at closest approach. The peak shift is the apparent shift of
the source; the interval is the 16th-84th percentile range of a Monte Carlo over the inflated Gaia DR4
covariances (for D, the range for ±20 % in lens mass). A
proper-motion fit absorbs much of a slowly changing shift: the next column gives what is left, peak to peak, when an
offset and a linear motion are fitted over ±2 or ±5 yr around closest approach.

<!-- BEGIN event-key -->
| Event | Lens class | Closest approach (1 sigma) | d_min (mas) | Peak shift (mas; 16-84 %) | Observing window | Shift left after a proper-motion fit, ±2 / ±5 yr (mas) | Precision needed | Status | Papers |
|---|---|---|---|---|---|---|---|---|---|
| A | white-dwarf candidate (photometric) | 2029-09-06 (± 0.4 d) | 235.1 ± 2.6 | 0.51 (0.40-0.67) | years around closest approach; start before 2028 | 0.30 / 0.46 | 0.1 mas | submitted | [Zenodo](https://doi.org/10.5281/zenodo.24843133) · RNAAS: - |
| B | white-dwarf candidate (photometric) | 2035-02-17 (± 3.5 d) | 162.2 ± 6.3 | 0.60 (0.46-0.75) | years around closest approach | 0.55 / 0.59 | 0.1 mas | submitted | [Zenodo](https://doi.org/10.5281/zenodo.24843133) · RNAAS: - |
| C | undecided | 2030-01-28 (± 8.9 d) | 18 ± 5 | 0.21 (0.12-0.36); blended light centroid, at the 0.07 Msun floor | around closest approach | - | 0.1 mas | submitted | [Zenodo](https://doi.org/10.5281/zenodo.24843133) · RNAAS: - |
| D | M dwarf with a co-moving primary | 2034-02-23 (± 0.9 d) | 155.4 ± 1.5 | 0.159 (0.126-0.191); range for ±20 % in lens mass | years around closest approach | 0.09 / 0.14 | 0.1 mas | submitted | [Zenodo](https://doi.org/10.5281/zenodo.24843133) · RNAAS: - |
<!-- END event-key -->

**How to observe.**

<!-- BEGIN event-howto -->
- **A:** 0.1 mas astrometry of the source (G = 17.67) for years around closest approach, starting the baseline before 2028; the lens (G = 18.34) is 235.1 mas away at closest approach.
- **B:** 0.1 mas astrometry around closest approach; the source is faint (G = 20.26), a task for JWST or a 30-m class telescope.
- **C:** The pair is unresolved (d_min = 18 ± 5 mas): centroid astrometry near closest approach; deeper red photometry or a spectrum for the lens class; new astrometry to refine d_min.
- **D:** The lens is 1.0 mag brighter than the source (G = 16.23) and must be resolved at 155.4 mas: an unresolved measurement keeps only 28 % of the shift. Graded of low practical value.
<!-- END event-howto -->

## Status

Each entry has one status, from this list, in order:

1. **candidate**: the Zenodo record (data and code) is published.
2. **submitted**: the note is submitted to Research Notes of the AAS (RNAAS) and not yet published.
3. **published**: the RNAAS note is published; the Papers column then links its DOI and its ADS entry.
4. **confirmed** or **refuted**: by follow-up observations or analysis.

Entries are never deleted. A refuted entry stays in the list, marked refuted, with the reason.

The Papers column links the Zenodo record now, and the RNAAS DOI and ADS entry once the note is published (a dash
until then).

## How entries are added

An entry is added only when its Zenodo record is published. Each result goes through a known-object check (SIMBAD,
VizieR, ADS, the literature and public code repositories) and an independent review before it is posted.

Report errors or follow-up via [Issues](https://github.com/arcane99/gaia-dr4-findings/issues).

## Licences

- **Our text, tables and figures:** CC BY 4.0. The figures are copied unchanged from the Zenodo records.
- **Code** (`gen_tables.py`): MIT.
- **Gaia-derived values** (source_ids, positions, magnitudes, and the values computed from Gaia data): they keep
  ESA's terms, CC BY-NC 3.0 IGO (ESA/Gaia/DPAC). Credit Gaia DR4 (doi:10.57780/esa-da4c46f).

Licences are also set per record on Zenodo. This work has made use of data from the European Space Agency (ESA)
mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC,
https://www.cosmos.esa.int/web/gaia/dpac/consortium).
