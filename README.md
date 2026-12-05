# Gaia DR4 findings: public list

A list of results from an independent search of Gaia Data Release 4 (released 2 December 2026). Every entry here is
already public: each has a Zenodo record, with a DOI, that holds the data and code that regenerate its numbers. Most
are also submitted to Research Notes of the AAS (RNAAS). Entries are **candidates and predictions, not confirmed
discoveries**. Read each record's caveats before using it.

Machine-readable list: [`findings.csv`](findings.csv). Licences are set per record on Zenodo: generally CC BY 4.0 for
text and tables and MIT for code. Gaia values keep ESA's terms (CC BY-NC 3.0 IGO).

If you use an entry, please cite its Zenodo DOI (and the RNAAS note once it is published).

## Candidate dark companions (astrometric orbits, Gaia DR4)

| Gaia DR4 source_id | What | Zenodo | RNAAS |
|---|---|---|---|
| 3798169910636154368 | candidate ~1.4 Msun dark companion, 48.6-day orbit, metal-poor halo dwarf | [10.5281/zenodo.24812906](https://doi.org/10.5281/zenodo.24812906) | submitted |
| 2092824730262458496 | candidate dark companion of 1.33-1.49 Msun, 7.6-yr orbit (neutron star, ultramassive white dwarf, or a close pair with a white dwarf) | [10.5281/zenodo.24824526](https://doi.org/10.5281/zenodo.24824526) | submitted |
| 3557553645007308800 | astrometry-only candidate dark companion of ~1.3 Msun, 2.79-yr orbit, metal-poor dwarf | [10.5281/zenodo.24825014](https://doi.org/10.5281/zenodo.24825014) | submitted |

## Predicted astrometric microlensing events (from Gaia DR4 astrometry)

Four events that none of the 17 compared published prediction lists holds. These are predictions of future events,
to be observed, and not detections. Details, Monte Carlo bands and shift curves: [10.5281/zenodo.24843133](https://doi.org/10.5281/zenodo.24843133).

| Event | Lens (Gaia DR4) | Source (Gaia DR4) | Closest approach | Lens class |
|---|---|---|---|---|
| A | 5969940116940360192 | 5969940116940360320 | 2029-09-06 | white-dwarf candidate (photometric) |
| B | 4474081489674847360 (LSPM J1747+0546) | 4474081485384332416 | 2035-02-17 | white-dwarf candidate (photometric) |
| C | 5856715196952262784 | 5856715196952266624 | 2030-01-28 | undecided |
| D | 5887910884494098432 | 5887910884442172800 | 2034-02-23 | M dwarf with a co-moving primary |

## How entries are added

An entry is added only when its Zenodo record is published. Each result goes through a known-object check (SIMBAD,
VizieR, ADS, the literature and public code repositories) and an independent review before it is posted.
