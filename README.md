# Gaia DR4 findings: public list

Results from an independent search of Gaia Data Release 4 (released 2 December 2026). Every entry has a published
Zenodo record, with a DOI, that holds the data and code behind its numbers. Entries are **candidates and
predictions, not confirmed discoveries**: read each record's caveats before using them.

<!-- BEGIN summary -->
| # | Object (Gaia DR4 id) | What | Status | Zenodo |
|---|---|---|---|---|
| 1 | [3798169910636154368](#gaia-dr4-3798169910636154368) | dark companion, 1.37 Msun, 48.612 d | submitted | [24812906](https://doi.org/10.5281/zenodo.24812906) |
| 2 | [2092824730262458496](#gaia-dr4-2092824730262458496) | dark companion, 1.42 Msun, 7.6 yr | submitted | [24824526](https://doi.org/10.5281/zenodo.24824526) |
| 3 | [3557553645007308800](#gaia-dr4-3557553645007308800) | dark companion, 1.34 Msun, 2.79 yr | submitted | [24825014](https://doi.org/10.5281/zenodo.24825014) |
| 4 | [5969940116940360192](#event-a-lens-gaia-dr4-5969940116940360192) | lens of event A, 2029-09-06 | submitted | [24843133](https://doi.org/10.5281/zenodo.24843133) |
| 5 | [4474081489674847360](#event-b-lens-gaia-dr4-4474081489674847360) | lens of event B, 2035-02-17 | submitted | [24843133](https://doi.org/10.5281/zenodo.24843133) |
| 6 | [5856715196952262784](#event-c-lens-gaia-dr4-5856715196952262784) | lens of event C, 2030-01-28 | submitted | [24843133](https://doi.org/10.5281/zenodo.24843133) |
| 7 | [5887910884494098432](#event-d-lens-gaia-dr4-5887910884494098432) | lens of event D, 2034-02-23 | submitted | [24843133](https://doi.org/10.5281/zenodo.24843133) |
| 8 | [3518575511126138240](#tic-398268505-gaia-dr4-3518575511126138240) | eclipsing M-dwarf pair in a triple, 2.8721042 d | candidate | [24873199](https://doi.org/10.5281/zenodo.24873199) |
| 9 | [3045485305853841536](#tic-178484144-gaia-dr4-3045485305853841536) | transiting companion (~1.5 RJ giant planet or low-mass star), 5.3851832 d | candidate | [24873406](https://doi.org/10.5281/zenodo.24873406) |
<!-- END summary -->

Machine-readable list: [`findings.csv`](findings.csv). The numbers, dates, positions and names below are read from
the published Zenodo packages by [`gen_tables.py`](gen_tables.py), which also writes [`values.json`](values.json)
with the source of each value.

## Candidate dark companions (astrometric orbits)

Each star has an unseen companion of about 1.3 to 1.4 solar masses, a compact-object candidate: a neutron star, an
ultramassive white dwarf, or a close pair that includes a white dwarf. Positions are ICRS at epoch J2017.5, the Gaia
DR4 reference epoch (`findings.csv` also gives J2000.0); G is as the notes print it.

<!-- BEGIN dark-sections -->
### Gaia DR4 3798169910636154368

- **Position** (ICRS, J2017.5): RA 169.9466523, Dec 0.6952142 (11:19:47.20 +00:41:42.77)
- **Gaia G:** 13.3
- **Other names:** EPIC 201511294; TIC 363477914; 2MASS J11194717+0041451; UCAC4 454-049823; LAMOST J111947.18+004145.0
- **Companion mass:** M2 = 1.37 Msun (68 %: 1.32-1.42), above 1.23 at 2 sigma; the 2-sigma bound allows extra LAMOST error
- **Period:** 48.612 ± 0.007 d, joint fit of Gaia epoch astrometry and radial velocities
- **Host:** metal-poor halo dwarf, [Fe/H] = -1.6 (LAMOST), M1 = 0.60 ± 0.03 Msun
- **Caveat:** the companion is not detected; K1's precision rests on five LAMOST spectra; a 3 mmag scan-angle signal in G is unexplained
- **Status:** submitted
- **Papers:** [Zenodo](https://doi.org/10.5281/zenodo.24812906) · RNAAS: -

<img src="figures/fig_3798.png" width="600" alt="Figure for Gaia DR4 3798169910636154368">

*The Gaia DR4 single-lined spectroscopic orbit with the LAMOST and DESI DR1 radial velocities. Figure from the Zenodo record (CC BY 4.0).*

### Gaia DR4 2092824730262458496

- **Position** (ICRS, J2017.5): RA 284.8131948, Dec 35.6460616 (18:59:15.167 +35:38:45.82)
- **Gaia G:** 13.1
- **Other names:** Gaia DR3 2092824730262458496; Gaia DR2 2092824730262458496; TIC 20823917; 2MASS J18591517+3538460; UCAC4 629-062568; WISE J185915.17+353845.9; APASS 49948023
- **Companion mass:** M2 = 1.42 Msun (68 %: 1.37-1.47), above 1.32 at 2 sigma; bias-corrected parallax; the raw parallax gives 1.47 Msun, above 1.36 at 2 sigma
- **Period:** 7.6 yr (2761 ± 49 d), Gaia DR4 catalogue orbit
- **Host:** G dwarf at 342 pc, M1 = 0.75-0.92 Msun
- **Caveat:** no spectrum yet, and M1 is the largest systematic; the Gaia radial-velocity test is only a marginal pass
- **Status:** submitted
- **Papers:** [Zenodo](https://doi.org/10.5281/zenodo.24824526) · RNAAS: -

<img src="figures/fig_2092.png" width="600" alt="Figure for Gaia DR4 2092824730262458496">

*Left: the photocentre orbit from the Gaia DR4 epoch astrometry (DPAC's orbit dashed). Right: the Gaia epoch radial velocities, the joint fit and the dark-companion model. Figure from the Zenodo record (CC BY 4.0).*

### Gaia DR4 3557553645007308800

- **Position** (ICRS, J2017.5): RA 163.8381387, Dec -15.3733442 (10:55:21.15 -15:22:24.0)
- **Gaia G:** 13.9
- **Other names:** Gaia DR3 3557553645007308800; Gaia DR2 3557553645007308800; HE 1052-1506; TIC 305600763; 2MASS J10552111-1522233; UCAC4 374-060361; WISE J105521.12-152223.8
- **Companion mass:** M2 = 1.34 Msun (68 %: 1.29-1.39), above 1.25 at 2 sigma; bias-corrected parallax
- **Period:** 2.79 yr (1019 ± 2 d), fit of Gaia DR4 epoch astrometry
- **Host:** metal-poor dwarf at about 690 pc, M1 = 0.70-0.82 Msun
- **Caveat:** astrometry alone: no radial velocity supports it yet; the mass lies at the white-dwarf / neutron-star boundary
- **Status:** submitted
- **Papers:** [Zenodo](https://doi.org/10.5281/zenodo.24825014) · RNAAS: -

<img src="figures/fig_3557.png" width="600" alt="Figure for Gaia DR4 3557553645007308800">

*Left: the photocentre orbit from the Gaia DR4 epoch astrometry (DPAC's orbit dashed). Right: the radial-velocity change predicted for a dark companion (median and band). Figure from the Zenodo record (CC BY 4.0).*
<!-- END dark-sections -->

## Predicted astrometric microlensing events

Four events that none of the 17 compared published prediction lists holds. They are predictions of future events,
not detections. All four are in one Zenodo record, [10.5281/zenodo.24843133](https://doi.org/10.5281/zenodo.24843133),
with Monte Carlo bands and shift curves (`shift_vs_time.csv`, per event and month over ±5 yr); it has no figure.

Positions are ICRS at epoch J2017.5: propagate them with the Gaia DR4 proper motions before pointing. Each lens has
the same source_id in Gaia DR3 and DR4. d_min is the lens-source separation at closest approach. The peak shift is
the apparent shift of the source; its interval is the 16th-84th percentile range of a Monte Carlo over the inflated
Gaia DR4 covariances (for D, the range for ±20 % in lens mass). A proper-motion fit absorbs much of a slowly
changing shift; where given, the peak-to-peak shift left after fitting an offset and a linear motion over ±2 or ±5
yr around closest approach is listed.

<!-- BEGIN event-sections -->
### Event A: lens Gaia DR4 5969940116940360192

- **Lens:** Gaia DR4 5969940116940360192, RA 252.3900663, Dec -39.6262889 (ICRS, J2017.5), G = 18.34; class: white-dwarf candidate (photometric)
- **Source:** Gaia DR4 5969940116940360320, RA 252.3896482, Dec -39.6266179 (ICRS, J2017.5), G = 17.67
- **Closest approach:** 2029-09-06 (± 0.4 d, 1 sigma), d_min = 235.1 ± 2.6 mas
- **Peak shift:** 0.51 mas (0.40-0.67); a proper-motion fit over ±2 / ±5 yr leaves 0.30 / 0.46 mas of it
- **Observing window:** years around closest approach; start before 2028
- **Precision needed:** 0.1 mas
- **Status:** submitted
- **Papers:** [Zenodo](https://doi.org/10.5281/zenodo.24843133) · RNAAS: -

**How to observe.** 0.1 mas astrometry of the source (G = 17.67) for years around closest approach, starting the baseline before 2028; the lens (G = 18.34) is 235.1 mas away at closest approach.

### Event B: lens Gaia DR4 4474081489674847360

- **Lens:** Gaia DR4 4474081489674847360, also LSPM J1747+0546, RA 266.8006604, Dec 5.7774531 (ICRS, J2017.5), G = 18.35; class: white-dwarf candidate (photometric)
- **Source:** Gaia DR4 4474081485384332416, RA 266.7999898, Dec 5.7785637 (ICRS, J2017.5), G = 20.26
- **Closest approach:** 2035-02-17 (± 3.5 d, 1 sigma), d_min = 162.2 ± 6.3 mas
- **Peak shift:** 0.60 mas (0.46-0.75); a proper-motion fit over ±2 / ±5 yr leaves 0.55 / 0.59 mas of it
- **Observing window:** years around closest approach
- **Precision needed:** 0.1 mas
- **Status:** submitted
- **Papers:** [Zenodo](https://doi.org/10.5281/zenodo.24843133) · RNAAS: -

**How to observe.** 0.1 mas astrometry around closest approach; the source is faint (G = 20.26), a task for JWST or a 30-m class telescope.

### Event C: lens Gaia DR4 5856715196952262784

- **Lens:** Gaia DR4 5856715196952262784, RA 188.6728649, Dec -67.7272586 (ICRS, J2017.5), G = 20.62; class: undecided
- **Source:** Gaia DR4 5856715196952266624, RA 188.6711984, Dec -67.7269944 (ICRS, J2017.5), G = 18.79
- **Closest approach:** 2030-01-28 (± 8.9 d, 1 sigma), d_min = 18 ± 5 mas
- **Peak shift:** 0.21 mas (0.12-0.36); blended light centroid, at the 0.07 Msun floor
- **Observing window:** around closest approach
- **Precision needed:** 0.1 mas
- **Status:** submitted
- **Papers:** [Zenodo](https://doi.org/10.5281/zenodo.24843133) · RNAAS: -

**How to observe.** The pair is unresolved (d_min = 18 ± 5 mas): centroid astrometry near closest approach; deeper red photometry or a spectrum for the lens class; new astrometry to refine d_min.

### Event D: lens Gaia DR4 5887910884494098432

- **Lens:** Gaia DR4 5887910884494098432, RA 228.8997215, Dec -53.8204118 (ICRS, J2017.5), G = 15.21; class: M dwarf with a co-moving primary
- **Source:** Gaia DR4 5887910884442172800, RA 228.8994040, Dec -53.8207901 (ICRS, J2017.5), G = 16.23
- **Closest approach:** 2034-02-23 (± 0.9 d, 1 sigma), d_min = 155.4 ± 1.5 mas
- **Peak shift:** 0.159 mas (0.126-0.191); range for ±20 % in lens mass; a proper-motion fit over ±2 / ±5 yr leaves 0.09 / 0.14 mas of it
- **Observing window:** years around closest approach
- **Precision needed:** 0.1 mas
- **Status:** submitted
- **Papers:** [Zenodo](https://doi.org/10.5281/zenodo.24843133) · RNAAS: -

**How to observe.** The lens is 1.0 mag brighter than the source (G = 16.23) and must be resolved at 155.4 mas: an unresolved measurement keeps only 28 % of the shift. Graded of low practical value.
<!-- END event-sections -->

## Eclipsing binaries and triples

Eclipsing binaries found in TESS full-frame-image light curves (2019 to 2026) whose eclipse times tie them to an
orbit that Gaia DR4 measured astrometrically. The light-travel-time effect is the common delay of both eclipses as
the eclipsing pair moves on that outer orbit. Positions are ICRS at epoch J2017.5, the Gaia DR4 reference epoch:
propagate them with the Gaia DR4 proper motion before pointing. G is the Gaia DR4 mean G magnitude.

<!-- BEGIN eb-sections -->
### TIC 398268505: Gaia DR4 3518575511126138240

- **Position** (ICRS, J2017.5): RA 181.3118405, Dec -19.5956861 (12:05:14.842 -19:35:44.47)
- **Gaia G:** 15.73
- **Other names:** TIC 398268505; SCR J1205-1935; Gaia DR3 3518575511126138240; 2MASS J12051509-1935435
- **Eclipsing pair:** two M dwarfs eclipsing every 2.8721042 ± 0.0000004 d (sidereal period); e = 0.58293 ± 0.00007
- **Eclipse timing:** the eclipses drift apart by 2.23 ± 0.05 min/yr, mainly through a falling eccentricity (de/dt = (-1.06 ± 0.03) × 10^-3 per yr)
- **Third body:** a light-travel-time effect of semi-amplitude 5 ± 1 min on the 749.6-d Gaia DR4 astrometric orbit makes it a hierarchical triple; the third body gives light of its own
- **Distance:** 97 pc (Gaia DR4 parallax 10.31 mas)
- **Caveat:** no masses are measured; the light-travel-time amplitude leans most on the 2026 TESS visit (sector 101), whose QLP time stamps were repaired (4.7 ± 0.8 min without it); no usable radial velocities
- **Status:** candidate
- **Papers:** [Zenodo](https://doi.org/10.5281/zenodo.24873199) · RNAAS: -

<img src="figures/fig_tic398.png" width="600" alt="Figure for TIC 398268505 (Gaia DR4 3518575511126138240)">

*(a) The eclipses on the sector-63 depth scale (grey: data; black: 6-min means; colour: model). (b) Eclipse times, light-travel-time effect removed, against a linear ephemeris, with the model. (c) Sector-mean residuals from the binary model, with the fitted light-travel-time effect (green: median, 68 % band) and the one a dark tertiary would cause (dotted). Figure from the Zenodo record (CC BY 4.0).*
<!-- END eb-sections -->

## Transiting-companion candidates

Transit-like dips found in TESS full-frame-image light curves and vetted against archival data (Gaia DR3 and DR4,
archival spectra, ground photometry). A companion of about Jupiter's size can be a giant planet or a low-mass star:
only radial velocities can tell which, so each record gives transit and quadrature times for planning them.
Positions are J2000, to the precision the record gives; G is the Gaia mean G magnitude.

<!-- BEGIN tc-sections -->
### TIC 178484144: Gaia DR4 3045485305853841536

- **Position** (J2000): RA 108.56521, Dec -11.26869 (07:14:15.65 -11:16:07.3)
- **Magnitudes:** Gaia G 13.02; V 13.2
- **Other names:** TIC 178484144; Gaia DR3 3045485305853841536; 2MASS J07141565-1116071
- **Transit:** a 3660 ± 160 ppm (QLP; adopted pipeline systematic +700 / -400 ppm), 7.2-h transit-like dip every 5.3851832 ± 0.0000161 d (T_mid 2459315.56048 ± 0.00275 BJD_TDB) in TESS sectors 7, 33 and 87
- **Companion:** about 1.5 RJ (1.49 ± 0.15 RJ; 1.4-1.6 RJ across the depth systematic): an inflated hot Jupiter or a 0.13-0.16 Msun star
- **Host:** evolved F star, Teff 6083 K (GALAH DR4); adopted R* = 2.7 ± 0.25 Rsun, M* = 1.6 ± 0.15 Msun; distance about 1.18 kpc (Gaia DR3 parallax)
- **Caveat:** unverified by spectroscopy, and not a TOI or a CTOI; a ~250 ppm (2.4 sigma) dip at phase 0.5 in sectors 7 and 33 (absent in sector 87); a bound companion seen in the Gaia DR4 astrometry (5.2 sigma acceleration); Gaia RVS epochs (K 2.8 ± 2.0 km/s) disfavour, but do not rule out, a stellar companion
- **Ephemeris:** predicted times of 27 transits (2026-12-08 to 2027-04-27) and of the quadratures (phases 0.25 and 0.75) are in the record's `ephem_178484144_2026-27.csv` (realistic error 20-21 min)
- **Status:** candidate
- **Papers:** [Zenodo](https://doi.org/10.5281/zenodo.24873406) · RNAAS: -

<img src="figures/fig_tic178.png" width="600" alt="Figure for TIC 178484144 (Gaia DR4 3045485305853841536)">

*Figure 1 of the report, rendered from its PDF: QLP SAP light curves folded on the fitted ephemeris, one column per sector (S7, S33, S87). Top: the transit with the fitted model (orange). Bottom: the same data around phase 0.5; the blue band is the box used to measure a phase-0.5 dip. Grey: individual points; black: means in 0.75-h (top) and 1-h (bottom) bins. Figure from the Zenodo record (CC BY 4.0).*
<!-- END tc-sections -->

## Status

Each entry has one status: **candidate** (Zenodo record published), **submitted** (note submitted to Research Notes
of the AAS, RNAAS), **published** (RNAAS note out; its DOI and ADS links then appear under Papers), then
**confirmed** or **refuted** by follow-up. Entries are never deleted: a refuted entry stays, marked refuted, with the
reason.

## How entries are added

An entry is added only when its Zenodo record is published. Each result goes through a known-object check (SIMBAD,
VizieR, ADS, the literature and public code repositories) and an independent review before it is posted.

More Gaia DR4 results are in preparation.

## How to cite

Please cite the Zenodo DOI of the entry you use, and its RNAAS note once published. GitHub's "Cite this repository"
box cites this list ([`CITATION.cff`](CITATION.cff)).

## Issues

Report errors or follow-up via [Issues](https://github.com/arcane99/gaia-dr4-findings/issues).

## Licences

Our text, tables and figures: CC BY 4.0 (the figures are copied unchanged from the Zenodo records;
`fig_tic178.png` is Figure 1 of that record's PDF report, rendered as an image). Code
(`gen_tables.py`): MIT. Gaia-derived values (source_ids, positions, magnitudes and values computed from Gaia data)
keep ESA's terms, CC BY-NC 3.0 IGO (ESA/Gaia/DPAC); credit Gaia DR4 (doi:10.57780/esa-da4c46f). Licences are also
set per record on Zenodo. This work has made use of data from the European Space Agency (ESA) mission Gaia
(https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC,
https://www.cosmos.esa.int/web/gaia/dpac/consortium). This work includes data collected by the TESS mission, obtained
from the Mikulski Archive for Space Telescopes (MAST) at the Space Telescope Science Institute (STScI). Funding for
the TESS mission is provided by the NASA Explorer Program. STScI is operated by the Association of Universities for
Research in Astronomy, Inc., under NASA contract NAS 5-26555. The TIC 178484144 entry also quotes the GALAH DR4
temperature (Buder et al. 2025), which keeps its provider's terms.
