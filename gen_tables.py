#!/usr/bin/env python3
"""Regenerate the tables of README.md, findings.csv, values.json and figures/ from the
published Zenodo packages.

Every number, date, coordinate and alias in the tables is read from the five published
Zenodo packages (the zip in each record):
  - note/numbers.tex     the numbers each note prints, as LaTeX macros;
  - data/coordinates.csv the dark-companion positions;
  - inputs/record/...    the Gaia DR4 rows of the microlensing events;
  - gaia_dr4/gaia_source.csv  the eclipsing binary's Gaia DR4 row (position and G);
  - README.md            the other names of each star, and the phrases quoted below;
  - figure/*.png         the figures, checked against the package's CHECKSUMS.sha256.
The text around the numbers is fixed in this file. Each phrase taken from a package
README is checked to be in that README, so a changed package fails loudly.

The transiting-companion candidate's record holds loose files, not a zip (FILE_RECORDS,
each file's md5 pinned):
  - README.md, vetting_summary.md  every value, captured from a phrase of the published
                         text (TRANSITS below); a phrase not found stops the run;
  - ephem_*.csv          checked against the captured T_mid and period;
  - the report PDF       its Figure 1, rendered to PNG with poppler's pdftoppm
                         (--render-pdf-figures) and pinned by sha256.

The dark-companion re-fit note's record also holds loose files (FILE_RECORDS, md5 pinned):
  - GaiaDR4_dark_companion_candidates.csv  every value of its four entries (the note's
                         Table 1) and of the six systems it lists as checks (Table 2 and the
                         appendix), rounded as the note prints them (DCN below);
  - README.md            the phrases that tie the CSV to the record's own summary.

The V2874 Cyg record also holds loose files (FILE_RECORDS, md5 pinned):
  - README.md            the names, the inner period and the outer period, captured from phrases
                         of the published text (TRIPLES below); a phrase not found stops the run;
  - V2874Cyg_fit_results.csv  every orbit value, as the note quotes it (column quoted_value);
  - V2874Cyg_eclipse_timing.csv  its row count is the number of O-C points;
  - V2874Cyg_code.zip    the position: the query centre in code/fetch_phot.py (approximate, J2000);
  - the note PDF         G, the caveats and the earlier mentions are phrases of the note, checked
                         with poppler's pdftotext, and its Figure 1 rendered with pdftoppm, both
                         with --render-pdf-figures; the PNG is pinned by sha256.

The eclipse-timing record (one entry, sixteen systems) also holds loose files (FILE_RECORDS, md5 pinned):
  - ETVtriples_final_set.csv  every per-system value, printed as the note's Tables 1 and 2 print it (ETV below);
  - ETVtriples_prior_catalogues.csv  each system's group (tier A, tier B, previously reported) and prior;
  - README.md            the phrases that tie the files to the record's own summary;
  - ETVtriples_oc_figure.png  Figure 1 of the note, copied unchanged;
  - the note PDF         the group lists, every printed table column, the caveats and the caption are checked
                         against its text with poppler's pdftotext (with --render-pdf-figures).
  Online, the tier lists and the caveats are also checked against the record's published description.
  Its sequel (record 24961410, ETV2 below) is read the same way, from its final set alone (it has no group column).

The wide co-moving pairs record (one entry, 24 pairs in 23 systems) also holds loose files (FILE_RECORDS, md5
pinned):
  - E17_subset.csv       every per-pair value, printed as the note's Table 1 prints it (E17 below);
  - README.md            the phrases that tie the files to the record's own summary;
  - the note PDF         its Table 1 columns and the caveats are checked against its text with pdftotext (with
                         --render-pdf-figures). The record has no figure.
  Online, the counts, flags and caveats are also checked against the record's published description.

The RV-companion record (one entry, 26 TOIs) also holds loose files (FILE_RECORDS, md5 pinned):
  - RVEPH_candidates.csv every per-TOI value, printed as the note's Table 1 prints it (RVEPH below);
  - RVEPH_controls.csv   the controls (published or reported orbits), quoted in the text, not entries;
  - RVEPH_numbers.csv    the record's summary numbers; those that count rows are checked against the candidate table;
  - README.md            the phrases that tie the files to the record's own summary;
  - the note PDF         its Table 1 (every row), Table 2 and the caveats are checked against its text with pdftotext
                         (with --render-pdf-figures). The record has no figure.
  Online, the tiers, controls and caveats are also checked against the record's published description.

The addendum to the second eclipse-timing record (record 24972171, ETV3 below; four systems) also holds loose files
(FILE_RECORDS, md5 pinned) and is read like the two eclipse-timing records above, from its systems table alone
(ETVtriplesIIadd_systems.csv, which has no group column); its note PDF prints Table 1 row by row, so each row is
checked as one phrase of the PDF text.

The addendum to the RV-companion record (record 24974694, RVEPHADD below; six TOIs) also holds loose files
(FILE_RECORDS, md5 pinned): RVEPHadd_candidates.csv (every per-TOI value, printed as the note's Table 1 prints it),
RVEPHadd_numbers.csv (its row counts are checked against the candidate table), README.md and the note PDF (Table 1,
row by row, and the quoted sentences, with pdftotext, with --render-pdf-figures). Online, every quoted description
phrase is checked against the record's published description. It has no figure.

The second addendum to the RV-companion record (record 24988002, RVEPHADD2 below; one TOI, TOI-7891.01) holds loose
files too (FILE_RECORDS, md5 pinned): RVEPHadd2_candidates.csv (the record row), RVEPHadd2_numbers.csv (every number
of the note as it prints it; each one used is checked against the record row), README.md and the note PDF (its
Table 1 cells and the quoted sentences, with pdftotext, with --render-pdf-figures). Online, every quoted description
phrase is checked against the record's published description. Its figure is in the note PDF and is not reproduced.

The two RV-companion records above (24969301, 24974694) carry an erratum of 8 December 2026 in their published
descriptions (ERRATA below; checked online): their candidates CSV column G_mag holds the Gaia RVS magnitude. The first
(24969301) also carries a note added to its description on 23 December 2026 (TOI-860.01: its amplitude and companion
mass are not secured; NOTES_ADDED below, checked online): a README note line, a marker on the TOI-860 table row, and
the note after the erratum in the row's findings.csv erratum column.

The second eclipse-timing record was corrected on 15 December 2026 in a new Zenodo version: version 2, record 25244484
(version 1 is 24961410). Version 2 keeps the files of version 1 unchanged (the pinned md5s are the same) and adds
ERRATUM_ETV-T_II.txt and regrade_ETV-T_II.csv. The entry keeps its first publication date (PUBLISHED_UTC), links
version 2 and names version 1 (FILE_RECORDS "version", "earlier_versions"); its erratum (ERRATA) is the findings.csv
note, its phrases checked online against the version-2 description. regrade_ETV-T_II.csv re-grades the 11 systems not
timed only in the author's FFI photometry (ETV2 "regrade"): the systems it marks "not kept" leave tier_a_source_ids,
tier_b_source_ids and the counts of the title, but stay in the entry (gaia_dr4_source_id, aliases, the README table)
as candidates. The tiers were not re-run.

Two dark-companion records (24812906, 24824526) carry a disclosure of earlier public lists, appended to their published
descriptions on 13 December 2026 (a wording-only edit: same DOI and publication date). Each is quoted in DARK below
("disclosure"), checked online against the published description, and added to the entry's earlier mentions in the
record's own words.

The Wolf-Rayet candidates record (record 25104359, ELSWR below; one entry, 3 primary and 7 secondary unconfirmed
candidates) holds loose files too (FILE_RECORDS, md5 pinned): ELSWR_candidates.csv (every per-candidate value, printed
as the note's Table 1 prints it), ELSWR_sidelists.csv (the side-list counts and ids), README.md, the note PDF (Table 1,
in list order, the Figure 1 caption and the quoted sentences, with pdftotext, with --render-pdf-figures) and
ELSWR_xp_wc_comparison.png (Figure 1 of the note, copied unchanged). Online, every quoted description phrase, each
candidate's position, G, label, P_WR and flag as the description prints them, and the side-list ids are checked
against the record's published description. Its version 2 (record 25295652, live 16 December 2026; version 1 is
25104359) keeps every file of version 1 unchanged (the pinned md5s are the same) and adds a SPHEREx look at the two
primary candidates with the WC-like Gaia XP pattern. The entry keeps its first publication date (PUBLISHED_UTC), links
version 2 and names version 1 (FILE_RECORDS "version", "earlier_versions"); its version-2 line (ELSWR "v2") quotes
the version-2 note, checked against ELSWR_v2_README.md (md5 pinned) and, online, the version-2 description.

The [Ba/Fe] companion-mass record (record 25115951, BAFE below) is a population result: 99 GALAH DR4 dwarfs and
subgiants with catalogue [Ba/Fe] >= +1.0 against 223 matched controls. It is ONE entry of this list, and its systems
are not entries. It holds loose files too (FILE_RECORDS, md5 pinned): BaFe_DR4_systems.csv (the group counts, medians,
mass windows, eccentricities, overlaps and the low-mass rows are computed from it), README.md, the note PDF (the quoted
sentences, Table 1 row by row and the Figure 1 caption, with pdftotext, with --render-pdf-figures) and
BaFe_DR4_m2_distributions.png (Figure 1 of the note, copied unchanged). Online, every quoted description phrase is
checked against the record's published description.

The dropped-orbits record (record 25142658, DROP below) is a population result too: Gaia DR3 binary orbits that Gaia
DR4 dropped, tested against APOGEE DR17 velocities and matched comparison stars. It is ONE entry of this list; its 58
tested orbits and the 9 candidates it lists after the result are not entries. It holds loose files (FILE_RECORDS, md5
pinned): dropped_orbits_apogee.csv (the Test 2 counts, rates, interval, binomial p-values, classes, timing groups and
the candidates' Table 1 values are computed from it), novelty_evidence.csv (the candidates' names and literature
status), README.md, SHA256SUMS (each pinned file's sha256 is checked against it), the note PDF (the quoted sentences,
the Test 1 numbers, Table 1 column by column and the Figure 1 caption, with pdftotext, with --render-pdf-figures) and
fig_dropped.png (Figure 1 of the note, copied unchanged). Online, every quoted description phrase is checked against
the record's published description.

The Roman out-of-sample record (record 25178891, ACC below) is a population result too: Gaia DR4 acceleration
solutions tested against later Roman WFI positions of 2,700 stars. It is ONE entry of this list; its stars are not
entries. The record is one zip, pinned by md5 (FILE_RECORDS) and kept whole in ./_zenodo/25178891/; each member used
is checked against the zip's own SHA256SUMS.txt. The numbers are computed from results/acc_oos_results.json,
results/posthoc_sensitivity.json, heldout/heldout_summary.json and note/fig_acc_oos_data.csv; the zip's README.md and
note PDF (pdftotext, with --render-pdf-figures) must print them, and note/fig_acc_oos.png (Figure 1) is copied
unchanged. Online, the quoted description phrases are checked against the record's published description.

The RV-trend out-of-sample record (record 25192410, RVT below) is a population result too: Gaia DR4 radial-velocity
trends (TrendSB1) tested against later APOGEE DR20 and BOSS velocities of 1,568 stars. It is ONE entry of this list;
its stars are not entries. The record is one zip, pinned by md5 (FILE_RECORDS) and kept whole in ./_zenodo/25192410/;
each member used is checked against the zip's own SHA256SUMS.txt. The numbers are computed from
results/rvt_oos_results.json and note/fig_rvt_oos_data.csv; the zip's README.md and note PDF (pdftotext, with
--render-pdf-figures) must print them, and note/fig_rvt_oos.png (Figure 1) is copied unchanged. Online, the quoted
description phrases are checked against the record's published description.

The eclipsing-binary ephemeris out-of-sample record (record 25210453, EPH below) is a population result too: Gaia DR4
eclipsing-binary ephemerides tested against primary-eclipse times in TESS full-frame images of 9,116 systems. It is
ONE entry of this list; its systems are not entries. The record is one zip, pinned by md5 (FILE_RECORDS) and kept whole
in ./_zenodo/25210453/; each member used is checked against the zip's own SHA256SUMS.txt. The numbers are computed
from results/eph_oos_results.json, results/truth_gating.json, results/posthoc_diagnostics.txt and
note/fig_eph_oos_data.csv; the zip's README.md and note PDF (pdftotext, with --render-pdf-figures) must print them,
and note/fig_eph_oos.png (Figure 1) is copied unchanged. Online, the quoted description phrases are checked against
the record's published description.

The PF-DR4 record (record 25228243, PF below) is a pre-registered, gated list of 725 predicted Gaia DR4 astrometric
microlensing events with closest approach in 2027-2045. It is ONE entry of this list; its lens-source pairs are not
entries (the earlier record 24843133's events A-D stay entries of their own, unchanged). It is read in its version 3
(record 25861383, live 1 January 2027; version 2 is 25296125, version 1 is 25228243): one zip, pinned by md5 (FILE_RECORDS) and kept
whole in ./_zenodo/25861383/; each member used is checked against the zip's own SHA256SUMS.txt. Version 2 leaves the 725
events and their values unchanged and corrects the summary of the new pairs (lens contamination, astrometrically
clean and verified pairs; "about 1.5 expected false from noise" withdrawn); the protocol columns moved to
data/PF_DR4_PROTOCOL.csv. The counts are computed from data/PF_DR4_LIST.csv, data/PF_DR4_PROTOCOL.csv,
data/PF_DR4_VERIFIED.csv and results/GATE_ADDON.json; the zip's README.md must print them. The entry keeps its first
publication date (PUBLISHED_UTC) and links version 3, which adds a second list and the best targets (PF "v3"). The record has
no note PDF and no figure. Online, the quoted description phrases (all versions) are checked against the version-3 published description.

The ACC and EPH records each carry a note added to their published descriptions on 16 December 2026 (a metadata-only
edit: same DOI, files, title and dates): ACC a correction of the sign of a small bias correction, EPH a longer-horizon
check. Each entry's erratum (ERRATA below) is the findings.csv note as approved, its phrases and numbers checked
online against the published description; the record's files and the values read from them are unchanged.

On 1 January 2027 four of these descriptions got a further note (metadata only; ERRATA below, checked online): ACC one more
secondary value moved by the sign correction, EPH one count (6,443 systems never examined, not 6,446; the "n_never" read
from the record's file stays as published), and both eclipse-timing records a correction of wording: a photocentre on the
third star's side does not show that this star gives most of the light. The page uses the corrected wording ("label_shown",
"desc_shown"); the record's own wording is kept only for the checks against its note, description and data files.

The V2874 Cyg record and the first eclipse-timing record were corrected on 16 December 2026 in new Zenodo versions:
V2874 Cyg in version 2, record 25307550 (version 1 is 24907339), the eclipse-timing record in version 2, record
25307447 (version 1 is 24946743). Each version 2 keeps the files of version 1 unchanged (the pinned md5s are the same)
and adds an erratum text and a re-grade table (ERRATUM_V2874Cyg.txt and regrade_V2874Cyg.csv; ERRATUM_ETV-T_I.txt and
regrade_ETV-T_I.csv). The entries keep their first publication dates (PUBLISHED_UTC), link version 2 and name version
1 (FILE_RECORDS "version", "earlier_versions"); each erratum (ERRATA) is the findings.csv note as approved, its phrases
checked online against the version-2 description, and each title is checked online. regrade_ETV-T_I.csv re-grades
every system of the record on photometry without Gaia-based calibration (ETV "regrade"; a PASS whose amplitude moves
by more than 3 sigma is not kept): the systems it marks "not kept" leave tier_a_source_ids, tier_b_source_ids and the
counts of the title, but stay in the entry (gaia_dr4_source_id, aliases, the README table) as candidates. The tiers
were not re-run. The V2874 Cyg entry's summary follows the version-2 title, and the results and the TESS amplitude its
erratum quotes are checked against regrade_V2874Cyg.csv (TRIPLES "regrade").

The eclipse-ephemeris RV record (record 25551665, EPHRV below) is a population result too: Gaia DR4 epoch radial
velocities tested against OGLE-IV and ASAS-SN eclipse ephemerides in three disjoint samples (1,662 OGLE-IV bulge, 3,765
OGLE-IV disk and 9,731 ASAS-SN eclipsing binaries). It is ONE entry of this list; its stars are not entries. It holds
loose files (FILE_RECORDS, md5 pinned): EPHRV_numbers.csv (every number of the note as it prints it; the entry's numbers
are read from it), EPHRV_fig_data.csv (the plotted values of Figure 1, each checked against the numbers file, rounded
as the note prints it) and the note PDF (the quoted sentences and Table 1 row by row, with pdftotext, with
--render-pdf-figures). Its figure is in the note PDF and is not reproduced. Online, the title and every quoted
description phrase are checked against the record's published description.

The TIC 137580206 record (record 25830632, EBCHAR below) characterises one already-known eclipsing-binary candidate:
its eclipse ephemeris and light-curve geometry. It is not a discovery. It holds loose files (FILE_RECORDS, md5 pinned):
TIC137580206_parameters.csv (every value of the entry it holds), TIC137580206_eclipse_times.csv (the eclipse counts and
sectors; each O-C is checked against the ephemeris) and the note PDF (the quoted sentences, with pdftotext, and
Figure 1, with --render-pdf-figures). It was added on 31 December 2026 with --offline-add, from the local copies of the
uploaded files (FILE_RECORDS "offline_note"); an ordinary online run checks it against Zenodo like the others.

The Magellanic apsidal-motion record (record 25863947, MCAPSE below) is a list of candidates from OGLE photometry; Gaia
DR4 is one of its outside tests. It is one population-type entry: its stars are not entries. It holds the note PDF and
one zip (FILE_RECORDS, md5 pinned): every count of the entry is taken from data/candidates.csv in the zip, and the
quoted sentences are checked against the note (pdftotext, with --render-pdf-figures). Added on 1 January 2027 with
--offline-add, from the local copies of the uploaded files. The entry is read in version 2 (record 25863947, the same day;
version 1 is 25860877): it keeps the two files of version 1 unchanged and adds 328 fainter stars (MCAPSE_v2_note.pdf,
MCAPSE_zenodo_v2_additions.zip). Counts are taken from the tables of both zips and checked against each other. The limits
on wandering stars (7 % and 10 %) are from the correction in the descriptions of 1 January 2027, not from the files.

The changing-depth record (record 25892460, MCTILT below) is a list of 214 candidates from OGLE photometry, and the
velocity-noise record (record 25892569, RVNOISE below) a population result on the Gaia DR4 radial velocities. Each is ONE
entry of this list; their stars are not entries. Of each record the zip is pinned by md5 (FILE_RECORDS) and read; the members
used are checked against the zip's own SHA256SUMS.txt, and the numbers are computed from its tables. The other files (the
plots of the first record, the 285 MB star file of the second) are not read. Both were added on 2 January 2027 with
--offline-add, from the local copies of the uploaded files. On the same day the TIC 178484144 record got a correction in its
description (metadata only; ERRATA below, checked online): its files still carry the corrected sentence, which this list
never quoted.

The record of the further out-of-window tests (record 25892825, POOS below) continues records 25178891, 25192410 and
25210453 (ACC, RVT and EPH). It is ONE population entry; its stars are not entries. Its zip is pinned by md5 (FILE_RECORDS);
only the number of scored orbits is counted from it, and all other text follows the published description (checked online).
Added on 2 January 2027 with --offline-add, from the local copy of the uploaded file.

Usage:
    python gen_tables.py                  # downloads the zips into ./_zenodo/ if missing
    python gen_tables.py --packages DIR   # use zips already in DIR
    python gen_tables.py --offline        # no network: skip the Zenodo checksum check
    python gen_tables.py --offline-add KEY ...  # no network: add (or redo) these records only; every other one must
                                          # come out as in values.json, which keeps its last online check
    python gen_tables.py --render-pdf-figures   # re-render figures taken from a PDF and check PDF phrases

Needs only the Python 3 standard library (and pdftoppm and pdftotext for --render-pdf-figures).
Licence: MIT (see README).
"""
import argparse
import csv
import gzip
import hashlib
import html
import io
import json
import math
import re
import shutil
import statistics
import subprocess
import sys
import urllib.request
import zipfile
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = {"User-Agent": "gaia-dr4-findings-gen-tables/1.0"}
ZENODO_API = "https://zenodo.org/api/records/{rec}"

RECORDS = {
    "3798": {"record": "24812906", "zip": "gaia_dr4_3798169910636154368_v1.0.zip"},
    "2092": {"record": "24824526", "zip": "gaia_dr4_2092824730262458496_v1.0.zip"},
    "3557": {"record": "24825014", "zip": "gaia_dr4_3557553645007308800_v1.0.zip"},
    "trackb": {"record": "24843133", "zip": "trackb_dr4_microlensing_predictions_v1.0.zip"},
    "tic398": {"record": "24873199", "zip": "tic398268505_eclipsing_triple_v1.0.zip"},
}

# Records of loose files (no zip): each file's md5, pinned to the published version and also
# checked against the Zenodo API. Downloaded into ./_zenodo/<record>/.
FILE_RECORDS = {
    "tic178": {"record": "24873406", "files": {
        "README.md": "53ec43d1b2e1b46c3db0fd59838d8a39",
        "vetting_summary.md": "a01cbdad3c3c14bce8dd9ea972c9a3c6",
        "ephem_178484144_2026-27.csv": "be87dc2897e085531ec5e1d4efde0a20",
        "TIC178484144_candidate_report.pdf": "83b4d1995baa6a722909eab49a30e7cf",
    }, "offline_note": "the correction of 2 January 2027 in the record's description is quoted from the text as posted, not "
                       "yet checked against the Zenodo API; files, title and publication time were checked before"},
    "dcn": {"record": "24905796", "files": {
        "GaiaDR4_dark_companion_candidates.csv": "b91cd49327269202941eebbae58f2696",
        "GaiaDR4_dark_companion_candidates_columns.csv": "7835280324416853710bd1e2a8ae76fe",
        "README.md": "c4a237d08000f93290e4e5c8443fc9a9",
    }},
    # version 2 (live 16 December 2026) of record 24907339: the files of version 1 unchanged, plus the re-grade table;
    # the entry keeps its first publication date (PUBLISHED_UTC) and links this version
    "v2874": {"record": "25307550", "version": "2", "live_utc": "2026-12-16", "earlier_versions": ["24907339"],
              "files": {
        "README.md": "88a6b1477b38385315f27e86b41438ea",
        "V2874Cyg_fit_results.csv": "f1b348a4e38115b6ed65393afb2aa150",
        "V2874Cyg_eclipse_timing.csv": "a704c38017b2f3d2ff263ec3085b6138",
        "V2874Cyg_code.zip": "367f8f01e176672c553a6bb680c9880a",
        "V2874Cyg_triple_note.pdf": "70b23cfad344861a4620bbc08328b59c",
        "regrade_V2874Cyg.csv": "31e3d0b909fbd80ebb1f160806f52d49",
    }},
    # version 2 (live 16 December 2026) of record 24946743: the files of version 1 unchanged, plus the re-grade table;
    # the entry keeps its first publication date (PUBLISHED_UTC) and links this version
    "etv": {"record": "25307447", "version": "2", "live_utc": "2026-12-16", "earlier_versions": ["24946743"],
            "files": {
        "README.md": "ac0966f58f36bd8a57b6cc2726b08a92",
        "ETVtriples_final_set.csv": "787624a701dad84d5e18e90835b95a7c",
        "ETVtriples_prior_catalogues.csv": "ba6e48f193b0dbfd1a6f80d2ed3757a5",
        "ETVtriples_oc_figure.png": "35c556f6656732718ad269d39d9bf81f",
        "ETVtriples_note.pdf": "c95940c4fb53ea234be2bc902061d049",
        "regrade_ETV-T_I.csv": "242d94200c9c57864868128017d92cd2",
    }},
    "e17": {"record": "24956918", "files": {
        "README.md": "624eb2ffcb113d5a800d95fc2869b3f2",
        "E17_subset.csv": "0647be8cdd26be2da74b7b622664f329",
        "E17_note.pdf": "993207ab53cc46fc969a30c2a8015112",
    }},
    # version 2 (live 15 December 2026) of record 24961410: the files of version 1 unchanged, plus the re-grade table;
    # the entry keeps its first publication date (PUBLISHED_UTC) and links this version
    "etv2": {"record": "25244484", "version": "2", "live_utc": "2026-12-15", "earlier_versions": ["24961410"],
             "files": {
        "README.md": "aaa15b84b777e02f24628ef9af7b14c3",
        "ETVtriplesII_final_set.csv": "466d7dc2c1e258530337b91140d9f58c",
        "ETVtriplesII_oc_figure.png": "418f342d5aabe8a7c32c7d973466374b",
        "ETVtriplesII_note.pdf": "02db9e1d592ded443199d7155f77d628",
        "regrade_ETV-T_II.csv": "11cd7a478c01c07378ca7136e663ce9a",
    }},
    "rveph": {"record": "24969301", "files": {
        "README.md": "d9a7ef724ffd1214436bc0bca51e1a6e",
        "RVEPH_candidates.csv": "7be30cfdf257a7e285eebd035680c801",
        "RVEPH_controls.csv": "8eaea3c3db12270bb5988c1ffdfafe1d",
        "RVEPH_numbers.csv": "0db4814704838a27c5fde110c2ce9c67",
        "RVEPH_note.pdf": "9bcad05fe786578521c2d8e01bc3a927",
    }},
    "etv3": {"record": "24972171", "files": {
        "README.md": "045ca49cafebabddde7ce189ff073598",
        "ETVtriplesIIadd_systems.csv": "16c99eb1ab81ac3b47e30efc85f6c63c",
        "ETVtriplesIIadd_oc_figure.png": "cc4be827aaa2baefb8a8122b6908f12b",
        "ETVtriplesIIadd_note.pdf": "66a2f21e857258c44a9b7d79fc515a88",
    }},
    "rvephadd": {"record": "24974694", "files": {
        "README.md": "729c651d8a2834bdd1e654305daf62c3",
        "RVEPHadd_candidates.csv": "f862ff46351b95c24762ed62e70f7e6d",
        "RVEPHadd_numbers.csv": "ad677c43627b6c185c5e1c21d0df4cf0",
        "RVEPHadd_note.pdf": "0f6e70c34ba5ed44fd9235633d3d4f34",
    }},
    "rvephadd2": {"record": "24988002", "files": {
        "README.md": "fee834ed38ee713a7fe38ece66ecbdab",
        "RVEPHadd2_candidates.csv": "17870ff77ce6517c54faa819f1d95ba2",
        "RVEPHadd2_numbers.csv": "4c0c0f909fccf9e69d50418ef8680fde",
        "RVEPHadd2_note.pdf": "2fb32a60a5e16c607da2390ab5338b3f",
    }},
    # version 2 (live 16 December 2026) of record 25104359: the files of version 1 unchanged, plus the SPHEREx look;
    # the entry keeps its first publication date (PUBLISHED_UTC) and links this version
    "elswr": {"record": "25295652", "version": "2", "live_utc": "2026-12-16", "earlier_versions": ["25104359"],
              "files": {
        "README.md": "2794d09ec3d6d34b689ed56f5d9638b1",
        "ELSWR_candidates.csv": "b1b85142f98078751e32cd498bc691d6",
        "ELSWR_sidelists.csv": "eea6244a785e7cc2bbc8b2843e0f1cde",
        "ELSWR_note.pdf": "bae81c1eb37ad0a7931f5c7f0b693a9e",
        "ELSWR_xp_wc_comparison.png": "be80056b5bdf6fc3fe1b9c0f705c764f",
        "ELSWR_v2_README.md": "f900cc2869773633e13eddabcf5f5abf",
    }},
    "bafe": {"record": "25115951", "files": {
        "README.md": "e48f9d0e2b3e556c0e506b62158b77d4",
        "BaFe_DR4_systems.csv": "54bdca130dbeb99a1135cd9510d56585",
        "BaFe_DR4_note.pdf": "1818a5642d5ff0303c51dbd62b0d9685",
        "BaFe_DR4_m2_distributions.png": "1bbca5942758b1bab15350c5093ddd74",
    }},
    "drop": {"record": "25142658", "files": {
        "README.md": "1dcd291d07e21b262682afd7ed011c35",
        "dropped_orbits_apogee.csv": "fc5124608a984f68ed9ebab360d4ff2d",
        "novelty_evidence.csv": "5db06c55ce7665ffc9d152f34104e188",
        "dropped_dr3_orbits_note.pdf": "2822fbb931de93557481bddf14206f92",
        "fig_dropped.png": "f70c7cbd55920f0ab365469c9af91211",
        "SHA256SUMS": "e02f3a4074c452e08861b485a643709f",
    }},
    # one zip; its members are read in build_acc and checked against the zip's SHA256SUMS.txt
    "acc": {"record": "25178891", "files": {
        "ACC_OOS_zenodo_v1.zip": "14a256e18efcddeb64bfa04d5b33f493",
    }},
    # one zip; its members are read in build_rvt and checked against the zip's SHA256SUMS.txt
    "rvt": {"record": "25192410", "files": {
        "RVT_OOS_zenodo_v1.zip": "f9d507fceda822a3a499313decf33342",
    }},
    # one zip; its members are read in build_eph and checked against the zip's SHA256SUMS.txt
    "eph": {"record": "25210453", "files": {
        "EPH_OOS_zenodo_v1.zip": "70263df2097ddf2a718012379ce06911",
    }},
    # one zip; its members are read in build_pf and checked against the zip's SHA256SUMS.txt. Version 3 (live 1 January 2027;
    # version 2: 25296125) of record 25228243 (version 1: PF_DR4_zenodo_v1.zip, md5 1bfa2cfae1c50ee580fe96e1092c95c5); the
    # entry keeps its first publication date (PUBLISHED_UTC) and links this version
    "pf": {"record": "25861383", "version": "3", "live_utc": "2027-01-01", "earlier_versions": ["25228243", "25296125"],
           "files": {
        "PF_DR4_zenodo_v3.zip": "3f25b6d0985dd711f9da539b43c3ea19",
    }},
    "ephrv": {"record": "25551665", "files": {
        "EPHRV_note.pdf": "76b3092a3bebd07f6950c28b9124d7d4",
        "EPHRV_numbers.csv": "9b8cf19080280d774cb3147d98f2fd34",
        "EPHRV_fig_data.csv": "787667480ed3a910f180ae8d7dfbf1e3",
    }},
    "tic137": {"record": "25830632", "files": {
        "TIC137580206_note.pdf": "2961e75370d9e938f3c3b4cb32ec01ec",
        "TIC137580206_eclipse_times.csv": "b99292f4d200f6334196237dfa5fb18e",
        "TIC137580206_parameters.csv": "1b733f857ff2f8517b0b91c6b31bfb1b",
        "recompute_tic137580206.py": "1c6e1b3cc8816e861b0773c066e685c4",
    }, "offline_note": "read from the local copies of the files uploaded to Zenodo (md5 pinned), not downloaded from "
                       "the record; files, title, description and publication time not yet checked against the Zenodo "
                       "API"},
    "mcapse": {"record": "25863947", "version": "2", "live_utc": "2027-01-01", "earlier_versions": ["25860877"],
               "files": {
        "MCAPSE_note.pdf": "e484fee80366e54df888f29f5e3531b0",
        "MCAPSE_zenodo_v1_20270101.zip": "ba46bd79e9ae095dc899f9a379f5317d",
        "MCAPSE_v2_note.pdf": "4386ef6355991c9118da6d3d7dd0323d",
        "MCAPSE_zenodo_v2_additions.zip": "809a5b1a980dec9236875521f8e29eea",
    }},
    # the record's second file, plots_all_candidates.pdf, is not read
    "mctilt": {"record": "25892460", "files": {
        "MC_TILT_zenodo_v1.zip": "c9188ec2aea0170fe498fb1d665790fe",
    }, "offline_note": "read from the local copies of the files uploaded to Zenodo (md5 pinned), not downloaded from "
                       "the record; files, title, description and publication time not yet checked against the Zenodo "
                       "API"},
    # the record's second file, rv_constancy_valid_transits_dr4.parquet (285 MB), is not read
    "rvnoise": {"record": "25892569", "files": {
        "rv_noise_note_v1.zip": "aa533bb027a25353ff63a75cc2a2427f",
    }, "offline_note": "read from the local copies of the files uploaded to Zenodo (md5 pinned), not downloaded from "
                       "the record; files, title, description and publication time not yet checked against the Zenodo "
                       "API"},
    "poos": {"record": "25892825", "files": {
        "P_OOS_data_and_code.zip": "3daca2cb56cef4a72737d6e82588ed89",
    }, "offline_note": "read from the local copies of the files uploaded to Zenodo (md5 pinned), not downloaded from "
                       "the record; files, title, description and publication time not yet checked against the Zenodo "
                       "API"},
}

# Status vocabulary (README, "Status"). Entries are never deleted.
STATUS_VOCAB = ("candidate", "submitted", "published", "confirmed", "refuted")

# Per entry: status, RNAAS DOI and ADS link (empty until published), and the CSV's
# original rnaas_status text, kept as it was.
STATUS = {
    "3798": ("submitted", "", "", "submitted (AAS84493)"),
    "2092": ("submitted", "", "", "submitted (AAS84504)"),
    "3557": ("submitted", "", "", "submitted (AAS84515)"),
    "A": ("submitted", "", "", "submitted (AAS84556)"),
    "B": ("submitted", "", "", "submitted (AAS84556)"),
    "C": ("submitted", "", "", "submitted (AAS84556)"),
    "D": ("submitted", "", "", "submitted (AAS84556)"),
    "tic398": ("submitted", "", "", "submitted (AAS84595)"),
    "tic178": ("candidate", "", "", "none"),
    "2436": ("submitted", "", "", "submitted (AAS84775)"),
    "343331": ("submitted", "", "", "submitted (AAS84775)"),
    "3495": ("submitted", "", "", "submitted (AAS84775)"),
    "6012": ("submitted", "", "", "submitted (AAS84775)"),
    "v2874": ("submitted", "", "", "submitted (AAS84640)"),
    "etv": ("submitted", "", "", "submitted (AAS84683)"),
    "e17": ("submitted", "", "", "submitted (AAS84773)"),
    "etv2": ("submitted", "", "", "submitted (AAS84772)"),
    "rveph": ("submitted", "", "", "submitted (AAS84777)"),
    "etv3": ("candidate", "", "", "none"),
    "rvephadd": ("candidate", "", "", "none"),
    "rvephadd2": ("candidate", "", "", "none"),
    # 19 Dec 2026: AAS returned AAS85356 (findings.csv and values.json updated that day; the text kept here so a
    # regeneration keeps it)
    "elswr": ("submitted", "", "", "returned by AAS 19 Dec 2026 (AAS85356; AAS now allows one active submission per "
                                   "author); to be resubmitted"),
    "bafe": ("candidate", "", "", "none"),
    "drop": ("candidate", "", "", "none"),
    "acc": ("candidate", "", "", "none"),
    "rvt": ("candidate", "", "", "none"),
    "eph": ("candidate", "", "", "none"),
    "pf": ("candidate", "", "", "none"),
    "ephrv": ("candidate", "", "", "none"),
    "tic137": ("candidate", "", "", "none"),
    "mcapse": ("candidate", "", "", "none"),
    "mctilt": ("candidate", "", "", "none"),
    "rvnoise": ("candidate", "", "", "none"),
    "poos": ("candidate", "", "", "none"),
}
# Reason for a refuted entry (README, "Status"); empty while none is refuted.
REFUTED_REASON = {}

PUBLISHED_UTC = {"3798": "2026-12-04", "2092": "2026-12-04", "3557": "2026-12-04", "trackb": "2026-12-05",
                 "tic398": "2026-12-05",
                 # A FILE_RECORDS entry is checked against the UTC time the record went live (the API's
                 # "created"): 24873406 went live 2026-12-06 03:58 UTC; its metadata date is 2026-12-05.
                 "tic178": "2026-12-06",
                 # 24905796 went live 2026-12-06 20:38 UTC.
                 "dcn": "2026-12-06",
                 # 24907339 went live 2026-12-06 21:33 UTC (its version 2, 25307550, on 2026-12-16: FILE_RECORDS).
                 "v2874": "2026-12-06",
                 # 24946743 went live 2026-12-07 18:11 UTC (its version 2, 25307447, on 2026-12-16: FILE_RECORDS).
                 "etv": "2026-12-07",
                 # 24956918 went live 2026-12-07 22:38 UTC.
                 "e17": "2026-12-07",
                 # 24961410 went live 2026-12-08 02:32 UTC (its version 2, 25244484, on 2026-12-15: FILE_RECORDS).
                 "etv2": "2026-12-08",
                 # 24969301 went live 2026-12-08 (about 09:16 UTC).
                 "rveph": "2026-12-08",
                 # 24972171 went live 2026-12-08 11:23 UTC.
                 "etv3": "2026-12-08",
                 # 24974694 went live 2026-12-08 13:07 UTC.
                 "rvephadd": "2026-12-08",
                 # 24988002 went live 2026-12-08 22:07 UTC.
                 "rvephadd2": "2026-12-08",
                 # 25104359 went live 2026-12-11 20:07 UTC (its version 2, 25295652, on 2026-12-16: FILE_RECORDS).
                 "elswr": "2026-12-11",
                 # 25115951 went live 2026-12-12 07:57 UTC.
                 "bafe": "2026-12-12",
                 # 25142658 went live 2026-12-13 04:15 UTC.
                 "drop": "2026-12-13",
                 # 25178891 went live 2026-12-14 about 06:17 UTC.
                 "acc": "2026-12-14",
                 # 25192410 went live 2026-12-14 12:45 UTC.
                 "rvt": "2026-12-14",
                 # 25210453 went live 2026-12-14 20:16 UTC.
                 "eph": "2026-12-14",
                 # 25228243 went live 2026-12-15 08:08 UTC.
                 "pf": "2026-12-15",
                 # 25551665 went live 2026-12-23 04:41 UTC.
                 "ephrv": "2026-12-23",
                 # 25830632 went live 2026-12-31 10:30 UTC.
                 "tic137": "2026-12-31",
                 # 25860877 went live 2027-01-01 07:47 UTC.
                 "mcapse": "2027-01-01",
                 # 25892460 went live 2027-01-02 08:07 UTC, 25892569 at 08:12, 25892825 at 08:25 UTC.
                 "mctilt": "2027-01-02", "rvnoise": "2027-01-02", "poos": "2027-01-02"}

# Errata published in a record's description (Zenodo), quoted on that entry: the note shown, and the phrases of the
# published description it rests on (checked online).
ERRATA = {
    k: {"note": "Erratum 8 Dec 2026: the G_mag column holds the Gaia RVS magnitude (grvs_mag), not G; no result affected "
                "(Zenodo description updated)",
        "desc_phrases": ["Erratum (8 December 2026): the column G_mag in the candidates CSV holds the Gaia DR4 RVS "
                         "magnitude ( grvs_mag ; external_apparent_grvs where grvs_mag is missing), not the Gaia G "
                         "magnitude as the columns file states. No result is affected."]}
    for k in ("rveph", "rvephadd")}
# The second eclipse-timing record, corrected in version 2 (15 December 2026): the findings.csv erratum as approved, and
# the phrases of the version-2 description it rests on.
ERRATA["etv2"] = {
    "note": "2026-12-15 independence re-check: 11 of 20 systems were timed on Gaia-calibrated photometry (TESS PDCSAP / "
            "QLP; ASAS-SN zero points from Refcat2, built in part on Gaia DR2), and 4 second looks used Gaia DR4 epoch "
            "times. Re-measured without them, 2 keep their grade (Gaia DR3 5358482291789322112, HD 226957). The lead "
            "ATO J353.2465+59.8350 drops to MARGINAL. ZTF J220636.26+664433.7 and TIC 306256367 lose PASS only when "
            "the Gaia DR4 times are removed, and 6 others grade FAIL. A power check finds 2 of the 9 in tension with "
            "the published orbit and 7 inconclusive. The 9 own-FFI systems are unaffected. For 9 of the 20 systems the "
            "timing confirmation is not independent of Gaia."
            " 2027-01-01 correction (wording only): where the record says that the third star \"dominates the light\" "
            "(label LUMINOUS_TERTIARY_DOMINANT), read: the photocentre lies on the third star's side of the barycentre, "
            "so its share of the light exceeds its share of the mass; where it says that the pair dominates the light "
            "(label LUMINOUS), read: the photocentre stays on the pair's side; neither shows which of the two gives more "
            "light; all numbers, fits and grades are unchanged (Zenodo description updated).",
    "desc_phrases": [
        "Correction (wording only, 1 January 2027).",
        "the photocentre lies on the third star's side of the barycentre, which means that the third star's share of "
        "the light exceeds its share of the mass.",
        "the photocentre stays on the pair's side. Neither shows which of the two gives more light.",
        "The labels rest on the timing amplitude and the shift of the photocentre in eclipse together, not on the "
        "shift alone. All numbers, fits and grades are unchanged.",
        "Note added 15 December 2026 (independence of the timing evidence). For 11 of the 20 systems, the eclipse "
        "times were measured on photometry calibrated with Gaia.",
        "whose zero points are set with the ATLAS Refcat2 catalogue, built in part on Gaia DR2 photometry. Four second "
        "looks also used eclipse times measured in Gaia DR4 epoch photometry, the same mission as the orbits tested",
        "The other 9 systems use only my own photometry of the TESS full-frame images and are not affected.",
        "ATO J353.2465+59.8350, the lead system, drops to MARGINAL (scramble p 0.0135).",
        "Without those times they drop to WATCH and FAIL",
        "so this is tension with the published orbits.",
        "so their failures are inconclusive.",
        "For these nine systems, the eclipse-timing confirmation stated in this record does not hold on "
        "Gaia-independent data.",
    ]}
# The first eclipse-timing record and the V2874 Cyg record, each corrected in version 2 (16 December 2026): the
# findings.csv erratum as approved, and the phrases of the version-2 description it rests on.
ERRATA["etv"] = {
    "note": "2026-12-16 independence re-check: the timing used Gaia-calibrated photometry (TESS PDCSAP / QLP; ASAS-SN "
            "zero points from Refcat2, built in part on Gaia DR2). Re-measured without Gaia calibration (TESS SAP / own "
            "FFI; ASAS-SN raw counts with a comparison-star ensemble), 12 of 16 keep their grade, including the lead "
            "V489 Cep (CRTS J100529.4-144406 with a 2.97-sigma amplitude shift). TYC 9184-344-1, TIC 355702950 and "
            "TIC 684956744 drop to MARGINAL, and the amplitude of TIC 464199693 moves by 3.04 sigma; a power check finds "
            "the first two inconclusive; the last two miss narrowly on data that would usually have confirmed them "
            "(82-98 % and 96-100 % of simulations). 7 of 9 tier-A systems keep their confirmation."
            " 2027-01-01 correction (wording only): where the record says that the third star \"dominates the light\" "
            "(label LUMINOUS_TERTIARY_DOMINANT), read: the photocentre lies on the third star's side of the barycentre, "
            "so its share of the light exceeds its share of the mass; where it says that the pair dominates the light "
            "(label LUMINOUS), read: the photocentre stays on the pair's side; neither shows which of the two gives more "
            "light; all numbers, fits and grades are unchanged (Zenodo description updated).",
    "desc_phrases": [
        "Correction (wording only, 1 January 2027).",
        "the photocentre lies on the third star's side of the barycentre, which means that the third star's share of "
        "the light exceeds its share of the mass.",
        "the photocentre stays on the pair's side. Neither shows which of the two gives more light.",
        "The labels rest on the timing amplitude and the shift of the photocentre in eclipse together, not on the "
        "shift alone. All numbers, fits and grades are unchanged.",
        "Note added 16 December 2026 (independence of the timing evidence). The eclipse times in this record were "
        "measured on photometry calibrated with Gaia.",
        "whose zero points are set with the ATLAS Refcat2 catalogue, which is built in part on Gaia DR2 photometry. I "
        "re-measured all 16 systems without Gaia-based calibration.",
        "The TESS times come from simple-aperture (SAP) flux or my own photometry of the full-frame images (314 "
        "sectors). The ASAS-SN times come from the raw counts, normalised image by image with 3-6 comparison stars "
        "chosen from 2MASS.",
        "The lead system V489 Cep and ten others keep their grade and amplitude:",
        "CRTS J100529.4-144406 keeps its grade, with an amplitude 2.97 sigma larger",
        "TYC 9184-344-1 and TIC 355702950 drop from PASS to MARGINAL",
        "so these two failures are inconclusive.",
        "TIC 684956744 drops to MARGINAL (scramble p 0.0110). The Gaia-free data would have confirmed it in 82-98 % of "
        "simulations",
        "TIC 464199693 keeps PASS, but its amplitude moves by 3.04 sigma",
        "The Gaia-free data would have kept it in 96-100 % of simulations",
        "TIC 684956744 and TIC 464199693 are tier-A systems, so 7 of the 9 tier-A systems keep their confirmation.",
    ]}
ERRATA["v2874"] = {
    "note": "2026-12-16 independence re-check: the timing used Gaia-calibrated photometry (TESS QLP; ASAS-SN zero "
            "points from Refcat2, built in part on Gaia DR2) and 5 Gaia DR4 G times. The orbit is unchanged with "
            "own-FFI TESS times and without the G times, and the Gaia-free TESS times give A = 690 +- 29 s at the "
            "published shape. On fully Gaia-free photometry the period, eccentricity and periastron are not recovered "
            "(a power check finds this inconclusive). A pre-registered test on new Gaia-free WISE / NEOWISE photometry "
            "(23 visits, 2010-2024) confirms the predicted signal at the published shape (A = 752 +- 69 s; 687 +- 44 s "
            "without two discrepant 2010 visits); it does not fix the period, so the match to the DR4 astrometric orbit "
            "is not an independent confirmation.",
    "desc_phrases": [
        "Note added 16 December 2026 (independence of the eclipse-timing orbit). The eclipse times behind the "
        "light-travel-time orbit were measured on photometry calibrated with Gaia.",
        "The sources are TESS QLP light curves, deblended with the TESS Input Catalog (built on Gaia DR2);",
        "and ASAS-SN Sky Patrol V3 light curves, whose zero points are set with the ATLAS Refcat2 catalogue, built in "
        "part on Gaia DR2 photometry. Five of the 42 times also come from Gaia DR4 epoch photometry.",
        "With the TESS times re-measured on my own full-frame-image photometry, the orbit is unchanged:",
        "Without the five Gaia DR4 times, it is also unchanged:",
        "With the published orbit shape held fixed, the Gaia-free TESS times alone give A = 690 +- 29 s.",
        "With every Gaia-dependent input removed, the published fitting code finds no acceptable orbit:",
        "The failure is therefore inconclusive: the Gaia-free data neither confirm nor contradict the published orbit.",
        "WISE and NEOWISE observed V2874 Cyg in 23 visits between 2010.3 and 2024.3;",
        "the 46 WISE eclipse times give a light-travel-time amplitude of 752 +- 69 s (10.9 sigma)",
        "Without them, the WISE visits of 2014-2024 give 687 +- 44 s.",
        "They do not by themselves fix the period:",
        "The match between the timing orbit and the Gaia DR4 astrometric orbit is therefore still not confirmed "
        "independently of Gaia:",
    ]}
# The Roman and TESS out-of-sample records, each with a note added to its published description on 16 December 2026
# (metadata only: same DOI, files, title and dates): the findings.csv erratum as approved, and the phrases of the
# published description it rests on.
ERRATA["acc"] = {
    "note": "2026-12-16 correction: the code subtracted a small bias correction where it should have added it; re-run "
            "with only that sign changed: Z 7.0 -> 7.2, f 0.053 (0.040-0.066) -> 0.054 (0.041-0.068), perfect-model "
            "score 0.73 -> 0.74, over-extrapolation about 14 times (11-19) -> (11-18), Kepler-law rho 0.71 (0.54-0.88) "
            "-> 0.72 (0.55-0.89); shifts of 0.2 standard errors or less for these values; the secondary test with "
            "the acceleration alone moves from Z 3.7 to 4.4 (0.7 standard errors; added 2027-01-01); verdict, gates and "
            "claims unchanged; the published files reproduce as they are (Zenodo description updated)",
    "desc_phrases": [
        "Correction (16 December 2026). The code subtracted a small bias correction where it should have added it.",
        "I re-ran the frozen analysis with only that sign changed. The verdict, every gate and every claim stay the "
        "same.",
        "The numbers move by 0.2 standard errors or less; the published Z and f were slightly conservative.",
        "The original files reproduce byte for byte from the code in this record, so I have left them as they are.",
        "Z (residuals along d) 7.0 7.2",
        "f, fraction of d along d (95% interval) 0.053 (0.040-0.066) 0.054 (0.041-0.068)",
        "perfect-model score (post hoc) 0.73 0.74",
        "over-extrapolation about 14 times (11-19) about 14 times (11-18)",
        "ρ, Kepler-law prior 0.71 (0.54-0.88) 0.72 (0.55-0.89)",
        "Addition (1 January 2027). One secondary value in the result file moves by more than 0.2 standard errors. For "
        "the acceleration alone, without its derivative",
        "Z changes from 3.7 to 4.4 and the realised share from 0.11 (0.05-0.17) to 0.13 (0.07-0.19), or 0.7 standard "
        "errors.",
        "The note in this record does not use this value, and the conclusions do not change.",
    ]}
ERRATA["eph"] = {
    "note": "2026-12-16 longer-horizon check (pre-registered): on 155 Gaia DR4 EBs not used here, in TESS data "
            "(Aug-Dec 2024), 6.3-8.4 yr after the DR4 epochs, 131 of 147 timed systems fell within 0.05 cycle (89.1%, "
            "exact 95% interval 82.9-93.6%) and 14 of 147 were gross misses (9.5%), below this record's 96.8% and "
            "4.1%; the loss is at P < 1 d; the DR4 periods still fold these systems; the 4-5 yr result is not "
            "re-tested or contradicted; post hoc, \"pull widths do not grow\" holds only to about 1,900 d; no file "
            "changes (Zenodo description updated); 2027-01-01 correction: 6,443 systems had never been examined before, "
            "not 6,446 (star identifiers rounded in one list); share within 0.05 cycle 97.11% instead of 97.08%; no other "
            "value changes except the related counts of earlier looks (Zenodo description updated)",
    "desc_phrases": [
        "Longer-horizon check (16 December 2026). After posting, I tested this record's predictions further ahead "
        "than it did: on 155 Gaia DR4 eclipsing binaries it never used, in TESS data from August–December 2024, "
        "6.3–8.4 years after the DR4 reference dates (this record tested 4–5 years).",
        "131 of 147 timed systems fell within 0.05 cycle of the prediction (89.1 %, 95 % interval 82.9–93.6 %), and "
        "14 of 147 (9.5 %) missed badly, against 96.8 % and 4.1 % here, so the check's pre-registered thresholds "
        "were not met.",
        "The shortfall is in binaries with periods under 1 day; the Gaia periods still fit these systems.",
        "Looking back at this record's own data (post hoc), the same short-period systems also drift after about 5 "
        "years, so the statement that errors do not grow with time holds only up to about 1,900 days.",
        "The 4–5 year result itself is not contradicted, and no file in this record changes.",
        "Correction (one count, 1 January 2027). The number of systems that had never been examined before is 6,443, "
        "not 6,446. One list of earlier looks was read with rounded star identifiers, so three systems were counted by "
        "mistake.",
        "Of the 6,443, 97.11 % (6,257) fall within 0.05 cycle;",
        "The main results and the conclusions do not change, and the files stay as they are.",
    ]}
# The TIC 178484144 record: a correction in its description (metadata only: same DOI, files, title and dates).
ERRATA["tic178"] = {
    "note": "2027-01-02 correction: the \"unexplained excess scatter\" in the Gaia DR4 velocities that the record reports "
            "(p = 6e-15) comes mostly from one of 45 transits, which Gaia marks invalid; the 44 valid transits scatter by 7.5 "
            "km/s for a mean error of 6.9 (p = 3.9e-4, common at this brightness); the companion limit is unchanged: it "
            "already excluded that transit (Zenodo description updated)",
    "desc_phrases": [
        "the \"unexplained excess scatter\" in the Gaia DR4 velocities (p = 6e-15) comes mostly from one of 45 transits, which "
        "Gaia marks invalid. The 44 valid transits scatter by 7.5 km/s for a mean error of 6.9 (p = 3.9e-4, common at this "
        "brightness). The companion limit is unchanged: it already excluded that transit.",
    ]}

# Notes added to a record's published description after publication (Zenodo), quoted on that entry after any
# erratum: the note shown, and the phrases of the published description it rests on (checked online).
NOTES_ADDED = {
    "rvephadd": {"note": "Note added 14 Dec 2026: %s" % (
                     "TOI-3606.01 was independently classed as a likely false positive by statistical validation in "
                     "Piccinini et al. (2026, arXiv:2611.20785), posted before this record; the anti-phase Gaia DR4 "
                     "RVs give a dynamical reason, an eclipsing binary (Zenodo description updated)"),
                 "desc_phrases": ["Note added (14 December 2026): TOI-3606.01 was independently classed as a likely "
                                  "false positive by statistical validation in Piccinini et al. (2026, "
                                  "arXiv:2611.20785), posted before this record. The Gaia DR4 epoch radial velocities "
                                  "reported here, which vary in anti-phase at the TOI period, give a dynamical reason: "
                                  "an eclipsing binary."]},
    # 23 December 2026 (metadata only: same DOI, version 1, files unchanged). "mark": the README table cell that
    # carries a marker; "in_csv": the note is also appended to the row's erratum column in findings.csv.
    "rveph": {"note": "Note added 23 Dec 2026: %s" % (
                  "TOI-860.01: its 45 Gaia DR4 epoch velocities scatter by 39 km/s rms against errors of about 4 km/s; "
                  "the outlier mixture used in the record set aside 16 of them, and K = 49.45 ± 1.58 km/s was fitted "
                  "to the rest; with a per-star jitter term instead, the same epochs give K = 13 km/s (1 sigma range "
                  "5-22) and no significant signal at the TESS period (false-alarm probability 0.17), as also found by "
                  "Semedo (2026, doi:10.5281/zenodo.25358426); the velocities of TOI-860 are variable, but its "
                  "amplitude and companion mass at the TESS period are not secured; for other high-scatter stars in "
                  "the table the amplitude also depends on the noise model (e.g. TOI-3413: 80 vs 55 km/s), and their "
                  "detections stand (Zenodo description updated)"),
              "mark": {"TOI-860": "(not secured: note added 23 Dec 2026)"}, "in_csv": True,
              # the published description as gen_tables.py reads it: tags dropped, so "km s<sup>-1</sup>" reads
              # "km s -1"; "&plusmn;", "&sigma;" and "&ndash;" are unescaped
              "desc_phrases": ["Note added (23 December 2026): TOI-860.01. Its 45 DR4 epoch velocities scatter by 39 "
                               "km s -1 rms against errors of about 4 km s -1 ; the outlier mixture used here set aside "
                               "16 of them, and K = 49.45 ± 1.58 km s -1 was fitted to the rest.",
                               "With a per-star jitter term instead, the same epochs give K = 13 km s -1 (1σ range "
                               "5–22) and no significant signal at the TESS period (false-alarm probability 0.17), as "
                               "also found by Semedo (2026, doi:10.5281/zenodo.25358426).",
                               "The velocities of TOI-860 are variable, but its amplitude and companion mass at the "
                               "TESS period are not secured.",
                               "For other high-scatter stars in the table the amplitude also depends on the noise model "
                               "(e.g. TOI-3413: 80 vs 55 km s -1 ); their detections stand."]},
}

# ---------------------------------------------------------------- dark companions
# {Macro} is replaced by the value printed in that package's note/numbers.tex.
DARK = [
    {
        "key": "3798",
        "source_id": "3798169910636154368",
        "G": "PaG",
        "mass": ("PfMtwo", "PfMoneS", "PfMtwoHi", "PfMtwoSrob"),
        "mass_note": "the 2-sigma bound allows extra LAMOST error",
        "period": ("PfP", "PfeP", None),
        "period_basis": "joint fit of Gaia epoch astrometry and radial velocities",
        "summary": "M2 = {PfMtwo} Msun dark companion, {PfP}-d orbit, metal-poor halo dwarf",
        "host": "metal-poor halo dwarf, [Fe/H] = {PaFeH} (LAMOST), M1 = {PaMoneIso} ± {PaeMoneIso} Msun",
        "caveat": "the companion is not detected; K1's precision rests on {PfNmrs} LAMOST spectra; "
                  "a {PfPhot} mmag scan-angle signal in G is unexplained",
        "anchors": ["The companion has not been detected",
                    "The precision of K1 rests on the {PfNmrs} LAMOST MRS coadds",
                    "Unexplained photometric signal",
                    "varies with scan angle by about {PfPhot} mmag",
                    "is a metal-poor halo dwarf"],
        # Not from the package: earlier reports found after the record went live (added to this list on
        # 2026-12-07); fixed text, kept here so that a regeneration keeps it.
        "earlier": "first reported as a dark-companion candidate by Paliwal 2026, Zenodo doi:10.5281/zenodo.24773378 "
                   "(public 2026-12-03 07:55 UTC, about 22 h before this record), and independently by Kadlec 2026, "
                   "doi:10.5281/zenodo.24805011 (2026-12-04 06:01 UTC); this record is an independent analysis "
                   "(epoch-level joint fit, LAMOST/DESI velocities, mass bound) with consistent values and claims no "
                   "priority",
        # The disclosure appended to the record's published description on 13 December 2026 (wording-only edit; same
        # DOI and publication date), checked online and added to the earlier mentions in the record's own words.
        "disclosure": "Disclosure (added 13 December 2026): a public self-lensing search sample (GitHub "
                      "derek/transit-trials, searches/TTS-0153, committed 2 December 2026) included this source among "
                      "679 Gaia DR4 orbits selected as having a dark partner.",
        "caption": "The Gaia DR4 single-lined spectroscopic orbit with the LAMOST and DESI DR1 radial velocities.",
    },
    {
        "key": "2092",
        "source_id": "2092824730262458496",
        "G": "QbG",
        "mass": ("QbMtwoC", "QbMtwoCLo", "QbMtwoCHi", "QbMtwoCB"),
        "mass_note": "bias-corrected parallax; the raw parallax gives {QbMtwo} Msun, above {QbMtwoB} at 2 sigma",
        "period": ("QbPdpac", "QbePdpac", "QbPyrDpac"),
        "period_basis": "Gaia DR4 catalogue orbit",
        "summary": "M2 = {QbMtwoC} Msun dark companion, {QbPyrDpac}-yr astrometric orbit, G dwarf",
        "host": "G dwarf at {QbDist} pc, M1 = {QbMoneLo}-{QbMoneHi} Msun",
        "caveat": "no spectrum yet, and M1 is the largest systematic; the Gaia radial-velocity test is only a marginal pass",
        "anchors": ["M1 is the largest systematic", "The velocity check is marginal", "no spectrum yet",
                    "is a G dwarf at {QbDist} pc"],
        # The disclosure appended to the record's published description on 13 December 2026 (wording-only edit; same
        # DOI and publication date), checked online and given as the earlier mentions in the record's own words.
        "disclosure": "Disclosure (added 13 December 2026): before Gaia DR4, a public GitHub repository "
                      "(danielJAmoils/gaia-dark-companions, file phase2/giant_mass_pre_dr4.csv, committed 27 November "
                      "2026) listed this source among about 1,344 Gaia DR3 orbits with an inferred dark-companion mass "
                      "of at least 1.4 solar masses, to be tested with DR4. The result in this record rests on the Gaia "
                      "DR4 orbit and mass.",
        "caption": "Left: the photocentre orbit from the Gaia DR4 epoch astrometry (DPAC's orbit dashed). "
                   "Right: the Gaia epoch radial velocities, the joint fit and the dark-companion model.",
    },
    {
        "key": "3557",
        "source_id": "3557553645007308800",
        "G": "QcG",
        "mass": ("QcMtwo", "QcMtwoLo", "QcMtwoHi", "QcMtwoB"),
        "mass_note": "bias-corrected parallax",
        "period": ("QcPd", "QcePd", "QcPyr"),
        "period_basis": "fit of Gaia DR4 epoch astrometry",
        "summary": "M2 = {QcMtwo} Msun astrometry-only dark companion, {QcPyr}-yr orbit, metal-poor dwarf",
        "host": "metal-poor dwarf at about {QcDist} pc, M1 = {QcMoneLo}-{QcMoneHi} Msun",
        "caveat": "astrometry alone: no radial velocity supports it yet; the mass lies at the "
                  "white-dwarf / neutron-star boundary",
        "anchors": ["No radial velocity of any kind supports it",
                    "The mass lies at the white-dwarf / neutron-star boundary",
                    "is a metal-poor dwarf at about {QcDist} pc"],
        "caption": "Left: the photocentre orbit from the Gaia DR4 epoch astrometry (DPAC's orbit dashed). "
                   "Right: the radial-velocity change predicted for a dark companion (median and band).",
    },
]

# ---------------------------------------------------------------- microlensing events
# The precision every event needs, from the note's "Tests" paragraph: "Each event needs
# years of 0.1 mas astrometry around closest approach". The package README states the
# same 0.1 mas threshold for the shifts (checked below).
PRECISION_MAS = "0.1"

EVENTS = [
    {
        "ev": "A", "rows": "inputs/record/evidence/trackB_record_events.csv",
        "lens_class": "white-dwarf candidate (photometric)",
        "summary": "closest approach {QbAIso}; white-dwarf candidate lens",
        "shift": ("QbASh", "QbAShLo", "QbAShHi"), "shift_note": "",
        "surv": ("QbASurvTwo", "QbASurvFive"),
        "window": "years around closest approach; start before {QbAStart}",
        "how": "0.1 mas astrometry of the source (G = {QbAGs}) for years around closest approach, "
               "starting the baseline before {QbAStart}; the lens (G = {QbAGl}) is {QbADmin} mas away "
               "at closest approach.",
        "anchors": ["start the baseline before {QbAStart}", "The source is G = {QbAGs}, and the lens (G = {QbAGl}) "
                    "is {QbADmin} mas away at closest approach"],
    },
    {
        "ev": "B", "rows": "inputs/record/evidence/trackB_record_events.csv",
        "lens_class": "white-dwarf candidate (photometric)",
        "summary": "closest approach {QbBIso}; white-dwarf candidate lens",
        "shift": ("QbBSh", "QbBShLo", "QbBShHi"), "shift_note": "",
        "surv": ("QbBSurvTwo", "QbBSurvFive"),
        "window": "years around closest approach",
        "how": "0.1 mas astrometry around closest approach; the source is faint (G = {QbBGs}), "
               "a task for JWST or a 30-m class telescope.",
        "anchors": ["the source is faint (G = {QbBGs}), a task for JWST or a 30-m class telescope"],
    },
    {
        "ev": "C", "rows": "inputs/record/evidence/trackB_record_events.csv",
        "lens_class": "undecided",
        "summary": "closest approach {QbCIso}; lens class undecided",
        "shift": ("QbCShFloor", "QbCShBlLo", "QbCShBlHi"),
        "shift_note": "blended light centroid, at the 0.07 Msun floor",
        "surv": None,
        "window": "around closest approach",
        "how": "The pair is unresolved (d_min = {QbCDmin} ± {QbCDsig} mas): centroid astrometry near closest "
               "approach; deeper red photometry or a spectrum for the lens class; new astrometry to refine d_min.",
        "anchors": ["At the 0.07 Msun floor the blended shift is {QbCShFloor} mas ({QbCShBlLo}-{QbCShBlHi})",
                    "centroid astrometry near closest approach; deeper red photometry or a spectrum for the class; "
                    "new astrometry to refine d_min",
                    "the pair is unresolved"],
    },
    {
        "ev": "D", "rows": "inputs/record/evidence/eventD_20261204/eventD_dr4_row.csv",
        "lens_class": "M dwarf with a co-moving primary",
        "summary": "closest approach {QbDIso}; M-dwarf lens",
        "shift": ("QbDShThree", "QbDShAdLo", "QbDShAdHi"),
        "shift_note": "range for ±{QbDMadopt} % in lens mass",
        "surv": ("QbDSurvTwo", "QbDSurvFive"),
        "window": "years around closest approach",
        "how": "The lens is {QbDdG} mag brighter than the source (G = {QbDGs}) and must be resolved at "
               "{QbDDmin} mas: an unresolved measurement keeps only {QbDKeepPct} % of the shift. "
               "Graded of low practical value.",
        "anchors": ["The lens is {QbDdG} mag brighter than the source (G = {QbDGs}). It must be resolved at {QbDDmin} mas",
                    "An unresolved measurement keeps only {QbDKeepPct} % of the shift",
                    "We grade this event of low practical value",
                    "We adopt +-{QbDMadopt} %, which gives {QbDShAdLo}-{QbDShAdHi} mas"],
    },
]
EVENT_ANCHORS = ["Lens (Gaia DR4 = DR3 id)", "the shift passes 0.1 mas"]

# ---------------------------------------------------------------- eclipsing binaries
# Position and G come from the package's Gaia DR4 row (gaia_dr4/gaia_source.csv); the note
# prints no G, so G is phot_g_mean_mag rounded to 0.01 mag. Everything else is a macro of
# the package's note/numbers.tex.
EBS = [
    {
        "key": "tic398",
        "source_id": "3518575511126138240",
        "tic": "398268505",
        "summary": "eclipsing M-dwarf pair, P = {TqP} d, e = {Tqecc}, in a hierarchical triple "
                   "({TqPout}-d Gaia DR4 outer orbit)",
        "what": "eclipsing M-dwarf pair in a triple, {TqP} d",
        "pair": "two M dwarfs eclipsing every {TqP} ± {TqeP} d (sidereal period); e = {Tqecc} ± {Tqeecc}",
        "timing": "the eclipses drift apart by {TqRate} ± {TqeRate} min/yr, mainly through a falling eccentricity "
                  "(de/dt = ({TqEdot} ± {TqeEdot}) × 10^-3 per yr)",
        "third": "a light-travel-time effect of semi-amplitude {TqAltte} ± {TqeAltte} min on the {TqPout}-d "
                 "Gaia DR4 astrometric orbit makes it a hierarchical triple; the third body gives light of its own",
        "distance": "{TqDist} pc (Gaia DR4 parallax {TqPlx} mas)",
        "period_basis": "sidereal period of the eclipsing pair, from TESS eclipse timing",
        "caveat": "no masses are measured; the light-travel-time amplitude leans most on the 2026 TESS visit "
                  "(sector 101), whose QLP time stamps were repaired ({TqAltteNo} ± {TqeAltteNo} min without it); "
                  "no usable radial velocities",
        "anchors": ["is an M dwarf {TqDist} pc away (Gaia DR4 parallax {TqPlx} mas)",
                    "Sidereal period {TqP} +/- {TqeP} d",
                    "e = {Tqecc} +/- {Tqeecc}",
                    "The secondary moves against the primary by {TqRate} +/- {TqeRate} min/yr",
                    "the fit gives de/dt = ({TqEdot} +/- {TqeEdot}) x 10^-3 /yr",
                    "a light-travel-time effect (LTTE) of semi-amplitude {TqAltte} +/- {TqeAltte} min",
                    "along the {TqPout}-d astrometric orbit that Gaia DR4 publishes for the star",
                    "so the third body gives light of its own",
                    "No masses are measured", "No usable radial velocities exist",
                    "the LTTE leans on sector 101", "(2019, 2021, 2023, 2025, 2026)",
                    "sector 101, the repaired sector",
                    "QLP sector 101 (v01) carries a known barycentric-time error",
                    "the amplitude is {TqAltteNo} +/- {TqeAltteNo} min without sector 101"],
        "caption": "(a) The eclipses on the sector-63 depth scale (grey: data; black: 6-min means; colour: model). "
                   "(b) Eclipse times, light-travel-time effect removed, against a linear ephemeris, with the model. "
                   "(c) Sector-mean residuals from the binary model, with the fitted light-travel-time effect "
                   "(green: median, 68 % band) and the one a dark tertiary would cause (dotted).",
    },
]
EB_KIND = "eclipsing binary in a hierarchical triple"

# ---------------------------------------------------------------- transiting-companion candidates
# Every value is captured from a phrase of the record's published README.md or vetting_summary.md:
# in "capture", {name} stands for a number and {name:kind} for a token of CAPTURE[kind]; each phrase
# must be found (whitespace-flattened), or the run stops. The output texts then use {name}. The
# record gives the position to 5 decimals with no epoch; it is labelled J2000, and checked to lie
# within 1 arcsec of the record's own 2MASS (J2000) designation.
TRANSITS = [
    {
        "key": "tic178",
        "source_id": "3045485305853841536",
        "tic": "178484144",
        "capture": [
            ("vetting_summary.md", "TIC {tic:int} = Gaia DR3 / DR4 {gaia:int} = {tmass:twomass} (RA {ra}, Dec {dec}; "
                                   "V {vmag}, Gaia G {gmag}, TESS T {tmag})"),
            ("README.md", "TESS sectors {sectors:list} show a {depth} +- {depth_e} ppm (QLP; adopted pipeline "
                          "systematic +{dsys_hi} / -{dsys_lo} ppm), {dur}-h transit-like dip every {P} +- {Pe} d "
                          "(T_mid {tmid} +- {tmid_e} BJD_TDB)"),
            ("README.md", "On the adopted host (R* {rstar} +- {rstar_e} Rsun, M* {mstar} +- {mstar_e} Msun) the "
                          "companion is about {rp_about} RJ ({rp} +- {rp_e} RJ; {rp_lo}-{rp_hi} RJ across the depth "
                          "systematic): an inflated hot Jupiter or a {ms_lo}-{ms_hi} Msun star."),
            ("README.md", "a ~{p05} ppm ({p05_sig} sigma) dip at phase 0.5 in sectors {p05_in:list} "
                          "(absent in sector {p05_out:int})"),
            ("README.md", "a bound companion seen in the Gaia DR4 astrometry ({acc_sig} sigma acceleration)"),
            ("README.md", "and Gaia RVS epochs (K {rvs_k} +- {rvs_ke} km/s) that disfavour, but do not rule out, "
                          "a stellar companion"),
            ("vetting_summary.md", "the TIC value ({teff_tic} K) is wrong; GALAH DR4 {teff} K,"),
            ("vetting_summary.md", "Parallax {plx} +- {plx_e} mas, no zero-point correction (adopted: {dist_kpc} kpc;"),
            ("vetting_summary.md", "transit fit | P {P} +- {Pe} d; T_mid {tmid} +- {tmid_e} BJD_TDB"),
        ],
        "anchors": [
            ("README.md", "a transiting-companion candidate (giant planet or low-mass star) on an evolved F star"),
            ("README.md", "unverified by spectroscopy"),
            ("README.md", "It is not a TOI or a CTOI, and it is not a confirmed or validated planet"),
            ("README.md", "a phase-folded TESS light curve per sector with the fit and the phase-0.5 window (Figure 1)"),
            ("vetting_summary.md", "agree on a ~6100 K evolved F star"),
            ("vetting_summary.md", "batman + emcee on QLP SAP_FLUX (quality 0), S7 + S33 + S87"),
            ("vetting_summary.md", "A bound companion exists"),
        ],
        "ephemeris": "ephem_178484144_2026-27.csv",
        "summary": "transiting companion of about {rp_about} RJ (inflated hot Jupiter or {ms_lo}-{ms_hi} Msun star), "
                   "P = {P} d, on an evolved F star",
        "what": "transiting companion (~{rp_about} RJ giant planet or low-mass star), {P} d",
        "transit": "a {depth} ± {depth_e} ppm (QLP; adopted pipeline systematic +{dsys_hi} / -{dsys_lo} ppm), "
                   "{dur}-h transit-like dip every {P} ± {Pe} d (T_mid {tmid} ± {tmid_e} BJD_TDB) in TESS "
                   "sectors {sectors}",
        "companion": "about {rp_about} RJ ({rp} ± {rp_e} RJ; {rp_lo}-{rp_hi} RJ across the depth systematic): "
                     "an inflated hot Jupiter or a {ms_lo}-{ms_hi} Msun star",
        "host": "evolved F star, Teff {teff} K (GALAH DR4); adopted R* = {rstar} ± {rstar_e} Rsun, "
                "M* = {mstar} ± {mstar_e} Msun; distance about {dist_kpc} kpc (Gaia DR3 parallax)",
        "period_basis": "transit fit to the QLP light curves of TESS sectors {sectors}",
        "caveat": "unverified by spectroscopy, and not a TOI or a CTOI; a ~{p05} ppm ({p05_sig} sigma) dip at "
                  "phase 0.5 in sectors {p05_in} (absent in sector {p05_out}); a bound companion seen in the Gaia "
                  "DR4 astrometry ({acc_sig} sigma acceleration); Gaia RVS epochs (K {rvs_k} ± {rvs_ke} km/s) "
                  "disfavour, but do not rule out, a stellar companion",
        # Figure 1 of the report PDF (page 2), rendered with pdftoppm -r 200 and cropped to the figure
        # (x, y, width, height in pixels at 200 dpi): the caption is not part of the image.
        "figure": {"name": "fig_tic178.png", "pdf": "TIC178484144_candidate_report.pdf", "label": "Figure 1",
                   "page": 2, "dpi": 200, "crop_px": (164, 111, 1328, 714),
                   "sha256": "2574fd673c1a0a731b876fdefbb5775bd6cb454b68766750af5fe2a079e3f289"},
        "caption": "Figure 1 of the report, rendered from its PDF: QLP SAP light curves folded on the fitted "
                   "ephemeris, one column per sector (S7, S33, S87). Top: the transit with the fitted model "
                   "(orange). Bottom: the same data around phase 0.5; the blue band is the box used to measure a "
                   "phase-0.5 dip. Grey: individual points; black: means in 0.75-h (top) and 1-h (bottom) bins.",
    },
]
TC_KIND = "transiting-companion candidate"

# ---------------------------------------------------------------- eclipsing binaries with a light-travel-time orbit
# A known eclipsing binary whose eclipse times follow a light-travel-time orbit that its Gaia DR4 epoch astrometry
# also describes (record of loose files). Names and periods are captured from the published README.md ("capture",
# as in TRANSITS); every orbit value is the note's quoted value in V2874Cyg_fit_results.csv ("fit": parameter ->
# decimals as the note prints them); the position is the query centre in the record's code/fetch_phot.py. G, the
# caveats and the earlier mentions are phrases of the note ("pdf_phrases"), checked with pdftotext when run with
# --render-pdf-figures, as the figure is.
TRIPLES = [
    {
        "key": "v2874",
        "name": "V2874 Cyg",
        "source_id": "2035388334469594624",
        "tic": "83978706",
        "capture": [
            ("README.md", "V2874 Cyg = TIC {tic:int} = Gaia DR4 (and DR3) {gaia:int} = HAT {hat:hat}, a known W "
                          "UMa-type eclipsing binary (P = {Pin} d)"),
            ("README.md", "follow a {P3} yr light-travel-time orbit that also describes its Gaia DR4 epoch astrometry"),
            ("README.md", "the {n_oc:int} eclipse-timing O-C points"),
        ],
        "anchors": [
            ("README.md", "Its eclipse times (TESS, ASAS-SN, Gaia DR4 epoch photometry, 2015-2026)"),
            ("README.md", "Read the caveats in Section 1 of the note"),
        ],
        "fit": {  # name: (parameter in V2874Cyg_fit_results.csv, decimals of the value, decimals of the error)
            "P3": ("P3 (outer period)", 1, 1),
            "e": ("e (outer eccentricity)", 2, 2),
            "A": ("light-time semi-amplitude", 0, 0),
            "a12": ("a12 sin i", 2, 2),
            "T1": ("periastron passage 1", 2, None),
            "T2": ("periastron passage 2", 2, None),
            "inc": ("inclination (outer)", 1, 1),
            "a0": ("a0 (photocentre semi-major axis)", 1, None),
            "kappa": ("kappa (eclipse-locked photocentre shift / orbital offset)", 2, 2),
            "ratio": ("measured / predicted timing amplitude", 2, 2),
            "fm": ("mass function", 3, None),
            "m3": ("m3 for a 1.5 Msun inner binary", 2, 2),
            "m3min": ("minimum m3 for a 1.5 Msun inner binary", 1, None),
        },
        "fit_rows_required": ["chi2 astrometry (99 transits)", "chi2 timing ({n_oc} points)"],
        "gaia_g": "11.8",
        "pdf": "V2874Cyg_triple_note.pdf",
        "pdf_phrases": [
            "(TIC {tic}, Gaia DR4 {gaia}; G = 11.8) is a known W UMa-type eclipsing binary with P = {Pin} d",
            "New: the identification of V2874 Cyg as a triple; its light-travel-time orbit; and the agreement of "
            "that orbit, in period, shape, orientation and amplitude, with the Gaia DR4 epoch astrometry and the "
            "eclipse-locked photocentre shift",
            "the eclipsing binary (HATNet, ASAS-SN, GCVS)",
            "which Gaia DR3 implied with an astrometric acceleration solution (Gaia DR4 lists no astrometric "
            "solution for it)",
            "a fitted third-light ratio l3 = 0.38", "ApJS 277, 51",
            "and that work does not interpret it as a companion",
            "The star was picked after the fact from a search whose registered outcome was inconclusive",
            "The timing covers 1.4 outer cycles, and the second O-C minimum has not yet been observed",
            "The quoted errors are widened to cover the spread between analysis choices",
            "The third-body mass assumes the inner-binary mass",
            "No spectrum or high-resolution image exists",
            "epoch astrometry (99 transits, 2014.9", "The mass function is {fm}",
            "the measured timing amplitude is {ratio}",
        ],
        # the title of version 2 (record 25307550, 16 December 2026), checked online; the summary follows it
        "title": "V2874 Cyg is a hierarchical triple: a Gaia DR4 astrometric orbit and a light-travel-time signal seen "
                 "in Gaia-free TESS and WISE eclipse times",
        "summary": "known W UMa eclipsing binary (P = {Pin} d) in a hierarchical triple: a Gaia DR4 astrometric orbit "
                   "and a light-travel-time signal seen in Gaia-free TESS and WISE eclipse times",
        # Version 2's regrade_V2874Cyg.csv (one row per variant of the timing fit): the result of each variant the
        # erratum (ERRATA) states, and the variant whose amplitude it quotes ("A = <A> +- <eA> s at the published
        # shape", rounded half up to 1 s)
        "regrade": {
            "csv": "regrade_V2874Cyg.csv",
            "results": {"TESS re-measured on own FFI photometry": "orbit unchanged",
                        "as above, without the 5 Gaia DR4 G times": "orbit unchanged",
                        "fully Gaia-free (as above, without the G times)":
                            "no acceptable orbit (all solutions at e > 0.97)"},
            "amplitude": ("TESS times alone, published orbit shape fixed", "A = {A} +- {eA} s at the published shape"),
        },
        "what": "W UMa eclipsing binary in a triple, {P3}-yr outer orbit",
        "pair": "a known W UMa-type eclipsing binary, P = {Pin} d (HATNet, ASAS-SN, GCVS)",
        "timing": "{n_oc} eclipse times from TESS, ASAS-SN and Gaia DR4 epoch photometry (2015-2026) follow a "
                  "light-travel-time orbit: P3 = {P3} ± {P3_e} yr, e = {e} ± {e_e}, semi-amplitude {A} ± {A_e} s "
                  "(a12 sin i = {a12} ± {a12_e} AU), periastron passages {T1} and {T2}",
        "third": "in a joint fit the Gaia DR4 epoch astrometry (99 transits) shares this orbit: photocentre "
                 "semi-major axis {a0} mas, outer inclination {inc} ± {inc_e} deg, and a measured timing amplitude "
                 "of {ratio} ± {ratio_e} times the astrometric prediction; an eclipse-locked photocentre shift "
                 "({kappa} ± {kappa_e} of the orbital offset) shows the third body is luminous; mass function "
                 "{fm} Msun, so m3 is about {m3} ± {m3_e} Msun (at least {m3min}) for a 1.5 Msun inner binary",
        "new": "the identification as a triple, its light-travel-time orbit, and the agreement of that orbit with "
               "the Gaia DR4 epoch astrometry and the eclipse-locked photocentre shift",
        "earlier": "the eclipsing binary itself (HATNet, ASAS-SN, GCVS); a companion implied by the Gaia DR3 "
                   "astrometric acceleration solution (Gaia DR4 lists no astrometric solution for it); a fitted "
                   "third-light ratio l3 = 0.38 ± 0.12 in a 2025 neural-network light-curve catalogue (ApJS 277, 51), "
                   "which does not interpret it as a companion; a fitted companion (P = 47 d, about 2 solar masses; "
                   "not the 7.6-yr orbit) in the Gaia DR3 search for dormant compact objects of Mueller-Horn et al. "
                   "2026 (A&A 709, A62), disclosed in the record's description on 13 December 2026",
        "caveat": "picked after the fact from a search whose registered outcome was inconclusive; the timing covers "
                  "1.4 outer cycles and the second O-C minimum has not yet been observed; the quoted errors are "
                  "widened over analysis choices; m3 assumes the inner-binary mass; no spectrum or high-resolution "
                  "image exists",
        "period_basis": "the eclipsing pair's period as the record's README gives it; the outer period is P3",
        # Figure 1 of the note PDF (page 2), rendered with pdftoppm -r 200 and cropped to the figure with its
        # title and axis labels (x, y, width, height in pixels at 200 dpi): the caption is not part of the image.
        "figure": {"name": "fig_v2874.png", "pdf": "V2874Cyg_triple_note.pdf", "label": "Figure 1",
                   "page": 2, "dpi": 200, "crop_px": (270, 334, 1116, 1386),
                   "sha256": "4e03b5d7368185f78911b0b8391bd25a3c6d80d378081006282927b1d293e86d"},
        "caption": "Figure 1 of the note, rendered from its PDF: eclipse timing and Gaia DR4 epoch astrometry "
                   "described by one orbit (the tied joint fit). Top: O-C of the eclipse minima (TESS, ASAS-SN V and "
                   "g, Gaia DR4 G) with the joint fit whose timing amplitude is tied to the astrometric orbit (solid) "
                   "and the fit with a free amplitude (dashed), and residuals. Bottom: Gaia DR4 along-scan abscissae "
                   "of the 99 transits minus the five-parameter solution, with the orbit model including the "
                   "eclipse-locked photocentre shift, and residuals. The grey band is the Gaia DR4 time span.",
    },
]
CAPTURE = {
    "num": r"[-+]?\d+(?:\.\d+)?",
    "int": r"\d+",
    "list": r"\d+(?:, \d+)* and \d+",
    "twomass": r"2MASS J\d{8}[-+]\d{7}",
    "hat": r"\d{3}-\d{5}",
}

# ---------------------------------------------------------------- dark-companion re-fit note (one record, ten systems)
# Record 24905796 re-fits ten Gaia DR4 binaries. Only the four systems of its Table 1 (CSV column `table` =
# new_main: the candidate; new_lower: the secondary list with lower 2-sigma floors), for which no earlier report
# was found, are entries of this list. Its Table 2 (prior_reported: first reported by others) and its appendix
# system (appendix_dpac: already flagged by Gaia DPAC) are listed in the same README section as the record's
# checks, not as findings of this project, and are not rows of findings.csv. Every value is read from the
# published CSV and rounded (half up) as the note prints it; the record README's phrases below are required,
# and its summary figures are rebuilt from the CSV and required too.
DCN = {
    "key": "dcn",
    "csv": "GaiaDR4_dark_companion_candidates.csv",
    "entries": [  # in this order: the candidate first, then the secondary list
        {"key": "2436", "source_id": "2436461352756899200", "table": "new_main", "name": "HD 220798"},
        {"key": "343331", "source_id": "343331100005596800", "table": "new_lower"},
        {"key": "3495", "source_id": "3495404982901948416", "table": "new_lower"},
        {"key": "6012", "source_id": "6012744383779376640", "table": "new_lower"},
    ],
    "groups": {"new_main": 1, "new_lower": 3, "prior_reported": 5, "appendix_dpac": 1},
    "anchors": [
        ("README.md", "**Candidates only.** None of these systems is a confirmed or classified compact object"),
        ("README.md", "**Not previously reported (Table 1 of the note):**"),
        ("README.md", "**Reported earlier by others (Table 2; an independent check, not a first report):**"),
        ("README.md", "**Appendix (already flagged by Gaia DPAC, not our claim):**"),
        ("README.md", "If the companions are dark, these masses allow a massive white dwarf or a neutron star"),
    ],
    # rebuilt from the CSV and required in the record README
    "main_phrase": "the candidate: companion {m2} Msun, 2-sigma floor {floor} Msun",
    "lower_phrase": "with companions of {m2_lo}-{m2_hi} Msun and floors of {fl_lo}-{fl_hi} Msun",
    "appendix_phrase": "(a hierarchical triple) is not excluded",
}
DCN_TABLE = {"new_main": "Table 1 (the candidate)", "new_lower": "Table 1 (secondary list)"}
DCN_CHECKS = []  # the record's Table 2 and appendix systems, filled by build(); README only
# One earlier report in the CSV's prior_public_reports: "<Author> 2026[a|b], Zenodo doi:<doi> (posted <UTC>): ..."
DCN_REPORT = re.compile(r"^(?P<who>[A-Z][a-z]+ 2026[ab]?), Zenodo doi:(?P<doi>10\.5281/zenodo\.\d+) "
                        r"\(posted (?P<when>\d{4}-\d\d-\d\d \d\d:\d\d) UTC\):")

# ---------------------------------------------------------------- eclipse-timing confirmations (one record, 16 systems)
# Record 24946743 times the eclipses of eclipsing binaries whose Gaia DR4 orbit (a few years) can only be the outer
# orbit of a hierarchical triple. It is ONE entry of this list: its tier-A systems and tier-B candidates. The one
# previously reported system it confirms is listed in the same section, not as a finding of this project. Each
# system's group is read from ETVtriples_prior_catalogues.csv and checked against the final set's tier, photocentre
# and branch columns; the names and their order are the note's (Tables 1 and 2). Per-system values are those of
# ETVtriples_final_set.csv, printed as the note's tables print them ("%.Nf" of the CSV value); with
# --render-pdf-figures every printed column is checked against the note's text. The figure is the record's
# ETVtriples_oc_figure.png (Figure 1 of the note), copied unchanged (md5 pinned in FILE_RECORDS).
ETV = {
    "key": "etv", "name": "ETV", "block": "etv-sections",
    # the title of version 2 counts the systems that keep their confirmation ("regrade" below)
    "title": "Eclipse-timing confirmation of Gaia DR4 astrometric orbits: {n_a_kept} eclipsing binaries in "
             "hierarchical triples and {n_b_kept} further candidates",
    "csv": "ETVtriples_final_set.csv",
    "groups_csv": "ETVtriples_prior_catalogues.csv",
    "pdf": "ETVtriples_note.pdf",
    "figure": {"name": "fig_etv_triples.png", "file": "ETVtriples_oc_figure.png", "max_kb": 600},
    # group: column `group` of groups_csv; tier: column `tier` of the final set; label: as the note's tables print it;
    # short: the README table's group column; desc: the tier-A group as the record description names it;
    # require: final-set values every member must have; names: the note's order
    "groups": [
        {"group": "A", "tier": "A", "label": "Tier A: full V2874 pattern (photocentre LUMINOUS)",
         "short": "A: full V2874 pattern", "desc": "full V2874 pattern (photocentre LUMINOUS)",
         "require": {"full_v2874_pattern": "True", "photocentre": "LUMINOUS", "joint_branch": "D"},
         "names": ["V489 Cep", "TIC 420802071", "CRTS J070350.3-531149"]},
        {"group": "A", "tier": "A", "label": "Tier A: luminous tertiary dominant (branch L)",
         "short": "A: photocentre on the third star's side", "desc": "luminous tertiary dominant (branch L)",
         # shown on the page instead of the record's wording (correction of 1 January 2027, ERRATA)
         "label_shown": "Tier A: photocentre on the third star's side (branch L)",
         "desc_shown": "photocentre on the third star's side (branch L)",
         "require": {"full_v2874_pattern": "False", "photocentre": "LUMINOUS_TERTIARY_DOMINANT", "joint_branch": "L"},
         "names": ["TYC 9380-1073-1", "HD 8560", "TIC 684956744"]},
        {"group": "A", "tier": "A", "label": "Tier A: photocentre undetermined",
         "short": "A: photocentre undetermined", "desc": "photocentre undetermined",
         "require": {"full_v2874_pattern": "False", "photocentre": "UNDETERMINED"},
         "names": ["CD-81 10", "TIC 464199693", "CRTS J100529.4-144406"]},
        {"group": "B", "tier": "B", "label": "Tier B: ratio poorly constrained, more timing needed",
         "short": "B", "desc": None, "require": {"full_v2874_pattern": "False"},
         "names": ["TYC 9184-344-1", "UCAC4 093-011801", "TYC 4275-344-1", "TIC 372747875",
                   "ASASSN-V J062601.93-554111.4", "TIC 355702950"]},
        {"group": "R", "tier": "B", "label": "Previously reported, confirmed here",
         "short": "previously reported", "desc": None, "require": {"full_v2874_pattern": "False"},
         "names": ["ATO J139.5673-18.8004"]},
    ],
    # the note's abbreviations (Table 2)
    "sol": {"Orbital": "Orb", "OrbitalAlternative": "OrbAlt", "AstroSpectroSB1": "ASB1"},
    "photocentre": {"LUMINOUS": "lum.", "LUMINOUS_TERTIARY_DOMINANT": "lum. (3rd)", "UNDETERMINED": "undet.",
                    "DARK": "dark"},
    "prior": {"new": "new", "EM": "EM", "reported": "rep."},
    # systems whose ASAS-SN times alone do not support the DR4 phase (column asassn_alone_support "no: ...")
    "support_col": "asassn_alone_support",
    "support_not": {"A": ["CD-81 10", "HD 8560", "CRTS J070350.3-531149"],
                   "B": ["TYC 9184-344-1", "TYC 4275-344-1", "ASASSN-V J062601.93-554111.4"]},
    "support_counts": {"yes": 4, "marginal": 6, "no": 6},
    "n_prev": 1,
    # the note's Table 2 as pdftotext reads it: the head, the fields after each name, then whole columns
    "table2": {"head": "Name Sol. Branch A/Apred", "fields": ["sol", "branch", "a_over_a_pred"],
               "cols": [("Photocentre", "photocentre"), ("Prior", "prior")]},
    "anchors": [
        ("README.md", "The outer orbits were found by Gaia DPAC; these are timing confirmations of DR4 orbits."),
        ("README.md", "Systems are graded in tier A (the timing amplitude is tested against the astrometric "
                      "prediction), tier B (that ratio is poorly constrained; more timing needed), and a separate group "
                      "of systems whose outer orbit was reported before and is confirmed here."),
        ("README.md", "| `ETVtriples_oc_figure.png` | Figure 1 of the note |"),
    ],
    # phrases of the note (pdftotext, with --render-pdf-figures); the table columns are added by build_etv()
    "pdf_phrases": [
        "The outer orbits were found by the Gaia Data Processing and Analysis Consortium: these are timing "
        "confirmations of DR4 orbits, not independent discoveries of the third bodies",
        "The rules are conservative: they select clean cases and say nothing about completeness",
        "The tiers were defined after the joint fits were seen. The limit of 0.3 on the ratio error and the three "
        "tier-A groups describe the result; they are not part of the registered rule",
        "O-C of the {n_all} systems after subtraction of the fitted linear ephemeris, ordered by tier (in brackets) "
        "and outer period",
        "dashed: the same curve with the amplitude predicted for a dark third body",
        "No offset between bands is fitted in this plot, and the ASAS-SN segments of some systems sit off the TESS "
        "points",
    ],
    # phrases of the record's published description (Zenodo API), checked when run online
    "desc_phrases": [
        "I tested this on the 60 highest-ranked of 163 such Gaia DR4 systems for which a literature screen had found "
        "no third-body report.",
        "In {n_all} systems the eclipse times follow the DR4 outer orbit (P_out = {p_lo}-{p_hi} yr, LTT "
        "semi-amplitudes {a_lo}-{a_hi} s), and a joint fit with the Gaia DR4 epoch astrometry describes both data "
        "sets with one orbit.",
        "Tier A ({n_a}; third body at this period not reported before): the timing amplitude is also consistent with "
        "the amplitude predicted from the DR4 photocentre orbit (within 3 sigma; within 2 sigma for seven). By the "
        "photocentre test: {tier_a_desc}.",
        "Tier B ({n_b}; third body at this period not reported before): that ratio is poorly constrained; these are "
        "candidates that need more timing. {tier_b_desc}.",
        "Previously reported, confirmed here (one): {prev}. It had a Gaia DR3 orbit consistent with the DR4 period "
        "(P = 1330 +- 286 d) and a reported eclipse-timing variation (Lohr et al. 2015, A&A 578, A136).",
        "New: for each system, the identification of the eclipsing pair as the inner binary of the DR4 outer orbit, "
        "the LTT orbit in its eclipse times, a12 sin i and the LTT mass function, and the joint fit with the Gaia "
        "epoch astrometry.",
        "the outer orbits, which were detected by the Gaia Data Processing and Analysis Consortium (Gaia DR4);",
        "the eclipsing binaries themselves;",
        "for {prev}, the Gaia DR3 orbit and the timing variation (listed separately above);",
        "for TYC 9184-344-1, a radial-velocity companion candidate at a different period (Mueller-Horn et al. 2026, "
        "A&A 709, A62: fitted period 76.5 d; the DR4 orbit is 439 d);",
        "Gaia DR3 acceleration solutions (four) and a radial-velocity trend (one), which implied unseen companions "
        "without a period;",
        "the methods: eclipse timing, and the joint timing and epoch-astrometry fit used for V2874 Cyg "
        "(doi:10.5281/zenodo.24907339).",
        "End-to-end decoy run: every system was given another system's DR4 orbit (five independent assignments) and "
        "the whole chain ran unchanged. False leads per real lead: 0.020 for rule v2 counted at the real selection "
        "threshold, 0.012 under the registered reading, and 0.058 for rule v1 (pre-stated limit 0.10).",
        "Recall on 12 published triples: rule v1 recovers 5 and rule v2 4 (4 and 3 of 11 without the system used to "
        "calibrate rule v1). The rules are conservative, and the set makes no statement about completeness.",
        "These are timing confirmations of Gaia DR4 orbits, not independent discoveries of the third bodies.",
        "The selection used TESS eclipse times, so the TESS part of the test is not independent. The ASAS-SN times, "
        "which no selection step used, support the DR4 phase on their own at p <= 0.01 for four systems, marginally "
        "for six, and not for six ({support_not}); for those the confirmation rests on TESS and the astrometry.",
        "The tiers were defined after the joint fits were seen: the limit of 0.3 on the ratio error and the three "
        "tier-A groups describe the result and are not part of the registered rule.",
        "Dynamical eclipse-timing terms are not modelled, and masses are indicative.",
    ],
    # the entry's text; {name} is filled by build_etv()
    "object": "{n_a_kept} eclipsing binaries in hierarchical triples (tier A) and {n_b_kept} further candidates "
              "(tier B)",
    "summary": "eclipse times of {n_ab} eclipsing binaries follow their Gaia DR4 outer orbits (P_out = {p_lo}-{p_hi} "
               "yr), with a joint fit of the Gaia DR4 epoch astrometry: {n_a} in hierarchical triples (tier A) and "
               "{n_b} further candidates (tier B); timing confirmations of orbits detected by Gaia DPAC",
    # Version 2 (16 December 2026): the record's regrade_ETV-T_I.csv re-grades all its systems, with the unchanged rule
    # v2, on photometry without Gaia-based calibration; a PASS whose amplitude moves by more than 3 sigma is not kept
    # ("shift_limit": the limit the description says was set before the re-measurement). A system that does not keep
    # its confirmation ("not kept") leaves the tier lists and the counts but stays in the entry as a candidate.
    # desc_phrases: checked against the version-2 description.
    "regrade": {
        "csv": "regrade_ETV-T_I.csv", "unaffected_route": None, "shift_limit": 3,
        "desc_phrases": [
            "I re-measured all {n_regraded} systems without Gaia-based calibration.",
            "All {w_not_kept} misses are close to a threshold. For these {w_not_kept}, the eclipse-timing "
            "confirmation is not established on Gaia-free photometry, and they are candidates that need more timing.",
            "{not_kept_a} are tier-A systems, so {n_a_kept} of the {n_a} tier-A systems keep their confirmation. For "
            "the other {w_kept} systems, the eclipse-timing confirmation holds on Gaia-free photometry. The joint fits "
            "with the Gaia DR4 astrometry and the tiers were not re-run.",
        ],
        "summary": "; corrected in version 2 (doi:10.5281/zenodo.{record}, 16 December 2026): on Gaia-free photometry "
                   "{n_a_kept} of the {n_a} tier-A and {n_b_kept} of the {n_b} tier-B systems keep the timing "
                   "confirmation, and the other {n_not_kept} are candidates that need more timing",
        "bullets": [
            ("Kept (version 2)", "{n_a_kept} of the {n_a} tier-A systems keep their confirmation on Gaia-free "
                                 "photometry: {kept_a}; {n_b_kept} of the {n_b} tier-B systems keep it: {kept_b}. The "
                                 "joint fits with the Gaia DR4 astrometry and the tiers were not re-run"),
            ("Not kept (version 2)", "{n_not_kept} systems are candidates that need more timing: for them the "
                                     "eclipse-timing confirmation is not established on Gaia-free photometry. Tier A: "
                                     "{not_kept_a}; tier B: {not_kept_b}"),
        ],
    },
    "what": "eclipse-timing confirmation of Gaia DR4 outer orbits ({p_lo}-{p_hi} yr) of eclipsing binaries in "
            "hierarchical triples",
    "systems": "{n_all} eclipsing binaries whose TESS and ASAS-SN eclipse times follow their Gaia DR4 outer orbit "
               "(P_out = {p_lo}-{p_hi} yr, LTT semi-amplitudes {a_lo}-{a_hi} s); a joint fit with the Gaia DR4 epoch "
               "astrometry describes both data sets with one orbit. They come from the 60 highest-ranked of 163 such "
               "Gaia DR4 systems for which a literature screen had found no third-body report, tested with a verdict "
               "rule fixed before any of them was timed and a stricter rule (v2) registered before its own tests "
               "were run",
    "tier_a": "{n_a}, third body at this period not reported before: the timing amplitude is also consistent with the "
              "amplitude predicted from the DR4 photocentre orbit (within 3 sigma; within 2 sigma for seven). By the "
              "photocentre test: {tier_a_shown}",
    "tier_b": "{n_b}, third body at this period not reported before: that ratio is poorly constrained; these are "
              "candidates that need more timing: {tier_b_desc}",
    "previous": "{prev}, not an entry of this list: it had a Gaia DR3 orbit consistent with the DR4 period "
                "(P = 1330 ± 286 d) and a reported eclipse-timing variation (Lohr et al. 2015, A&A 578, A136)",
    "new": "for each system, the identification of the eclipsing pair as the inner binary of the DR4 outer orbit, the "
           "LTT orbit in its eclipse times, a12 sin i and the LTT mass function, and the joint fit with the Gaia epoch "
           "astrometry",
    "not_new": "the outer orbits, which were detected by the Gaia Data Processing and Analysis Consortium (Gaia DR4); "
               "the eclipsing binaries themselves; for {prev}, the Gaia DR3 orbit and the timing variation; for "
               "TYC 9184-344-1, a radial-velocity companion candidate at a different period (Mueller-Horn et al. 2026, "
               "A&A 709, A62: fitted period 76.5 d; the DR4 orbit is 439 d); Gaia DR3 acceleration solutions (four) "
               "and a radial-velocity trend (one), which implied unseen companions without a period; the methods: "
               "eclipse timing, and the joint timing and epoch-astrometry fit used for V2874 Cyg "
               "(doi:10.5281/zenodo.24907339)",
    "controls": "in an end-to-end decoy run every system was given another system's DR4 orbit (five independent "
                "assignments): 0.020 false leads per real lead for rule v2 at the real selection threshold and 0.058 "
                "for rule v1 (pre-stated limit 0.10); on 12 published triples rule v1 recovers 5 and rule v2 4, so the "
                "rules are conservative",
    "caveat": "these are timing confirmations of Gaia DR4 orbits, not independent discoveries of the third bodies: "
              "Gaia DPAC detected the outer orbits; the set makes no statement about completeness; the tiers were "
              "defined after the joint fits were seen (the limit of 0.3 on the ratio error and the three tier-A groups "
              "describe the result and are not part of the registered rule); the selection used TESS eclipse times, "
              "so the TESS part of the test is not independent, and the ASAS-SN times alone do not support the DR4 "
              "phase for six systems ({support_not}), for which the confirmation rests on TESS and the astrometry; "
              "dynamical eclipse-timing terms are not modelled, and masses are indicative",
    "caption": "Figure 1 of the note: O-C of the {n_all} systems after subtraction of the fitted linear ephemeris, "
               "ordered by tier (in brackets) and outer period. Circles: TESS sectors; triangles: ASAS-SN V; squares: "
               "ASAS-SN g (120-day segments). Solid: the LTT curve of the Gaia DR4 outer orbit (P, e, ω, T_peri fixed) "
               "with the fitted amplitude (DR4 elements fixed); dashed: the same curve with the amplitude predicted "
               "for a dark third body. No offset between bands is fitted in this plot, and the ASAS-SN segments of "
               "some systems sit off the TESS points.",
    # README: (bullet label, entry key, text template) in this order; the per-system table's columns
    "bullets": [("Systems", "systems_text", "systems"), ("Tier A (version 1)", "tier_a_text", "tier_a"),
                ("Tier B (version 1)", "tier_b_text", "tier_b"),
                ("Previously reported, confirmed here", "previous_text", "previous"), ("New", "new", "new"),
                ("Not new", "earlier_mentions", "not_new"), ("Controls", "controls", "controls"),
                ("Caveat", "main_caveat", "caveat")],
    "readme_cols": [("Group", "group"), ("Name", "name"), ("Gaia DR4 source_id", "gaia_dr4_source_id"),
                    ("P_in (d)", "p_in_d"), ("P_out (d)", "p_out_d"), ("A (s)", "a_s"), ("A/A_pred", "a_over_a_pred"),
                    ("Photocentre", "photocentre"), ("Prior", "prior"), ("Gaia-free re-check (v2)", "recheck")],
    "alt": "O-C diagrams of the %d systems of the eclipse-timing record",
    "legend": "Values as the note's Tables 1 and 2 print them. P_in: the eclipse period; P_out: the Gaia DR4 outer "
              "period; A: the light-travel-time semi-amplitude with the DR4 elements free within ±3 sigma (its sign "
              "follows the astrometric ω convention); A/A_pred: the timing amplitude over the amplitude predicted from "
              "the DR4 photocentre orbit. Photocentre in eclipse: lum. = luminous third star, photocentre on the pair's "
              "side; lum. (3rd) = luminous third star, photocentre on the third star's side (its share of the light "
              "exceeds its share of the mass); dark = no shift; undet. = not "
              "determined. Prior: new = no earlier third-body report found; EM = an earlier mention at another period "
              "or without a period; rep. = the outer orbit was reported before. The record's `ETVtriples_final_set.csv` "
              "gives every value at full precision, with the other names of each star. Gaia-free re-check (version 2, "
              "the record's `regrade_ETV-T_I.csv`): the grade under the unchanged rule v2 on TESS and ASAS-SN "
              "photometry without Gaia-based calibration; kept / not kept = the published PASS is kept / not kept (a "
              "PASS whose amplitude moves by more than 3 sigma is not kept). Groups and tiers are those of version 1 "
              "(not re-run).",
}
ETV_KIND = "eclipse-timing confirmations of Gaia DR4 outer orbits"

# Record 24961410 continues record 24946743 (Paper I) with the same rules and code: one entry of this list, its tier-A
# systems and tier-B candidates. Its final set has no group or prior column: the tiers are the final set's, the tier-A
# groups are the note's photocentre groups (checked against the photocentre and branch columns), and each system's
# route (batch 3, second look, FFI timing) is read from the route, batch and promoted_on_added_data columns.
ETV2 = {
    "key": "etv2", "name": "ETV2", "block": "etv2-sections",
    # the title of version 2 counts the systems that keep their confirmation ("regrade" below)
    "title": "Eclipse-timing confirmation of Gaia DR4 astrometric orbits II: {n_a_kept} more eclipsing binaries in "
             "hierarchical triples and {n_b_kept} further candidates",
    "csv": "ETVtriplesII_final_set.csv",
    "groups_csv": None,
    "pdf": "ETVtriplesII_note.pdf",
    "figure": {"name": "fig_etv_triples_ii.png", "file": "ETVtriplesII_oc_figure.png", "max_kb": 600},
    "groups": [
        {"group": "A", "tier": "A", "label": "Tier A: luminous tertiary dominant (branch L)",
         "short": "A: photocentre on the third star's side", "desc": "Luminous tertiary dominant (branch L)",
         # shown on the page instead of the record's wording (correction of 1 January 2027, ERRATA)
         "label_shown": "Tier A: photocentre on the third star's side (branch L)",
         "desc_shown": "Photocentre on the third star's side (branch L)",
         "require": {"full_v2874_pattern": "False", "photocentre": "LUMINOUS_TERTIARY_DOMINANT", "joint_branch": "L"},
         "names": ["ATO J353.2465+59.8350", "TIC 306256367"]},
        {"group": "A", "tier": "A", "label": "Tier A: photocentre undetermined",
         "short": "A: photocentre undetermined", "desc": "photocentre undetermined",
         "require": {"full_v2874_pattern": "False", "photocentre": "UNDETERMINED"},
         "names": ["ZTF J222404.63+642623.1", "HD 226957", "Gaia DR3 5477705533025735936",
                   "Gaia DR3 2298221542505028224", "Gaia DR3 5302949670311291648", "Gaia DR3 5201882836355697408",
                   "Gaia DR3 5358482291789322112", "HD 111171", "Gaia DR3 5488453705865998080",
                   "Gaia DR3 571400971591410816", "ZTF J220636.26+664433.7"]},
        {"group": "B", "tier": "B", "label": "Tier B: ratio poorly constrained, more timing needed",
         "short": "B", "desc": None, "require": {"full_v2874_pattern": "False"},
         "names": ["Gaia DR3 5799024921358557568", "TYC 3964-1227-1", "ZTF J203943.02+613351.4", "TYC 8609-1021-1",
                   "TIC 361277603", "Gaia DR3 5321081991443014528", "TIC 384555164"]},
    ],
    "sol": {"Orbital": "Orb", "OrbitalPoorlyConstrained": "OrbPC"},
    "photocentre": {"LUMINOUS": "lum.", "LUMINOUS_TERTIARY_DOMINANT": "lum. (3rd)", "UNDETERMINED": "undet.",
                    "DARK": "dark"},
    # (route, batch, promoted_on_added_data) -> the note's route label (Table 2)
    "route": {("batch3", "3", "False"): "B3", ("ffi_r1", "TESS FFI R1", "False"): "FFI",
              ("nw_task2", "1", "True"): "2L-a", ("nw_task2", "2", "True"): "2L-a", ("nw_round2", "3", "True"): "2L-b"},
    # systems whose ASAS-SN and Gaia G times alone do not support the DR4 phase (non_tess_alone_support "no: ...")
    "support_col": "non_tess_alone_support",
    "support_not": {"A": ["ATO J353.2465+59.8350", "Gaia DR3 5302949670311291648", "Gaia DR3 5358482291789322112"],
                    "B": ["TYC 3964-1227-1", "TYC 8609-1021-1"]},
    "support_counts": {"yes": 4, "marginal": 2, "no": 5, "n/a": 9},
    "n_prev": 0,
    "table2": {"head": "Name Route Sol. Branch", "fields": ["route", "sol", "branch"],
               "cols": [("A/Apred", "a_over_a_pred"), ("Photocentre", "photocentre")]},
    "anchors": [
        ("README.md", "This record continues Paper I, \"Eclipse-timing confirmation of Gaia DR4 astrometric orbits\" "
                      "(Zenodo, doi:10.5281/zenodo.24946743), with the same rules and code."),
        ("README.md", "The outer orbits were found by Gaia DPAC; these are timing confirmations of DR4 orbits, not "
                      "discoveries of the third bodies."),
        ("README.md", "The final set has 20 systems: 13 in tier A (the timing amplitude agrees with the astrometric "
                      "prediction) and 7 in tier B (that ratio is poorly constrained; more timing needed)."),
        ("README.md", "| `ETVtriplesII_oc_figure.png` | Figure 1 of the note |"),
    ],
    "pdf_phrases": [
        "The outer orbits were found by the Gaia Data Processing and Analysis Consortium: these are timing "
        "confirmations of DR4 orbits, not independent discoveries of the third bodies",
        "O-C of the {n_all} systems after subtraction of the fitted linear ephemeris, ordered by tier (in brackets) "
        "and outer period",
        "dashed: the same curve with the amplitude predicted for a dark third body",
        "No offset between data sets is fitted in this plot",
    ],
    "desc_phrases": [
        "This note applies the same frozen verdict rule (v2) and the same joint fit of the eclipse times with the Gaia "
        "DR4 epoch astrometry to the next 100 systems of the same ranked list (batch 3), to a second look with added "
        "data (Gaia DR4 epoch photometry and earlier ASAS-SN seasons) at leads that had missed one gate, to systems "
        "timed in ZTF light curves, and to systems without a TESS light-curve product, timed in our own photometry "
        "of the TESS full-frame images (FFI).",
        "Twenty systems pass: {w_b3} from batch 3, {w_2l} from the second looks (marked as promoted on added data) "
        "and {w_ffi} from the FFI timing.",
        "Their eclipse times follow the DR4 outer orbit (P_out = {p_lo}-{p_hi} yr, LTT semi-amplitudes {a_lo}-{a_hi} "
        "s), and one orbit describes both the timing and the astrometry.",
        "Tier A ({n_a}): the timing amplitude is also consistent with the amplitude predicted from the DR4 "
        "photocentre orbit (within 3 sigma; within 2 sigma for nine). {tier_a_desc}.",
        "Tier B ({n_b}): that ratio is poorly constrained; these are candidates that need more timing. "
        "{tier_b_desc}.",
        "Near misses (not in the set): ATO J278.3246+50.1205 (the ZTF route's one PASS), ATO J296.0455+41.8987 and "
        "TIC 61010544 (FFI route) and ATO J128.4289+09.6354 (left out of Paper I) pass the timing and joint-fit "
        "tests, but their 30-arcsec VizieR all-catalogue cone never completed.",
        "New: for each system, the identification of the eclipsing pair as the inner binary of the DR4 outer orbit, "
        "the LTT orbit in its eclipse times, a12 sin i and the LTT mass function, and the joint fit with the Gaia "
        "epoch astrometry. For none of them did a literature search find an earlier report of the third body.",
        "Not new: the outer orbits, which were detected by the Gaia Data Processing and Analysis Consortium (Gaia "
        "DR4); the eclipsing binaries themselves; Gaia DR3 acceleration solutions for two systems, which implied "
        "unseen companions without a period; the method, rules, controls and timing code, which are those of Paper I.",
        "Batch 3 and the second looks come from Paper I's selection chain, whose end-to-end decoy run gave 0.020 "
        "false PASS or WATCH leads per real one (0.058 at the v1 stage; pre-stated limit 0.10). Batch 3 is a deeper "
        "slice of the same list; the rates were not re-measured for it. The second looks have no decoy control of "
        "their own.",
        "FFI route: its own decoy test gave a v1-stage false-lead rate of 0.22, also above 0.10, so its systems stand "
        "on their own p values and joint fits;",
        "The two stages are not independent, so no combined false rate is claimed for the FFI list.",
        "These are timing confirmations of Gaia DR4 orbits, not independent discoveries of the third bodies.",
        "Second looks: four systems passed only after data were added to leads that had missed a gate: a second "
        "trial for those leads. One passes with a thin margin (ZTF J220636.26+664433.7: O-C span 2.02 outer periods "
        "against 2).",
        "The nine FFI systems are timed in our own FFI photometry and nothing else, so every timing test re-uses the "
        "data that selected them; their joint fits with the Gaia astrometry are the independent check.",
        "The ASAS-SN and Gaia G times alone do not support the DR4 phase in {w_not} systems; for those the "
        "confirmation rests on TESS and the astrometry.",
        "With the points dropped instead, Gaia DR3 5358482291789322112, TYC 3964-1227-1, TYC 8609-1021-1 and ZTF "
        "J220636.26+664433.7 fall below PASS. The published O-C points are uncorrected;",
        "The amplitude depends on the adopted elements (largest change: Gaia DR3 5321081991443014528, 352 s fixed, "
        "561 s free). Dynamical eclipse-timing terms are not modelled",
    ],
    "object": "{n_a_kept} more eclipsing binaries in hierarchical triples (tier A) and {n_b_kept} further candidates "
              "(tier B)",
    "summary": "eclipse times of {n_ab} eclipsing binaries follow their Gaia DR4 outer orbits (P_out = {p_lo}-{p_hi} "
               "yr), with a joint fit of the Gaia DR4 epoch astrometry: {n_a} in hierarchical triples (tier A) and "
               "{n_b} further candidates (tier B); timing confirmations of orbits detected by Gaia DPAC; continues "
               "doi:10.5281/zenodo.24946743",
    # Version 2 (15 December 2026): the record's regrade_ETV-T_II.csv re-grades, with the unchanged rule v2, the 11
    # systems timed on Gaia-calibrated photometry or with Gaia DR4 times; the FFI systems are not affected. A system
    # that does not keep its grade ("not kept") leaves the tier lists and the counts but stays in the entry as a
    # candidate. desc_phrases: checked against the version-2 description.
    "regrade": {
        "csv": "regrade_ETV-T_II.csv", "unaffected_route": "FFI",
        "desc_phrases": [
            "{kept_remeasured} keep their grade. The other {w_not_kept} do not.",
            "The other {n_unaffected} systems use only my own photometry of the TESS full-frame images and are not "
            "affected.",
            "They are candidates, not confirmed triples. The headline counts change accordingly. Of the {n_a} tier-A "
            "systems, {n_a_kept} keep an independent timing confirmation:",
            "Of the {n_b} tier-B systems, {n_b_kept} keep it, all timed on full-frame-image photometry. The joint fits "
            "with the Gaia DR4 astrometry and the tiers were not re-run.",
        ],
        "summary": "; corrected in version 2 (doi:10.5281/zenodo.{record}, 15 December 2026): on Gaia-independent "
                   "data {n_a_kept} of the {n_a} tier-A and {n_b_kept} of the {n_b} tier-B systems keep the timing "
                   "confirmation, and the other {n_not_kept} are candidates, not confirmed triples",
        "bullets": [
            ("Kept (version 2)", "{n_a_kept} of the {n_a} tier-A systems keep an independent timing confirmation: "
                                 "{kept_a}; {n_b_kept} of the {n_b} tier-B systems keep it: {kept_b}. The "
                                 "{n_unaffected} systems timed only in the author's FFI photometry are not affected; "
                                 "the joint fits with the Gaia DR4 astrometry and the tiers were not re-run"),
            ("Not kept (version 2)", "{n_not_kept} systems are candidates, not confirmed triples: for them the "
                                     "eclipse-timing confirmation stated in the record does not hold on "
                                     "Gaia-independent data. Tier A: {not_kept_a}; tier B: {not_kept_b}"),
        ],
    },
    "what": "eclipse-timing confirmation of Gaia DR4 outer orbits ({p_lo}-{p_hi} yr) of eclipsing binaries in "
            "hierarchical triples, II",
    "systems": "{n_all} eclipsing binaries whose eclipse times follow their Gaia DR4 outer orbit (P_out = "
               "{p_lo}-{p_hi} yr, LTT semi-amplitudes {a_lo}-{a_hi} s); one orbit describes both the timing and the "
               "Gaia DR4 epoch astrometry. The record applies Paper I's frozen verdict rule (v2) and joint fit "
               "(doi:10.5281/zenodo.24946743) to the next 100 systems of the same ranked list (batch 3), to a second "
               "look with added data (Gaia DR4 epoch photometry and earlier ASAS-SN seasons) at leads that had missed "
               "one gate, to systems timed in ZTF light curves, and to systems without a TESS light-curve product, "
               "timed in the author's own photometry of the TESS full-frame images (FFI): {w_b3} systems pass from "
               "batch 3, {w_2l} from the second looks (marked as promoted on added data) and {w_ffi} from the FFI "
               "timing",
    "tier_a": "{n_a}: the timing amplitude is also consistent with the amplitude predicted from the DR4 photocentre "
              "orbit (within 3 sigma; within 2 sigma for nine). {tier_a_shown}",
    "tier_b": "{n_b}: that ratio is poorly constrained; these are candidates that need more timing: {tier_b_desc}",
    "near": "ATO J278.3246+50.1205 (the ZTF route's one PASS), ATO J296.0455+41.8987 and TIC 61010544 (FFI route) "
            "and ATO J128.4289+09.6354 (left out of Paper I) pass the timing and joint-fit tests, but their "
            "30-arcsec VizieR all-catalogue cone never completed; they are not in the set and are not entries of "
            "this list",
    "new": "for each system, the identification of the eclipsing pair as the inner binary of the DR4 outer orbit, the "
           "LTT orbit in its eclipse times, a12 sin i and the LTT mass function, and the joint fit with the Gaia epoch "
           "astrometry; for none of them did a literature search find an earlier report of the third body",
    "not_new": "the outer orbits, which were detected by the Gaia Data Processing and Analysis Consortium (Gaia DR4); "
               "the eclipsing binaries themselves; Gaia DR3 acceleration solutions for two systems, which implied "
               "unseen companions without a period; the method, rules, controls and timing code, which are those of "
               "Paper I",
    "controls": "batch 3 and the second looks come from Paper I's selection chain, whose end-to-end decoy run gave "
                "0.020 false PASS or WATCH leads per real one (0.058 at the v1 stage; pre-stated limit 0.10); the "
                "rates were not re-measured for batch 3, and the second looks have no decoy control of their own; the "
                "FFI route's own decoy test gave a v1-stage false-lead rate of 0.22, above 0.10, so its systems stand "
                "on their own p values and joint fits, and no combined false rate is claimed for the FFI list",
    "caveat": "these are timing confirmations of Gaia DR4 orbits, not independent discoveries of the third bodies: "
              "Gaia DPAC detected the outer orbits; the {w_2l} second-look systems passed only after data were added "
              "to leads that had missed a gate (a second trial for those leads), one with a thin margin "
              "(ZTF J220636.26+664433.7: O-C span 2.02 outer periods against 2); the {w_ffi} FFI systems are timed in "
              "the author's own FFI photometry and nothing else, so every timing test re-uses the data that selected "
              "them, and their joint fits with the Gaia astrometry are the independent check; the ASAS-SN and Gaia G "
              "times alone do not support the DR4 phase in {w_not} systems ({support_not}), for which the "
              "confirmation rests on TESS and the astrometry; with the QLP points from sectors with time-stamp "
              "offsets dropped, Gaia DR3 5358482291789322112, TYC 3964-1227-1, TYC 8609-1021-1 and "
              "ZTF J220636.26+664433.7 fall below PASS (the published O-C points are uncorrected); the amplitude "
              "depends on the adopted elements, and dynamical eclipse-timing terms are not modelled",
    "caption": "Figure 1 of the note: O-C of the {n_all} systems after subtraction of the fitted linear ephemeris, "
               "ordered by tier (in brackets) and outer period; \"2nd look\" marks the systems promoted on added data "
               "and \"FFI\" those timed in the author's FFI photometry. Filled circles: TESS sectors; open circles: "
               "TESS FFI sectors; triangles: ASAS-SN V; squares: ASAS-SN g (120-day segments; open symbols: one point "
               "per sparse season); diamonds: Gaia DR4 G (yearly bins). Solid: the LTT curve of the Gaia DR4 outer "
               "orbit (P, e, ω, T_peri fixed) with the fitted amplitude (DR4 elements fixed); dashed: the same curve "
               "with the amplitude predicted for a dark third body. No offset between data sets is fitted in this "
               "plot.",
    "bullets": [("Systems", "systems_text", "systems"), ("Tier A (version 1)", "tier_a_text", "tier_a"),
                ("Tier B (version 1)", "tier_b_text", "tier_b"), ("Near misses", "near_misses_text", "near"),
                ("New", "new", "new"), ("Not new", "earlier_mentions", "not_new"),
                ("Controls", "controls", "controls"), ("Caveat", "main_caveat", "caveat")],
    "readme_cols": [("Group", "group"), ("Name", "name"), ("Gaia DR4 source_id", "gaia_dr4_source_id"),
                    ("Route", "route"), ("P_in (d)", "p_in_d"), ("P_out (d)", "p_out_d"), ("A (s)", "a_s"),
                    ("A/A_pred", "a_over_a_pred"), ("Photocentre", "photocentre"),
                    ("Gaia-free re-check (v2)", "recheck")],
    "alt": "O-C diagrams of the %d systems of the second eclipse-timing record",
    "legend": "Values as the note's Tables 1 and 2 print them. Route: B3 = batch 3 of Paper I's ranked list; 2L-a, "
              "2L-b = second look with added data at a batch-1/2 or a batch-3 lead; FFI = timed in the author's TESS "
              "full-frame-image photometry. P_in: the eclipse period; P_out: the Gaia DR4 outer period; A: the "
              "light-travel-time semi-amplitude with the DR4 elements free within ±3 sigma (its sign follows the "
              "astrometric ω convention); A/A_pred: the timing amplitude over the amplitude predicted from the DR4 "
              "photocentre orbit. Photocentre in eclipse: lum. (3rd) = luminous third star, photocentre on the "
              "third star's side (its share of the light exceeds its share of the mass); undet. = not determined. The record's `ETVtriplesII_final_set.csv` gives every value at full "
              "precision, with the other names of each star. Gaia-free re-check (version 2, the record's "
              "`regrade_ETV-T_II.csv`): the grade under the unchanged rule v2 on photometry without Gaia-based "
              "calibration and without the Gaia DR4 times; kept / not kept = the published PASS is kept / not kept; "
              "not affected = timed only in the author's FFI photometry. Groups and tiers are those of version 1 "
              "(not re-run).",
}
# Record 24972171 is an addendum to record 24961410 (Paper II, which continues Paper I, 24946743): the four systems that
# passed every timing gate of those papers but were held out only because a 30-arcsec VizieR cone had not completed.
# One entry of this list, its tier-A system and tier-B candidates. Its systems table has no group or prior column: the
# tiers are the table's, the groups are the note's (checked against the full_v2874_pattern, photocentre and branch
# columns), and each system's route is read from the route, batch and promoted_on_added_data columns. The note prints
# Table 1 row by row, so each row is checked as one phrase of the PDF text (row_pdf). The texts quoted from the
# published description are the constants below (checked online against it; the table's "+-" printed as the README's
# "±").
_ETV3_HELD = (
    "left out four eclipsing binaries whose eclipse times passed every gate of the frozen verdict rule (v2) "
    "and whose joint fit with the Gaia DR4 epoch astrometry was CONSISTENT. They were held out for one reason "
    "only: the 30-arcsec VizieR all-catalogue cone at their positions never completed, so the literature "
    "check was incomplete. Those cones have now been completed and found no earlier report of a third body. "
    "The timing grades, joint fits and tiers are those frozen for Papers I and II; nothing was re-graded. The "
    "DR4 outer periods are {p_lo}-{p_hi} yr and the light-travel-time (LTT) semi-amplitudes {a_lo}-{a_hi} s.")
_ETV3_TIER_A = (
    "Its timing amplitude agrees with the amplitude predicted from the DR4 photocentre orbit (ratio 0.909 +- "
    "0.129), and the photocentre moves in eclipse with light dominated by the eclipsing pair: the pattern of "
    "V2874 Cyg. Paper I left it out for this cone alone.")
# shown on the page; the record's own sentence above is kept for the check (see the correction of 1 January 2027, ERRATA)
_ETV3_TIER_A_SHOWN = _ETV3_TIER_A.replace(
    "moves in eclipse with light dominated by the eclipsing pair:",
    "moves in eclipse and stays on the eclipsing pair's side of the barycentre:")
assert _ETV3_TIER_A_SHOWN != _ETV3_TIER_A
_ETV3_TIER_B = (
    "The amplitude ratio is poorly constrained; these are candidates that need more timing. ATO "
    "J278.3246+50.1205 is timed in ZTF; ATO J296.0455+41.8987 and TIC 61010544 in the author's own photometry "
    "of the TESS full-frame images (FFI). For ATO J296.0455+41.8987 the ratio is 0.616 +- 0.301: its error is "
    "just above the tier-A limit of 0.3.")
_ETV3_CONES = (
    "on 8 December 2026 the single all-catalogue request to the VizieR mirror at the Center for Astrophysics "
    "(CfA) was cut again at all four positions. The same cone (30 arcsec, at most five rows per table, Paper "
    "II's parser and flag rule) was asked once per VizieR collection (I to IX, B and J), and a part the "
    "mirror cut or answered empty was split by the next character of the catalogue name until every part "
    "answered. At a control position where the single request completes (ATO J139.5673-18.8004, Paper I), the "
    "parts hold all 83 of its tables plus 4 survey tables it missed. At the four targets every part answered "
    "(112, 66, 60 and 48 tables with rows). Not asked: one index, B/assocdata (VizieR's index of associated "
    "data files; the mirror cut it at every split depth, and it holds none of the B catalogues counted). Only "
    "the CfA mirror was used (CDS was offline). The flagged tables are survey listings of the eclipsing "
    "binaries; none is a Gaia DR3 non-single-star, WDS or SB9 entry, an eclipse-timing table or an outer "
    "orbit.")
_ETV3_NEW = (
    "for each system, the identification of the eclipsing pair as the inner binary of the DR4 outer orbit, "
    "the LTT orbit in its eclipse times, a12 sin i and the LTT mass function, and the joint fit with the Gaia "
    "epoch astrometry. For none of them did a literature search find an earlier report of the third body.")
_ETV3_NOT_NEW = (
    "the outer orbits, which were detected by the Gaia Data Processing and Analysis Consortium (Gaia DR4); "
    "the eclipsing binaries themselves; the eclipse times, rules, controls, joint fits and grades, which are "
    "those of Papers I and II (the four were graded before Paper II was published and are reported "
    "unchanged).")
_ETV3_CHECKS = (
    "the scramble p with 100,000 draws (registered seeds) reproduces the stored values and stays at or below "
    "0.01 for all four (largest 0.0064); of the four only ATO J128.4289+09.6354 uses QLP light curves, in "
    "sectors 61 and 88, whose measured time-stamp offsets are not flagged, so nothing changes.")
_ETV3_NOVELTY = (
    "SIMBAD and VizieR through their CfA mirrors; NASA ADS full text, arXiv and GitHub code on every "
    "identifier; Zenodo; a local known-object table; the Li and Wang (2025) third-light catalogue; public "
    "repositories of other groups working on Gaia DR4, scanned for identifiers and positions. Apart from "
    "catalogue listings of the eclipsing binaries, the only records that name any of them are the author's "
    "own: Paper II, which lists the four as near misses, and Paper I, which names ATO J128.4289+09.6354 as "
    "one. A positional ADS search within 15 arcsec was not run (ADS's object service failed its control). A "
    "final re-check of ADS, arXiv, Zenodo, GitHub code and the local repository copies on every identifier "
    "finished on 8 December 2026 at 11:21 UTC and found no report of a third body.")
_ETV3_CAVEATS = [
    "These are timing confirmations of Gaia DR4 orbits, not independent discoveries of the third bodies.",
    "The literature check of these four was completed later, and in a different way (one collection at a "
    "time), than that of the systems in Papers I and II.",
    "The ZTF and FFI routes of Paper II had first-stage decoy false-lead rates above the stated threshold of "
    "0.10, so their three systems stand on their own p values and joint fits. The FFI systems are timed in "
    "the author's own FFI photometry and nothing else; their joint fits add the Gaia astrometry, but the "
    "timing and joint stages are not independent (Paper II).",
    "ATO J128.4289+09.6354: the ASAS-SN times alone support the DR4 phase only marginally (scramble p 0.026); "
    "the confirmation rests on TESS and the astrometry.",
    "ATO J278.3246+50.1205 and TIC 61010544: which star carries the light is not decided (the dark-third-body "
    "reading fits about as well).",
]
ETV3 = {
    "key": "etv3", "name": "ETV3", "block": "etv3-sections", "row_pdf": True, "typo": True, "ratio_dp": 3,
    "title": "Eclipse-timing confirmation of Gaia DR4 astrometric orbits II (addendum): {n_a} more eclipsing binary in "
             "a hierarchical triple and {n_b} further candidates",
    "csv": "ETVtriplesIIadd_systems.csv",
    "groups_csv": None,
    "pdf": "ETVtriplesIIadd_note.pdf",
    "figure": {"name": "fig_etv_triples_ii_add.png", "file": "ETVtriplesIIadd_oc_figure.png", "max_kb": 600},
    "groups": [
        {"group": "A", "tier": "A", "label": "Tier A", "short": "A: full V2874 Cyg pattern", "desc": None,
         "require": {"full_v2874_pattern": "True", "photocentre": "LUMINOUS", "joint_branch": "D"},
         "names": ["ATO J128.4289+09.6354"]},
        {"group": "B", "tier": "B", "label": "Tier B: ratio poorly constrained, more timing needed", "short": "B",
         "desc": None, "require": {"full_v2874_pattern": "False"},
         "names": ["TIC 61010544", "ATO J296.0455+41.8987", "ATO J278.3246+50.1205"]},
    ],
    "sol": {"Orbital": "Orb"},
    "photocentre": {"LUMINOUS": "lum.", "UNDETERMINED": "undet."},
    # (route, batch, promoted_on_added_data) -> the route label of the README table
    "route": {("rec1_nearmiss", "1 (Paper I)", "False"): "B1", ("ffi_r1", "TESS FFI route (Paper II)", "False"): "FFI",
              ("ztf_ii", "ZTF route (Paper II)", "False"): "ZTF"},
    "support_col": "non_tess_alone_support",
    "support_not": {"A": [], "B": []},
    "support_counts": {"marginal": 1, "n/a": 3},
    "n_prev": 0,
    "anchors": [
        ("README.md", "This record is an addendum to Paper II (doi:10.5281/zenodo.24961410), which continues Paper I "
                      "(doi:10.5281/zenodo.24946743)."),
        ("README.md", "The outer orbits were found by the Gaia Data Processing and Analysis Consortium; these are "
                      "timing confirmations of Gaia DR4 orbits, not independent discoveries of the third bodies."),
        ("README.md", "Nothing was re-graded: the eclipse times, rule-v2 grades, joint fits and tiers are those frozen "
                      "for Papers I and II."),
        ("README.md", "| ETVtriplesIIadd_oc_figure.png | Figure 1 of the note |"),
    ],
    "pdf_phrases": [
        "The outer orbits were found by the Gaia Data Processing and Analysis Consortium: these are timing "
        "confirmations of DR4 orbits, not independent discoveries of the third bodies",
        "Tier B: ratio poorly constrained, more timing needed",
        "O-C of the four systems after subtraction of the fitted linear ephemeris, tier in brackets",
        "dashed: the amplitude predicted for a dark third body. No offset between data sets is fitted here.",
    ],
    "desc_phrases": [_ETV3_HELD, _ETV3_TIER_A, _ETV3_TIER_B, _ETV3_CONES, _ETV3_NEW, _ETV3_NOT_NEW, _ETV3_CHECKS,
                     _ETV3_NOVELTY] + _ETV3_CAVEATS,
    "object": "{n_a} more eclipsing binary in a hierarchical triple (tier A) and {n_b} further candidates (tier B)",
    "summary": "addendum to doi:10.5281/zenodo.24961410: eclipse times of {n_all} eclipsing binaries follow their Gaia "
               "DR4 outer orbits (P_out = {p_lo}-{p_hi} yr), with a joint fit of the Gaia DR4 epoch astrometry: {n_a} "
               "in a hierarchical triple (tier A) and {n_b} further candidates (tier B); timing confirmations of "
               "orbits detected by Gaia DPAC; held out of Papers I and II only because a literature cone had not "
               "completed",
    "what": "eclipse-timing confirmation of Gaia DR4 outer orbits ({p_lo}-{p_hi} yr) of eclipsing binaries in "
            "hierarchical triples, II (addendum)",
    "systems": "Paper II (Zenodo, doi:10.5281/zenodo.24961410) and Paper I (doi:10.5281/zenodo.24946743) " + _ETV3_HELD,
    "tier_a": "{n_a}: ATO J128.4289+09.6354. " + _ETV3_TIER_A_SHOWN,
    "tier_b": "{n_b}: TIC 61010544; ATO J296.0455+41.8987; ATO J278.3246+50.1205. " + _ETV3_TIER_B,
    "cones": _ETV3_CONES,
    "new": _ETV3_NEW,
    "not_new": _ETV3_NOT_NEW,
    "controls": _ETV3_CHECKS,
    "novelty": _ETV3_NOVELTY,
    "caveat": " ".join(_ETV3_CAVEATS),
    "caption": "Figure 1 of the note: O-C of the {n_all} systems after subtraction of the fitted linear ephemeris, tier in "
               "brackets. Filled circles: TESS sectors; open circles: TESS FFI sectors (our photometry); triangles and "
               "squares: ASAS-SN V and g; down and left triangles: ZTF g and r. Solid: the LTT curve of the Gaia DR4 "
               "outer orbit (elements fixed) with the fitted amplitude; dashed: the amplitude predicted for a dark "
               "third body. No offset between data sets is fitted here.",
    "bullets": [("Systems", "systems_text", "systems"), ("Tier A", "tier_a_text", "tier_a"),
                ("Tier B", "tier_b_text", "tier_b"), ("Literature cones", "cones_text", "cones"),
                ("New", "new", "new"), ("Not new", "earlier_mentions", "not_new"),
                ("Checks", "controls", "controls"), ("Novelty checks", "novelty_text", "novelty"),
                ("Caveat", "main_caveat", "caveat")],
    "readme_cols": [("Group", "group"), ("Name", "name"), ("Gaia DR4 source_id", "gaia_dr4_source_id"),
                    ("Route", "route"), ("P_in (d)", "p_in_d"), ("P_out (d)", "p_out_d"), ("A (s)", "a_s"),
                    ("A/A_pred", "a_over_a_pred"), ("Photocentre", "photocentre")],
    "alt": "O-C diagrams of the %d systems of the addendum to the second eclipse-timing record",
    "legend": "Values as the note's Table 1 prints them. Route: B1 = timed in Paper I's first batch (TESS and ASAS-SN "
              "times); FFI = timed in the author's TESS full-frame-image photometry (Paper II's FFI route); ZTF = timed "
              "in ZTF light curves (Paper II's ZTF route). P_in: the eclipse period; P_out: the Gaia DR4 outer period; "
              "A: the light-travel-time semi-amplitude with the DR4 elements free within ±3 sigma (its sign follows "
              "the astrometric ω convention); A/A_pred: the timing amplitude over the amplitude predicted from the DR4 "
              "photocentre orbit (the joint fit's ratio). Photocentre in eclipse: lum. = luminous third star, "
              "photocentre on the pair's side; undet. = not determined. The record's "
              "`ETVtriplesIIadd_systems.csv` gives every value at full precision, with the other names of each star.",
}
ETV_SPECS = [ETV, ETV2, ETV3]

# ---------------------------------------------------------------- wide co-moving pairs (one record, 23 systems)
# Record 24956918 lists candidate wide co-moving pairs: a nearby primary and a faint companion that is a cool
# white-dwarf candidate (Gaia photometry) or, in one system, a spectroscopic L0 dwarf. It is ONE entry of this list.
# Pairs are numbered as the record numbers them ("#": the rank in its frozen ranking), which its caveats use. Every
# value is read from E17_subset.csv and printed as the note's Table 1 prints it; with --render-pdf-figures the
# printed columns are checked against the note's text. The counts, flags and caveats below are computed from the CSV
# where they can be, and every phrase is checked against the published description when run online.
E17 = {
    "key": "e17",
    "title": "{n_sys} candidate wide co-moving systems with a cool white dwarf or an L0 dwarf in Gaia DR4: a dated list",
    "csv": "E17_subset.csv",
    "pdf": "E17_note.pdf",
    "types": {"cool WD (Gaia photometry)": "cwd", "L0 (SDSS optical spectrum)": "l0"},
    "primary_class": {"WD": "WD", "MS-K": "K", "MS-M": "M", "MS-F/G": "FG", "giant/subgiant": "Gi"},
    "l0": {"rank": "1", "companion": "SDSS J134338.74-022044.6", "primary": "UPM J1343-0220"},
    "dpac_primary": {"rank": "4", "primary": "BD+17 2085"},
    "anchors": [
        ("README.md", "These are candidates for follow-up: binding is not shown, no spectra of the white-dwarf "
                      "candidates exist, and the list makes no completeness claim."),
        ("README.md", "Known pairs were removed first, and the rest were checked in the named literature sources on "
                      "the dates given in the note."),
    ],
    "pdf_phrases": [
        "Candidates, not binaries: binding is not shown; projected separations reach {s_max} au",
        "in an old system an L0 object is expected to be a very-low-mass star near the hydrogen-burning limit, not a "
        "brown dwarf",
        "already listed in public code repositories; this note claims nothing about it",
        "Companions are cool white-dwarf candidates from Gaia photometry except #{l0_rank}",
        "The search recovers 233 of 265 known wide ultracool companions (87.9 %); this measures the code, not the "
        "completeness of the list",
        "no completeness is claimed, and novelty only against the named, dated sources; a DR4 wide-binary catalogue "
        "will supersede this list",
    ],
    "desc_phrases": [
        "I searched Gaia DR4 for wide co-moving companions of nearby stars among 320,621 ultracool-dwarf and "
        "cool-white-dwarf candidates.",
        "a shifted-position null of 3,847,452 trials calibrates a false-pair probability for each companion class.",
        "keeps {n_pairs} pairs in {n_sys} systems that I did not find in those sources: {n_cwd} with a cool "
        "white-dwarf candidate ({n_wdwd} of them with a white-dwarf primary), and {l0_name}, an L0 dwarf with an "
        "SDSS spectrum that shares the 190 mas/yr motion of the M dwarf {l0_primary} at {l0_theta} arcsec (about "
        "{l0_s} au).",
        "New: the pairing of each listed companion with its primary: co-motion and consistent Gaia DR4 parallaxes, "
        "with a false-pair probability from the shifted-position null of its class; the survivor-level false-pair "
        "rate of the list: pushed through the same vetting, known-object gate and subset cuts, the null leaves 0.08 "
        "chance pairs per search; the dated record of what was checked (below).",
        "Not new: the Gaia DR4 astrometry and photometry of every star, and the Gaia DR4 orbit solutions of "
        "{n_dpac} of the primaries, which are results of the Gaia Data Processing and Analysis Consortium (DPAC).",
        "The inner companion of {dpac_primary} is DPAC's astrometric-spectroscopic orbit, already listed in public "
        "code repositories; nothing is claimed about it;",
        "the L0 spectral type of {l0_name} (from its SDSS spectrum; Schmidt et al. 2010, AJ 139, 1808);",
        "the method: a common-proper-motion pair rule and a shifted-position chance-alignment null in the style of "
        "El-Badry, Rix & Heintz (2021, MNRAS 506, 2269).",
        "With the subset rule's non-literature cuts, the 12 null searches leave 1 (0.08 per search), against 25 real "
        "pairs that pass the same cuts ({n_pairs} after the literature grade). The rate is whole-sky.",
        "Recovery of known wide ultracool companions: 233 of 265 (87.9 %). This measures the code, not the "
        "completeness of the list.",
        "These are candidates, not binaries: binding is not shown. Projected separations reach {s_max} au.",
        "\"Cool white dwarf\" rests on Gaia BP-RP photometry of sources with G = {g_lo}-{g_hi}; colour errors from "
        "the Gaia DR3 fluxes are {ce_lo}-{ce_hi} mag (median 0.17); the list selects BP-RP >= 0.80 near the faint "
        "limit (Eddington bias). No spectra exist.",
        "Distances are uncertain: in {n_wd_far} of the {n_wdwd} white dwarf + white dwarf rows the companion's "
        "parallax exceeds the primary's (median ratio 1.09), a selection bias of the companion list.",
        "{l0_name}: the kinematics are flagged as possibly thick-disc, and in an old system an L0 object is expected "
        "to be a very-low-mass star near the hydrogen-burning limit, not a brown dwarf; no mass or age is derived. "
        "Its own parallax is a {l0_plx_sig}-sigma measurement, and the DPAC orbit of its primary (P = 2,056 d) is "
        "untested here.",
        "Flags: |b| < 10 deg: {low_b}; primary RUWE above 1.4 in DR4: none; no DR4 RUWE for {no_ruwe}, with DPAC DR4 "
        "orbits for {dpac_ranks}.",
        "Neighbours: the white dwarf of #34 lies 4.6 arcsec from a G = 14.8 star, the primary's known wide companion "
        "(El-Badry & Rix 2018; Tian et al. 2020), so its BP-RP may be contaminated and \"cool\" is less secure; a "
        "background G = 10.4 star (TYC 6141-446-1, parallax 2.7 mas) lies 19-23 arcsec from both members of #15.",
        "Post-hoc choices, all disclosed in the note: the subset rule was proposed by the independent reviewer after "
        "the results were known;",
        "No completeness is claimed, and novelty is claimed only against the named, dated sources. Gaia DR4 is days "
        "old, and a DR4 wide-binary catalogue from DPAC or the community will supersede this list.",
    ],
    "object": "{n_sys} candidate wide co-moving systems ({n_pairs} pairs) with a cool white dwarf or an L0 dwarf",
    "summary": "{n_pairs} candidate wide co-moving pairs in {n_sys} systems: a nearby primary and a cool white-dwarf "
               "candidate from Gaia photometry ({n_cwd} pairs) or the L0 dwarf {l0_name} ({l0_rank_h}); binding not "
               "shown",
    "what": "candidate wide co-moving companions: cool white-dwarf candidates (photometric) and one L0 dwarf",
    "systems": "{n_pairs} pairs in {n_sys} systems not found in the named, dated sources: {n_cwd} with a cool "
               "white-dwarf candidate ({n_wdwd} of them with a white-dwarf primary), and {l0_name} ({l0_rank_h}), an L0 "
               "dwarf with an SDSS spectrum that shares the 190 mas/yr motion of the M dwarf {l0_primary} at "
               "{l0_theta} arcsec (about {l0_s} au); one companion with two primaries ({shared}) is one system. Pairs "
               "were selected from 320,621 ultracool-dwarf and cool-white-dwarf candidates by parallax and "
               "proper-motion agreement within a pre-registered tolerance; known pairs were removed first",
    "new": "the pairing of each listed companion with its primary (co-motion and consistent Gaia DR4 parallaxes, with "
           "a false-pair probability from the shifted-position null of its class); the survivor-level false-pair rate "
           "of the list; the dated record of what was checked",
    "not_new": "the Gaia DR4 astrometry and photometry of every star, and the Gaia DR4 orbit solutions of {n_dpac} of "
               "the primaries, which are results of the Gaia Data Processing and Analysis Consortium (DPAC); the inner "
               "companion of {dpac_primary} ({dpac_rank_h}), DPAC's astrometric-spectroscopic orbit, already listed in "
               "public code repositories: nothing is claimed about it; entries of some members in single-object "
               "catalogues and samples (white-dwarf candidate catalogues, ultracool-dwarf samples), which do not pair "
               "them; the L0 spectral type of {l0_name} (from its SDSS spectrum; Schmidt et al. 2010, AJ 139, 1808); "
               "the method, a common-proper-motion pair rule and a shifted-position chance-alignment null in the style "
               "of El-Badry, Rix & Heintz (2021, MNRAS 506, 2269)",
    "controls": "a shifted-position null (3,847,452 trials at 12 positions in Galactic longitude, per companion class) "
                "pushed through the same vetting, known-object gate and subset cuts leaves 0.08 chance pairs per "
                "search, against 25 real pairs that pass the same cuts (a whole-sky rate); the search recovers 233 of "
                "265 known wide ultracool companions (87.9 %), which measures the code, not the completeness of the "
                "list",
    "caveat": "these are candidates, not binaries: binding is not shown, and projected separations reach {s_max} au; "
              "\"cool white dwarf\" is photometric: it rests on Gaia BP-RP of sources with G = {g_lo}-{g_hi} (colour "
              "errors {ce_lo}-{ce_hi} mag; Eddington bias near the faint limit), and no spectra exist; distances are "
              "uncertain (in {n_wd_far} of the {n_wdwd} white dwarf + white dwarf rows the companion's parallax exceeds "
              "the primary's); {l0_rank_h}, {l0_name}, is an L0 object that in an old system is expected to be a "
              "very-low-mass star near the hydrogen-burning limit, not a brown dwarf (its kinematics are flagged as "
              "possibly thick-disc; no mass or age is derived; its parallax is a {l0_plx_sig}-sigma measurement); "
              "nothing is claimed about the inner DPAC companion of {dpac_primary}; post-hoc choices are disclosed in "
              "the note (the subset rule was proposed by the independent reviewer after the results were known); no "
              "completeness is claimed, novelty is claimed only against the named, dated sources, and a Gaia DR4 "
              "wide-binary catalogue will supersede this list",
    "flags": "|b| < 10 deg: {low_b}; no DR4 RUWE for {no_ruwe}, with DPAC DR4 orbits for {dpac_ranks}; the white dwarf "
             "of #34 lies 4.6 arcsec from a G = 14.8 star, the primary's known wide companion, so its BP-RP may be "
             "contaminated and \"cool\" is less secure; a background G = 10.4 star (TYC 6141-446-1, parallax 2.7 mas) "
             "lies 19-23 arcsec from both members of #15",
}
E17_KIND = "candidate wide co-moving systems"
# E17_subset.csv columns kept per pair in values.json
E17_COLS = ["rank", "system", "companion", "companion_gaia_dr4_id", "companion_gaia_dr3_id", "companion_type",
            "primary", "primary_gaia_dr4_id", "primary_gaia_dr3_id", "primary_class", "primary_G", "companion_G",
            "ra_primary_deg", "dec_primary_deg", "ra_companion_deg", "dec_companion_deg", "epoch", "gal_b_deg",
            "sep_arcsec", "proj_sep_au", "plx_primary_mas", "plx_err_primary_mas", "plx_companion_mas",
            "plx_err_companion_mas", "companion_bp_rp_dr4", "companion_bp_rp_err_dr3", "p_false",
            "primary_ruwe", "primary_ruwe_dr3", "primary_dr4_orbit_dpac"]

# ---------------------------------------------------------------- RV companions of TOIs (one record, 26 TOIs)
# Record 24969301 fits the Gaia DR4 epoch radial velocities (RVs) of TESS objects of interest (TOIs) at their TESS
# ephemerides and lists the TOIs, all still planet candidates on ExoFOP, whose RVs show a companion of stellar or
# substellar mass at the TOI period. It is ONE entry of this list; its controls (RVEPH_controls.csv) are not entries.
# TOIs are listed in the record's order (the note's Table 1). Every per-TOI value is read from RVEPH_candidates.csv
# and printed as the note's Table 1 prints it; with --render-pdf-figures every row of that table is checked against
# the note's text. The counts are computed from the CSV and checked against RVEPH_numbers.csv; every phrase is checked
# against the record's README and, when run online, its published description. The README text below is the
# description's, with "+-" and ">=" printed as "±" and "≥".
RVEPH = {
    "key": "rveph", "block": "rveph-sections",
    "title": "Gaia DR4 epoch radial velocities at TESS ephemerides: {n_post} TOI planet candidates with stellar or "
             "substellar-mass RV companions, including two at or below the hydrogen-burning limit",
    "csv": "RVEPH_candidates.csv", "controls_csv": "RVEPH_controls.csv", "numbers_csv": "RVEPH_numbers.csv",
    "pdf": "RVEPH_note.pdf",
    # the record's row classes and their tiers
    "classes": {"BD boundary": "1", "RV companion (lower limit)": "2", "low-mass-star EB": "3",
                "low-mass-star EB (lower limit)": "3", "diluted stellar EB": "3", "large-amplitude SB": "3"},
    "t1": {"limit": "TOI-3276", "bd_mass": "TOI-7728"},
    "t2": ["TOI-2946", "TOI-3232"],  # in the description's order
    "ctl": {"bd": "TOI-5422", "lambert": "TOI-5375", "binnenfeld": "TOI-4244"},
    # the note's Table 1 flags: letter, label (its caption) and how the CSV marks the row
    "flags": [("LL", "lower limit (R3 or review)"), ("A", "noise-cell audit (R1)"),
              ("B", "Binnenfeld et al. 2026 Table 2"), ("K", "Kostov et al. 2025 unvetted EB candidate")],
    # RVEPH_numbers.csv keys that count rows of the candidate table
    "count_keys": ["Npost", "NtierOne", "NtierTwo", "NtierThree", "Nlms", "Nlmsll", "Nfp", "Nsb", "Nll", "NauditRone",
                   "MaxAbsDphi", "MaxRank", "NrankOne"],
    "anchors": [
        "The Gaia DR4 epoch radial velocities (RVs) of TESS objects of interest (TOIs) were fitted at their known "
        "transit ephemerides with a pre-registered test whose false-alarm rate was measured on held-out constant stars "
        "before any target was analysed.",
        "This record lists {n_post} TOIs, all still planet candidates (PC) on ExoFOP on 8 December 2026, whose RVs show "
        "a companion at the TOI period with a minimum mass far above the planetary range, so the TOI is not a planet:",
        "tier 1 ({n1}): companions at or below the hydrogen-burning limit, {t1_limit} (a brown-dwarf or "
        "very-low-mass-star candidate at the limit) and {t1_bd} (brown-dwarf mass; grazing or diluted eclipse);",
        "tier 2 ({n2}): RV companions on blended Gaia sources, lower limits only ({t2_ll});",
        "tier 3 ({n3}): eclipsing low-mass-star binaries, a diluted stellar eclipsing binary and large-amplitude "
        "spectroscopic binaries.",
        "Masses are minimum masses (m2 sin i) from circular fits. These are RV companions of TOIs, not confirmed brown "
        "dwarfs.",
        "Fits of Gaia DR4 epoch RVs at TESS ephemerides were first published by Binnenfeld et al. (2026, "
        "arXiv:2612.03385); TOI-4244 is their result and appears here only as a comparison.",
        "Gaia DR4 values (epoch RVs used in the fits, DPAC orbit values, source parameters): (c) ESA/Gaia/DPAC, CC "
        "BY-NC 3.0 IGO. TESS data (MAST) and ExoFOP values keep their providers' terms.",
    ],
    "pdf_phrases": [
        "These are RV companions of TOIs, not confirmed brown dwarfs; masses are minimum masses from circular fits.",
        "Fits of Gaia DR4 epoch RVs at TESS ephemerides were first published by A. Binnenfeld et al. (2026)",
        "so the eclipse is grazing or diluted; I call it a brown-dwarf-mass RV companion.",
        "they have an RV companion at the TOI period, with no brown-dwarf label.",
        "In all tier-3 rows the TOI is not a planet.",
        "The TOIs, the Gaia data and the method idea (A. Binnenfeld et al. 2026) are not new.",
        "TOI-3276 is a candidate at the hydrogen-burning limit, not a confirmed brown dwarf.",
        "Flags: LL lower limit (R3 or review), A noise-cell audit (R1), B Binnenfeld et al. 2026 Table 2 (Section 5), "
        "K Kostov et al. 2025 unvetted EB candidate.",
    ],
    "desc_phrases": [
        "On {gone_trials} trials of held-out constant stars the false-detection rate was {gone_rate} %; on {g2b_n} known "
        "planets with small reflex amplitudes it was {g2b_rate} %; recall on known binaries was {rec_pct} %.",
        "Of {n_rows} target rows, {n_graded} were graded, {n_det} were detected and {n_leads} reached the lead level "
        "({n_expfalse} false leads expected).",
        "After novelty checks, one independent review and four record rules fixed in writing before they were applied, "
        "{n_post} TOIs are in this record. All are still planet candidates (PC) on ExoFOP, and for each the Gaia RVs "
        "show a companion at the TOI period and phase whose minimum mass is far above the planetary range, so the TOI "
        "is not a planet.",
        "{tier1}", "{tier2}", "{tier3}",
        "New: for each TOI, the RV companion at the TOI period in the Gaia DR4 epoch RVs, its minimum mass, and the "
        "resulting verdict that the TOI is not a planet. For none of them did a search find a published RV or "
        "spectroscopic companion.",
        "Not new: the TOIs and their ephemerides (TESS, ExoFOP); the Gaia DR4 epoch RVs (Gaia DPAC); the idea of "
        "fitting Gaia DR4 epoch RVs at TESS ephemerides, first published by Binnenfeld et al. (2026, arXiv:2612.03385), "
        "who flagged six TOIs including TOI-4244 (their result; shown here only as a comparison); photometric "
        "eclipsing-binary listings of some of these stars (Kostov et al. 2025; IJspeert et al. 2024) and ExoFOP "
        "comments on V-shaped transits.",
        "Checks before this record: {checks}.",
        "Controls: {controls}.",
        "{binnenfeld}",
        "Caveats: masses are minimum masses from circular fits and scale with the primary mass; eccentric orbits and "
        "blended light make K low; below about 10 km/s recall rests on injections and a few controls; depth-implied "
        "radii assume an undiluted, non-grazing transit; dispositions are those of ExoFOP on 8 December 2026. TOI-3276 "
        "is a candidate at the hydrogen-burning limit, not a confirmed brown dwarf. Rows with an occultation phase, "
        "shallow-eclipse rows from the Gaia eclipsing-binary table and TOIs with a discrepant period or phase were held "
        "back and are not in this record.",
        "Gaia values are (c) ESA/Gaia/DPAC under CC BY-NC 3.0 IGO and are not covered by CC BY 4.0. TESS and ExoFOP "
        "data keep their providers' terms.",
    ],
    # pieces of the description, filled from the CSVs and used both in the check above and in the README
    "tier1": "Tier 1 ({n1}): {t1_limit}, a companion at the hydrogen-burning boundary, m2 sin i = {t1_limit_m} MJ: a "
             "brown-dwarf or very-low-mass-star candidate, not a planet (listed without a period as an unvetted "
             "eclipsing-binary candidate by Kostov et al. 2025). {t1_bd}, a brown-dwarf-mass RV companion, m2 sin i = "
             "{t1_bd_m} MJ; its transit depth implies a grazing or diluted eclipse.",
    "tier2": "Tier 2 ({n2}): {t2a} (m2 sin i >= {t2a_m} MJ) and {t2b} (>= {t2b_m} MJ): RV companions at the TOI period "
             "on blended Gaia sources (close WDS pairs, multi-peak images), so only lower limits and no brown-dwarf "
             "label.",
    "tier3": "Tier 3 ({n3}): eclipsing low-mass-star binaries, TOI not a planet: {lms}; lower limits (blended or "
             "contaminated): {lmsll}; a diluted stellar eclipsing binary: {fp}; large-amplitude spectroscopic binaries "
             "(EB false positives, no mass quoted): {sb}.",
    # the published description as edited on 2026-12-08 (metadata-only edit, same DOI and files)
    "checks": "rows whose noise cell borrows another cell's model were refitted with the cell's own model where that "
              "cell has at least 3 stars (all refitted rows stay above the lead threshold; {a_unrefit}, in a "
              "{a_unrefit_n}-star cell, could not be refitted and is flagged A in the table); every row's RV phase agrees with the TESS ephemeris within {max_dphi} cycle, "
              "and the TOI period ranks within the top {max_rank} peaks of a blind periodogram over 0.3-100 d; m2 sin i "
              "is a lower limit wherever RUWE > 1.4, ipd_frac_multi_peak > 2 or a WDS pair is closer than 2 arcsec",
    "controls": "the fit recovers the published brown dwarf {c_bd} b ({c_bd_k} +- {c_bd_e} km/s against {c_bd_p}), "
                "{c_l} B ({c_l_k} +- {c_l_e} against {c_l_p} +- {c_l_pe} km/s, {c_l_sig} sigma high) and {c_b} "
                "({c_b_k} against Binnenfeld et al.'s {c_b_p} km/s). For {dk_n} graded stars with a Gaia DR4 "
                "spectroscopic orbit at the same period, the median ratio of fitted K to the DPAC K1 is {dk_med} "
                "({dk_medc} for the {dk_nc} with e < 0.2)",
    "binnenfeld": "Binnenfeld et al. (2026) list {b_list} without an RV flag. Their RV screening folded the epoch RVs on "
                  "the Gaia photometric-pipeline ephemerides, which for these three stars are not the TESS periods; at "
                  "those ephemerides our frozen test detects nothing either. The two analyses agree.",
    # README and findings.csv text
    "object": "{n_post} TOI planet candidates with stellar or substellar-mass RV companions (tier 1: {n1}, tier 2: "
              "{n2}, tier 3: {n3})",
    "summary": "{n_post} TOIs, all still planet candidates (PC) on ExoFOP on 8 December 2026, whose RVs show a companion "
               "at the TOI period with a minimum mass far above the planetary range, so the TOI is not a planet; tier "
               "1 ({n1}): companions at or below the hydrogen-burning limit, {t1_limit} (a brown-dwarf or "
               "very-low-mass-star candidate at the limit) and {t1_bd} (brown-dwarf mass; grazing or diluted eclipse); "
               "these are RV companions of TOIs, not confirmed brown dwarfs; fits of Gaia DR4 epoch RVs at TESS "
               "ephemerides were first published by Binnenfeld et al. (2026, arXiv:2612.03385)",
    "what": "TOI planet candidates with stellar or substellar-mass RV companions (Gaia DR4 epoch RVs at TESS "
            "ephemerides), including two at or below the hydrogen-burning limit",
    "systems": "{n_post} TOIs, all still planet candidates (PC) on ExoFOP on 8 December 2026, whose RVs show a "
               "companion at the TOI period with a minimum mass far above the planetary range, so the TOI is not a "
               "planet. The Gaia DR4 epoch radial velocities (RVs) of TESS objects of interest (TOIs) were fitted at "
               "their known transit ephemerides with a pre-registered test whose false-alarm rate was measured on "
               "held-out constant stars before any target was analysed. {tier1} {tier2} {tier3}",
    "new": "for each TOI, the RV companion at the TOI period in the Gaia DR4 epoch RVs, its minimum mass, and the "
           "resulting verdict that the TOI is not a planet; for none of them did a search find a published RV or "
           "spectroscopic companion",
    "not_new": "the TOIs and their ephemerides (TESS, ExoFOP); the Gaia DR4 epoch RVs (Gaia DPAC); the idea of fitting "
               "Gaia DR4 epoch RVs at TESS ephemerides, first published by Binnenfeld et al. (2026, arXiv:2612.03385), "
               "who flagged six TOIs including TOI-4244 (their result; shown here only as a comparison); photometric "
               "eclipsing-binary listings of some of these stars (Kostov et al. 2025; IJspeert et al. 2024) and ExoFOP "
               "comments on V-shaped transits",
    "controls_text": "a test, thresholds and false-alarm controls fixed in advance: on {gone_trials} trials of held-out "
                     "constant stars the false-detection rate was {gone_rate} %; on {g2b_n} known planets with small "
                     "reflex amplitudes it was {g2b_rate} %; recall on known binaries was {rec_pct} %; of {n_rows} "
                     "target rows, {n_graded} were graded, {n_det} were detected and {n_leads} reached the lead level "
                     "({n_expfalse} false leads expected); {controls}; checks before this record: {checks}",
    "caveat": "these are RV companions of TOIs, not confirmed brown dwarfs; {t1_limit} is a candidate at the "
              "hydrogen-burning limit, not a confirmed brown dwarf; for {t1_bd} (a brown-dwarf-mass RV companion) the "
              "transit depth implies a grazing or diluted eclipse ({t1_bd_radius}); {t2a} and {t2b} are on blended "
              "Gaia sources (close WDS pairs, multi-peak images), so only lower limits and no brown-dwarf label; masses "
              "are minimum masses from circular fits and scale with the primary mass; eccentric orbits and blended "
              "light make K low; below about 10 km/s recall rests on injections and a few controls; depth-implied "
              "radii assume an undiluted, non-grazing transit; dispositions are those of ExoFOP on 8 December 2026; "
              "rows with an occultation phase, shallow-eclipse rows from the Gaia eclipsing-binary table and TOIs with "
              "a discrepant period or phase were held back and are not in this record",
    # f_LL etc.: "<letter>, <label>: <TOIs>", with the record's reason or audit note for LL and A
    "flags_text": "{f_LL}; {f_A}; {f_B} (Binnenfeld et al. (2026) list them without an RV flag: their RV screening "
                  "folded the epoch RVs on the Gaia photometric-pipeline ephemerides, which for these three stars are "
                  "not the TESS periods, and at those ephemerides the record's frozen test detects nothing either; the "
                  "two analyses agree); {f_K}",
    "legend": "TOIs in the record's order; values as the note's Table 1 prints them. Tier (as the record defines it): "
              "1 = companion at or below the hydrogen-burning limit; 2 = RV companion, blended source (lower limit); "
              "3 = TOI false positive (low-mass-star EB, diluted stellar EB or large-amplitude SB). P: the TOI period; "
              "K: fitted semi-amplitude at the TOI period; m2 sin i: minimum companion mass (circular orbit), median "
              "(16-84th percentile) or lower limit (≥), none for the large-amplitude rows. Class: the record's row class "
              "(BD: brown dwarf; EB: eclipsing binary; SB: spectroscopic binary). Flags: LL lower limit (R3 or review), "
              "A noise-cell audit (R1), B Binnenfeld et al. 2026 Table 2, K Kostov et al. 2025 unvetted EB candidate. "
              "The record's `RVEPH_candidates.csv` gives every value at full precision, with the ephemeris, scores, "
              "phase and periodogram checks, blend flags, audit notes, prior public context and the record statement "
              "of each TOI; its controls ({ctl_list}) are in `RVEPH_controls.csv` and are not entries of this list. "
              "The record has no figure.",
}
RVEPH_KIND = "TOI planet candidates with stellar or substellar-mass RV companions"


# ---------------------------------------------------------------- RV-companion record, addendum
# Record 24974694 is an addendum to record 24969301 (RVEPH): six of the ten TOI leads that record held back.
RVEPHADD = {
    "key": "rvephadd", "block": "rvephadd-sections",
    "title": "Gaia DR4 epoch radial velocities at TESS ephemerides (addendum): {n} further TOI planet candidates with "
             "RV signals at the TOI period",
    "csv": "RVEPHadd_candidates.csv", "numbers_csv": "RVEPHadd_numbers.csv", "pdf": "RVEPHadd_note.pdf",
    "parent": "24969301", "lead": "TOI-4831", "anti": ["TOI-4661", "TOI-3606", "TOI-346"], "softened": "TOI-7895",
    "posthoc": "TOI-3490",
    # |K| and its error as the published description prints them (1 decimal); checked against the CSV to 0.06 km/s
    "kq": {"TOI-4831": ("7.6", "1.1"), "TOI-4661": ("44.2", "1.2"), "TOI-3606": ("33.6", "1.8"),
           "TOI-346": ("16.8", "2.0"), "TOI-7895": ("9.0", "1.4"), "TOI-3490": ("8.4", "1.3")},
    # the note's Table 1 flags
    "flags": [("LL", "lower limit"), ("AP", "anti-phase RV signal, no mass"),
              ("EC", "TESS ephemeris corrected post hoc"), ("PH", "post hoc (fails the parent record's rank rule R2)"),
              ("K", "Kostov et al. 2025 unvetted EB candidate")],
    "count_keys": ["Nadded", "NaddTierTwo", "NaddTierThree", "NaddAnti", "NaddPostHoc"],
    "anchors": [
        "This record is an addendum to the RV-EPH record (Zenodo, doi:10.5281/zenodo.24969301), which fitted the Gaia "
        "DR4 epoch radial velocities (RVs) of TESS objects of interest (TOIs) at their known transit ephemerides with a "
        "pre-registered test.",
        "That record held back 10 TOI leads. This addendum reports 6 of them (TOI-4831, TOI-4661, TOI-3606, TOI-346, "
        "TOI-7895, TOI-3490), all still planet candidates (PC) on ExoFOP on 8 December 2026,",
        "tier 2 (1): TOI-4831, an RV companion at the TOI period with a blend-biased lower limit on m2 sin i and no "
        "brown-dwarf label;",
        "tier 3 (5): four RV signals at the TOI period in anti-phase with the TESS ephemeris for a circular orbit "
        "(TOI-4661, TOI-3606, TOI-346, TOI-7895), and TOI-3490, which fails the parent record's published rank rule "
        "and is added only with a post-hoc label. These TOIs are not planets; no masses are given.",
        "Fits of Gaia DR4 epoch RVs at TESS ephemerides were first published by Binnenfeld et al. (2026, "
        "arXiv:2612.03385).",
    ],
    "pdf_phrases": [
        "TOI-4831 has an RV companion at the TOI period with m2 sin i ≥ 60 (48–71) MJ, a blend-biased lower "
        "limit, with no brown-dwarf label.",
        "the TOIs are not planets, and no masses are given.",
        "is added only with a post-hoc label. All six are still planet candidates on ExoFOP.",
        "It is not labelled a brown dwarf.",
        "The anti-phase reading of four rows assumes circular orbits.",
        "TOI-3490 rests on a posthoc check and fails a published rule.",
        "The TOIs, the Gaia data and the method idea (A. Binnenfeld et al. 2026) are not new.",
        "Masses (TOI-4831 only) are minimum masses from a circular fit and scale with M1; blending biases K low.",
    ],
    "desc_phrases": [
        "which fitted the Gaia DR4 epoch radial velocities (RVs) of TESS objects of interest (TOIs) at their transit "
        "ephemerides with a pre-registered test and listed 26 TOIs whose RVs show a companion at the TOI period. That "
        "record held back 10 further TOI leads.",
        "{n_words} are reported here, each with the disclosures that review required. The frozen test, thresholds, "
        "grades and fitted K values are unchanged, and these rows are not part of the parent record's count. All six "
        "are still planet candidates (PC) on ExoFOP.",
        "{lead} (tier 2): RV companion at the TOI period (K = {lead_k} +- {lead_e} km/s); m2 sin i {lead_m} MJ, "
        "blend-biased lower limit; no brown-dwarf label.",
        "The primary mass is the TIC value on a blended source (RUWE 2.34, TIC contamination ratio 1.24), and a "
        "low-mass-star companion is likely.",
        "{anti_list} (tier 3): RV signals at the TOI period (|K| = {anti_k}), anti-phase; eclipsing-binary false "
        "positives; no masses.",
        "{soft} (tier 3): RV signal at the TOI period (|K| = {soft_k} +- {soft_e} km/s), anti-phase for a circular fit; "
        "TOI not a planet; no masses.",
        "{ph} (tier 3, POST HOC): RV signal at the TOI period (|K| = {ph_k} +- {ph_e} km/s). It fails the parent "
        "record's published rank rule (the TOI period is at rank 7 in a blind periodogram, not in the top 3) and is "
        "added only with a post-hoc sampling check designed after the rank was seen: rank 7 or worse in 9 of 100 "
        "simulations (p = 0.09). Eclipsing-binary false positive; no masses.",
        "The anti-phase readings assume circular orbits; for TOI-346 and TOI-7895 an eccentric orbit can shift the "
        "apparent RV phase.",
        "New: for each TOI, the RV signal at the TOI period in the Gaia DR4 epoch RVs, the resulting verdict that it is "
        "not a planet, and for TOI-4831 the companion's minimum mass. For none of them did a search find a published RV "
        "or spectroscopic companion.",
        "Not new: the TOIs and their ephemerides (TESS, ExoFOP); the Gaia DR4 epoch RVs (Gaia DPAC); the method, its "
        "rules and checks (the parent record), and the idea of fitting Gaia DR4 epoch RVs at TESS ephemerides "
        "(Binnenfeld et al. 2026, arXiv:2612.03385); photometric, statistical and catalogue listings: TOI-3490 is an "
        "unvetted eclipsing-binary candidate of Kostov et al. (2025); TOI-3606 is a statistical false positive in "
        "arXiv:2611.20785 (photometry, no RVs) and an RS CVn-type variable in VSX and the ZTF catalogue of Chen et al. "
        "(2020) (photometric period 8.96 d); ExoFOP comments call the TOI-346 transit V-shaped; ExoFOP logs "
        "reconnaissance spectra of TOI-3490 and TOI-3606 without a posted orbit.",
        "Caveats: the TOI-4831 mass is a minimum mass from a circular fit and scales with the primary mass; blended "
        "light makes K low; TOI-3490 rests on a post-hoc check; dispositions are those of ExoFOP on 8 December 2026.",
        "Gaia values are (c) ESA/Gaia/DPAC under CC BY-NC 3.0 IGO and are not covered by CC BY 4.0. TESS and ExoFOP "
        "data keep their providers' terms.",
    ],
    "pieces": {
        "tier2": "Tier 2 (1): {lead}, an RV companion at the TOI period (K = {lead_k} +- {lead_e} km/s) with m2 sin i "
                 "{lead_m} MJ, a blend-biased lower limit and no brown-dwarf label.",
        "tier3": "Tier 3 (5): {anti_list}: RV signals at the TOI period (|K| = {anti_k}), anti-phase, eclipsing-binary "
                 "false positives, no masses; {soft}: RV signal at the TOI period (|K| = {soft_k} +- {soft_e} km/s), "
                 "anti-phase for a circular fit, TOI not a planet, no masses; {ph}: POST HOC, an RV signal at the TOI "
                 "period (|K| = {ph_k} +- {ph_e} km/s) that fails the parent record's published rank rule (the TOI "
                 "period is at rank 7 in a blind periodogram, not in the top 3) and is added only with a post-hoc "
                 "sampling check designed after the rank was seen (rank 7 or worse in 9 of 100 simulations, p = 0.09); "
                 "eclipsing-binary false positive, no masses.",
    },
    "object": "{n} further TOI planet candidates with RV signals at the TOI period (tier 2: 1, tier 3: 5)",
    "summary": "{n} of the 10 TOI leads held back by the RV-EPH record (entry 18, Zenodo 10.5281/zenodo.24969301), all "
               "still planet candidates (PC) on ExoFOP on 8 December 2026: {lead}, an RV companion at the TOI period "
               "with m2 sin i {lead_m} MJ, a blend-biased lower limit, no brown-dwarf label; {anti_list}, "
               "eclipsing-binary false positives (anti-phase RV signals, no masses); {soft} (anti-phase for a circular "
               "fit, no masses); {ph} (POST HOC: fails the parent record's rank rule)",
    "what": "further TOI planet candidates with RV signals at the TOI period (addendum to entry 18; Gaia DR4 epoch RVs "
            "at TESS ephemerides)",
    "systems": "{n} of the 10 TOI leads held back by the RV-EPH record (entry 18; Zenodo, "
               "doi:10.5281/zenodo.24969301), which fitted the Gaia DR4 epoch radial velocities (RVs) of TESS objects "
               "of interest (TOIs) at their transit ephemerides with a pre-registered test and listed 26 TOIs whose "
               "RVs show a companion at the TOI period; all {n} are still planet candidates (PC) on ExoFOP on 8 "
               "December 2026. The frozen test, thresholds, grades and fitted K values are unchanged, and these rows "
               "are not part of the parent record's count. {tier2} {tier3} The anti-phase readings assume circular "
               "orbits; for TOI-346 and TOI-7895 an eccentric orbit can shift the apparent RV phase.",
    "new": "for each TOI, the RV signal at the TOI period in the Gaia DR4 epoch RVs, the resulting verdict that it is "
           "not a planet, and for TOI-4831 the companion's minimum mass; for none of them did a search find a "
           "published RV or spectroscopic companion",
    "not_new": "the TOIs and their ephemerides (TESS, ExoFOP); the Gaia DR4 epoch RVs (Gaia DPAC); the method, its "
               "rules and checks (the parent record), and the idea of fitting Gaia DR4 epoch RVs at TESS ephemerides "
               "(Binnenfeld et al. 2026, arXiv:2612.03385); photometric, statistical and catalogue listings: TOI-3490 "
               "is an unvetted eclipsing-binary candidate of Kostov et al. (2025); TOI-3606 is a statistical false "
               "positive in arXiv:2611.20785 (photometry, no RVs) and an RS CVn-type variable in VSX and the ZTF "
               "catalogue of Chen et al. (2020) (photometric period 8.96 d); ExoFOP comments call the TOI-346 transit "
               "V-shaped; ExoFOP logs reconnaissance spectra of TOI-3490 and TOI-3606 without a posted orbit",
    "caveat": "the TOI-4831 mass is a minimum mass from a circular fit and scales with the primary mass; blended light "
              "makes K low; TOI-3490 rests on a post-hoc check; dispositions are those of ExoFOP on 8 December 2026",
    "legend": "TOIs in the record's order; values as the note's Table 1 prints them. Tier: 2 = RV companion at the TOI "
              "period with a blend-biased lower limit on m2 sin i; 3 = TOI false positive, no mass. P: the TOI "
              "period; K: fitted fixed-phase semi-amplitude at the TOI period (negative: anti-phase); m2 sin i: "
              "minimum companion mass (circular orbit), lower limit (≥; median rounded down, 16-84th "
              "percentiles rounded outward) or none. Flags: LL lower limit; AP anti-phase RV signal, no mass; EC TESS "
              "ephemeris corrected post hoc; PH post hoc (fails the parent record's rank rule R2); K Kostov et al. "
              "2025 unvetted EB candidate. The record's `RVEPHadd_candidates.csv` gives every value at full "
              "precision, with the ephemeris, scores, phase and periodogram checks, blend flags, why each row was "
              "held, its disclosure and the record statement of each TOI. The record has no figure.",
}
RVEPHADD_KIND = "further TOI planet candidates with RV signals at the TOI period (addendum)"


# ---------------------------------------------------------------- RV-companion record, second addendum
# Record 24988002 is a second addendum to record 24969301 (RVEPH; first addendum 24974694, RVEPHADD): one TOI.
# {Key} is the value RVEPHadd2_numbers.csv gives for that key (as the note prints it); each one used is checked
# against the record row (RVEPHadd2_candidates.csv) in build_rvephadd2.
RVEPHADD2 = {
    "key": "rvephadd2", "block": "rvephadd2-sections",
    "title": "Gaia DR4 epoch radial velocities at TESS ephemerides (addendum II): {toi_full} has a companion at or "
             "above the hydrogen-burning boundary",
    "csv": "RVEPHadd2_candidates.csv", "numbers_csv": "RVEPHadd2_numbers.csv", "pdf": "RVEPHadd2_note.pdf",
    "parent": "24969301", "first_addendum": "24974694",
    "anchors": [
        "This record is a second addendum to the RV-EPH record (Zenodo, doi:10.5281/zenodo.24969301), which fitted the "
        "Gaia DR4 epoch radial velocities (RVs) of TESS objects of interest (TOIs) at their known transit ephemerides "
        "with a pre-registered test; the first addendum is doi:10.5281/zenodo.24974694.",
        "It reports one TOI of that search that neither record posted, {toi_full} (TIC {tic}; Gaia DR3/DR4 {gaia}), a "
        "planet candidate on ExoFOP on 8 December 2026, after a pre-registered one-or-two-orbit analysis and one "
        "independent review:",
        "the {Nep} Gaia DR4 RVS epochs show one orbit at the TOI period (P = {Pa} d, K = {Ka} +- {sKa} km/s, "
        "circular);",
        "m2 sin i = {Mmed} ({Mlo}-{Mhi}) MJ for the TIC primary mass and {MFL} MJ for the Gaia DR4 FLAME mass: a "
        "companion at or above the hydrogen-burning boundary (very-low-mass-star / BD-boundary candidate); the TOI is "
        "not a planet;",
        "the DPAC SB1 period ({Pdpac} d), fitted to the same epochs, is not required and is consistent with leakage of "
        "the {Pa}-d orbit;",
        "circular orbit assumed; not confirmed by independent RVs (two archival single-epoch RVs are consistent with "
        "the orbit but do not confirm it).",
        "Fits of Gaia DR4 epoch RVs at TESS ephemerides were first published by Binnenfeld et al. (2026, "
        "arXiv:2612.03385).",
    ],
    "pdf_phrases": [
        "Its {Nep} Gaia DR4 RVS epoch velocities show an orbit at the TOI period, P = {Pa} d, with K = {Ka} ± {sKa} "
        "km/s (circular; FAR ≤ {FARa} with {Nnull_c} nulls).",
        "This gives m2 sin i = {Mmed} ({Mlo}–{Mhi}) MJ for M1 = {MoneTIC} ± {sMoneTIC} M⊙ (TIC 8) and {MFL} MJ for "
        "the Gaia DR4 FLAME M1 = {MoneFL} M⊙.",
        "Circular orbit assumed; e < {Eeight} not excluded.",
        "The orbit is not confirmed by independent RVs.",
        "Not new: the TOI, the Gaia data, the DPAC solution, these listings and the method idea (A. Binnenfeld et al. "
        "2026).",
        # the note's Table 1 (pdftotext reads its label and value cells in turn), the cells quoted in the table below
        "P (TOI); epochs (span) {Pafive} d; {Nep} ({Tspan_c} d) K (circular, free phase); γ {Ka} ± {sKa}; {Gam} ± "
        "{sGam} km/s",
        "m2 sin i, M1 = {MoneTIC} ± {sMoneTIC} (TIC) m2 sin i, M1 = {MoneFL} (FLAME)",
        "{Mmed} ({Mlo}–{Mhi}) MJ {MFL} MJ {MfixLo}–{MfixHi} MJ",
    ],
    "desc_phrases": [
        "the first addendum is doi:10.5281/zenodo.24974694.",
        "{toi_full} was a lead of that search that neither record posted, because the Gaia DPAC DR4 SB1 solution for "
        "the star, fitted to the same RVS epochs, has a different period. This record reports a one-or-two-orbit "
        "analysis of it that followed a pre-registration written before any new data of the star were opened "
        "(included in the code archive), with one independent review of the result.",
        "{toi_full} (TIC {tic}; Gaia DR3/DR4 {gaia}) is a TESS planet candidate. Its {Nep} Gaia DR4 RVS epoch "
        "velocities show an orbit at the TOI period, P = {Pa} d, with K = {Ka} +- {sKa} km/s (circular; FAR <= {FARa} "
        "with {Nnull_c} nulls). This gives m2 sin i = {Mmed} ({Mlo}-{Mhi}) MJ for M1 = {MoneTIC} +- {sMoneTIC} Msun "
        "(TIC 8) and {MFL} MJ for the Gaia DR4 FLAME M1 = {MoneFL} Msun. Circular orbit assumed; e < {Eeight} not "
        "excluded. A companion at or above the hydrogen-burning boundary (very-low-mass-star / BD-boundary "
        "candidate); TOI not a planet. One orbit explains the velocities: the DPAC SB1 period ({Pdpac} d), fitted to "
        "the same epochs, is not required once the {Pa}-d orbit is fitted and is consistent with leakage of it. The "
        "RVs prefer P over P/2. Two archival single-epoch RVs (TRES and LAMOST MRS) are consistent with the orbit but "
        "do not confirm it. Not confirmed by independent RVs.",
        "New: the RV orbit at the TOI period in the Gaia DR4 epoch RVs, the companion's minimum mass, and the finding "
        "that the DPAC SB1 period is not required. A search found no published orbit, companion mass or RV analysis "
        "of this star.",
        "the TOI and its ephemeris (TESS, ExoFOP; a planet candidate, TFOPWG PC);",
        "the Gaia DR4 epoch RVs and the DPAC SB1 solution (Gaia DPAC);",
        "the method of the parent record, and the idea of fitting Gaia DR4 epoch RVs at TESS ephemerides (Binnenfeld "
        "et al. 2026, arXiv:2612.03385);",
        "catalogue listings: an unvetted eclipsing-binary candidate of Kostov et al. (2025, no period); a T16 transit "
        "candidate at 9.930 d, half the TOI period, of Roth et al. (2026); the DPAC SB1 solution in one public GitHub "
        "selection list and the TOI in one public target queue, neither with a claim;",
        "ExoFOP follow-up: one TRES reconnaissance spectrum (2026-09-21, RV {TrRV} km/s) and an observing note asking "
        "for a second TRES spectrum near phase 0.75. This is active follow-up by another team that may measure the "
        "orbit independently.",
        "Caveats: circular orbit assumed (e < {Eeight} not excluded); the masses are minimum masses and scale with M1 "
        "(TIC {MoneTIC} or FLAME {MoneFL} Msun); only Gaia RVs constrain the orbit, and the DPAC SB1 comes from the "
        "same epochs; second orbits with K below about {KinjEight} km/s are not excluded; the two archival ground RVs "
        "are consistent with the orbit but do not confirm it (instrument zero points); the SB1 nulls and injections, "
        "P against P/2, the fixed-phase K and the ground-RV predictions are post hoc; dispositions are those of ExoFOP "
        "on 8 December 2026.",
        "Gaia values are (c) ESA/Gaia/DPAC under CC BY-NC 3.0 IGO and are not covered by CC BY 4.0. TESS, ExoFOP and "
        "LAMOST data keep their providers' terms.",
    ],
    # The entry's text: the description's sentences above (desc_phrases 1, 2 and 3; 4; 5 to 9; 10), with the entry
    # numbers of the parent record and the first addendum.
    "systems": "{toi_full} (TIC {tic}; Gaia DR3/DR4 {gaia}), a planet candidate (PC) on ExoFOP on 8 December 2026, was "
               "a lead of the RV-EPH search (entry 18; Zenodo, doi:10.5281/zenodo.24969301; first addendum: entry 20, "
               "doi:10.5281/zenodo.24974694) that neither record posted, because the Gaia DPAC DR4 SB1 solution for "
               "the star, fitted to the same RVS epochs, has a different period. This record reports a "
               "one-or-two-orbit analysis of it that followed a pre-registration written before any new data of the "
               "star were opened (included in the code archive), with one independent review of the result. Its "
               "{Nep} Gaia DR4 RVS epoch velocities show an orbit at the TOI period, P = {Pa} d, with K = {Ka} +- "
               "{sKa} km/s (circular; FAR <= {FARa} with {Nnull_c} nulls). This gives m2 sin i = {Mmed} ({Mlo}-{Mhi}) "
               "MJ for M1 = {MoneTIC} +- {sMoneTIC} Msun (TIC 8) and {MFL} MJ for the Gaia DR4 FLAME M1 = {MoneFL} "
               "Msun. Circular orbit assumed; e < {Eeight} not excluded. A companion at or above the hydrogen-burning "
               "boundary (very-low-mass-star / BD-boundary candidate); TOI not a planet. One orbit explains the "
               "velocities: the DPAC SB1 period ({Pdpac} d), fitted to the same epochs, is not required once the "
               "{Pa}-d orbit is fitted and is consistent with leakage of it. The RVs prefer P over P/2. Two archival "
               "single-epoch RVs (TRES and LAMOST MRS) are consistent with the orbit but do not confirm it. Not "
               "confirmed by independent RVs.",
    "new": "the RV orbit at the TOI period in the Gaia DR4 epoch RVs, the companion's minimum mass, and the finding "
           "that the DPAC SB1 period is not required; a search found no published orbit, companion mass or RV "
           "analysis of this star",
    "not_new": "the TOI and its ephemeris (TESS, ExoFOP; a planet candidate, TFOPWG PC); the Gaia DR4 epoch RVs and "
               "the DPAC SB1 solution (Gaia DPAC); the method of the parent record, and the idea of fitting Gaia DR4 "
               "epoch RVs at TESS ephemerides (Binnenfeld et al. 2026, arXiv:2612.03385); catalogue listings: an "
               "unvetted eclipsing-binary candidate of Kostov et al. (2025, no period); a T16 transit candidate at "
               "9.930 d, half the TOI period, of Roth et al. (2026); the DPAC SB1 solution in one public GitHub "
               "selection list and the TOI in one public target queue, neither with a claim; ExoFOP follow-up: one "
               "TRES reconnaissance spectrum (2026-09-21, RV {TrRV} km/s) and an observing note asking for a second "
               "TRES spectrum near phase 0.75, active follow-up by another team that may measure the orbit "
               "independently",
    "caveat": "circular orbit assumed (e < {Eeight} not excluded); the masses are minimum masses and scale with M1 "
              "(TIC {MoneTIC} or FLAME {MoneFL} Msun); only Gaia RVs constrain the orbit, and the DPAC SB1 comes from "
              "the same epochs; second orbits with K below about {KinjEight} km/s are not excluded; the two archival "
              "ground RVs are consistent with the orbit but do not confirm it (instrument zero points); the SB1 nulls "
              "and injections, P against P/2, the fixed-phase K and the ground-RV predictions are post hoc; "
              "dispositions are those of ExoFOP on 8 December 2026",
    "object": "{toi_full} (TIC {tic}), a TOI planet candidate with an RV companion at or above the hydrogen-burning "
              "boundary",
    "summary": "{toi_full}, a planet candidate (PC) on ExoFOP on 8 December 2026: its {Nep} Gaia DR4 RVS epoch "
               "velocities show one orbit at the TOI period (P = {Pa} d, K = {Ka} +- {sKa} km/s, circular); m2 sin i = "
               "{Mmed} ({Mlo}-{Mhi}) MJ for the TIC primary mass and {MFL} MJ for the Gaia DR4 FLAME mass: a companion "
               "at or above the hydrogen-burning boundary (very-low-mass-star / BD-boundary candidate); the TOI is not "
               "a planet; circular orbit assumed; not confirmed by independent RVs; second addendum to the RV-EPH "
               "record (entry 18, Zenodo 10.5281/zenodo.24969301; first addendum: entry 20, 10.5281/zenodo.24974694)",
    "what": "{toi_full}: RV companion at or above the hydrogen-burning boundary, {Pa} d; TOI not a planet (second "
            "addendum to entry 18; Gaia DR4 epoch RVs at TESS ephemerides)",
    "legend": "Values as the note's Table 1 prints them. P: the TOI period; K: fitted semi-amplitude of the circular "
              "orbit at the TOI period (free phase); m2 sin i: minimum companion mass (circular orbit), for the TIC 8 "
              "primary mass (M1 = {MoneTIC} ± {sMoneTIC} Msun; median and 16-84th percentiles) and for the Gaia DR4 "
              "FLAME mass (M1 = {MoneFL} Msun). The record's `{csv}` gives every value at full precision, with "
              "the ephemeris, false-alarm rates, phase checks, the fixed-phase fit, the DPAC SB1 tests, the TESS and "
              "ground-RV checks, prior public context and the record statement. The note's Figure 1 (the RV orbit and "
              "the TESS light curve) is in the record's PDF and is not reproduced here.",
}
RVEPHADD2_KIND = "TOI planet candidate with an RV companion at or above the hydrogen-burning boundary (addendum II)"


# ---------------------------------------------------------------- Wolf-Rayet candidates (one record, 10 candidates)
# Record 25104359 lists Gaia DR4 sources that the DPAC emission-line-star classifier (ESP-ELS, table ApEmission) labels
# as Wolf-Rayet (wC or wN) and that are not known Wolf-Rayet stars or known objects of another class, vetted in two
# rounds: 3 primary and 7 secondary unconfirmed candidates (an editorial split made after the vetting, not a test). It
# is ONE entry of this list; its side-list sources (ELSWR_sidelists.csv) are not entries. Candidates are listed in the
# record's order (the note's Table 1). Every per-candidate value is read from ELSWR_candidates.csv and printed as the
# note's Table 1 prints it; with --render-pdf-figures that table is checked against the note's text, in list order.
# The counts are computed from the two CSVs; every phrase is checked against the record's README and, when run online,
# its published description, as are each candidate's position, G, label, P_WR and flag as the description prints them.
ELSWR = {
    "key": "elswr", "block": "elswr-sections",
    "title": "{Prim_w} primary and {sec_w} secondary unconfirmed Wolf-Rayet star candidates newly labelled by the Gaia "
             "DR4 emission-line classifier: a vetted, dated list",
    "csv": "ELSWR_candidates.csv", "side_csv": "ELSWR_sidelists.csv", "pdf": "ELSWR_note.pdf",
    # the primary list as the record gives it (checked against the CSV's list column)
    "primary_ids": ["5971899966375062912", "2175530888252945024", "4281546214691615872"],
    "lists": ("primary", "secondary"),
    "side_lists": ("not_advanced", "known_listed", "unchecked", "removed_by_rule", "not_vetted"),
    "max_abs_b_deg": 5.0,
    "figure": {"name": "fig_elswr.png", "file": "ELSWR_xp_wc_comparison.png", "max_kb": 400},
    "anchors": [
        "Of 406 DR4 sources with a Wolf-Rayet label, 22 passed the selection and {n_kept} survived the vetting. "
        "{n_cand} are listed as unconfirmed candidates: a primary list of {n_prim} (two with Gaia XP spectra showing the "
        "pattern of early-type WC stars, in a post-hoc comparison; one with Wolf-Rayet-like infrared colours and an "
        "X-ray source) and a secondary list of {n_sec} (Wolf-Rayet-like infrared colours, which look-alikes also pass).",
        "The side lists hold those {n_na} sources not advanced, {n_listed} sources already in emission-line catalogues "
        "(Wolf-Rayet nature untested), {n_unch} unchecked sources, {n_rem} sources removed by rule as probable "
        "look-alikes (unconfirmed) and {n_nv} sources that were not vetted.",
        "Purity is not a number: I expect a minority of the {n_cand} to be genuine Wolf-Rayet stars. Only a spectrum can "
        "confirm one. This is a dated target list for follow-up spectroscopy.",
        "Not spectroscopically classified Wolf-Rayet stars: no candidate has a spectrum.",
        "| `ELSWR_xp_wc_comparison.png` | Gaia DR3 XP spectra of the wC candidates against known WC stars and removed "
        "sources (post hoc, not a test) |",
        "Column rules: identifiers are Gaia DR4 source_id (int64, as strings in the CSV); RA and Dec in degrees, ICRS, "
        "epoch J2017.5; missing values are empty cells.",
    ],
    # the note's Table 1 header of each list (pdftotext); its rows are added by build_elswr()
    "list_heads": {
        "primary": "Primary list ({n}): the Gaia XP pattern of early-type WC stars (post hoc), or Wolf-Rayet-like "
                   "infrared colours + an X-ray source",
        "secondary": "Secondary list ({n}): label + Wolf-Rayet-like infrared colours, which look-alikes also pass",
    },
    "pdf_phrases": [
        "Of the {n_kept} sources kept by the vetting, I list {n_cand} as candidates ({n_wc} wC, {n_wn} wN; Table 1): a "
        "primary list of {n_prim} and a secondary list of {n_sec}.",
        "Purity. There is no out-of-training recall (Section 2), so the purity of this list is not a number. I expect a "
        "minority of the {n_cand} to be genuine Wolf-Rayet stars.",
        "RA, Dec: ICRS, epoch J2017.5 (deg); G: Gaia DR4; label, PWR (pWC/pWN) and flag: DR4 ESP-ELS (flag 0 = "
        "unambiguous, 4 = ambiguous);",
        "Table 2 gives the {n_side} sources that are not counted as candidates. All of them are still worth a spectrum.",
        "Figure 1. {caption}",
    ],
    "caption": "Gaia DR3 XP spectra (GaiaXPy 2.2.0), each divided by its median over 600–1000 nm and offset. Left to "
               "right: the three wC candidates with an XP spectrum (5975143078986892544 is on the secondary list); known "
               "early-type and late-type WC stars from the GWRC; the three sources removed by the variability rule that "
               "have an XP spectrum (they have no other spectra). Dotted lines mark 465, 580, 706, 772, 828 and 971 nm. "
               "This is a post-hoc comparison, not a test.",
    "desc_phrases": [
        "{Prim_w} primary and {sec_w} secondary unconfirmed Wolf-Rayet star candidates newly labelled in Gaia DR4 (the "
        "primary/secondary split is an editorial choice made after vetting): a vetted, dated list for spectroscopic "
        "follow-up.",
        "I selected Gaia DR4 sources that the DPAC emission-line-star classifier (ESP-ELS, table ApEmission) labels as "
        "Wolf-Rayet, and I expect only a minority of the candidates to be genuine Wolf-Rayet stars. Only a spectrum can "
        "confirm one.",
        "The selection kept sources labelled wC or wN with P_WR = pWC + pWN >= 0.60 and G < 17.65.",
        "Of 406 DR4 sources with a Wolf-Rayet label, 22 remained. Two vetting rounds followed; each round's rules were "
        "committed before that round's new data were read.",
        "{n_rem} sources were removed by a variability and colour rule as probable look-alikes (unconfirmed: none has a "
        "spectrum). {n_listed} were set aside because they are already listed in H-alpha or emission-line catalogues; "
        "one of them is flagged there as not a likely emitter. {n_unch} were set aside because I could not check them "
        "in the catalogue listings. {n_kept} sources survived the vetting, and I list {n_cand} of them as candidates: a "
        "primary list of {n_prim}: two wC candidates whose Gaia XP spectra show the emission pattern of known "
        "early-type WC stars, in a comparison made after the results were known, and one that passes the "
        "pre-registered infrared cuts and has a hard, variable X-ray source 2.4\" away; a secondary list of {n_sec}: "
        "the evidence is the DR4 label plus infrared colours that look-alikes also pass. I did not advance the {n_na} "
        "sources that rest on the DR4 label alone; one of them is too faint at its Gaia parallax to be a massive "
        "Wolf-Rayet star.",
        "The split into a primary and a secondary list, and the decision not to advance {n_na_w} sources that rest on "
        "the DR4 label alone, is an editorial choice I made after the vetting; it is not a pre-registered test.",
        "In the sources listed below, I found no published spectrum, classification or prior Wolf-Rayet claim for any "
        "of the {n_kept}. This is a dated target list for follow-up spectroscopy, produced by an independent researcher "
        "with AI assistance.",
        "New: the selection of these {n_cand} Gaia DR4 sources as Wolf-Rayet candidates ({n_prim} primary, {n_sec} "
        "secondary), with the vetting record of each; the side lists: {n_na} sources not advanced (DR4 label only); "
        "{n_listed} sources already in emission-line catalogues whose Wolf-Rayet nature is untested; {n_unch} unchecked "
        "sources; and {n_rem} sources removed by rule, with the reasons.",
        "Not new: the ESP-ELS labels and class probabilities, and all Gaia astrometry, photometry, XP spectra and "
        "variability classes. These are results of the Gaia Data Processing and Analysis Consortium (DPAC).",
        "Several are in photometric catalogues (2MASS, AllWISE, IPHAS / VPHAS+, Gaia variability tables) or in "
        "infrared-colour YSO-candidate lists, and one is in the IRAS Point Source Catalogue. None of those sources "
        "classifies them spectroscopically.",
        "the infrared colour cuts (Faherty et al. 2014) and the Wolf-Rayet control sample (Rosslowe & Crowther 2015, "
        "the Galactic Wolf-Rayet Catalogue).",
        "Both gates were fixed in advance and passed. They are sanity checks on brighter, well-studied stars and do not "
        "measure the purity of this list. Recall: on the held-out half of the known Galactic Wolf-Rayet stars (GWRC "
        "v1.36, G < 17.65), the selection recovers 104 of 136 (0.765). False rate: 2 of 107 held-out SIMBAD-typed "
        "non-Wolf-Rayet sources with a DR4 label pass (0.019).",
        "The Faherty et al. (2014) cuts P1-P5 pass 96 of 111 Galactic Wolf-Rayet stars with usable 2MASS + AllWISE "
        "photometry (0.865). They also pass both of the removed sources that have usable photometry. The same "
        "photometry was already seen and used in the first vetting round, so this cut is not an independent test.",
        "The planned line test could not be validated.",
        "so no threshold was set, and the test neither removed nor supported anything.",
        "Only 3 of 30 Wolf-Rayet control stars had a usable field locus, so the test was never validated and was not "
        "applied.",
        "Local copies of eROSITA-DE DR1, the XMM-Newton serendipitous source catalogue 5XMM-DR15, the Chandra Source "
        "Catalog 2.2, Swift 2SXPS / LSXPS and ROSAT 2RXS. Matches are reported, and none was used to remove a "
        "candidate.",
        "All {n_cand} pass the Faherty infrared cuts.",
        "Follow-up order within the primary list (my judgement, made after the results were seen): {prio_first} first, "
        "then {prio_next}.",
        "No out-of-training recall. The 39 Galactic Wolf-Rayet stars published in 2024-2026 that fall in the validated "
        "range were checked. 37 already carried a Gaia DR3 ESP-ELS Wolf-Rayet label, 2 could not be checked, and none "
        "lacked one. So the classifier's success rate on genuinely new Wolf-Rayet stars is unknown, and the purity of "
        "this list is not a number.",
        "Look-alikes. The likely ones are dusty red giants and supergiants, carbon stars, young stellar objects, Be and "
        "other emission-line stars, and planetary-nebula nuclei. Several candidates carry photometric YSO or "
        "variable-star labels.",
        "4281546214691615872 and 5876863919361869184 come out at M_G of about -7.1 and -6.1: the bright end for "
        "Wolf-Rayet stars, and typical of red supergiants.",
        "Fields. All {n_cand} candidates lie within 5 deg of the Galactic plane, in crowded, heavily reddened fields "
        "(estimated A_G about 5-13 mag), where blending and nebular light can affect the XP spectra.",
        "It is a reason to observe the two WC-like candidates first and one basis of the editorial primary list, not a "
        "test.",
        "Lists. The primary and secondary lists, and the {n_na} sources not advanced, are an editorial choice made after "
        "the vetting, not a test; two of the {n_prim} primary rows rest on the post-hoc XP comparison.",
        "Novelty is claimed only against the named, dated sources below. Gaia DR4 is days old, and its labels are public "
        "to everyone.",
        "SIMBAD: CDS Strasbourg returned HTTP 404 at 13:03Z and 15:09Z, so the CfA mirror was used at 13:03Z",
        "Not vetted: {nv_sel_id} (G {nv_sel_g}, P_WR {nv_sel_p}): unchecked at the selection stage (no DR3 answer); "
        "{n_nv_faint} sources at 17.65 <= G < 18.25, outside the validated magnitude range.",
        "Gaia values are (c) ESA/Gaia/DPAC under CC BY-NC 3.0 IGO and are not covered by CC BY 4.0.",
    ],
    # The entry's text: the description's sentences above, in the third person.
    "candidates": "{n_cand} unconfirmed Wolf-Rayet star candidates ({n_wc} wC, {n_wn} wN): Gaia DR4 sources that the "
                  "DPAC emission-line-star classifier (ESP-ELS, table ApEmission) labels as Wolf-Rayet and that are not "
                  "known Wolf-Rayet stars or known objects of another class. A primary list of {n_prim}: two wC "
                  "candidates whose Gaia XP spectra show the emission pattern of known early-type WC stars, in a "
                  "comparison made after the results were known, and one that passes the pre-registered infrared cuts "
                  "and has a hard, variable X-ray source 2.4\" away; a secondary list of {n_sec}: the evidence is the "
                  "DR4 label plus infrared colours that look-alikes also pass. The selection kept sources labelled wC "
                  "or wN with P_WR = pWC + pWN >= 0.60 and G < 17.65 and removed known Wolf-Rayet stars and known "
                  "objects of other classes (the Galactic Wolf-Rayet Catalogue v1.36, Gaia DR3 ESP-ELS, SIMBAD): of 406 "
                  "DR4 sources with a Wolf-Rayet label, 22 remained. Two vetting rounds followed, each round's rules "
                  "committed before that round's new data were read; {n_kept} sources survived. The split into a "
                  "primary and a secondary list, and the decision not to advance {n_na_w} sources that rest on the DR4 "
                  "label alone, is an editorial choice made after the vetting; it is not a pre-registered test. "
                  "Follow-up order within the primary list (the author's judgement, made after the results were seen): "
                  "{prio_first} first, then {prio_next}",
    "new": "the selection of these {n_cand} Gaia DR4 sources as Wolf-Rayet candidates ({n_prim} primary, {n_sec} "
           "secondary), with the vetting record of each; the side lists ({n_na} sources not advanced, DR4 label only; "
           "{n_listed} sources already in emission-line catalogues whose Wolf-Rayet nature is untested; {n_unch} "
           "unchecked sources; {n_rem} sources removed by rule), with the reasons; in the named, dated sources checked, "
           "no published spectrum, classification or prior Wolf-Rayet claim was found for any of the {n_kept} sources "
           "kept by the vetting",
    "not_new": "the ESP-ELS labels and class probabilities, and all Gaia astrometry, photometry, XP spectra and "
               "variability classes, which are results of the Gaia Data Processing and Analysis Consortium (DPAC); the "
               "single objects: several are in photometric catalogues (2MASS, AllWISE, IPHAS / VPHAS+, Gaia "
               "variability tables) or in infrared-colour YSO-candidate lists, and one is in the IRAS Point Source "
               "Catalogue, none of which classifies them spectroscopically; the infrared colour cuts (Faherty et al. "
               "2014) and the Wolf-Rayet control sample (Rosslowe & Crowther 2015, the Galactic Wolf-Rayet Catalogue)",
    "controls": "two selection gates, fixed in advance and passed, which are sanity checks on brighter, well-studied "
                "stars and do not measure the purity of this list: on the held-out half of the known Galactic "
                "Wolf-Rayet stars (GWRC v1.36, G < 17.65) the selection recovers 104 of 136 (0.765), and 2 of 107 "
                "held-out SIMBAD-typed non-Wolf-Rayet sources with a DR4 label pass (0.019); the Faherty et al. (2014) "
                "infrared cuts P1-P5 pass 96 of 111 Galactic Wolf-Rayet stars with usable 2MASS + AllWISE photometry "
                "(0.865) and all {n_cand} candidates, but also both removed sources with usable photometry, and they "
                "reuse photometry seen in the first vetting round, so they are not an independent test; the Gaia XP "
                "line test could not be validated and neither removed nor supported anything, and the H-alpha test "
                "was never validated and was not applied; X-ray matches (eROSITA-DE DR1, 5XMM-DR15, Chandra Source "
                "Catalog 2.2, Swift 2SXPS / LSXPS, ROSAT 2RXS) are reported, and none was used to remove a candidate",
    # Version 2 (16 December 2026) adds a SPHEREx look at the two primary candidates with the WC-like XP pattern; no
    # file of version 1 changes. "summary" is appended to the entry's summary; "line" is the README line. Each phrase
    # is checked against the version-2 README (readme_phrases) and, online, the version-2 description (desc_phrases).
    "v2": {
        "readme": "ELSWR_v2_README.md",
        "summary": "; version 2 (doi:{doi}, 16 December 2026) adds a SPHEREx look at the two primary candidates with "
                   "the WC-like Gaia XP pattern: both show near-infrared carbon emission consistent with WC Wolf-Rayet "
                   "stars, in data independent of Gaia; under the plan fixed in advance the result is formally "
                   "inconclusive, and the candidates remain unconfirmed",
        "line": "a SPHEREx look at the two primary candidates with the WC-like Gaia XP pattern, {wc_ids}, with the "
                "public IRSA SPHEREx Spectrophotometry Tool (the method of Crowther & Smith 2026, MNRAS 553, "
                "stag1822), alongside three known WC stars and two field stars, under a plan fixed before any SPHEREx "
                "data was requested. Both show near-infrared carbon emission consistent with WC Wolf-Rayet stars, in "
                "data independent of Gaia. The clearer case is {clear_id}: C IV 2.08 um at roughly three times the "
                "continuum in all seven clean exposures (a field star in the same exposures is flat), emission at 0.97 "
                "and 3.3 um, and no Br gamma; beyond 2 um {blend_id} is blended with an equally Ks-bright star 10\" "
                "away. Under the plan fixed in advance the result is formally inconclusive, mainly because two of the "
                "three known WC comparison stars lost all or all but one of their points in the C IV 2.08 um window "
                "to quality flags. This look does not classify them: no subtype is assigned, a [WC] central star of a "
                "planetary nebula is not excluded, and the candidates remain unconfirmed",
        "ids": {"clear_id": "2175530888252945024", "blend_id": "5971899966375062912"},
        "readme_phrases": [
            "On 16 December 2026 I measured two primary candidates, Gaia DR4 {blend_id} and {clear_id}, with the "
            "public IRSA SPHEREx Spectrophotometry Tool, the method of Crowther & Smith (2026, MNRAS 553, stag1822;",
            "- Both candidates show near-infrared carbon emission consistent with WC Wolf-Rayet stars, in data "
            "independent of Gaia.",
            "- The clearer case is {clear_id}: C IV 2.08 um emission at roughly three times the continuum in all seven "
            "clean exposures (a field star in the same exposures is flat)",
            "- Under the plan's frozen rules the result is formally INCONCLUSIVE for both, mainly because two of the "
            "three WC comparison stars lost all or all but one of their points in the C IV 2.08 um window",
            "This look does not classify them: no subtype is assigned, a [WC] central star of a planetary nebula is "
            "not excluded, and the candidates remain unconfirmed.",
        ],
        "desc_phrases": [
            "Version 2 (16 December 2026): a SPHEREx look at the two primary candidates with the WC-like Gaia XP "
            "pattern is added. Version 1 (11 December 2026) follows below unchanged, and all its files are kept.",
            "On 16 December 2026 I measured {blend_id} and {clear_id} with the public IRSA SPHEREx Spectrophotometry "
            "Tool, the method of Crowther & Smith (2026, MNRAS 553, stag1822), alongside three known WC stars and two "
            "field stars, under a plan fixed before any SPHEREx data was requested.",
            "Both candidates show near-infrared carbon emission consistent with WC Wolf-Rayet stars, in data "
            "independent of Gaia.",
            "The clearer case is {clear_id}: C IV 2.08 um at roughly three times the continuum in all seven clean "
            "exposures (a field star in the same exposures is flat), emission at 0.97 and 3.3 um, and no Br gamma",
            "beyond 2 um it is blended with an equally Ks-bright star 10\" away.",
            "Under the plan fixed in advance the result is formally inconclusive, mainly because two of the three "
            "known WC comparison stars lost all or all but one of their points in the C IV 2.08 um window to quality "
            "flags",
            "This look does not classify them: no subtype is assigned, a [WC] central star of a planetary nebula is "
            "not excluded, and the candidates remain unconfirmed.",
        ],
    },
    "caveat": "unconfirmed candidates, not Wolf-Rayet stars: no candidate has a spectrum, only a spectrum can confirm "
              "one, and the record expects only a minority of the {n_cand} to be genuine Wolf-Rayet stars; there is no "
              "out-of-training recall (of the 39 Galactic Wolf-Rayet stars published in 2024-2026 in the validated "
              "range, 37 already carried a Gaia DR3 ESP-ELS Wolf-Rayet label, 2 could not be checked and none lacked "
              "one), so the classifier's success rate on genuinely new Wolf-Rayet stars is unknown and the purity of "
              "the list is not a number; the likely look-alikes are dusty red giants and supergiants, carbon stars, "
              "young stellar objects, Be and other emission-line stars, and planetary-nebula nuclei, and several "
              "candidates carry photometric YSO or variable-star labels; 4281546214691615872 and 5876863919361869184 "
              "come out at M_G of about -7.1 and -6.1 (Gaia parallaxes and a crude extinction estimate): the bright end "
              "for Wolf-Rayet stars, and typical of red supergiants; all {n_cand} lie within 5 deg of the Galactic "
              "plane, in crowded, heavily reddened fields where blending and nebular light can affect the XP spectra; "
              "the XP comparison was made after the results were seen and is a reason to observe the two WC-like "
              "candidates first, not a test; the primary and secondary lists are an editorial choice made after the "
              "vetting, not a test; novelty is claimed only against the named, dated sources of the record (11 "
              "December 2026; CDS SIMBAD returned HTTP 404, so the CfA mirror was used), and the Gaia DR4 labels are "
              "public to everyone",
    "side": "not counted as candidates, all still worth a spectrum: {n_na} not advanced (DR4 label only; an editorial "
            "choice made after the vetting): {ids_na}; {n_listed} in emission-line catalogues, Wolf-Rayet nature "
            "untested: {ids_listed}; {n_unch} unchecked (the catalogue-listing search failed twice): {ids_unch}; {n_rem} "
            "removed by the pre-registered variability and colour rule as probable look-alikes (unconfirmed): "
            "{ids_rem}; {n_nv} not vetted ({nv_sel_id}, unchecked at the selection stage, which already carries a Gaia "
            "DR3 emission-line WC label and so is not new in DR4 (correction added to the record on 13 December "
            "2026), and {n_nv_faint} at 17.65 ≤ G < 18.25, outside the validated magnitude range). The record's "
            "`{side_csv}` gives each source's reason",
    "object": "{n_cand} unconfirmed Wolf-Rayet star candidates ({n_prim} primary, {n_sec} secondary) newly labelled by "
              "the Gaia DR4 emission-line classifier",
    "summary": "{n_cand} unconfirmed Wolf-Rayet star candidates labelled wC or wN by the Gaia DR4 emission-line "
               "classifier (ESP-ELS) and not known Wolf-Rayet stars or known objects of another class: a primary list "
               "of {n_prim} (two with Gaia XP spectra showing the pattern of early-type WC stars, in a post-hoc "
               "comparison; one with Wolf-Rayet-like infrared colours and an X-ray source) and a secondary list of "
               "{n_sec} (Wolf-Rayet-like infrared colours, which look-alikes also pass); no candidate has a spectrum; "
               "the split is an editorial choice made after the vetting; a dated target list for follow-up spectroscopy",
    "what": "unconfirmed Wolf-Rayet star candidates newly labelled by the Gaia DR4 emission-line classifier (ESP-ELS); "
            "no spectra",
    "legend": "Candidates in the record's order, as the note's Table 1 prints them, in a primary and a secondary list "
              "(an editorial split made after the vetting, not a test). RA, Dec: ICRS, epoch J2017.5 (deg); G: Gaia "
              "DR4; label, P_WR (pWC/pWN) and flag: DR4 ESP-ELS (flag 0 = unambiguous, 4 = ambiguous); IR: the "
              "Faherty et al. (2014) infrared colour cuts; X-ray: matched source (LSXPS: Swift LSXPS); XP: a Gaia DR3 "
              "XP spectrum exists; WC pattern: the post-hoc XP comparison (n/a = no spectrum, or a wN label); Prio.: "
              "post-hoc follow-up order within the primary list. The record's `{csv}` gives every value at full "
              "precision, with the notes of each candidate.",
}
ELSWR_KIND = "unconfirmed Wolf-Rayet star candidates"


# ---------------------------------------------------------------- [Ba/Fe] companion masses (one record, a population)
# Record 25115951 compares the Gaia DR4 companion masses (dark-companion assumption) of GALAH DR4 dwarfs and subgiants
# with catalogue [Ba/Fe] >= +1.0 with those of matched controls, in a pre-registered test. It is a population result,
# not a list of candidate objects: it is ONE entry of this list, and its 99 + 223 systems (BaFe_DR4_systems.csv) are not
# entries. The record's wording is kept: "[Ba/Fe] >= +1 stars", not a validated set of Ba dwarfs, and not a discovery.
# The group counts, medians, mass windows, eccentricities, overlaps and the low-mass rows (the note's Table 1) are
# computed from the CSV; the parent counts and the 95% intervals of the medians are fixed text below. Every phrase is
# checked against the record's README and, with --render-pdf-figures, the note's text and, when run online, its
# published description.
BAFE = {
    "key": "bafe", "block": "bafe-sections",
    "title": "Companion masses of GALAH DR4 [Ba/Fe] >= +1 dwarfs and subgiants with Gaia DR4 astrometric orbits: a "
             "matched-control comparison",
    "csv": "BaFe_DR4_systems.csv", "pdf": "BaFe_DR4_note.pdf",
    "groups": {"b": "bafe_ge_1", "c": "control"},
    "parents": {"b": "262", "c": "2,620"},
    "window": "0.45-1.00", "low": "<0.45", "max_m2_msun": "1.2", "max_period_d": "2005",
    # the 95% intervals of the two medians, as the note prints them
    "ci": {"b": "0.582–0.600", "c": "0.407–0.458"},
    "figure": {"name": "fig_bafe.png", "file": "BaFe_DR4_m2_distributions.png", "max_kb": 400},
    "anchors": [
        "I selected {par_b} GALAH DR4 dwarfs and subgiants with catalogue [Ba/Fe] >= +1.0 and {par_c} controls with "
        "[Ba/Fe] <= +0.2, matched in Teff, log g, [Fe/H], G and parallax before any orbit was read. Gaia DR4 astrometric "
        "orbits pass the quality cuts for {n_b} of the [Ba/Fe] >= +1 stars ({frac_b}%) and {n_c} controls ({frac_c}%).",
        "the dark-assumption companion masses differ: p < 1e-4 (0 of 10,000 permutations reached the observed value), "
        "median {med_b} against {med_c} Msun.",
        "{win_b} of the {n_b} masses lie in 0.45-1.0 Msun, consistent with white dwarfs, but so do {win_c_pct}% of the "
        "control masses, and {low_b} of the {n_b} are low-mass companions (AMRF class I). None exceeds 1.2 Msun. This "
        "is a Gaia DR4 extension of the DR3 results of Rekhi et al. (2026) and Yamaguchi et al. (2026).",
        "Not a validated sample of Ba dwarfs. The selection-truth floor failed: none of the 11 independently published "
        "Ba dwarfs inside the parameter window reaches GALAH DR4 [Ba/Fe] >= +1.0, and GALAH DR4 [Ba/Fe] differs from "
        "high-resolution values by 0.34 dex rms (10 stars). The sample is \"GALAH DR4 dwarfs and subgiants with "
        "catalogue [Ba/Fe] >= +1.0\".",
        "Not confirmed white-dwarf companions. Every mass assumes a dark companion and the GALAH primary mass; no light "
        "test and no radial-velocity follow-up was done. The 0.45-1.0 Msun window is not a white-dwarf test: "
        "{win_c_pct}% of the controls fall in it too.",
        "Not a discovery. The 0.6 Msun peak and the low eccentricities of Ba-star companions are known; this is a dated "
        "DR4 table with a matched control.",
        "| `BaFe_DR4_systems.csv` | the {n_b} [Ba/Fe] >= +1 systems and {n_c} matched controls:",
        "DR3 and DR4 ids differ for {iddiff_b} [Ba/Fe] >= +1 systems and {iddiff_c} controls",
        "After the cuts (significance >= 5, goodness of fit <= 10, orbit-parallax S/N >= 10, period <= 2,005 d) and "
        "the double-lined veto (none vetoed): {n_b} / {n_c}, the test samples.",
        "The orbit cuts leave the test samples less balanced than their parents (log g SMD +0.42, M1 -0.24). The "
        "log g >= 4.0 stratum and three M1 bins give the same direction (the note, Section 4).",
        "{dr3_b} of the {n_b} systems already had a Gaia DR3 orbit; {rekhi_b} are in the tables of Rekhi et al. 2026. "
        "{esc_b} are in the s-rich catalogue of Escorza et al. 2026 ({esc_c} controls).",
        "Gaia values (identifiers, orbit elements, parallaxes, photometry): (c) ESA/Gaia/DPAC, CC BY-NC 3.0 IGO; they "
        "are not covered by CC BY 4.0. GALAH DR4 values keep the GALAH terms.",
    ],
    "pdf_phrases": [
        "Gaia DR4 astrometric orbits pass the quality cuts for {n_b} of the [Ba/Fe] ≥ +1 stars ({frac_b}%) and {n_c} "
        "controls ({frac_c}%).",
        "No companion is individually confirmed.",
        "The selection, the control matching, the orbit cuts, the mass model and the test were pre-registered: "
        "committed to the author’s version control on 12 December 2026, before any orbit or companion mass of these "
        "stars was read.",
        "This leaves {n_b} [Ba/Fe] ≥ +1 systems ({sg_b} subgiants, log g < 4) and {n_c} controls ({sg_c} subgiants).",
        "The sample is “GALAH DR4 dwarfs and subgiants with catalogue [Ba/Fe] ≥ +1.0”, not a validated set of Ba "
        "dwarfs;",
        "Orbit fraction. {n_b} of {par_b} [Ba/Fe] ≥ +1 stars ({frac_b}%) have an orbit passing the cuts, against {n_c} "
        "of {par_c} controls ({frac_c}%): a factor {fac}",
        "The medians are {med_b} (95% interval {ci_b}) and {med_c} ({ci_c}) M⊙ (Figure 1).",
        "maximum {max_b} M⊙). {win_b} of the {n_b} lie in 0.45–1.0 M⊙,",
        "but {win_c} of the {n_c} controls ({win_c_pct}%) also do, so the window alone is not a white-dwarf test. The "
        "other {low_b} ({low_min}–{low_max} M⊙; Table 1) are all AMRF class I, most of them eccentric (e = "
        "{low_e_min}–{low_e_max}): ordinary low-mass companions, or stars whose high [Ba/Fe] is not from mass transfer.",
        "The [Ba/Fe] ≥ +1 orbits are rounder (median e {e_b} against {e_c}; e < 0.2 for {round_b}% against "
        "{round_c}%).",
        "For log g ≥ 4.0 alone the medians are {lg_med_b} ({lg_b} systems) and {lg_med_c} ({lg_c}), p = 5×10-4, the "
        "floor of 2,000 permutations.",
        "{dr3_b} of the {n_b} systems already had a DR3 orbit; {rekhi_b} are in the tables of P. Rekhi et al. (2026)",
        "{esc_b} of the {n_b} [Ba/Fe] ≥ +1 systems are in the 1,059-star “s-rich catalogue” of A. Escorza et al. "
        "(2026) ({esc_low_b} of them among the {low_b} low-mass systems), and {esc_c} of the controls;",
        "0 of the {n_b} [Ba/Fe] ≥ +1 systems and 0 of the {n_c} controls are in the 486-star table of G. Yang et al. "
        "(2026)",
        "What the note adds: dated DR4 companion masses of {n_b} GALAH DR4 [Ba/Fe] ≥ +1 dwarfs and subgiants and {n_c} "
        "matched controls through the identical pipeline, a pre-registered comparison, and the orbit-fraction excess.",
        "It adds no new physics (the 0.6 M⊙ peak and the low eccentricities are known) and no confirmed object.",
        "Gaia values are © ESA/Gaia/DPAC under CC BY-NC 3.0 IGO and are not covered by CC BY 4.0; GALAH values keep the "
        "GALAH terms.",
        "Figure 1. {caption}",
    ],
    # the note's Table 1 header (pdftotext); its rows are added by build_bafe()
    "table1_head": "Table 1. The {low_b} [Ba/Fe] ≥ +1 systems with M2 < 0.45 M⊙, all AMRF class I. M2, M1 in M⊙; P "
                   "in days; E: in the catalogue of A. Escorza et al. (2026). Gaia DR3 source_id M2 M1 P e log g "
                   "[Ba/Fe] AMRF E",
    "caption": "Companion masses (posterior medians, dark-companion assumption) of the {n_b} GALAH DR4 [Ba/Fe] ≥ +1 "
               "dwarfs and subgiants (blue) and the {n_c} matched controls (orange) with Gaia DR4 astrometric orbits, "
               "as the fraction of each group per 0.05 M⊙ bin. Shaded: 0.45–1.0 M⊙. Dashed: the group medians. One "
               "control lies at {max_c} M⊙.",
    "desc_phrases": [
        "Companion masses from Gaia DR4 astrometric orbits for GALAH DR4 dwarfs and subgiants with catalogue [Ba/Fe] "
        ">= +1.0, compared with a matched control through the same pipeline in a pre-registered test: a Gaia DR4 "
        "extension of published DR3 results, not a discovery.",
        "Gaia DR4 astrometric orbits pass the quality cuts for {n_b} of the [Ba/Fe] >= +1 stars ({frac_b}%) and {n_c} "
        "controls ({frac_c}%), a factor {fac}.",
        "The companion masses, computed under the assumption of a dark companion, differ: two-sample Anderson-Darling "
        "permutation p < 1e-4 (0 of 10,000 permutations reached the observed value). The medians are {med_b} and "
        "{med_c} Msun.",
        "{win_b} of the {n_b} masses lie in 0.45-1.0 Msun, consistent with white dwarfs, but {win_c_pct}% of the "
        "control masses also lie there.",
        "{low_b} of the {n_b} are low-mass companions ({low_min}-{low_max} Msun, AMRF class I, mostly eccentric).",
        "None exceeds 1.2 Msun; no system shows a double-lined orbit.",
        "The result holds for log g >= 4.0 alone ({lg_med_b} against {lg_med_c} Msun) and in three bins of primary "
        "mass.",
        "The selection is not validated. None of the 11 independently published Ba dwarfs inside the parameter window "
        "reaches GALAH DR4 [Ba/Fe] >= +1.0. GALAH DR4 [Ba/Fe] differs from high-resolution values by 0.34 dex rms (10 "
        "stars), and from GALAH DR3 by up to 0.51 dex. The sample is \"GALAH DR4 dwarfs and subgiants with catalogue "
        "[Ba/Fe] >= +1.0\", not a validated set of Ba dwarfs.",
        "No companion is individually confirmed. Every mass assumes a dark companion and the GALAH primary mass; no "
        "light test and no radial-velocity follow-up was done.",
        "Incremental. Rekhi et al. (2026) and Yamaguchi et al. (2026) measured white-dwarf companions of Ba dwarfs from "
        "Gaia DR3 orbits; Li & Wang (2026) did so for Ba giants with DR4. {dr3_b} of the {n_b} systems already had a "
        "DR3 orbit, {rekhi_b} are in the tables of Rekhi et al., and {esc_b} are in the GALAH DR4 s-rich catalogue of "
        "Escorza et al. (2026), read through the CfA VizieR mirror because CDS was unavailable. None is in the "
        "486-star GALAH DR4 Ba-star table of Yang et al. (2026, arXiv:2602.21014).",
        "Final re-check, 12 December 2026, 07:31-07:32 UTC (NASA ADS full text, arXiv, GitHub and Zenodo, once each; "
        "positive controls passed for the first three): no other Gaia DR4 companion-mass study of GALAH dwarfs or "
        "subgiants selected on [Ba/Fe] found.",
        "Gaia values are (c) ESA/Gaia/DPAC under CC BY-NC 3.0 IGO and are not covered by CC BY 4.0. GALAH DR4 values "
        "keep the GALAH terms.",
    ],
    # The entry's text: the record's sentences above, in the third person.
    "sample": "{par_b} GALAH DR4 dwarfs and subgiants with catalogue [Ba/Fe] >= +1.0 and {par_c} controls with [Ba/Fe] "
              "<= +0.2, matched in Teff, log g, [Fe/H], G and parallax before any orbit was read. Gaia DR4 astrometric "
              "orbits pass the quality cuts (significance >= 5, goodness of fit <= 10, orbit-parallax S/N >= 10, "
              "period <= 2,005 d; no double-lined system) for {n_b} of the [Ba/Fe] >= +1 stars ({frac_b}%; {sg_b} "
              "subgiants, log g < 4) and {n_c} controls ({frac_c}%; {sg_c} subgiants), a factor {fac}. The selection, "
              "the control matching, the orbit cuts, the mass model and the test were pre-registered before any orbit "
              "or companion mass of these stars was read",
    "result": "the companion masses, computed under the assumption of a dark companion, differ: two-sample "
              "Anderson-Darling permutation p < 1e-4 (0 of 10,000 permutations reached the observed value); medians "
              "{med_b} and {med_c} Msun. {win_b} of the {n_b} masses lie in 0.45-1.0 Msun, consistent with white "
              "dwarfs, but {win_c_pct}% of the control masses also lie there; {low_b} of the {n_b} are low-mass "
              "companions ({low_min}-{low_max} Msun, AMRF class I, mostly eccentric); none exceeds 1.2 Msun, and no "
              "system shows a double-lined orbit. The result holds for log g >= 4.0 alone ({lg_med_b} against "
              "{lg_med_c} Msun) and in three bins of primary mass",
    "new": "dated DR4 companion masses of {n_b} GALAH DR4 [Ba/Fe] >= +1 dwarfs and subgiants and {n_c} matched controls "
           "through the identical pipeline, a pre-registered comparison, and the orbit-fraction excess; the record's "
           "checks (NASA ADS full text, arXiv, GitHub and Zenodo, 12 December 2026) found no other Gaia DR4 "
           "companion-mass study of GALAH dwarfs or subgiants selected on [Ba/Fe]",
    "not_new": "a Gaia DR4 extension of published DR3 results, not a discovery: no new physics (the 0.6 Msun peak and "
               "the low eccentricities of Ba-star companions are known) and no confirmed object; Rekhi et al. (2026) "
               "and Yamaguchi et al. (2026) measured white-dwarf companions of Ba dwarfs from Gaia DR3 orbits, and Li "
               "& Wang (2026) did so for Ba giants with DR4; {dr3_b} of the {n_b} systems already had a DR3 orbit, "
               "{rekhi_b} are in the tables of Rekhi et al. (2026), and {esc_b} are in the GALAH DR4 s-rich catalogue "
               "of Escorza et al. (2026); none is in the 486-star GALAH DR4 Ba-star table of Yang et al. (2026); the "
               "Gaia DR4 orbits are results of the Gaia Data Processing and Analysis Consortium (DPAC), and the "
               "stellar parameters and [Ba/Fe] values are those of the GALAH DR4 catalogue",
    "caveat": "the selection is not validated: none of the 11 independently published Ba dwarfs inside the parameter "
              "window reaches GALAH DR4 [Ba/Fe] >= +1.0, and GALAH DR4 [Ba/Fe] differs from high-resolution values by "
              "0.34 dex rms (10 stars) and from GALAH DR3 by up to 0.51 dex, so the sample is \"GALAH DR4 dwarfs and "
              "subgiants with catalogue [Ba/Fe] >= +1.0\", not a validated set of Ba dwarfs; no companion is "
              "individually confirmed: every mass assumes a dark companion and the GALAH primary mass, and no light "
              "test and no radial-velocity follow-up was done; the 0.45-1.0 Msun window is not a white-dwarf test "
              "({win_c_pct}% of the controls fall in it too); the orbit cuts leave the test samples less balanced than "
              "their parents (log g SMD +0.42, M1 -0.24), and the log g >= 4.0 stratum and three M1 bins give the "
              "same direction; the Escorza et al. (2026) catalogue was read through the CfA VizieR mirror because CDS "
              "was unavailable",
    "object": "{n_b} GALAH DR4 dwarfs and subgiants with catalogue [Ba/Fe] >= +1.0 and {n_c} matched controls with Gaia "
              "DR4 astrometric orbits (a population comparison; the systems are not entries)",
    "summary": "a population result, not a list of candidates: the Gaia DR4 companion masses (dark-companion "
               "assumption) of {n_b} GALAH DR4 dwarfs and subgiants with catalogue [Ba/Fe] >= +1.0 differ from those "
               "of {n_c} matched controls in a pre-registered test (Anderson-Darling permutation p < 1e-4; medians "
               "{med_b} and {med_c} Msun); a Gaia DR4 extension of published DR3 results, not a discovery; the "
               "selection is not validated, and no companion is individually confirmed",
    "what": "population result: Gaia DR4 companion masses of GALAH DR4 [Ba/Fe] >= +1 dwarfs and subgiants against "
            "matched controls; not a discovery",
    "legend": "Values as the record prints them (the two groups of the pre-registered test). Parents: the GALAH DR4 "
              "stars of each group before any orbit was read; with orbit: those whose Gaia DR4 astrometric orbit "
              "passes the cuts; M2: companion mass (posterior median per star, dark-companion assumption, GALAH M1); "
              "e: orbital eccentricity. The record's `{csv}` gives every system's identifiers, GALAH parameters, Gaia "
              "DR4 orbit elements, companion masses and flags; its systems are not entries of this list.",
}
BAFE_KIND = "population result: companion masses of a selected sample against matched controls"


# ---------------------------------------------------------------- dropped DR3 orbits (one record, a population test)
# Record 25142658 tests Gaia DR3 binary orbits that Gaia DR4 dropped against APOGEE DR17 velocities and matched
# comparison stars, in two tests written down and reviewed before they were run. It is a population result, not a list
# of candidate objects: it is ONE entry of this list, and its 58 tested orbits (dropped_orbits_apogee.csv) and the 9
# candidates it lists after the result (Table 1 of the note) are not entries. The record's wording is kept: a missing
# DR4 orbit does not by itself show that the star is not a binary, DR4 may have had valid reasons, and nothing shows
# that DR4 erred for any one star. The Test 2 counts, rates, interval, binomial p-values, classes, timing groups and
# Table 1 are computed from the CSVs; the Test 1 numbers and the kept-orbit and ratio values are fixed text below
# ("fixed"), checked for consistency with each other here and against the note's text and the published description.
DROP = {
    "key": "drop", "block": "drop-sections",
    "title": "Gaia DR3 spectroscopic binary orbits dropped from Gaia DR4: a test against APOGEE velocities",
    "csv": "dropped_orbits_apogee.csv", "evidence": "novelty_evidence.csv", "pdf": "dropped_dr3_orbits_note.pdf",
    "sums": "SHA256SUMS",
    "figure": {"name": "fig_dropped.png", "file": "fig_dropped.png", "max_kb": 400},
    # the record's class rules (README.md, "class (defined after the result)"), checked row by row
    "uninformative_below": "0.25", "year_range_d": ("330", "400"), "hit_max": "0.05", "frozen_max": "0.01",
    "chance": "0.05", "fit_chi2_below": "2",
    "statuses": {"KNOWN_ORBIT": "Joker", "KNOWN_BINARY": "binary", "MENTIONED": "mentioned", "NOT_FOUND": "none"},
    "not_checked": "not checked (p_pred > 0.05)",
    "timing": {"after DR3": "after", "before DR3": "before", "inside DR3": "inside", "straddles DR3": "str"},
    # a published orbit "agrees" with DR3 when its period is within this fraction of the DR3 period
    "agree_frac": "0.05",
    # the numbers the CSVs cannot give: Test 1 and the kept orbits of Test 2, as the note and description print them
    "fixed": {"n_dropped": "16,694", "pct_dropped": "5.0", "n_dr3": "331,160", "n1": "129", "f_drop": "35.7",
              "f_kept": "52.5", "f_ord": "0.27", "r1": "0.68", "r1_ci": "0.54-0.83", "n_kept2": "1,509",
              "kept_hit_pct": "46.3", "kept_exp_pct": "28.8", "r_kept": "1.73", "ratio": "0.72",
              "ratio_ci": "0.38-1.12", "n_primary": "141", "movers": "8"},
    # Table 1 of the note: the Literature cell of each candidate (by Gaia DR3 id), as the note prints it; its first
    # word is checked against the candidate's status, and a Joker period against novelty_evidence.csv
    "literature": {
        "4563163062763088640": "Joker, P 43.17 d",
        "2187456122652138112": "binary (PW+18)",
        "598878183781818368": "Joker, P 160.47 d",
        "925624039937709312": "none",
        "3893903322914999040": "binary (PW+18), eclipsing",
        "4661356323129995136": "mentioned",
        "3794842788451115904": "mentioned",
        "1298416584072531200": "none",
        "4565911287778792192": "Joker conflicts: P 20.5 d",
    },
    "anchors": [
        "`dropped_orbits_apogee.csv`: the {n2} dropped DR3 single-lined orbits tested against APOGEE (columns below).",
        "Table 1 of the note lists the {n_cand} candidates; every value in it is read from the two CSV files below.",
        "`novelty_evidence.csv`: literature and archive status of the {hits} stars with p_pred <= 0.05, with evidence, "
        "references and the distance to the nearest SB9 system by SB9's own positions.",
        "p_pred: share of 2,000 random phases that fit the visits at least as well as the DR3 phase (frozen test). It "
        "is a rank, not a goodness of fit. E: expected hit rate if the orbit were right within its DR3 errors.",
        "class (defined after the result): `uninformative` (phase_coverage under 0.25), `near 1-yr artefact` (P 330-400 "
        "d), `lead (p<=0.01)`, `lead (p<=0.05)`, `not supported` (p_pred > 0.05).",
        "The frozen output of the second test was the list at p_pred <= 0.01 ({frozen} stars); the 0.05 threshold and "
        "the classes were defined after the result and are labelled so in the note. Both tests were written down, "
        "reviewed by a separate AI reviewer and run once;",
        "SIMBAD lists every star as a binary because of Gaia DR3 itself; that does not count.",
        "Gaia values are (c) ESA/Gaia/DPAC; Gaia data are distributed under CC BY-NC 3.0 IGO "
        "(https://www.cosmos.esa.int/web/gaia-users/license) and are not covered by CC BY 4.0.",
    ],
    "pdf_phrases": [
        "Gaia DR4 lists no orbit for {n_dropped} ({pct_dropped}%) of {n_dr3} Gaia DR3 binaries with an orbit and a "
        "single DR4 counterpart.",
        "APOGEE DR17 visits test {n1} of them against matched comparison stars: {f_drop}% change velocity between "
        "visits, about two-thirds as often as stars whose DR3 orbits DR4 kept ({f_kept}%) and over 100 times as often "
        "as matched ordinary stars ({f_ord}%; R = {r1}, 95% interval {r1_ci_pdf}).",
        "Where the orbit itself can be checked ({n2} stars), the DR3 orbit, with only an offset fitted, matches the "
        "visits better than 95% of random phases in {hit_pct}% of cases ({ci_lo}–{ci_hi}%), against 5% by chance and "
        "{exp_pct}% expected if every orbit were right; allowing for chance and for each orbit’s errors, that is "
        "{ratio} (about {ratio_ci_pdf}) times the rate of kept orbits.",
        "A missing DR4 orbit therefore does not by itself show that the star is not a binary, and many dropped DR3 "
        "orbits still agree with APOGEE, somewhat less often than kept ones. DR4 may have had valid reasons to leave "
        "these orbits out, and this is not evidence that DR4 was wrong for any one star. Both tests were written down "
        "and reviewed before they were run. After seeing the result we list {n_cand} candidates (Table 1); only "
        "{n_fit} of them fit within the velocity errors.",
        "Each dropped star was compared with up to 20 ordinary stars (no binary or variable listing) matched on "
        "visits, time span, S/N, G, BP - RP and log g, and with up to 5 kept orbits of the same DR3 type and period "
        "class.",
        "Results are in Fig. 1a: R = {r1} ({r1_ci_pdf}) for {n1} stars;",
        "For each dropped single-lined orbit with P ≥ 1 d, log g ≥ 2, no variable-star listing and at least three "
        "visits whose DR3 phase is known to 0.1 cycle (barycentric times), we compared the χ2 of the DR3 orbit at its "
        "own phase with that at 2,000 random phases;",
        "The visits came after the DR3 data span for {t_after} stars ({h_after} hits), before it for {t_before} "
        "({h_before}), inside it for {t_inside} ({h_inside}) and across its edge for {t_str} ({h_str}), so the test "
        "measures agreement more than prediction.",
        "On kept orbits only ({n_kept2} stars) the test hits {kept_hit_pct}% against {kept_exp_pct}% expected (R = "
        "{r_kept}), and 2.0% with ω flipped: the error model runs low, so R > 1 does not mean better than perfect "
        "agreement. For the {n2} dropped orbits it hits {hit_pct}% ({hits} stars, {ci_lo}–{ci_hi}%) against "
        "{exp_pct}% expected (binomial p = {binom_pdf}), R = {r2}",
        "or {ratio} of the kept-orbit R, the fairer summary.",
        "All {n2} stars are also in the {n_primary}-star primary sample of Test 1, with the same visits, so the two "
        "tests are not independent. Each test was run once.",
        "The frozen output of Test 2 was the list of dropped stars with ppred ≤ 0.01: {frozen} stars, {frozen_exp} "
        "expected by chance. Everything else in this section was defined after the result. Of the {hits} hits, "
        "{hits_uninf} are uninformative (visits cover under 0.25 of the orbit) and {hits_yr} more has a period of",
        "near the Gaia one-year artefact. In that range, {n_yrr} dropped stars give {h_yrr} hits against "
        "{yrr_exp_pct}% expected,",
        "On the {n_inf} informative stars alone, {hits_inf} hit ({inf_pct}% against {inf_exp_pct}% expected, R = "
        "{inf_r}, binomial p = {inf_binom_pdf}). Over all {n2}: {n_uninf} uninformative, {n_yr} more near one year, "
        "{n_notsup} not supported, and {n_cand} candidates with ppred ≤ 0.05 ({cand_exp} expected by chance), "
        "{n_lead1} of them at ≤ 0.01. With 20,000 random phases and another seed, {n_moves} candidate moves above "
        "0.05. Only {n_fit} candidates fit within the errors (χ2 per degree of freedom under 2, errors with a 0.5 km "
        "s-1 floor); the others fit better than random phases but not well. Table 1 lists them. {movers} of the "
        "{n_cand} are Test 1 movers.",
        "Of the {n_cand} candidates, {n_joker} have a published orbit, all from the APOGEE DR17 Joker catalogue",
        "it uses the same visits, so these confirm the stars rather than test them independently. {n_agree} agree "
        "with the DR3 period; one conflicts ({conf_pub} against {conf_dr3} d, Gaia DR3 {conf_id}). {n_bin} are named "
        "as binaries without an orbit (e.g. A. M. Price-Whelan et al. 2018), {n_ment} are listed elsewhere, and "
        "{n_none} were found nowhere (SIMBAD, SB9, arXiv, GitHub, Zenodo, and no NASA ADS full-text mention of their "
        "Gaia identifiers).",
        "Summary. Dropped stars that APOGEE can test change velocity about two-thirds as often as kept ones, and many "
        "dropped DR3 orbits still agree with the visits, somewhat less often than kept ones. A missing DR4 orbit "
        "therefore does not by itself show that a star is not a binary; DR4 may have had valid reasons to leave these "
        "orbits out, and these tests do not show that DR4 erred for a given star.",
        "F. Arenou et al. (2026) describe the DR3 orbits that DR4 did not confirm by their catalogue properties only. "
        "We know of no external test of the DR3 orbits that DR4 dropped.",
        "Table 1. The {n_cand} candidates, sorted by ppred, defined after the result (ppred ≤ 0.05, phase coverage at "
        "least 0.25, period outside 330–400 d). The {n_lead1} marked ∗ (ppred ≤ 0.01) belong to the frozen output of "
        "Test 2 ({frozen} stars; the others are uninformative).",
        "Figure 1. {caption}",
    ],
    "caption": "(a) Share of APOGEE stars whose velocity changes, for dropped DR3 orbits, matched ordinary stars and "
               "kept DR3 orbits. (b) Share of DR3 orbits whose phase fits the APOGEE visits better than 95% of random "
               "phases, observed (with 95% intervals) and expected if every orbit were right.",
    "desc_phrases": [
        "Gaia DR4 lists no orbit for {n_dropped} stars that had one in Gaia DR3 ({pct_dropped}% of the {n_dr3} DR3 "
        "orbits whose source has a single DR4 counterpart). APOGEE DR17 visits test {n1} of them against matched "
        "comparison stars: {f_drop}% change velocity between visits, about two-thirds as often as stars whose DR3 "
        "orbits DR4 kept ({f_kept}%) and over 100 times as often as matched ordinary stars ({f_ord}%).",
        "Where the orbit itself can be checked ({n2} stars), the DR3 orbits match the visits, allowing for chance and "
        "for each orbit's errors, {ratio} (about {ratio_ci}) times as often as kept orbits.",
        "A missing DR4 orbit therefore does not by itself show that the star is not a binary, and many dropped DR3 "
        "orbits still agree with APOGEE, somewhat less often than kept ones. DR4 may have had valid reasons to leave "
        "these orbits out, and this is not evidence that DR4 was wrong for any one star. Both tests were written down "
        "and reviewed before they were run.",
        "Test 1. {f_drop}% of {n1} dropped stars change velocity between APOGEE visits, against {f_ord}% of matched "
        "ordinary stars and {f_kept}% of DR3 orbits that DR4 kept (R = {r1}, 95% interval {r1_ci}).",
        "Test 2. For {n2} dropped single-lined orbits, the DR3 orbit, with only an offset fitted, fits the visits "
        "better than 95% of random phases in {hit_pct}% of cases ({hits} stars; 95% interval {ci_lo}-{ci_hi}%), "
        "against 5% by chance and {exp_pct}% expected if every orbit were right (binomial p = {binom_p}). Kept orbits "
        "do better against the same yardstick ({kept_hit_pct}% against {kept_exp_pct}%), so the ratio of the two, "
        "{ratio}, is the fairer summary. All {n2} stars are also in the sample of Test 1, with the same visits, so the "
        "two tests are not independent.",
        "Defined after the result, and labelled so in the note. The frozen output of Test 2 was the list at p_pred <= "
        "0.01: {frozen} stars, {frozen_exp} expected by chance. Of the {hits} hits, {hits_uninf} are uninformative "
        "(the visits cover under 0.25 of the orbit) and {hits_yr} more has a period near the Gaia one-year artefact "
        "(330-400 d). On the {n_inf} informative stars alone, {hits_inf} hit ({inf_pct}% against {inf_exp_pct}% "
        "expected, R = {inf_r}, binomial p = {inf_binom_p}). {n_cand} candidates fit better than 95% of random "
        "phases ({cand_exp} expected by chance); only {n_fit} fit within the velocity errors, and with 20,000 random "
        "phases {n_moves} moves above 0.05; Table 1 of the note lists them. Of the {n_cand}, {n_joker} have a "
        "published orbit from the APOGEE DR17 Joker catalogue, which uses the same visits ({n_agree} agree with DR3; "
        "one conflicts, {conf_pub} against {conf_dr3} d); {n_bin} are named as binaries without an orbit; {n_ment} "
        "are listed elsewhere; {n_none} were found nowhere, with no NASA ADS full-text mention of their Gaia "
        "identifiers.",
        "Prior work. Ground-velocity tests of Gaia DR3 orbits exist for single-lined orbits in general (Bashi et al. "
        "2022) and for compact-object candidates (Simon et al. 2026; El-Badry et al. 2026); Arenou et al. (2026) "
        "describe the DR3 orbits that DR4 did not confirm by their catalogue properties only. Final novelty pass, 12 "
        "December 2026, 15:18-15:26 UTC (arXiv, GitHub, Zenodo and NASA ADS abstracts and full text, once each; "
        "positive controls passed for all four): no external test of the DR3 orbits that DR4 dropped was found.",
        "Gaia values are (c) ESA/Gaia/DPAC; Gaia data are distributed under the CC BY-NC 3.0 IGO licence "
        "(https://www.cosmos.esa.int/web/gaia-users/license, checked 12 December 2026) and are not covered by CC BY "
        "4.0. APOGEE values are from SDSS DR17 (Abdurro'uf et al. 2022).",
    ],
    # The entry's text: the record's sentences above, in the third person.
    "sample": "Gaia DR4 lists no orbit for {n_dropped} stars that had one in Gaia DR3 ({pct_dropped}% of the {n_dr3} "
              "DR3 orbits whose source has a single DR4 counterpart). Test 1: APOGEE DR17 visits test {n1} of them, "
              "each compared with up to 20 matched ordinary stars (no binary or variable listing) and up to 5 kept "
              "orbits of the same DR3 type and period class. Test 2: for {n2} dropped single-lined orbits with at "
              "least three usable visits, the DR3 orbit at its own phase is compared with 2,000 random phases. Both "
              "tests were written down and reviewed before they were run",
    "result": "Test 1: {f_drop}% of {n1} dropped stars change velocity between APOGEE visits, about two-thirds as "
              "often as stars whose DR3 orbits DR4 kept ({f_kept}%) and over 100 times as often as matched ordinary "
              "stars ({f_ord}%; R = {r1}, 95% interval {r1_ci}). Test 2: the DR3 orbit, with only an offset fitted, "
              "fits the visits better than 95% of random phases in {hit_pct}% of cases ({hits} of {n2}; 95% interval "
              "{ci_lo}-{ci_hi}%), against 5% by chance and {exp_pct}% expected if every orbit were right (binomial p "
              "= {binom_p}); kept orbits do better against the same yardstick ({kept_hit_pct}% against "
              "{kept_exp_pct}%), so the ratio of the two, {ratio} (about {ratio_ci}), is the fairer summary. A "
              "missing DR4 orbit therefore does not by itself show that the star is not a binary, and many dropped "
              "DR3 orbits still agree with APOGEE, somewhat less often than kept ones",
    "new": "a test of the Gaia DR3 orbits that Gaia DR4 dropped against APOGEE DR17 visits and matched comparison "
           "stars, with both tests written down and reviewed before they were run; the record's final novelty pass "
           "(arXiv, GitHub, Zenodo and NASA ADS abstracts and full text, 12 December 2026) found no external test of "
           "the DR3 orbits that DR4 dropped; {n_none} of the {n_cand} candidates listed after the result were found "
           "nowhere, with no NASA ADS full-text mention of their Gaia identifiers",
    "not_new": "ground-velocity tests of Gaia DR3 orbits exist for single-lined orbits in general (Bashi et al. 2022) "
               "and for compact-object candidates (Simon et al. 2026; El-Badry et al. 2026); Arenou et al. (2026) "
               "describe the DR3 orbits that DR4 did not confirm by their catalogue properties only; of the {n_cand} "
               "candidates listed after the result, {n_joker} have a published orbit from the APOGEE DR17 Joker "
               "catalogue, which uses the same visits ({n_agree} agree with DR3; one conflicts, {conf_pub} against "
               "{conf_dr3} d), {n_bin} are named as binaries without an orbit and {n_ment} are listed elsewhere; the "
               "Gaia DR3 and DR4 orbits are results of the Gaia Data Processing and Analysis Consortium (DPAC), and "
               "the velocities are those of APOGEE DR17 (SDSS DR17)",
    "caveat": "DR4 may have had valid reasons to leave these orbits out, and this is not evidence that DR4 was wrong "
              "for any one star; the two tests are not independent (all {n2} stars of Test 2 are also in the sample "
              "of Test 1, with the same visits); the "
              "{n_cand} candidates were defined after the result (the frozen output of Test 2 was the list at p_pred "
              "<= 0.01: {frozen} stars, {frozen_exp} expected by chance): {n_cand} fit better than 95% of random "
              "phases ({cand_exp} expected by chance), only {n_fit} fit within the velocity errors, and with 20,000 "
              "random phases {n_moves} moves above 0.05; of the {hits} hits, {hits_uninf} are uninformative (the "
              "visits cover under 0.25 of the orbit) and {hits_yr} more has a period near the Gaia one-year artefact "
              "(330-400 d); the {n_joker} published Joker orbits of candidates use the same APOGEE visits, so they "
              "confirm the stars rather than test them independently",
    "object": "{n1} Gaia DR3 binaries without a Gaia DR4 orbit tested against APOGEE DR17 visits and matched "
              "comparison stars (Test 1), and {n2} dropped single-lined orbits checked against the visits (Test 2), of "
              "the {n_dropped} dropped orbits (a population test; the stars are not entries)",
    "summary": "a population result, not a list of candidates: {f_drop}% of {n1} dropped stars change velocity between "
               "APOGEE visits, about two-thirds as often as stars whose DR3 orbits DR4 kept ({f_kept}%) and over 100 "
               "times as often as matched ordinary stars ({f_ord}%); where the orbit itself can be checked ({n2} "
               "stars), the DR3 orbits match the visits {ratio} (about {ratio_ci}) times as often as kept orbits; a "
               "missing DR4 orbit does not by itself show that the star is not a binary, and many dropped DR3 orbits "
               "still agree with APOGEE, somewhat less often than kept ones; this is not evidence that DR4 was wrong "
               "for any one star",
    "what": "population result: Gaia DR3 binary orbits dropped from Gaia DR4, tested against APOGEE DR17 velocities; "
            "not evidence that DR4 was wrong for any one star",
    "legend": "Values as the record prints them. Test 1: R = (f_dropped - f_ordinary) / (f_kept - f_ordinary), with "
              "its 95% interval. Test 2: a hit is a DR3 orbit that fits the visits better than 95% of random phases "
              "(5% by chance); the expected share is each orbit's rate if it were right within its DR3 errors, and "
              "the dropped orbits are compared with the kept ones as a ratio, allowing for chance. The two tests are "
              "not independent. The record's `{csv}` gives every tested orbit with its test values, classes and "
              "checks, and `{evidence}` the literature status of the {hits} stars with p_pred ≤ 0.05; they are not "
              "entries of this list.",
}
DROP_KIND = "population result: Gaia DR3 orbits dropped from Gaia DR4, tested against APOGEE velocities"

# Record 25178891 tests the Gaia DR4 acceleration polynomial (JerkColour solutions) out of sample: Roman WFI positions
# of 2,700 stars in the Kepler field, about 9 years after Gaia's reference epoch, against the DR4 prediction, in a test
# frozen before it was run, and a held-out half scored in a second frozen test. It is a population result: ONE entry of
# this list; its stars (data/acc_oos_hosts_primary.csv) are not entries. The text keeps the note's wording: positions
# are relative to a local frame of DR4 single stars, and the held-out half is a replication, not independent evidence.
# The numbers are computed from the zip's result files ({name} below); the rest is fixed text.
ACC = {
    "key": "acc", "block": "acc-sections",
    "title": "Out-of-sample Test of Gaia DR4 Acceleration Solutions with Roman: Displacements Detected, but about 14 "
             "Times Smaller than the Extrapolated Polynomial",
    "zip": "ACC_OOS_zenodo_v1.zip", "sums": "SHA256SUMS.txt",
    "results": "results/acc_oos_results.json", "posthoc": "results/posthoc_sensitivity.json",
    "heldout": "heldout/heldout_summary.json", "figdata": "note/fig_acc_oos_data.csv",
    "pdf": "note/ACC_OOS_note.pdf",
    "figure": {"name": "fig_acc_oos.png", "file": "note/fig_acc_oos.png", "max_kb": 400},
    # the seven free-amplitude orbit priors (figure rows of group "free")
    "n_free": 7,
    "object": "{n} Gaia DR4 acceleration-solution stars at G = 16-19 in the Kepler field with Roman WFI positions "
              "from 2026.7-2026.8, tested against the DR4 prediction, and a held-out half of {n_hold} of them scored "
              "in a second test; a population test, the stars are not entries",
    "what": "population result: Gaia DR4 acceleration polynomials tested out of sample with Roman; displacements "
            "detected, but about {over} times smaller than the extrapolated polynomial",
    "summary": "a population result, not a list of candidates: Roman positions of {n} Gaia DR4 acceleration-solution "
               "stars lean along the DR4 acceleration-model displacement d at Z = {Z} (self-normalised; matched "
               "single stars give Z = {Z0}), but the offset is f = {f} (95% interval {f_lo}-{f_hi}) of d, against "
               "{perfect} for a perfect model (computed post hoc), so over about 9 years the polynomial "
               "over-extrapolates by about {over} times ({over_lo}-{over_hi}); positions are relative to the local "
               "Gaia frame; on a held-out half of the same stars (a replication, not independent evidence), "
               "extrapolating the polynomial gives {ratio} times the straight line's prediction loss; for stars like "
               "these, the DR4 acceleration polynomial should not be extrapolated years ahead",
    "sample": "Gaia DR4 gives {n_dr4} stars an acceleration (JerkColour) solution fitted to Gaia data from 2014-2020. "
              "The test takes those at G = 16-19 in the Kepler field with no DR4 neighbour brighter than G + 3 within "
              "1 arcsec and clean Roman WFI F146 positions from commissioning (activity CAR-916.4, program 1087; "
              "2026.7-2026.8), about 9 years after Gaia's reference epoch: {n} stars. Roman's archive astrometry is "
              "itself calibrated on Gaia, so positions are relative to a local frame: per exposure, an affine "
              "registration onto DR4 single stars, never the tested stars. Rules, code and orbit simulations were "
              "frozen on 13 Dec 2026, before any star's Roman position was compared with a DR4 prediction",
    "result": "The residuals lean along the DR4 acceleration-model displacement d at Z = {Z} (self-normalised); "
              "matched single stars give Z = {Z0}. The pre-registered verdict is {verdict}, graded below "
              "expectation. The offset is small: f = {f} (95% interval {f_lo}-{f_hi}), against {perfect} for a "
              "perfect model (computed post hoc), so over about 9 years the polynomial over-extrapolates by about "
              "{over} times ({over_lo}-{over_hi}). The signal is {rho} ({rho_lo}-{rho_hi}) of the expectation for a "
              "Kepler-law orbit population with companion light, and {free_lo}-{free_hi} for the free-amplitude "
              "priors. Held-out check, a second test frozen before scoring: on {n_hold} stars, extrapolating the "
              "published polynomial gives {ratio} times the straight line's mean loss, and a shrunk polynomial, "
              "{k} d, beats the straight line by {pct}% of its mean loss. For stars like these, the DR4 acceleration "
              "polynomial should not be extrapolated years ahead",
    "new": "a pre-registered out-of-sample test of Gaia DR4 acceleration solutions with Roman positions taken about 9 "
           "years after Gaia's reference epoch; the external checks the note found stay inside the Gaia window or "
           "test direction only",
    "not_new": "DPAC verified the acceleration solutions internally and documents them as an approximation, "
               "unphysical by construction but good for long-period binaries (Arenou et al. 2026; DR4 documentation, "
               "Sect. 4.1.6); external checks stay inside the Gaia window or test direction only (Nagarajan & "
               "El-Badry 2024; An et al. 2025; An & Brandt 2026); the shortfall measures how far that approximation "
               "reaches over about 9 years, it is not an error in the published terms, and it differs from the "
               "underestimated DR3 errors; the Gaia DR4 solutions are results of the Gaia Data Processing and "
               "Analysis Consortium (DPAC)",
    "caveat": "positions are relative to the local Gaia frame (an affine registration onto DR4 single stars, never "
              "the tested stars), since Roman's archive astrometry is itself calibrated on Gaia; the held-out half "
              "is a replication, not independent evidence: all held-out stars entered the first test; one field, one "
              "epoch window, G = 16-19; commissioning data products; a population average, no per-star claim (only "
              "{n_tested} stars could be tested individually; none was flagged, with little power); orbit amplitude "
              "and the fraction of spurious or diluted solutions are not separated; two pre-registered diagnostics "
              "were unexplained in the frozen test, so the Kepler-law population is not claimed to explain the "
              "result; post-hoc items follow the frozen test",
    "legend": "ρ = the observed along-d signal over each model's expectation, with its 95% host-bootstrap interval "
              "({n} stars), as `{figdata}` gives them. The free-amplitude priors leave orbit size free; the "
              "Kepler-law prior ties it to period and main-sequence masses, with companion light. \"DR4 polynomial "
              "exact\" (post hoc) takes the residual to be exactly d. The record's `data/acc_oos_hosts_primary.csv` "
              "gives every tested star; they are not entries of this list.",
    # the description (Zenodo) and the zip's README.md print these; {name} values are filled, "-" between numbers
    "desc_phrases": [
        "Gaia DR4 fits about 3 million stars with an acceleration polynomial",
        "of {n} such stars (G = 16-19, Kepler field) with the DR4 linear prediction",
        "The residuals lean along the DR4 acceleration-model displacement d at Z = {Z} (self-normalised); matched "
        "single stars give Z = {Z0}.",
        "The offset is much smaller than d: f = {f} (95% interval {f_lo}-{f_hi}), against {perfect} for a perfect "
        "model (computed post hoc), so over about 9 years the polynomial over-extrapolates by about {over} times "
        "({over_lo}-{over_hi}).",
        "The signal is {rho} ({rho_lo}-{rho_hi}) of the expectation for a Kepler-law orbit population with companion "
        "light.",
        "On a held-out half of the same stars (a replication, not independent evidence), extrapolating the polynomial "
        "gives {ratio} times the straight line's prediction loss.",
        "For stars like these, the DR4 acceleration polynomial should not be extrapolated years ahead.",
    ],
    # only in the published description (added there at publication), not in the zip's README.md
    "desc_only": ["Positions are relative to a local frame of DR4 single stars (never the tested stars), since "
                  "Roman's archive astrometry is itself calibrated on Gaia."],
    # the note's text layer (pdftotext): "–" is the note's en dash, "’" its apostrophe, and "affine" is set with an
    # "ff" ligature, so it is left out
    "pdf_phrases": [
        "DR4 gives {n_dr4} stars a JerkColour solution",
        "positions here are relative to a local frame: per exposure, an", "registration onto DR4 single stars (never "
        "the tested stars), a third kept out as controls.",
        "The residuals lean along d at Z = {Z} (sign-flip p at its",
        "the single-star null gives Z = {Z0}, every gate passes",
        "The pre-registered verdict is {verdict}, graded below expectation",
        "The offset is small: f = {f} ({f_lo}–{f_hi})",
        "Post hoc, a perfect model scores {perfect} on this winsorised estimator: the realised fraction of d is "
        "{rp} ({rp_lo}–{rp_hi}), an overshoot of about {over} times ({over_lo}–{over_hi}).",
        "= {rho} ({rho_lo}–{rho_hi}) for the Kepler-law prior and {free_lo}–{free_hi} for the free-amplitude priors.",
        "Only {n_tested} stars could be tested individually; none was flagged, with little power.",
        "any scale factor was fitted on {n_train} stars, and predictions were scored on the other {n_hold}",
        "Extrapolating the published polynomial gives {ratio} times the straight line’s mean loss",
        "A shrunk polynomial, {k} d, beats the straight line by {pct}% of its mean loss",
        "so this is a replication on a held-out half, not independent evidence.",
        "the DR4 polynomial should not be extrapolated years ahead",
    ],
    "caption": "ρ, the observed along-d signal over each model's expectation, with 95% host-bootstrap intervals "
               "({n} stars). Triangles: free-amplitude priors. Dashed line: observed = expected. \"DR4 polynomial "
               "exact\" (post hoc) takes the residual to be exactly d. Figure code: Claude Opus 5.5 (Claude Code).",
    # the number of stars with a DR4 acceleration solution, as the note prints it (not in the zip's result files)
    "fixed": {"n_dr4": "2,995,624"},
}
ACC_KIND = "population result: Gaia DR4 acceleration solutions tested out of sample with Roman positions"

# Record 25192410 tests the Gaia DR4 radial-velocity trends (TrendSB1, nss_non_linear_spectro) out of sample: later
# ground-based velocities (APOGEE DR20 and BOSS, 2020-2025) of 1,568 stars with degree 1-2 trends against the
# extrapolated DR4 trend, in a test frozen before any trend star's ground velocity was read. It is a population result:
# ONE entry of this list; its stars (data/rvt_oos_units_apogee_boss.csv) are not entries. The text keeps the note's
# wording: injection-validated only, effectively an APOGEE DR20 result, ground zero points tied to Gaia, and the
# backward RAVE result an open puzzle. The numbers are computed from the zip's result files ({name} below); the rest
# is fixed text.
RVT = {
    "key": "rvt", "block": "rvt-sections",
    "title": "Out-of-sample Test of Gaia DR4 Radial-velocity Trends with Later Ground-based Spectroscopy: Changes "
             "Detected, Several Times Smaller than the Extrapolated Polynomial, Consistent with Kepler-law Orbits",
    "zip": "RVT_OOS_zenodo_v1.zip", "sums": "SHA256SUMS.txt",
    "results": "results/rvt_oos_results.json", "figdata": "note/fig_rvt_oos_data.csv",
    "pdf": "note/RVT_OOS_note.pdf",
    "figure": {"name": "fig_rvt_oos.png", "file": "note/fig_rvt_oos.png", "max_kb": 400},
    # the six free-amplitude orbit priors (figure rows of group "free"; result-file keys)
    "free": ["base", "pmin4", "pmin15", "pmax100", "pmax1e4", "ethermal"],
    "object": "{n} Gaia DR4 stars with degree 1-2 radial-velocity trends (TrendSB1) and later APOGEE DR20 or BOSS "
              "velocities (2020-2025; {n_apogee} from APOGEE), tested against the extrapolated DR4 trend; a "
              "population test, the stars are not entries",
    "what": "population result: Gaia DR4 radial-velocity trends tested out of sample with later ground-based "
            "spectroscopy; changes detected, about five times smaller than the extrapolated polynomial, consistent "
            "with Kepler-law orbits",
    "summary": "a population result, not a list of candidates: later ground-based velocities of {n} Gaia DR4 trend "
               "stars ({n_apogee} from APOGEE DR20) moved in the predicted direction at Z = {Z} (self-normalised; "
               "matched control stars give Z = {Z0}), but the realised fraction of the extrapolated change is {f} "
               "(95% interval {f_lo}-{f_hi}; Kepler-weighted, median 5.5 yr after J2017.5), so the polynomial "
               "over-predicts about five-fold; this is {rho} ({rho_lo}-{rho_hi}) times the expectation for a "
               "Kepler-law orbit population, inside the pre-registered band {band_lo}-{band_hi}, and {free_lo}-"
               "{free_pub_hi} times that of six free-amplitude orbit priors, depending on the DR4 error scale; GALAH "
               "DR4 replicates on other stars ({galah}); a backward extrapolation to RAVE DR6 gives {rave} "
               "({rave_lo}-{rave_hi}), an open puzzle; validated by injection only, it rests mainly on APOGEE",
    "sample": "Gaia DR4 fits a polynomial trend (TrendSB1) to the radial velocities of about 78,000 stars measured in "
              "2014-2020. The test takes the degree 1-2 trends with visits after the DR4 window in APOGEE DR20 or "
              "BOSS (SDSS-V; 2020-2025), one unit per star: {n} stars, {n_apogee} from APOGEE and {n_boss} from "
              "BOSS; {giants}% are giants. APOGEE DR17 was not used, because DR4 velocities are calibrated partly on "
              "it, and no survey's zero point here is independent of Gaia: the test measures changes on Gaia's "
              "velocity scale. Rules, code and orbit simulations were frozen on 14 Dec 2026, before any trend "
              "star's ground velocity was read",
    "result": "The velocities moved in the predicted direction at Z = {Z} (self-normalised), against {E_Z} expected "
              "for Kepler-law orbits; matched control stars give Z = {Z0}. The pre-registered verdict is {verdict}, "
              "graded {grade} relative to the Kepler-law yardstick. The realised fraction of the extrapolated change "
              "is {f} (95% interval {f_lo}-{f_hi}; Kepler-weighted, median 5.5 yr after J2017.5), so the polynomial "
              "over-predicts about five-fold; rising and falling trends give consistent fractions ({f_up} and "
              "{f_down}). This is {rho} ({rho_lo}-{rho_hi}) times the Kepler-law expectation, inside the "
              "pre-registered band {band_lo}-{band_hi}; six free-amplitude orbit priors over-predict ({free_lo}-"
              "{free_hi} with the formal DR4 errors, {free_pub_lo}-{free_pub_hi} with the published ones). GALAH "
              "DR4 replicates on other stars ({galah}, {galah_lo}-{galah_hi}); a backward extrapolation to RAVE DR6 "
              "gives {rave} ({rave_lo}-{rave_hi}): inside the band, but not overlapping the forward APOGEE interval, "
              "an open puzzle. For trend stars like these, the average later change is consistent with Kepler-law "
              "orbit populations conditioned on the trend, and about five times smaller than the extrapolated "
              "polynomial",
    "new": "a pre-registered out-of-sample test of Gaia DR4 radial-velocity trends with later ground-based "
           "spectroscopy; the note's literature search (14 Dec 2026) found no earlier population-level test",
    "not_new": "the trend model and its centred basis (the Hipparcos formalism) are DPAC's (Damerdji et al. 2026, "
               "Sect. 4.3); that the published TrendSB1 errors exceed the formal errors of the epoch velocities was "
               "reported by Miroshnikov 2026 (doi:10.5281/zenodo.24860653; see also Russell 2026, "
               "doi:10.5281/zenodo.25082096); the shortfall does not indicate an error in the published trends; "
               "the Gaia DR4 solutions are results of the Gaia Data Processing and Analysis Consortium (DPAC)",
    "caveat": "validated by injection only: {n_matched} stars with published Gaia-independent orbits match the "
              "population, fewer than the 20 the rules require, so that check is reported, not gated; effectively "
              "one survey (BOSS alone has little power); ground zero points are tied to Gaia, and GALAH and RAVE "
              "may have entered DR4's velocity calibration, so they support but do not verify; the Kepler-law "
              "yardstick is known to about a factor 1.5, so the grade means consistent with Kepler-law orbits, not "
              "a 10% measurement; {giants}% giants; a population average, no per-star claim",
    "legend": "ρ = the observed signal over each model's expectation, with its 95% bootstrap interval ({n} stars; "
              "sampling error only), as `{figdata}` gives them. The free-amplitude priors leave orbit size free; "
              "the Kepler-law prior (the yardstick) ties it to period, masses and companion light. \"Extrapolated "
              "DR4 polynomial\" (a perfect model) gives the realised fraction. The record's "
              "`data/rvt_oos_units_apogee_boss.csv` gives every tested star; they are not entries of this list.",
    # the description (Zenodo) and the zip's README.md print these; {name} values are filled, "-" between numbers
    "desc_phrases": [
        "Gaia DR4 fits a polynomial trend to the radial velocities (RVs) of about 78,000 stars measured in "
        "2014-2020.",
        "I compared later ground-based RVs (2020-2025) of {n} stars with degree 1-2 trends, {n_apogee} of them from "
        "APOGEE DR20, with the extrapolated DR4 trends.",
        "The RVs moved in the predicted direction at Z = {Z} (self-normalised); matched control stars give Z = {Z0}.",
        "The realised fraction of the extrapolated change is {f} (95% interval {f_lo}-{f_hi}; Kepler-weighted, median "
        "5.5 yr after J2017.5): the polynomial over-predicts about five-fold.",
        "This is {rho} ({rho_lo}-{rho_hi}) times the expectation for a Kepler-law orbit population, inside the "
        "pre-registered band {band_lo}-{band_hi}, and {free_lo}-{free_pub_hi} times that of six free-amplitude orbit "
        "priors, depending on the DR4 error scale.",
        "GALAH DR4 replicates on other stars ({galah}); a backward extrapolation to RAVE DR6 gives {rave} "
        "({rave_lo}-{rave_hi}), an open puzzle.",
        "The test is validated by injection only, rests mainly on APOGEE, and makes no per-star claim.",
    ],
    "desc_only": [],
    # the note's text layer (pdftotext): "–" is the note's en dash, "’" its apostrophe
    "pdf_phrases": [
        "Every gate passed, and the verdict is {verdict}, graded {grade} relative to the Kepler-law yardstick.",
        "Z = {Z}, against {E_Z} expected for Kepler-law orbits",
        "The realised fraction is {f} ({f_lo}–{f_hi})",
        "Rising and falling trends give consistent fractions ({f_up} and {f_down}; descriptive split).",
        "BOSS alone has little power ({boss_lo}–{boss_hi}), so this is effectively an APOGEE DR20 result.",
        "The result is INJECTION-ONLY.",
        "A search on 14 Dec 2026 found no earlier population-level test.",
        "For trend stars like these, the average later RV change is consistent with Kepler-law orbit populations "
        "conditioned on the trend, and about five times smaller than the extrapolated polynomial.",
    ],
    "caption": "(a) ρ_V, the observed signal over each model's expectation, with 95% bootstrap intervals over the {n} "
               "stars (sampling error only). Triangles: free-amplitude priors, labelled by period range or "
               "eccentricity prior. \"Extrapolated DR4 polynomial\" (a perfect model) gives the realised fraction. "
               "(b) ρ_kepler by survey and set; \"BOSS only\" includes the {n_both} stars also observed by APOGEE; "
               "GALAH and degree 3-4 are secondary, and RAVE is a backward extrapolation. Shaded: the yardstick band "
               "[{band_lo}, {band_hi}]. Open diamonds: the realised fraction (a) and the backward set (b). Dashed: "
               "observed = expected.",
}
RVT_KIND = "population result: Gaia DR4 radial-velocity trends tested out of sample with later ground-based velocities"

# Record 25210453 tests the Gaia DR4 eclipsing-binary ephemerides (vari_eclipsing_binary) out of sample: primary-eclipse
# times measured in 2020-2024 TESS-SPOC full-frame-image light curves (sectors 21-81) of DR4 EBs with G < 15 and
# P <= 13 d, against the DR4-predicted times 4-5 yr past the DR4 reference epochs, in a test frozen before any
# DR4-predicted epoch was compared with a TESS time; a seeded second half is scored once as the replication. It is a
# population result: ONE entry of this list; its systems (data/eph_oos_systems.csv) are not entries. The text keeps
# the note's wording: the fractions are for systems with a valid timing, the scale factors are what an observer must
# apply (not a measurement of the DR4 error model), the period split is subgroup values without intervals, and the
# common offset is of open origin. The numbers are computed from the zip's result files ({name} below); the rest is
# fixed text.
EPH = {
    "key": "eph", "block": "eph-sections",
    "title": "Out-of-sample Test of Gaia DR4 Eclipsing-binary Ephemerides with TESS: Most Eclipses Fall within 0.05 "
             "Cycle; Period Errors Need about Twofold Inflation, Driven by Periods below One Day",
    "zip": "EPH_OOS_zenodo_v1.zip", "sums": "SHA256SUMS.txt",
    "results": "results/eph_oos_results.json", "truth": "results/truth_gating.json",
    "posthoc": "results/posthoc_diagnostics.txt", "figdata": "note/fig_eph_oos_data.csv",
    "pdf": "note/EPH_OOS_note.pdf",
    "figure": {"name": "fig_eph_oos.png", "file": "note/fig_eph_oos.png", "max_kb": 400},
    # panel (a) rows of the figure: label -> period class of the post-run diagnostics (None: the whole primary half)
    "classes": {"All, P $\\leq$ 13 d": None, "P < 1 d": "P<1", "P 1-5 d": "P1-5", "P 5-13 d": "P5-13"},
    "outcomes": ["within_0.01", "within_0.01-0.05", "timed_off_gt_0.05", "no_valid_timing"],
    "object": "{n_obs} Gaia DR4 eclipsing binaries (G < 15, P ≤ 13 d) observed in 2020-2024 TESS full-frame images, "
              "{n_timed} of them with a valid primary-eclipse timing, tested against the DR4-predicted eclipse times; "
              "a second half ({n_rep} timed systems) scored once as the replication; a population test, the systems "
              "are not entries",
    "what": "population result: Gaia DR4 eclipsing-binary ephemerides tested out of sample with TESS; most eclipses "
            "fall within 0.05 cycle, period errors need about twofold inflation, driven by periods below one day",
    "summary": "a population result, not a list of candidates: of {n_obs} Gaia DR4 eclipsing binaries (G < 15, "
               "P ≤ 13 d) observed in 2020-2024 TESS full-frame images, {n_timed} gave a valid primary-eclipse "
               "timing; of these, {f05}% fall within 0.05 cycle of the DR4 prediction, 4-5 yr ahead, and {f01}% "
               "within 0.01 cycle (a time-shifted null gives {null05}% and {null01}%); the scale an observer must "
               "apply to the DR4 frequency errors is {kf1} (95% interval {kf1_lo}-{kf1_hi}), carried by P < 1 d, "
               "about 1 at longer periods; no valid timing was found for {f_untimed}% of systems, {untimed_513}% at "
               "P = 5-13 d; whether the propagated errors are calibrated overall is inconclusive; a common +{off0} s "
               "offset is of open origin (DR4 or TESS); the second half of the sample replicates the fractions and "
               "the scale",
    "sample": "Gaia DR4 fits each eclipsing binary's 2014-2020 G-band light curve and publishes a frequency, a "
              "reference time and the primary-eclipse phase, with errors (vari_eclipsing_binary); extrapolated, they "
              "predict later eclipse times. The test takes DR4 EBs with G < 15, a published primary phase and "
              "P ≤ 13 d with TESS-SPOC full-frame-image light curves (sectors 21-81, 2020-2024), typically 4-5 yr past "
              "the DR4 reference times; systems whose DR4 epochs this project had already compared with timing data "
              "were excluded. A seeded split gave a primary half of {n_obs} observed systems and a second half, "
              "scored once as the replication. Eclipse times come from simple aperture flux folded at the DR4 "
              "period, the only DR4 input. Rules, code and calibration were frozen on 14 Dec 2026, before any "
              "DR4-predicted epoch was compared with a TESS time",
    "result": "Of the {n_obs} systems, {n_timed} ({f_timed}%) gave a valid timing; of these, {f05}% fall within 0.05 "
              "cycle of the DR4 prediction and {f01}% within 0.01 cycle (a time-shifted null gives {null05}% and "
              "{null01}%), and {gross}% are gross failures. The pre-registered verdict is {verdict}, for systems with "
              "a valid timing. No valid timing was found for {n_untimed} systems ({f_untimed}%), far more than the "
              "{exp_untimed} that injections predict (computed after the run), and for {untimed_513}% at "
              "P = 5-13 d. The frequency-error "
              "scale is k_f = {kf} (95% interval {kf_lo}-{kf_hi}), carried by P < 1 d: the frequency-pull width is "
              "{szf_p1} there, {szf_p15} at 1-5 d and {szf_p513} at 5-13 d (subgroup values without intervals). "
              "Whether the propagated errors are calibrated is inconclusive: the robust pull width is {sz} but the "
              "Gaussian core is {score} (the pulls are a mixture of widths). The median O - C is +{off} s "
              "({off_lo}-{off_hi}); the Kepler truths show a TESS-minus-Kepler offset of +{clock} s "
              "({clock_lo}-{clock_hi}), so by the pre-stated check it cannot be attributed to DR4; its origin is "
              "open. The second half "
              "({n_rep} timed systems) replicates the fractions and the scale (k_f = {kf_rep}). For a sample like "
              "this, DR4 alone places an eclipse 4-5 yr ahead to within 0.05 cycle; at P < 1 d, inflate the DR4 "
              "frequency (hence period) errors by about three before propagating (a subgroup value without an "
              "interval); at P = 5-13 d, check the ephemeris before use",
    "new": "a pre-registered out-of-sample test of Gaia DR4 eclipsing-binary ephemerides (eclipse times, not only "
           "periods) with TESS eclipse timings 4-5 yr later; the note's literature search (14 Dec 2026) found no "
           "earlier test of this kind; a calibration of published predictions, not a discovery",
    "not_new": "the DPAC validation the note found is period agreement for DR3 (Mowlavi et al. 2023) and for DR4 "
               "(with ASAS-SN periods; DR4 online documentation, section 15.9.5), and internal checks for DR4 "
               "(Fabricius et al. 2026); the DR4 eclipsing-binary model is Holl et al.'s (2026); the Gaia DR4 "
               "solutions are results of the Gaia Data Processing and Analysis Consortium (DPAC)",
    "caveat": "the fractions are for systems with a valid TESS timing ({f_timed}% of observed systems; at P = 5-13 d "
              "{untimed_513}% gave none, for reasons not tested); the scale factors are what an observer must apply, "
              "not a measurement of the DR4 error model: O - C contains real timing variation (spots, light-travel "
              "time, period changes) and a definition difference; the period split is subgroup values without "
              "intervals, and the replication's k_f interval ({kf_rep_lo}-{kf_rep_hi}) is wide; the truth gate's "
              "procedure was chosen on second-half truths (an amendment filed before the run), and its strict "
              "23-system sensitivity line failed (over-recall); the validity ratio was corrected after the run "
              "({validity_frozen} to {validity}, still above 0.85); the +{off0} s offset is of open origin (DR4 or "
              "TESS); G < 15, P ≤ 13 d and 4-5 yr extrapolations only; a population result, no per-star claim",
    "legend": "Figure 1 of the note as `{figdata}` gives it. Panel (a): every observed system of the primary half by "
              "DR4 period, as counts and fractions of observed systems (the percentages in the text are of timed "
              "systems). Panel (b): scale factors on the DR4-propagated errors (1 = the DR4 error matches the TESS "
              "scatter), with 95% bootstrap intervals where the record saved one; the period subgroups have none. "
              "The record's `data/eph_oos_systems.csv` gives every in-scope system of both halves; they are not "
              "entries of this list.",
    # the description (Zenodo) and the zip's README.md print these; {name} values are filled, "-" between numbers
    "desc_phrases": [
        "Gaia DR4 eclipsing-binary (EB) ephemerides predict most eclipse times to within 0.05 cycle 4-5 yr ahead, "
        "but below one day their period errors understate the scatter an observer sees.",
        "In a pre-registered test, I timed primary eclipses of DR4 EBs (G < 15, P ≤ 13 d) in 2020-2024 TESS "
        "full-frame images.",
        "Of {n_obs} observed systems, {n_timed} gave a valid timing; of these, {f05}% fall within 0.05 cycle of the "
        "prediction and {f01}% within 0.01 cycle (a time-shifted null gives {null05}% and {null01}%).",
        "The scale an observer must apply to the frequency errors is {kf1} (95% interval {kf1_lo}-{kf1_hi}), carried "
        "by P < 1 d; at longer periods it is about 1.",
        "No valid timing was found for {f_untimed}% of systems, {untimed_513}% at P = 5-13 d.",
        "Whether the propagated errors are calibrated overall is inconclusive (the pulls are not one Gaussian).",
        "A common +{off0} s offset is of open origin: this test cannot assign it to DR4 or to TESS.",
        "The second half of the sample replicates the fractions and the scale.",
        "A population result only: no per-star claim.",
    ],
    "desc_only": [],
    # the note's text layer (pdftotext, TeX minus read as "-"): "–" is the note's en dash, "’" its apostrophe;
    # subscripts are flattened (k_f prints as "kf", s_z as "sz")
    "pdf_phrases": [
        "Of {n_obs} observed systems, {n_timed} gave a valid timing; of these, {f05}% fall within 0.05 cycle of the "
        "prediction and {f01}% within 0.01 cycle (a time-shifted null gives {null05}% and {null01}%).",
        "The scale an observer must apply to the frequency errors is {kf1} (95% interval {kf1_lo}–{kf1_hi}), carried "
        "by P < 1 d; at longer periods it is about 1.",
        "It passed on the 49: {gate_obs} recalled against {gate_pred} predicted, and {deg_obs} against {deg_pred} "
        "with added noise.",
        "The strict 23 failed its tail test by over-recall",
        "Of the {n_obs} systems, {n_timed} ({f_timed}%) gave a valid timing.",
        "{gross}% are gross failures",
        "The {n_untimed} untimed systems far exceed the {exp_untimed} that injections predict; at P = 5–13 d they "
        "are {untimed_513}%, and only {within_513}% of systems are timed within 0.05 cycle",
        "The validity ratio, corrected after the run (Section 4), is {validity} ({validity_513} at 5–13 d), above "
        "0.85. Verdict: {verdict}, for systems with a valid timing.",
        "The robust pull width is sz = {sz} ({sz_lo}–{sz_hi})",
        "so by the pre-stated rule calibration is INCONCLUSIVE.",
        "The frequency-error scale is kf = {kf} ({kf_lo}–{kf_hi})",
        "Both are carried by P < 1 d ({p1_share}% of the timed systems): the frequency-pull width is {szf_p1} there, "
        "{szf_p15} at 1–5 d and {szf_p513} at 5–13 d",
        "= {kphi} ({kphi_lo}–{kphi_hi}), is unconstrained.",
        "The median O - C is +{off} s ({off_lo}–{off_hi}).",
        "The Kepler truths show a TESS-minus-Kepler offset of +{clock} s ({clock_lo}–{clock_hi})",
        "The second half ({n_rep} timed systems) gives sz = {sz_rep} and kf = {kf_rep}, ratios {rat_sz} and "
        "{rat_kf} to the primary half: REPLICATED.",
        "over all observed systems it falls from {validity_frozen} to {validity}, still above 0.85.",
        "The replication’s kf interval ({kf_rep_lo}–{kf_rep_hi}) is wide.",
        "the {n_never} never examined give the same result ({f05_never}% within 0.05 cycle; kf = {kf_never}, "
        "{kf_never_lo}–{kf_never_hi}).",
        "a search on 14 Dec 2026 found no earlier test of this kind.",
        "No per-star claim is made.",
        "(arranged after the run from saved counts)",
    ],
    "caption": "(a) Every observed system of the primary half, by DR4 period: TESS primary eclipse within 0.01 cycle "
               "of the prediction, 0.01-0.05 cycle, more than 0.05 cycle off, or no valid timing (arranged after the "
               "run from saved counts). (b) Scale factors on the DR4-propagated errors, with 95% bootstrap "
               "intervals: k_f (primary and replication halves), the frequency-pull width s_zf, and the eclipse-time "
               "pull widths s_z (robust) and s_core (Gaussian core). Open markers: pre-registered period subgroups "
               "(no interval saved). Shaded: the pre-registered calibrated band 0.8-1.25; dashed: 1.",
}
EPH_KIND = "population result: Gaia DR4 eclipsing-binary ephemerides tested out of sample with TESS eclipse timings"

# Record 25228243 (PF-DR4) is a pre-registered, gated list of Gaia DR4 astrometric-microlensing predictions with
# closest approach in 2027.0-2045.0: 725 lens-source pairs (data/PF_DR4_LIST.csv), 165 of them in none of the 17
# published prediction lists the record compared (109 with p >= 0.9, 56 low-probability candidates). It is ONE entry
# of this list; its pairs are not entries, and the earlier record 24843133 (events A-D) keeps its own entries,
# unchanged. The text keeps the record's wording: the 56 are low-probability candidates, the ten lens-binarity pairs
# are conditional predictions, and no robust tier was certified (a completeness result, not evidence against any
# listed event). The counts are computed from the zip's data/PF_DR4_LIST.csv and results/GATE_ADDON.json ({name}
# below); the rest is fixed text. The record has no figure.
# Version 2 (record 25296125, 16 December 2026) keeps the 725 events and their values and corrects the summary of the
# new pairs: lens contamination, astrometrically clean pairs, and verified pairs (the source detected as a separate
# star by an independent catalogue); it withdraws "about 1.5 expected false from noise" and completes the grade. The
# version-1 description, printed unchanged after the version-2 note, is still checked.
# Version 3 (record 25861383, 1 January 2027) counts the 3 pairs that version 2 set aside as new. The counts of the entry are
# those of version 3 (vals3 in build_pf); the version-1 and version-2 texts are checked against version 2's.
PF = {
    "key": "pf", "block": "pf-sections",
    "title": "PF-DR4: a pre-registered, gated list of Gaia DR4 astrometric-microlensing predictions (2027-2045)",
    "zip": "PF_DR4_zenodo_v3.zip", "sums": "SHA256SUMS.txt",
    "list": "data/PF_DR4_LIST.csv", "addon": "results/GATE_ADDON.json", "addon_list": "results/LIST_ADDON_ROBUST.csv",
    # version 2: the protocol columns (novelty status, run labels, test results, grade) and the verified pairs
    "protocol": "data/PF_DR4_PROTOCOL.csv", "verified": "data/PF_DR4_VERIFIED.csv",
    # version 3: the version-2 list (for roman_gps_wide_proxy, removed in version 3), the second list, the best targets and
    # the README line ("line3"; its counts are computed from these files)
    "list_v2": "code_v3/results/inputs/PF_DR4_LIST_v2.csv", "second": "data/PF_DR4_KNOWN_OTHER_BINS.csv",
    "targets": "data/PF_DR4_BEST_TARGETS.csv",
    "line3": "the {n_all} events and their predicted values are unchanged. The record adds a second list (`{second}`): DR4 values for {n_sec} events of Klüter et al. (2022) outside the magnitude bins of the catalogue, of which {n_sec_ok} pass its cuts; and the best targets for mass measurements (`{targets}`): {n_tgt} events of {n_tgt_wd} white dwarfs with types from spectra, the first that of LAWD 45 on 7 March 2028. None of the {n_tgt} is new: all were predicted before, by Bramich & Nielsen (2018), Klüter et al. (2018) or Klüter et al. (2022). It also adds DR4 astrometry, published white-dwarf types and masses and measurable shifts to the list, and the scripts. Version 2 counted {v2_new} new pairs ({v2_hl} with p ≥ 0.9, {v2_lp} below) and set {n_sep} aside (one near an unrelated OGLE event, two with a lens that has another listed event); version 3 counts these {n_sep} as new, none of them verified: {n_old} known + {n_new} new = {n_all}",
    # version 2 column group, from the protocol's novelty and new_status
    "group_hl": "new, p >= 0.9", "group_lp": "new, 0.5 <= p < 0.9", "group_sep": "set aside",
    "group_old": "in earlier lists", "group_earlier": "event %s",
    # the version-1 grade (127 ELIGIBLE, 38 INCOMPLETE: 20 with p >= 0.9, 18 low-probability), printed unchanged in the
    # version-1 description and README section and completed in version 2 (every new pair ELIGIBLE); these four
    # counts are checked against those texts only
    "grade_v1": {"n_elig": 127, "n_inc": 38, "inc_hl": 20, "inc_lp": 18},
    "window": ("2027.0", "2045.0"),
    # data/PF_DR4_LIST.csv column new_status of the new pairs
    "status_hl": "new, p >= 0.9 (headline)",
    "status_lp": "new, low-probability candidate (0.5 <= p < 0.9)",
    "status_sep": "new pair, named separately: ",
    "earlier": "earlier record 10.5281/zenodo.24843133 (event %s)", "earlier_events": ["A", "C", "D"],
    "robust_label": "robust (2 Dec criteria; gates at rank_ok)",
    # the record writes these two counts as words
    "words": {3: "Three", 10: "Ten"},
    "object": "{n_all} Gaia DR4 lens-source pairs with predicted closest approach in 2027-2045 (pre-registered, gated "
              "search); {n_new} new pairs: {n_hl} with p ≥ 0.9 and {n_lp} low-probability candidates; {n_ver} "
              "verified, {n_notver} not verified (version 3); the pairs are not entries",
    "what": "prediction list: {n_all} predicted astrometric microlensing events in 2027-2045, pre-registered and gated; "
            "{n_new} pairs in none of 17 published lists ({n_hl} with p ≥ 0.9, {n_lp} low-probability candidates); "
            "{n_ver} verified (source detected as a separate star by an independent catalogue), "
            "{n_notver} not verified",
    "summary": "a prediction list, not detections: {n_all} predicted Gaia DR4 astrometric-microlensing events with "
               "closest approach in 2027-2045 from a pre-registered, gated search; {n_new} pairs are in none of the 17 "
               "published prediction lists compared: {n_hl} with p ≥ 0.9 and {n_lp} low-probability candidates "
               "(0.5 ≤ p < 0.9); version 2 (doi:10.5281/zenodo.25296125, 16 December 2026) corrected the summary of the new pairs: "
               "{n_clean} of the {n_hl} are astrometrically clean and {n_ver} of these are verified (the source is "
               "detected as a separate star by an independent catalogue, which establishes the source, not the "
               "predicted geometry); the other {n_notver} new pairs are not verified, and the version-1 statement "
               "\"about {ef_hl} expected false from noise\" is withdrawn; no robust tier could be certified, so the "
               "record calls no new pair robust (a completeness result, not evidence against any listed event); none "
               "of these events has been observed; version 3 (doi:{doi}, 1 January 2027) adds DR4 values for {n_sec_ok} further known events and a "
               "table of the {n_tgt} best targets for mass measurements, all known events, and changes no predicted value of the {n_all}",
    "sample": "a pre-registered search of Gaia DR4 (epoch J2017.5): the protocol was frozen before the run and every "
              "test is logged. The record lists {n_all} predicted astrometric microlensing events with closest "
              "approach between 2027.0 and 2045.0, one row per lens-source pair: in each event a nearby lens star "
              "passes a background source star. For each event it gives p, the probability under the Gaia errors "
              "that the source's major-image shift reaches 0.1 mas, and the median predicted peak shift with its "
              "16-84 % range",
    "new": "{n_new} pairs are in none of the 17 published prediction lists the record compared: {n_hl} with p ≥ 0.9 "
           "and {n_lp} with 0.5 ≤ p < 0.9 (low-probability candidates). Of the {n_hl} (these groups "
           "overlap), {n_cont} are lens-contaminated: during the Gaia observations the source passed within 1 arcsec "
           "of the lens (up to 5.5 arcsec for a lens more than 2 mag brighter than the source); against the "
           "source-fidelity criterion of the earlier record 10.5281/zenodo.24843133 (GAVO fidelity_v2 ≥ 0.5, values "
           "re-fetched on 14 Dec) {fid_pass} pass, {fid_fail} fail and {fid_none} have no value; {n_snc} have a "
           "position-only source or a source whose best DR3 counterpart is missing or is the lens, and are not counted "
           "as predicted events. {n_clean} of the {n_hl} are astrometrically clean (the criteria of "
           "10.5281/zenodo.24843133 and standard Gaia quality cuts), and {n_ver} of these are verified: the source is "
           "detected as a separate star by an independent catalogue ({n_ps1} in Pan-STARRS1 DR2; {n_dec} in DECaPS "
           "DR2, south of declination -30 deg). This establishes the source as a separate star, not the predicted "
           "geometry; {n_cond} of the {n_ver} hold only under the adopted lens class. The other {n_cand} new pairs "
           "({n_cand_hl} with p ≥ 0.9 and all {n_lp} low-probability) are candidates with unverified source "
           "astrometry; with the {n_clean_nodet} clean pairs without a detection they are the {n_notver} new pairs "
           "that are not verified. The prediction grade, which concerns novelty and not source verification, is "
           "complete for the {n_elig_v2} pairs that version 2 counted as new: all are ELIGIBLE (the {n_inc} marked INCOMPLETE in version 1 "
           "were completed when the Bioverse catalogue answered on 16 December 2026)",
    "conditional": "{n_bin} new pairs ({bin_hl} with p ≥ 0.9, {bin_lp} low-probability) have a lens with a Gaia DR4 "
                   "companion, orbit or acceleration whose effect is at least 25 % of the shift or of the closest "
                   "approach; read them as conditional, not as clean predictions (the record names them, column "
                   "binarity_caution)",
    "not_new": "the other {n_old} pairs are in published lists or in the earlier record 10.5281/zenodo.24843133 "
               "(events A, C and D, listed above, unchanged); "
               "the Gaia DR4 astrometry and photometry are results of the Gaia Data Processing and Analysis "
               "Consortium (DPAC)",
    "robust": "'robust' has two meanings. In 10.5281/zenodo.24843133 it is a per-event label: the event passes that "
              "record's eight criteria. Separately, the record tried to certify a robust tier with injected events "
              "and source-reliability values re-fetched from GAVO; it failed in all {n_cells} cells: the criteria "
              "reject too many injected true events ({rec_lo}-{rec_hi} % recovered; the bars are 50 % and 90 %). So "
              "this record has no certified robust tier and calls no new pair robust. This is a completeness result. "
              "It is not evidence against any listed event, including A-D of the earlier record, and false events "
              "from unreliable source astrometry stay unbounded. The {n_robust} rows labelled \"robust (2 Dec "
              "criteria; gates at rank_ok)\" carry the per-event label of the earlier record's 2 Dec run; no gate in "
              "this search certifies it",
    "caveat": "the expected false count from measurement noise, sum(1 - p) = {ef_all} for the whole list, was checked "
              "with injected events, but it is an expectation only within the model: it assumes the adopted lens "
              "class, a real source and Gaia solutions free of gross errors (version 2), and p is not the "
              "probability that an event occurs; for the {k22_n} pairs shared with the eDR3-based catalogue of "
              "Klüter et al. (2022) the predictions differ by more than 3 sigma for {k22_range} % of pairs, tails "
              "that p does not allow for; false events from catastrophic lens or source astrometry are not bounded; "
              "the "
              "test for spurious-parallax lenses gives only an upper bound; lenses brighter than G = 12 are excluded; "
              "nine of 24 brightness cells failed the completeness test and contribute no events; completeness was "
              "measured with 35,633 injected events (of 72,000 planned), only where injections could be built, and "
              "not for sources moving faster than 30 mas/yr into the search corridor; the lens-class, Poisson and "
              "hindcast checks (G3b, Poisson, T-PAST) were not run; some checks were changed after a stage stopped, "
              "each disclosed and reviewed; lens classes are photometric and the source is verified for only "
              "{n_ver} new pairs; some pairs are close (< 1\") or have high RUWE, each flagged in the record's table; none of "
              "these events has been observed",
    "roman": "no event lies in the Galactic Bulge Time Domain Survey footprint (proxy from the published field centres "
             "and commissioning pointings); about {n_gps} lie in the Galactic Plane Survey wide field",
    "legend": "Counts as version 3 of the record gives them: `{list}` (columns `group`, `lens_contaminated`, "
              "`astrometrically_clean`, `verified`, `source_fidelity_class`, `binarity_caution`), with the version-2 "
              "novelty status (`new_status`) and grade (`grade_status`) in `{protocol}` and the verified pairs also in "
              "`{verified}`. Lens-contaminated: the source passed within 1 arcsec of the lens during the Gaia "
              "observations (5.5 arcsec for a lens more than 2 mag brighter). Verified: the source is detected as a "
              "separate star by an independent catalogue (Pan-STARRS1 DR2 or DECaPS DR2). Source fidelity: the "
              "criterion of 10.5281/zenodo.24843133 (GAVO fidelity_v2 ≥ 0.5, re-fetched on 14 Dec; most rows with "
              "p < 0.9 were not looked up). Version 2 withdrew the expected false counts from noise as statements "
              "about the new pairs: sum(1 - p) holds only within the model. The record's tables give every pair with "
              "its closest approach, d_min, predicted shift and its range, lens class and mass, positions, quality "
              "flags, verification columns and the P1-P8 grade of the {n_elig_v2} pairs that version 2 counted as new; the pairs are not entries of this "
              "list. The record has no figure.",
    # the description (Zenodo) and the zip's README.md print these (README read without its ** bold markers);
    # {name} values are filled
    "desc_phrases": [
        "We list {n_all} predicted astrometric microlensing events with closest approach between {win_lo} and "
        "{win_hi}, found in Gaia DR4 (epoch J2017.5) by a pre-registered search: the protocol was frozen before the "
        "run and every test is logged.",
        "For each event we give p, the probability under the Gaia errors that the source's major-image shift reaches "
        "0.1 mas, and the median predicted peak shift with its 16-84 % range.",
        "{n_new} pairs are in none of the 17 published prediction lists we compared.",
        "New here: {n_hl} pairs with p >= 0.9 (about {ef_hl} expected false from noise).",
        "{fid_pass} pass it ({obs_pass} of these have an observable shift);",
        "{fid_fail} fail it;",
        "{fid_none} have no value.",
        "A further {n_lp} pairs with 0.5 <= p < 0.9 are given as",
        "about {ef_lp} expected false from noise alone. The source reliability of {lp_none} of them was not checked; "
        "the other {lp_pass} have values, and both pass.",
        "{n_bin_word} new pairs ({bin_hl} with p >= 0.9, {bin_lp} low-probability) have a lens with a Gaia DR4 "
        "companion, orbit or acceleration whose effect is at least 25 % of the shift or of the closest approach. "
        "Read them as conditional, not as clean predictions",
        "{n_inc} of the {n_new} new pairs ({inc_hl} with p >= 0.9, {inc_lp} low-probability) are INCOMPLETE on our "
        "prediction grade.",
        "It can be completed later with one Bioverse query, with no other change.",
        "{n_sep_word} further pairs are listed separately: one new pair near an unrelated OGLE event, and two new "
        "sources for lenses already in published lists. The other {n_old} pairs are in published lists or in our "
        "earlier record (10.5281/zenodo.24843133, events A, C and D).",
        "The expected false count from measurement noise, sum(1 - p) = {ef_all} for the whole list, was checked with "
        "injected events.",
        "False events from catastrophic lens or source astrometry are not bounded.",
        "The test for spurious-parallax lenses gives only an upper bound.",
        "In 10.5281/zenodo.24843133 it is a per-event label: the event passes that record's eight criteria.",
        "Separately, we tried to certify a robust tier with injected events and source-reliability values re-fetched "
        "from GAVO. It failed in all {n_cells} cells: the criteria reject too many injected true events "
        "({rec_lo}-{rec_hi} % recovered; the bars are 50 % and 90 %). So this record has no certified robust tier and "
        "calls no new pair robust. This is a completeness result. It is not evidence against any listed event, "
        "including A-D of the earlier record, and false events from unreliable source astrometry stay unbounded.",
        "The table's tier column: {n_robust} rows carry",
        "This is the per-event label carried over from the 2 Dec run of 10.5281/zenodo.24843133. No gate in this "
        "search certifies it.",
        "Lenses brighter than G = 12 are excluded: the 26-year error model failed its test there.",
        "Nine of 24 brightness cells failed the completeness test and contribute no events.",
        "Completeness was measured with 35,633 injected events (of 72,000 planned), only where injections could be "
        "built, and not for sources moving faster than 30 mas/yr into the search corridor.",
        "Some checks and the add-on's route were changed after a stage stopped, each disclosed and reviewed",
        "The lens-class, Poisson and hindcast checks (G3b, Poisson, T-PAST) were not run.",
        "Lens classes are photometric. Source astrometry is not independently verified.",
        "Some pairs are close (< 1\") or have high RUWE. Each is flagged in the table.",
        "Roman: no event lies in the Galactic Bulge Time Domain Survey footprint (proxy from the published field "
        "centres and commissioning pointings). About {n_gps} lie in the Galactic Plane Survey wide field.",
        "None of these events has been observed.",
    ],
    "desc_only": [],
    # version 2: "line" is the README line; every phrase is checked against the zip's README.md and, online, the
    # published version-2 description (its note, printed before the unchanged version-1 description)
    "v2": {
        "k22": {"k22_n": "525", "k22_range": "2.5-9.4"},
        "line": "the {n_all} events and their values are unchanged (a separate re-computation of the nominal geometry "
                "from the raw Gaia DR4 rows reproduces t0 and d_min of all {n_all} to better than 0.1 d and 0.01 mas). "
                "Version 1 did not carry the lens-contamination flag, which 10.5281/zenodo.24843133 used as a veto, and "
                "its headline counted pairs whose source astrometry was not verified. Version 2 corrects the summary "
                "of the new pairs, adds the lens-contamination flag and verification columns to the list and a table "
                "of the {n_ver} verified pairs, states the prior used for position-only sources, withdraws \"about "
                "{ef_hl} expected false from noise\" (and the counts of about {ef_lp} and {ef_all}, which hold only "
                "within the model), and completes the prediction grade",
        "phrases": [
            "The {n_all} events and their values are unchanged; a separate re-computation of the nominal geometry "
            "from the raw Gaia DR4 rows reproduces t0 and d_min of all {n_all} to better than 0.1 d and 0.01 mas.",
            "Version 1 did not carry the lens-contamination flag, which 10.5281/zenodo.24843133 used as a veto, and "
            "its headline counted pairs whose source astrometry was not verified.",
            "Of the {n_new} new pairs, {n_hl} have p >= 0.9 and {n_lp} have 0.5 <= p < 0.9 ({n_hl} + {n_lp} = "
            "{n_new}); {n_ver} are verified and {n_notver} are not ({n_notver} + {n_ver} = {n_new}).",
            "{n_cont} of the {n_hl} new pairs with p >= 0.9 are lens-contaminated: during the Gaia observations the "
            "source passed within 1 arcsec of the lens (up to 5.5 arcsec for a lens more than 2 mag brighter than "
            "the source).",
            "Of the {n_hl} (these groups overlap), {fid_fail} fail the source-fidelity cut and {fid_none} have no "
            "fidelity value; {n_snc} have a position-only source or a source whose best DR3 counterpart is missing "
            "or is the lens: they stay in the list but are not counted as predicted events",
            "{n_clean} of the {n_hl} are astrometrically clean: they pass the criteria of 10.5281/zenodo.24843133 and "
            "standard Gaia quality cuts",
            "{n_ver} of these {n_clean} are verified, that is, the source is detected as a separate star by an "
            "independent catalogue ({n_ps1} in Pan-STARRS1 DR2; {n_dec} in DECaPS DR2, south of declination -30 deg, "
            "by a dated addendum with its own controls). This establishes the source as a separate star, not the "
            "predicted geometry;",
            "{n_cond} of the {n_ver} hold only under the adopted lens class. The other {n_clean_nodet} clean pairs "
            "have no such detection.",
            "The other {n_cand} new pairs ({n_cand_hl} with p >= 0.9 and all {n_lp} with 0.5 <= p < 0.9) are "
            "candidates with unverified source astrometry; with the {n_clean_nodet} clean pairs without a detection "
            "they are the {n_notver} new pairs that are not verified.",
            "expected false from noise\" is withdrawn. sum(1 - p) is an expectation only within the model: it "
            "assumes the adopted lens class, a real source and Gaia solutions free of gross errors",
            "The same applies to \"about {ef_lp}\" and \"{ef_all}\" below, and p itself carries these assumptions: "
            "it is not the probability that an event occurs.",
            "For the {k22_n} pairs shared with the eDR3-based catalogue of Klüter et al. (2022), the predictions "
            "differ by more than 3 sigma for {k22_range} % of pairs",
            "The {n_inc} grades marked INCOMPLETE are complete: the Bioverse catalogue answered on 16 December 2026, "
            "and all {n_inc} are ELIGIBLE",
            "Version 1 is 10.5281/zenodo.25228243. Its description follows unchanged.",
        ],
    },
    # the zip's README.md prints these outside the description section (its prediction-grade section)
    "readme_only": [
        "The posting-day P5 search (2026-12-15T07:48:48Z: the fixed NASA ADS queries and an arXiv sweep) found no "
        "published prediction list that holds any of the {n_new} pairs. {n_elig} pairs meet all eight criteria",
        "{n_inc} are `INCOMPLETE`: a star of the pair lies within 120 pc, so the Bioverse catalogue",
    ],
}
PF_KIND = "prediction list: Gaia DR4 astrometric-microlensing events with closest approach in 2027-2045"

# Record 25551665 (EPH-RV-DR4) is a population result: Gaia DR4 epoch radial velocities of eclipsing binaries tested
# against OGLE-IV and ASAS-SN eclipse ephemerides, extrapolated to the DR4 epochs, in three disjoint samples under
# pre-registered protocols (1,662 OGLE-IV bulge and 3,765 OGLE-IV disk eclipsing binaries that DR3 did not classify as
# eclipsing, and 9,731 ASAS-SN eclipsing binaries outside the OGLE lists). It is ONE entry of this list; its stars are
# not entries. Every number is read from the record's EPHRV_numbers.csv ({key} below, the file's key column, printed as
# the note prints it); the plotted values of Figure 1 (EPHRV_fig_data.csv) are checked against it. The text keeps the
# note's wording: f is a signed net over period classes, not comparable between samples; the frozen ASAS-SN prediction
# failed low; the giant half-cycle is descriptive only; no "first" (the note: "I am not aware of a population test").
# The figure is in the note PDF and is not reproduced.
EPHRV = {
    "key": "ephrv", "block": "ephrv-sections",
    "title": "Gaia DR4 epoch radial velocities are phase-locked to ground-based eclipse ephemerides",
    "numbers_csv": "EPHRV_numbers.csv", "figdata": "EPHRV_fig_data.csv", "pdf": "EPHRV_note.pdf",
    # the rows of EPHRV_fig_data.csv: (panel, label, sample) -> the numbers keys of f, lo, hi (None: no interval)
    "fig_keys": {
        ("a", "OGLE-IV BLG", "BLG"): ("BlgF", "BlgFlo", "BlgFhi"),
        ("a", "OGLE-IV GD", "GD"): ("GdF", "GdFlo", "GdFhi"),
        ("a", "ASAS-SN, all", "ASAS-SN"): ("AsnF", "AsnFlo", "AsnFhi"),
        ("a", "ASAS-SN, DR4 EB period matches", "ASAS-SN"): ("AsnSameF", "AsnSameLo", "AsnSameHi"),
        ("a", "ASAS-SN, no DR4 orbit, not DR3 EB", "ASAS-SN"): ("AsnMfF", "AsnMfLo", "AsnMfHi"),
        ("a", "ASAS-SN frozen prediction", "ASAS-SN"): ("AsnFpred", None, None),
        ("b", "P<1", "BLG"): ("BlgFa", None, None),
        ("b", "1-10", "BLG"): ("BlgFb", None, None),
        ("b", "P>=10", "BLG"): ("BlgFc", None, None),
        ("b", "P<1", "GD"): ("GdFa", None, None),
        ("b", "1-10", "GD"): ("GdFb", None, None),
        ("b", "P>=10", "GD"): ("GdFc", None, None),
        ("b", "P<1", "ASAS-SN"): ("AsnFa", None, None),
        ("b", "1-10", "ASAS-SN"): ("AsnFb", None, None),
        ("b", "P>=10", "ASAS-SN"): ("AsnFc", None, None),
        ("b", "P>=10 giant", "ASAS-SN"): ("AsnGiF", "AsnGiLo", "AsnGiHi"),
        ("b", "P>=10 non-giant", "ASAS-SN"): ("AsnNgF", "AsnNgLo", "AsnNgHi"),
    },
    # Table 1 of the note: sample label -> numbers-key prefix; the class counts must add up to the sample's n
    "samples": {"OGLE-IV BLG": "Blg", "OGLE-IV GD": "Gd", "ASAS-SN": "Asn"},
    "object": "three disjoint samples of eclipsing binaries with Gaia DR4 epoch radial velocities, tested against "
              "ground-based eclipse ephemerides: OGLE-IV eclipsing binaries that Gaia DR3 did not classify as "
              "eclipsing, {BlgN} towards the Galactic bulge (BLG) and {GdN} in the disk (GD), and {AsnN} ASAS-SN "
              "detached and semi-detached binaries outside the OGLE lists; a population test, the stars are not "
              "entries",
    "what": "population result: Gaia DR4 epoch radial velocities tested against OGLE-IV and ASAS-SN eclipse "
            "ephemerides; phase-locked in all three samples, phase offsets consistent with zero at the 0.01-cycle "
            "level; the frozen ASAS-SN prediction failed low",
    "summary": "a population result, not a list of candidates: eclipse ephemerides from OGLE-IV and ASAS-SN, "
               "extrapolated to the Gaia DR4 epochs, predict the phase of the DR4 RVS epoch velocities of eclipsing "
               "binaries in all three samples: f = {BlgF} [{BlgFlo}, {BlgFhi}] (OGLE-IV BLG, {BlgN} stars), {GdF} "
               "[{GdFlo}, {GdFhi}] (OGLE-IV GD, {GdN}) and {AsnF} [{AsnFlo}, {AsnFhi}] (ASAS-SN, {AsnN}), each above "
               "all 1,000 decoys, at {BlgFsd}, {GdFsd} and {AsnFsd} times its bootstrap standard deviation; f, the "
               "inverse-variance-weighted share of a fixed yardstick amplitude realised in phase with the "
               "ground-based ephemeris, is a signed net over period classes and is not comparable between samples; "
               "the phase offsets are consistent with zero at the 0.01-cycle level; binaries with P ≥ 10 d give "
               "negative f in GD and ASAS-SN, carried in ASAS-SN, descriptively, by stars flagged as giants, at half "
               "a cycle; in {AsnMfN} ASAS-SN stars with neither a DR4 RV orbit nor a DR3 eclipsing classification, "
               "f = {AsnMfF}; a frozen prediction for the ASAS-SN sample ({AsnFpred}) failed low",
    "sample": "Gaia DR4 RVS epoch radial velocities (time stamps converted to TDB; at least 8 usable epochs per star, "
              "spanning 2014.6-2020.1), against periods and primary-eclipse epochs from two ground-based surveys, "
              "extrapolated to the DR4 epochs. OGLE-IV: the 2026 OGLE collection of Milky Way eclipsing and "
              "ellipsoidal binaries, the stars that Gaia DR3 did not classify as eclipsing, with 12 ≤ G < 18: {BlgN} "
              "in the bulge fields (BLG) and {GdN} in the disk fields (GD). ASAS-SN: the ASAS-SN Catalog of Variable "
              "Stars, types EA or EB with class probability at least 0.9 and 10.5 ≤ G < 16, outside every OGLE-IV "
              "eclipsing or ellipsoidal list and without the {AsnLtwo} stars used as validation rows in earlier tests "
              "of this project: {AsnN} stars. The DR4 epoch-RV files used number {FilesAll}: {FilesFull} keep every "
              "star, and {FilesRv} keep only stars with a published DR4 radial velocity, so all three samples "
              "consist mainly of stars with a published DR4 RV",
    "test": "a population statistic f, the inverse-variance-weighted share of a fixed yardstick amplitude realised in "
            "phase with the ground-based ephemeris, tested against 1,000 decoys per sample that reassign the (P, T0) "
            "pairs among the stars within period classes (P < 1, 1-10 and ≥ 10 d); a sample is labelled detected if "
            "f exceeds all decoys, its decoy-based Z is at least 5, and its bootstrap lower bound is above zero. "
            "Both protocols (OGLE-IV and ASAS-SN) were frozen before any velocity of a primary sample was read, and "
            "the two pre-registered tests are reported side by side and never pooled",
    "result": "All three samples meet the detection rule: f = {BlgF} [{BlgFlo}, {BlgFhi}] (BLG), {GdF} [{GdFlo}, "
              "{GdFhi}] (GD) and {AsnF} [{AsnFlo}, {AsnFhi}] (ASAS-SN), at {BlgFsd}, {GdFsd} and {AsnFsd} times the "
              "bootstrap standard deviation (Z_decoy = {BlgZ}, {GdZ} and {AsnZ}); the period-preserving null for "
              "ASAS-SN gives Z = {AsnZc}. The phase offsets are {BlgPh} ± {BlgPhsd}, {GdPh} ± {GdPhsd} and {AsnPh} "
              "± {AsnPhsd} cycle: consistent with zero, which tests the time systems at the 0.01-cycle level but "
              "cannot detect errors of minutes. f is a signed, weighted net over period classes and depends on the "
              "period mix: in GD, f = {GdF} is {GdShort} from P < 10 d and {GdLong} from P ≥ 10 d; in ASAS-SN, f "
              "falls with field density, from {AsnDzF} in the sparsest class to {AsnDfF} in the densest ({AsnDfN} "
              "stars). In the {AsnMfN} ASAS-SN stars with no DR4 RV orbit and no Gaia DR3 eclipsing classification, "
              "f = {AsnMfF} [{AsnMfLo}, {AsnMfHi}], Z_decoy = {AsnMfZ}; in the {AsnNebN} of them without a DR4 "
              "eclipsing-binary row, f = {AsnNebF} [{AsnNebLo}, {AsnNebHi}]. The frozen ASAS-SN prediction, "
              "f_pred = {AsnFpred} ({AsnFpredS} under stressed dilution), failed low: in its stated scope, the "
              "{AsnSameN} stars whose DR4 eclipsing-binary period matches the ASAS-SN period, f = {AsnSameF} "
              "[{AsnSameLo}, {AsnSameHi}], {AsnSameX} times the prediction; the miss is mainly at P < 1 d (OGLE-IV "
              "value {FcA}, ASAS-SN {AsnFa}). The P ≥ 10 d class is {BlgFc} in BLG, {GdFc} in GD (Z = {GdZfc} "
              "against class decoys) and {AsnFc} in ASAS-SN ({AsnNc} stars); in ASAS-SN, split by a giant flag as "
              "pre-registered and for description only, giants give f = {AsnGiF} [{AsnGiLo}, {AsnGiHi}] ({AsnGiN} "
              "stars) and non-giants {AsnNgF} [{AsnNgLo}, {AsnNgHi}] ({AsnNgN} stars), and in a post-hoc check the "
              "giant cell lies {AsnGiAng} cycle from a half cycle",
    "new": "a population test of Gaia DR4 epoch velocities against ground-based eclipse ephemerides (OGLE-IV and "
           "ASAS-SN), under pre-registered protocols, in three disjoint samples that include faint bulge fields, stars "
           "that DR3 did not classify as eclipsing, and stars without a DR4 orbit; the note says: \"I am not aware of "
           "a population test of DR4 epoch velocities against ground-based eclipse ephemerides\"; the results bear on "
           "DR4 epoch velocities and time stamps at the population level, not on individual stars",
    "not_new": "DR4 epoch velocities are validated against ground-based RV standards and APOGEE, with a z-score "
               "calibration of the errors (Blomme et al. 2026); the DR4 single-lined orbits are compared, for "
               "periods, with Gaia's own variability classes (Damerdji et al. 2026), and the catalogue validation "
               "compares RVs with APOGEE (Fabricius et al. 2026); RVS spectra have been analysed along DR4 "
               "astrometric orbits (Bashi et al. 2026); DR4 epoch velocities have been fitted star by star at fixed "
               "TESS ephemerides of planet candidates (Badul 2026, doi:10.5281/zenodo.24969301, entry 18 of this "
               "list; MV2 of Munim, Inc. 2026, doi:10.5281/zenodo.25277292; Semedo 2026, doi:10.5281/zenodo.25358426); "
               "Gaia DR3 published combined eclipsing and spectroscopic solutions (Gaia Collaboration et al. 2023), "
               "and ASAS-SN eclipsing light curves have been combined with Gaia DR3 double-lined orbital solutions "
               "(Rowan et al. 2023); the ephemerides are those of the OGLE collection (Soszyński et al. 2026) and the "
               "ASAS-SN Catalog of Variable Stars (Jayasinghe et al. 2018, 2019); the Gaia DR4 epoch velocities are "
               "results of the Gaia Data Processing and Analysis Consortium (DPAC)",
    "caveat": "the samples consist mainly of stars with a published DR4 radial velocity: of the {FilesAll} DR4 "
              "epoch-RV files used, {FilesRv} keep only such stars, so stars without one are under-represented, not "
              "absent; the frozen prediction for the ASAS-SN sample (f_pred = {AsnFpred}, {AsnFpredS} under stressed "
              "dilution) failed low, mainly at P < 1 d (the reasons the note offers, fainter OGLE-IV stars in crowded "
              "fields and a different mix of binary types, were not tested); the giant half-cycle is descriptive "
              "only: the giant cell carries N_eff = {AsnGiNeff}, below the 121 a test would have needed, so no cause "
              "is claimed, and the reading that the cool giant dominates the RVS spectrum is offered as an idea and "
              "was not tested; f is a signed net that depends on the period mix, neither a physical fraction nor a "
              "lower bound on the locked fraction, and not comparable between samples; the positive BLG value of the "
              "P ≥ 10 d class is unexplained; a phase-locked component is not by itself orbital motion "
              "(Rossiter-McLaughlin and line-profile effects during eclipse, and pulsating or spotted stars "
              "catalogued as eclipsing, also lock to the photometric phase); no wrong-star rate was measured, and the "
              "cross-match figures are post hoc and descriptive; the phase offsets cannot detect time errors of "
              "minutes; a population result, no per-star claim",
    "legend": "First table: Table 1 of the note, as the record's `{numbers_csv}` gives it; intervals are bootstrap "
              "percentile intervals, and the class values of f are descriptive (no class interval), with the number "
              "of stars per class in parentheses; f is not comparable between samples. Second table: the ASAS-SN "
              "cells of the note and the frozen prediction, from the same file; their plotted values are in the "
              "record's `{figdata}` (Figure 1 of the note, which is in the note PDF and is not reproduced here). The "
              "stars are not entries of this list.",
    # the description (Zenodo, the note's abstract) and the note PDF both print these; {key} values are filled
    "desc_phrases": [
        "Three disjoint samples were analysed under pre-registered protocols: OGLE-IV eclipsing binaries towards the "
        "Galactic bulge (BLG, {BlgN} stars) and disk (GD, {GdN} stars) that Gaia DR3 did not classify as eclipsing, "
        "and {AsnN} ASAS-SN detached and semi-detached binaries outside the OGLE lists.",
        "Each sample carries a phase-locked component: f = {BlgF} [{BlgFlo}, {BlgFhi}], {GdF} [{GdFlo}, {GdFhi}] and "
        "{AsnF} [{AsnFlo}, {AsnFhi}], each above all 1,000 decoys, at {BlgFsd}, {GdFsd} and {AsnFsd} times its "
        "bootstrap standard deviation.",
        "The phase offsets are consistent with zero at the 0.01-cycle level.",
        "binaries with P ≥ 10 d give negative f in the GD and ASAS-SN samples, and in ASAS-SN this is carried, "
        "descriptively, by stars flagged as giants, at half a cycle.",
        "In {AsnMfN} ASAS-SN stars with neither a DR4 RV orbit nor a DR3 eclipsing classification, f = {AsnMfF}.",
        "A frozen prediction for the ASAS-SN sample ({AsnFpred}) failed low.",
        "The samples consist mainly of stars with a published DR4 radial velocity.",
    ],
    # the note's text layer (pdftotext, TeX minus read as "-"): "–" is the note's en dash; the ff ligature of N_eff
    # ("ﬀ") is avoided; Table 1 is read in pdftotext's order, one phrase per run of columns
    "pdf_phrases": [
        "I am not aware of a population test of DR4 epoch velocities against ground-based eclipse ephemerides.",
        "Two pre-registered tests on disjoint samples are reported side by side and never pooled.",
        "each star needs at least 8 usable epochs, which span 2014.6–2020.1.",
        "with 12 ≤ G < 18: {BlgN} in the bulge fields (BLG) and {GdN} in the disk fields (GD).",
        "The sample has types EA or EB with class probability at least 0.9",
        "and 10.5 ≤ G < 16. Stars in any OGLE-IV eclipsing or ellipsoidal list are excluded, as are {AsnLtwo} stars "
        "used as validation rows in earlier tests of this project",
        "This leaves {AsnN} stars.",
        "The DR4 epoch-RV files used here number {FilesAll}: {FilesFull} keep every star, and {FilesRv} keep only "
        "stars with a published DR4 radial velocity. All three samples therefore consist mainly of stars with a "
        "published DR4 RV; stars without one are under-represented, not absent.",
        "The null distribution comes from 1,000 decoys per sample. Each decoy reassigns the (P, T0) pairs among the "
        "stars of the sample within period classes (P < 1, 1–10 and ≥ 10 d)",
        "Both protocols were frozen at git tags",
        "before any velocity of a primary sample was read.",
        "A sample is labelled detected if f exceeds all decoys, its decoy-based Z is at least 5, and its bootstrap "
        "lower bound is above zero.",
        "All three samples meet the detection rule (Table 1). R also exceeds every decoy, and the period-preserving "
        "null for ASAS-SN gives Z = {AsnZc}. The phase offsets are {BlgPh} ± {BlgPhsd}, {GdPh} ± {GdPhsd} and "
        "{AsnPh} ± {AsnPhsd} cycle: consistent with zero, which tests the time systems at the 0.01-cycle level but "
        "cannot detect errors of minutes.",
        "f is a signed, weighted net over period classes and depends on the period mix.",
        "in GD, f = {GdF} is {GdShort} from P < 10 d and {GdLong} from P ≥ 10 d. f is therefore neither a physical "
        "fraction nor a lower bound on the locked fraction, and it is not comparable between samples. In ASAS-SN, f "
        "falls with field density, from {AsnDzF} in the sparsest class to {AsnDfF} in the densest ({AsnDfN} stars).",
        "In the {AsnMfN} ASAS-SN stars with no DR4 RV orbit and no Gaia DR3 eclipsing classification, a component "
        "locked to the ASAS-SN ephemeris is present: f = {AsnMfF} [{AsnMfLo}, {AsnMfHi}], Zdecoy = {AsnMfZ}. Many of "
        "these stars have a DR4 eclipsing-binary row; in the {AsnNebN} stars without one, f = {AsnNebF} "
        "[{AsnNebLo}, {AsnNebHi}].",
        "sample OGLE-IV BLG OGLE-IV GD ASAS-SN n {BlgN} {GdN} {AsnN}",
        "f [interval] {BlgF} [{BlgFlo}, {BlgFhi}] {GdF} [{GdFlo}, {GdFhi}] {AsnF} [{AsnFlo}, {AsnFhi}] f /sdboot "
        "{BlgFsd} {GdFsd} {AsnFsd} Zdecoy {BlgZ} {GdZ} {AsnZ} R [interval] {BlgR} [{BlgRlo}, {BlgRhi}] {GdR} "
        "[{GdRlo}, {GdRhi}] {AsnR} [{AsnRlo}, {AsnRhi}] f, P < 1d {BlgFa} ({BlgNa}) {GdFa} ({GdNa}) {AsnFa} "
        "({AsnNa}) f , 1–10 d {BlgFb} ({BlgNb}) {GdFb} ({GdNb}) {AsnFb} ({AsnNb}) f , P ≥ 10 d {BlgFc} ({BlgNc}) "
        "{GdFc} ({GdNc}) {AsnFc} ({AsnNc})",
        "The ASAS-SN protocol fixed fpred = {AsnFpred} ({AsnFpredS} under stressed dilution)",
        "In its stated scope, the {AsnSameN} stars whose DR4 eclipsing-binary period matches the ASAS-SN period, f = "
        "{AsnSameF} [{AsnSameLo}, {AsnSameHi}], {AsnSameX} times the prediction. The miss is mainly at P < 1 d "
        "(OGLE-IV value {FcA}, from fainter stars in crowded fields and a different mix of binary types, not tested; "
        "ASAS-SN {AsnFa}).",
        "The P ≥ 10 d class is {BlgFc} in BLG, {GdFc} in GD (Z = {GdZfc} against class decoys) and {AsnFc} in "
        "ASAS-SN ({AsnNc} stars,",
        "the positive BLG value is unexplained.",
        "In ASAS-SN the class was split, as pre-registered and for description only, by a giant flag from Gaia DR3 "
        "parallax and photometry: giants give f = {AsnGiF} [{AsnGiLo}, {AsnGiHi}] ({AsnGiN} stars) and non-giants "
        "{AsnNgF} [{AsnNgLo}, {AsnNgHi}] ({AsnNgN} stars). In post hoc, descriptive checks, the phase angle "
        "arctan(fquad/f ) of the giant cell lies {AsnGiAng} cycle from a half cycle",
        "= {AsnGiNeff}, below the 121 a test would have needed, so no cause is claimed.",
        "this is offered as an idea and was not tested.",
        "These cross-match figures are post hoc and descriptive. This excludes gross mismatches only. No wrong-star "
        "rate was measured",
        "A phase-locked component is not by itself orbital motion: Rossiter–McLaughlin and line-profile effects "
        "during eclipse, and pulsating or spotted stars catalogued as eclipsing, also lock to the photometric phase.",
        "The results bear on DR4 epoch velocities and time stamps at the population level, not on individual stars.",
    ],
}
EPHRV_KIND = "population result: Gaia DR4 epoch radial velocities tested against ground-based eclipse ephemerides"

# ---------------------------------------------------------------- a known eclipsing-binary candidate, characterised
# {key} values are read from the record's parameters file (its column adopted_fit, or gaia_dr4_AstroSpectroSB1 for the
# keys in "gaia") and its eclipse-times file; every sentence in pdf_phrases is checked in the note's text layer.
EBCHAR_KIND = "characterisation of a known eclipsing-binary candidate"
EBCHAR = {
    "key": "tic137", "block": "ebchar-sections", "tic": "137580206", "source_id": "1145720394935884800",
    "title": "Eclipse ephemeris and geometry of TIC 137580206, an eccentric 30.2-day M-dwarf binary with a Gaia DR4 "
             "orbit",
    "params": "TIC137580206_parameters.csv", "times": "TIC137580206_eclipse_times.csv", "pdf": "TIC137580206_note.pdf",
    "rows": {"P": "period_d", "T0": "T0_primary_BJD_TDB_minus_2450000", "ph": "secondary_phase", "ec": "e_cos_omega",
             "es": "e_sin_omega", "e": "eccentricity", "i": "inclination_deg", "aR": "a_over_R1", "k": "k_R2_over_R1",
             "b": "b_primary", "L": "L2_fraction_TESS_band", "logg": "log_g2_cgs",
             "M2": "M2_Msun_model_dependent_M1_0.544", "R1": "R1_Rsun_model_dependent",
             "R2": "R2_Rsun_model_dependent"},
    "gaia": {"gP": "period_d", "ge": "eccentricity", "gi": "inclination_deg", "K1": "K1_km_s"},
    "gaia_g": "13.3", "distance_pc": "87", "twomass": "2MASS J09075040+8218223", "other": ["FBS 0859+825"],
    "summary": "known TESS eclipsing-binary candidate (Kostov et al. 2025) with a Gaia DR4 orbit: eclipse ephemeris, P = "
               "{P} d, and light-curve geometry of an eccentric M-dwarf pair; a characterisation, not a discovery",
    "what": "known eclipsing-binary candidate, characterised: eclipse ephemeris, {P} d",
    "known": "the eclipsing-binary candidacy is from Kostov et al. (2025, doi:10.3847/1538-4365/ade2d8), who list the "
             "star as a TESS candidate, unvetted and without a period; the orbit is from Gaia DR4 (AstroSpectroSB1, "
             "astrometric and single-lined spectroscopic: P = {gP} ± {gP_e} d, e = {ge} ± {ge_e}, i = {gi} ± {gi_e} "
             "deg, K1 = {K1} ± {K1_e} km/s); the star, its binarity, the approximate period and its eclipsing-candidate "
             "status were therefore already known. It is also in VSX as a rotational variable without a period; Ogunwale "
             "et al. (2025) list automatic TESS detections near its position without a period or type; and an automated "
             "screen of October 2026 in a public GitHub repository (relh/exoplanet, not accessible on 31 December 2026) "
             "flagged one primary eclipse, with trial periods of 16.31, 17.30 and 10.06 d",
    "added": "the eclipse ephemeris, the secondary-eclipse phase and the light-curve geometry; no published eclipse "
             "ephemeris was found as of 31 December 2026 (SIMBAD could be read only through mirrors, not live)",
    "ephemeris": "primary mid-eclipse = BJD_TDB {T0full} ± {T0_e} + E × {P} ± {P_e} d; secondary eclipse at phase {ph} "
                 "± {ph_e}; from {n_pri} primary and {n_sec} secondary eclipses in {n_sectors} TESS sectors ({sectors}); "
                 "the linear fit uses the TESS-SPOC times, and one secondary (sector 73) is in the QLP data only",
    "geometry": "e cos ω = {ec} ± {ec_e}, e sin ω = {es} ± {es_e}, e = {e} ± {e_e}, i = {i} ± {i_e} deg, R2/R1 = {k} ± "
                "{k_e}, a/R1 = {aR} ± {aR_e}, companion's share of the TESS-band light {L} ± {L_e}; the secondary "
                "eclipse is total; consistent with the Gaia DR4 orbit",
    "masses": "for a primary of 0.54 ± 0.02 Msun from a photometric relation (Mann et al. 2019), the companion has "
              "M2 = {M2} ± {M2_e} Msun and R2 = {R2} ± {R2_e} Rsun, and the primary R1 = {R1} ± {R1_e} Rsun; the "
              "companion's surface gravity, log g2 = {logg} ± {logg_e} (cgs), needs no stellar model",
    "caveat": "the masses and radii depend on the photometric mass relation used for the primary, so they are not a test "
              "of stellar models; the Gaia DR4 eclipsing-binary database of Prša et al. (2026, arXiv:2612.47379) was "
              "not public on 31 December 2026 and may contain a period for this star; the orbit is single-lined, with "
              "no ground-based velocities known; light from an unresolved third star would bias R2/R1",
    "mass_note": "± {M2_e}; depends on a photometric mass relation (M1 = 0.54 Msun); an M dwarf, not a dark companion",
    "period_basis": "eclipse ephemeris: linear fit to the TESS-SPOC mid-eclipse times",
    "host": "M dwarf, M1 = 0.54 ± 0.02 Msun (photometric relation), R1 = {R1} ± {R1_e} Rsun (same)",
    # Figure 1 of the note PDF (page 2), rendered with pdftoppm -r 200 and cropped to the figure
    "figure": {"name": "fig_tic137.png", "pdf": "TIC137580206_note.pdf", "label": "Figure 1",
               "page": 2, "dpi": 200, "crop_px": (245, 830, 1220, 435),
               "sha256": "b7b5e431e7c064abb825f00fd4100f9c8cf1b73aedb7b9214e5b079b73b652ed"},
    "caption": "Figure 1 of the note, rendered from its PDF: TESS-SPOC photometry folded on the eclipse ephemeris: (a) "
               "seven primary and (b) seven secondary eclipses, with the model for zero exposure time (line). (c) "
               "Mid-time residuals from the linear ephemeris.",
    # the published description, checked when run online
    "desc_phrases": [
        "is a TESS eclipsing-binary candidate listed without a period by Kostov et al. (2025).",
        "The masses and radii depend on that relation. The star, its binarity, the approximate period and its "
        "eclipsing-candidate status were already known. No published eclipse ephemeris was found as of 31 December 2026.",
        "was not public at that date and may contain a period for this star.",
    ],
    "pdf_phrases": [
        "TIC {tic} (Gaia DR4 {source_id}; G = {gaia_g}, {distance_pc} pc)",
        "Seven primary and eight secondary eclipses in nine TESS sectors give P = {P} ± {P_e} d, T0 = BJDTDB {T0full} ± "
        "{T0_e}",
        "The secondary eclipse is total.",
        "consistent with the Gaia orbit. For a primary mass of 0.54 M⊙ from a photometric relation, the companion has "
        "{M2} ± {M2_e} M⊙ and {R2} ± {R2_e} R⊙. The masses and radii depend on that relation;",
        "TIC {tic} ({twomass}, FBS 0859+825) is listed as an M3/4 dwarf",
        "list it as a TESS eclipsing-binary candidate, unvetted and without a period.",
        "publishes an AstroSpectroSB1 orbit with P = {gP} ± {gP_e} d, e = {ge} ± {ge_e} and i = {gi} ± {gi_e} deg. The "
        "binary, its approximate period and its eclipsing-candidate status were therefore known.",
        "I found no published eclipse ephemeris as of 2026 December 31",
        "Sectors {sectors_and}.",
        "The adopted ephemeris is a linear fit to the TESS-SPOC mid-times",
        "log g2 = {logg} ± {logg_e}.",
        "The quoted errors assume ±0.02 M⊙ on M1.",
        "This is a consistency check and not a test of stellar models",
        "the star is in VSX as a rotational variable without a period",
        "list automatic TESS detections near its position without a period or type.",
        "(relh/exoplanet; not accessible on 2026 December 31) flagged one primary eclipse, with trial periods of 16.31, "
        "17.30 and 10.06 d.",
        "An eighth secondary (Sector 73) is present only in QLP.",
        "SIMBAD could not be checked live",
        "Their database was not public when this Note was written, and it may contain a period for this star.",
        "The orbit is single-lined and no ground-based velocities exist to my knowledge. Any light from an unresolved "
        "third star would bias k.",
    ],
}

# ---------------------------------------------------------------- apsidal-motion candidates in the Magellanic Clouds
# {key} values are counted from the tables in the record's two zips (1: version 1, 2: the fainter stars of version 2, no
# suffix: both), or (the keys in "note") read from the version-1 note's text by the phrases that carry them; every sentence
# in pdf_phrases and pdf_phrases_v2 is checked in the two notes' text layers, desc_phrases in the published description.
MCAPSE_KIND = "candidate list: apsidal motion of eclipsing binaries in the Magellanic Clouds"
MCAPSE = {
    "key": "mcapse", "block": "mcapse-sections", "pdf": "MCAPSE_note.pdf", "zip": "MCAPSE_zenodo_v1_20270101.zip",
    "table": "MCAPSE/data/candidates.csv",
    "pdf_v2": "MCAPSE_v2_note.pdf", "zip_v2": "MCAPSE_zenodo_v2_additions.zip",
    "table_all": "MCAPSE_v2/data/all_candidates.csv", "table_faint": "MCAPSE_v2/data/faint_candidates.csv",
    "table_test": "MCAPSE_v2/data/faint_old_data_test.csv",
    "title": "{n} candidate eclipsing binaries with apsidal motion in the Magellanic Clouds from OGLE photometry, with "
             "tests in earlier MACHO and OGLE-II data",
    # printed in the version-1 note, not derivable from the tables alone
    "note": {"mn": "959", "mr": "952", "on": "281", "or_": "280", "rf": "189", "rn": "206", "kall": "931"},
    "object": "{n} known OGLE eclipsing binaries in the Large ({lmc}) and Small ({smc}) Magellanic Cloud, candidates for "
              "apsidal motion; a candidate list, the stars are not entries",
    "summary": "candidate list: {n} known eclipsing binaries ({n1} in version 1, {n2} fainter ones added in version 2) whose "
               "primary and secondary eclipses drift against each other in OGLE-III and OGLE-IV photometry (2001-2024), as "
               "expected for apsidal motion; {a} are supported by data outside the fit (grade A), {b} pass the OGLE tests "
               "only (grade B); rotation periods determined for {per}; not found as apsidal-motion systems in the lists "
               "compared, but {k1} + {k2} had been listed earlier, with a changing eclipse separation, in the public "
               "repository chosen-141/kepleris, and {s1} + {s2} others are in its screening tables",
    "what": "candidate list: eclipsing binaries in the Magellanic Clouds with apsidal motion, from OGLE photometry, tested "
            "in earlier MACHO and OGLE-II data and in Gaia DR4; {k} had been listed earlier in a public repository, and "
            "{s} others are in its screening tables",
    "sample": "{n} known OGLE eclipsing binaries, {lmc} in the LMC and {smc} in the SMC, with orbital periods of 0.9-20 d: "
              "{n1} with I ≤ 19 (version 1) and {n2} with 19 < I ≤ 20 (added in version 2). The search uses OGLE-III and "
              "OGLE-IV photometry, not Gaia; Gaia DR4 is one of three outside tests",
    "result": "the eclipses drift against each other as expected when an eccentric orbit slowly turns. Rotation periods are "
              "determined for {per} systems (median {med} yr), indicative for {ind}; for {dri} only the drift rate is "
              "measured. At I ≤ 19 the same search recovers {rf} of {rn} published systems",
    "test": "grade A ({a}; {a1} of version 1, {a2} of version 2): data outside the fit agree with the predicted eclipse "
            "separation and disagree with a fixed one (MACHO {ma}, OGLE-II {og}, Gaia DR4 {g4}; some by more than one). "
            "Grade B ({b}; {b1} and {b2}): OGLE tests only. Version 1: of {mn} detections outside the published lists with a "
            "testable prediction, before any grading, MACHO lies on the predicted side for {mr}; OGLE-II for {or_} of {on}. "
            "Version 2: all {t2} detections that could be tested with MACHO or OGLE-II, before any grading, lie on the "
            "predicted side; {tl} of them are in the list, and {tn} of its {n2} stars could not be tested. A slowly wandering "
            "separation would also lie on the predicted side in most cases; the size of the change, which agrees with the "
            "prediction (median ratio 0.97 and 1.00), limits such stars to about 7 % (version 1) and 10 % (version 2) of the "
            "tested ones that pass the OGLE checks",
    "earlier": "all stars are known OGLE eclipsing binaries. {k1} stars of version 1 and {k2} of version 2 had been listed "
               "earlier, with a changing eclipse separation, in the public repository https://github.com/chosen-141/kepleris "
               "(30 December 2026, not refereed; {kall} Magellanic binaries), with trial apsidal periods for {kp1} and {kp2} "
               "of these. Another {s1} and {s2} are in its screening tables but not in that list, {f1} and {f2} of them with "
               "a fitted change of the separation; one, OGLE-LMC-ECL-01916, is also named there as a binary with changing "
               "eclipse spacing. {kn} stars are in none of its tables. "
               "None was found as an apsidal-motion system in the lists compared, which the notes name; the list of 79 LMC "
               "systems of Hong et al. (2014) and the Gaia DR4 solutions of Prša et al. (2026) could not be checked",
    "caveat": "candidates, not confirmed discoveries; the pre-set stop rule of the version 1 search plan fails as first "
              "written, and the list rests on the tests in earlier data instead (Section 4 of the version 1 note); in {fast} "
              "stars, all of version 1, the drift is at least ten times faster than a rough estimate for tides and relativity "
              "(column `fast_drift`): a third star is possible there and was not tested; {mult} have more than one Gaia source "
              "within 1.5 arcsec, {com} also show a shift common to both eclipses, and for OGLE-SMC-ECL-05540 a weak MACHO "
              "measurement may contradict the prediction; three more faint stars are set apart and not counted ({apart}); the "
              "list is incomplete for slow rotation and is not suited to occurrence rates",
    "line2": "{n2} candidates with 19 < I ≤ 20 added (LMC {lmc2}, SMC {smc2}) from the same search of {ns} further binaries. "
             "No star, grade or number of version 1 changes. Version 2 also gives two things that version 1 left out: the "
             "{s1} stars in the screening tables of the kepleris repository (the sentence was added to the description of "
             "version 1 too) and the {fast} fast drifts",
    "table_searched": "MCAPSE_v2/data/faint_searched.csv",
    "apart": ["OGLE-LMC-ECL-17098", "OGLE-LMC-ECL-03431", "OGLE-LMC-ECL-17500"],
    "pdf_phrases_v2": [
        "adds {n2} candidates",
        "so that the catalogue now holds {n}.",
        "{a2} of grade A and {b2} of grade B.",
        "For {k2} of them",
        "all {t2} lie on the predicted side.",
        "the {n2} candidates {tl} could be tested",
        "fitted change of the separation, but not in its final list",
        "For version 1 the numbers are {k1} and {kp1}.",
        "OGLE-LMC-ECL-01916",
    ],
    "desc_phrases": [
        "(LMC {lmc}, SMC {smc}): the {n1} of version 1 and {n2} fainter ones.",
        "They were not found as apsidal-motion systems in the lists compared. They are candidates.",
        "(LMC {lmc2}, SMC {smc2}), from the same search of {ns} further binaries",
        "for {k2} of the {n2}, a change of the eclipse separation was already public (30 December 2026) in a repository that "
        "is not refereed",
        "it also gives trial apsidal periods for {kp2} of these. A further {s2} are in its screening tables but not in its "
        "list of changing systems.",
        "grade A ({a2}) is supported by MACHO, OGLE-II or Gaia DR4 data outside the fit; grade B ({b2}) passes the OGLE "
        "tests only.",
        "before any grading, {t2} detections could be tested with earlier MACHO or OGLE-II data, and all lie on the side "
        "predicted beforehand",
        "{tl} of them are in the list, 70 of these in grade B. Correction (1 January 2027):",
        "a separation that wanders slowly would also lie on the predicted side in 75-95 % of cases. The size of the change "
        "is a stronger test: its median equals the predicted one, and it gives no sign of wandering stars, at most about "
        "10 % among the tested stars that pass the OGLE checks (95 % confidence).",
        "{tn} candidates could not be tested.",
        "{n1} candidates with I <= 19 (grade A {a1}, grade B {b1}); {mr} of {mn} testable detections on the predicted side "
        "in MACHO and {or_} of {on} in OGLE-II (at most about 7 % wandering stars from the size of the change); {rf} of "
        "{rn} published systems recovered;",
        "For {k1} of them a changing separation had been listed earlier in the same repository, with trial periods for "
        "{kp1}. Of the other {o1}, {s1} are in the screening tables of that repository, {f1} of them with a fitted change of "
        "the separation; one, OGLE-LMC-ECL-01916, is named there as a binary with changing eclipse spacing.",
        "{mult2} of the new candidates have more than one Gaia source within 1.5 arcsec",
        "In {fast} candidates of version 1 the drift is at least ten times faster than a rough estimate for tides and "
        "relativity; a third star is possible there and was not tested",
        "The list is incomplete for slow rotation and is not suited to occurrence rates.",
    ],
    "pdf_phrases": [
        "I list {n} known eclipsing binaries in the Large and Small Magellanic Clouds (LMC {lmc}, SMC {smc})",
        "for {k} of them a changing separation had been listed earlier in an unrefereed public repository.",
        "For {a} of them (grade A) data outside the fit",
        "{b} (grade B) pass the OGLE tests only.",
        "Of all {mn} detections outside these lists with a testable prediction, before any grading, MACHO lies on the "
        "predicted side of the mean for {mr};",
        "does so for {or_} of {on}.",
        "periods are determined for {per} systems (median {med} yr",
        "for {ind} they are indicative, and for the other {dri} only the drift rate is measured.",
        "The same search recovers {rf} of {rn} published systems",
        "Of grade A, {ma} are confirmed by MACHO, {og} by OGLE-II and {g4} by Gaia DR4 (some by more than one;",
        "lists changing eclipse separations for {kall} Magellanic binaries, {k} of them among these candidates, and trial "
        "apsidal periods for {kp} of these,",
        "(ii) {mult} of the {n} have more than one Gaia source within",
        "(iii) {com} show a shift common to both eclipses.",
        "Under the rule as first written the search fails.",
        "is not suited to occurrence rates",
        "For OGLE-SMC-ECL-05540 (grade B) the MACHO measurement gives no usable separation",
    ],
}
# ---------------------------------------------------------------- changing eclipse depths in the Magellanic Clouds
# {key} values are counted from data/candidates.csv in the record's zip; the other numbers are fixed text from the
# published description. desc_phrases are checked in the zip's README.md (which carries the same text) and, online, in the
# published description.
MCTILT_KIND = "candidate list: changing orbital inclination of eclipsing binaries in the Magellanic Clouds"
MCTILT = {
    "key": "mctilt", "block": "mctilt-sections", "zip": "MC_TILT_zenodo_v1.zip", "table": "data/candidates.csv",
    "readme": "README.md", "sums": "SHA256SUMS.txt",
    "title": "{n} candidate eclipsing binaries with changing orbital inclination in the Magellanic Clouds from "
             "eclipse-depth trends in OGLE photometry",
    "object": "{n} eclipsing binaries in the Large ({lmc}) and Small ({smc}) Magellanic Cloud, candidates for a changing "
              "orbital inclination; a candidate list, the stars are not entries",
    "summary": "candidate list: {n} eclipsing binaries whose two eclipses grow or fade by about the same factor in OGLE "
               "photometry (2001-2024) while the light outside eclipse stays constant; a changing orbital inclination is "
               "the simplest explanation; {e} of them had an earlier public indication of a changing eclipse depth; no "
               "statement about a third star in any single system",
    "what": "candidate list: eclipsing binaries in the Magellanic Clouds whose eclipses change depth in OGLE photometry, "
            "candidates for a changing orbital inclination; {e} had an earlier public indication",
    "sample": "{n} eclipsing binaries, {lmc} in the LMC and {smc} in the SMC, with I = 13.3-19.0 and periods of 0.5-25 d, "
              "selected to be blue (V - I < 0.5, or no V magnitude). {iv} were found in OGLE-IV alone (2010-2024) and {both} "
              "by fitting OGLE-III and OGLE-IV together (2001-2024). The search uses OGLE photometry, not Gaia",
    "result": "both eclipses of each binary grow or fade by about the same factor while the light outside eclipse stays "
              "constant; the median change is {med} % of the largest eclipse depth. In {rev} the change reverses within "
              "2001-2024, which is expected for some tilting orbits, but spots or cycles can cause it too. A changing "
              "orbital inclination is the simplest explanation, and a third star is its usual cause; the record reports the "
              "depth changes only and makes no statement about a third star in any single system",
    "test": "for {t} of the {iv}, OGLE-III offers an independent test: in {tc} the earlier depth is closer to the extrapolated "
            "trend than to a depth varying about its mean (69 ± 4 expected if every trend continues, 27 if none does). In the "
            "V band, {vs} of {v} measurable pairs change in the same direction as in I. OGLE-II and MACHO data (1992-2000) "
            "are inconclusive",
    "earlier": "{e} of the {n} have an earlier public indication of a changing eclipse depth (column "
               "`earlier_public_indication`): {ek} stand in a preliminary ranking of 50 Magellanic Cloud binaries by changing "
               "eclipse amplitude in the public repository https://github.com/chosen-141/kepleris (30 December 2026), and "
               "{es} have pages on their changing eclipses in https://github.com/dexes-org/skydex (13-31 December 2026); one "
               "is in both. For the other {en} no earlier public indication was found. None of the {n} is among the 134 "
               "published systems with changing eclipse depth that were compared (Graczyk et al. 2011; Jurysek et al. 2018; "
               "remarks in Glowacki et al. 2024). One has a published third body (OGLE-SMC-ECL-02315, Zasche et al. 2017), and "
               "OGLE-LMC-ECL-03906, 12857 and 35820 are known double eclipsing systems. The search of full texts in NASA ADS "
               "misses most OGLE names, so its silence proves little",
    "caveat": "candidates, not confirmed discoveries; up to about 30 % of the pairs found in OGLE-IV alone could be irregular "
              "variations, and up to about 35 % cycles of 10-40 years; growing pairs follow the extrapolation less often than "
              "expected ({gc} of {g}; 34 ± 2 expected); {m} pairs carry a mark for data quality, a known property, or "
              "disagreement with older data, and the other {cl} form the cleaner sample; no light-curve models were fitted, and "
              "no inclinations, masses or occurrence rates are given",
    "desc_phrases": [
        "{n} eclipsing binaries in the Magellanic Clouds ({lmc} LMC, {smc} SMC) whose eclipses change depth, as candidates for "
        "a changing orbital inclination.",
        "both eclipses of each binary grow or fade by about the same factor while the light outside eclipse stays constant; in "
        "{rev} the change reverses within 2001-2024",
        "A reversal is expected for some tilting orbits, when the inclination passes its extreme value, but spots or cycles "
        "can cause one too. The median change is {med} % of the largest eclipse depth. The binaries have I = 13.3-19.0, "
        "periods of 0.5-25 d, and were selected to be blue (V - I < 0.5, or no V magnitude).",
        "A changing orbital inclination is the simplest explanation, and a third star is its usual cause. This note reports "
        "the depth changes only. It makes no statement about a third star in any single system; one has a published third "
        "body (OGLE-SMC-ECL-02315).",
        "{iv} were found in OGLE-IV alone (2010-2024) and {both} by fitting OGLE-III and OGLE-IV together (2001-2024). For {t} "
        "of the {iv}, OGLE-III offers an independent test: in {tc} the earlier depth is closer to the extrapolated trend than "
        "to a depth varying about its mean (69 +- 4 expected if every trend continues, 27 if none does). In the V band, {vs} "
        "of {v} measurable pairs change in the same direction as in I.",
        "Up to about 30 % of the pairs found in OGLE-IV alone could be irregular variations, and up to about 35 % cycles of "
        "10-40 years. Growing pairs follow the extrapolation less often than expected ({gc} of {g}; 34 +- 2 expected). "
        "OGLE-II and MACHO data (1992-2000) are inconclusive. {m} pairs carry a mark for data quality, a known property, or "
        "disagreement with older data",
        "The other {cl} form the cleaner sample. No light-curve models were fitted, and no inclinations, masses or occurrence "
        "rates are given.",
        "None of the {n} is among the 134 published systems with changing eclipse depth",
        "Thirty-one of the {n} have an earlier public indication of a changing eclipse depth. Twenty-six stand in a "
        "preliminary ranking of 50 Magellanic Cloud binaries by changing eclipse amplitude in the kepleris repository",
        "Six have pages on their changing eclipses in the skydex repository",
        "the last is in both.",
        "For the other {en} we found no earlier public indication of a changing eclipse depth.",
        "and OGLE-LMC-ECL-03906, 12857 and 35820 are known double eclipsing systems.",
        "that search misses most names (7 of 72 in a test on Jurysek et al. 2018), so its silence proves little.",
    ],
}

# ---------------------------------------------------------------- false alarms in the DR4 radial velocities
# {key} values are computed from the tables in the record's zip, rounded as the published description prints them; the
# other numbers are fixed text from the description (desc_phrases, checked online). The record's second file, the star
# file (rv_constancy_valid_transits_dr4.parquet, 285 MB), is neither pinned nor read here.
RVNOISE_KIND = "population result: false alarms in the Gaia DR4 radial velocities"
RVNOISE = {
    "key": "rvnoise", "block": "rvnoise-sections", "zip": "rv_noise_note_v1.zip",
    "states": "rv_noise_note/data/flag_states.csv", "share": "rv_noise_note/data/flag_real_share.csv",
    "counts": "rv_noise_note/data/star_file_counts.csv", "noise": "rv_noise_note/data/noise_by_half_magnitude.csv",
    "sums": "rv_noise_note/SHA256SUMS.txt",
    "title": "False alarms in Gaia DR4 radial velocities: noise of ordinary stars by brightness and number of visits, and "
             "the velocity-constancy test repeated with valid transits only",
    "object": "1.34 million ordinary stars (false-alarm rates) and {nfile} million stars with G_RVS 12-13.5 "
              "(velocity-constancy test repeated); a population result, the stars are not entries",
    "summary": "population result: how often ordinary stars show a \"5 sigma\" velocity signal in Gaia DR4, by brightness and "
               "number of visits, and DR4's velocity-constancy test repeated with valid transits only; of the flagged stars "
               "without a DR4 orbit that APOGEE or GALAH observed on two or more nights, at most about 15 % (G_RVS 12-13) and "
               "10 % (13-13.5) show a real change of the size DR4 suggests; no new variable or binary star is claimed",
    "what": "population result: false-alarm rates of the Gaia DR4 radial velocities by brightness and number of visits, and "
            "the velocity-constancy test repeated with valid transits only; no new variable or binary star is claimed",
    "sample": "1.34 million stars without a known orbit or catalogued variability, with 10 or more valid transits each, tested "
              "at random periods: each trial uses one period and one zero time fixed beforehand, with 2 km/s added in "
              "quadrature to every quoted error. For the share of flagged stars that really vary: {s12} stars at G_RVS 12-13 "
              "and {s13} at 13-13.5 that DR4's constancy test flags (`rv_chisq_pvalue` below 0.0001 with 10 or more transits), "
              "that have no DR4 orbit, and that APOGEE or GALAH observed on two or more nights",
    "result": "a sinusoid of 5 or more times its error appears at a random period of 1-10 days in about 1 of {f9} trials at "
              "G_RVS 9-9.5 with 30 or more visits, 1 of {f12} at 12-12.5 and 1 of {f13} at 13-13.5; correct errors would give "
              "fewer than 1 in a million. To be misled in only 3 of 10,000 trials, the amplitude must reach roughly {a10} km/s at "
              "10-10.5, {a12} km/s at 12-12.5 and {a13} km/s at 13-13.5 (30 or more visits); with 10-19 visits it is {b12} km/s "
              "at 12-12.5, and fainter than 13.5 it is above 170 km/s. A search over many periods needs much higher limits",
    "real": "of the flagged stars observed from the ground, at most about 15 % (12-13) and 10 % (13-13.5) show a real change of "
            "the size DR4 suggests. Counting every ground change above 5 sigma as real gives {r12} % and {r13} % for the "
            "assumed mix of orbits; 15 % allows for other mixes. If every real orbit were longer than 1,000 days, the limit at "
            "12-13 would be 22 %",
    "test": "DR4's test uses the transits that were valid after the main processing (Sartoretti et al. 2026); many of them were "
            "marked invalid later, mostly by the cut on the outlier probability (Blomme et al. 2026). Without these, {k12} % of "
            "the flags survive at 12-13 and {k13} % at 13-13.5 (second table); brighter than 12 almost nothing changes",
    "new": "the record says: \"We know of no published value for the share of flagged stars that really vary, or for the share "
           "of DR4 flags that rest on transits marked invalid\"",
    "not_new": "Katz et al. (2023) give false-alarm rates of the DR3 recipe for stars brighter than 12; Gaia's own recipe for "
               "variable stars also uses `rv_renormalised_gof`, which is empty at these magnitudes, and its papers warn that "
               "small p values of faint stars do not prove variability; the velocities and the constancy test are results of "
               "the Gaia Data Processing and Analysis Consortium (DPAC)",
    "caveat": "a surviving flag does not show that a star varies (only about 1 in 10 is real at 12-13 and 1 in 20 at 13-13.5), "
              "and a lost flag does not show that a star is constant (at 12-13 the stars with too few valid transits are the "
              "richest in real changes, 25-33 %); the false-alarm rates include undetected binaries and are not a binary "
              "fraction; the star file is not complete and is not suited to binary fractions or complete samples; the ground "
              "test covers mostly cool stars, and its shares assume a mix of orbits; the shares for the three groups of flags "
              "are exploratory; for stars that large ground surveys observed on several nights the noise limits can be up to "
              "about a third higher",
    "legend": "First table: from `data/noise_by_half_magnitude.csv` in the record's zip, 30 or more visits, random periods of "
              "1-10 days, rounded as the description prints them (–: not in the description, see the table); the "
              "amplitudes are rough. Second table: shares of all stars "
              "that DR4's test flags, from `data/flag_states.csv`. The repeated test for {nfile} million stars with G_RVS "
              "12-13.5 and no row in a DR4 non-single-star table is in the record's `rv_constancy_valid_transits_dr4.parquet`; "
              "the record's three figures are not reproduced here. The stars are not entries of this list.",
    "desc_phrases": [
        "the test repeated with valid transits only for {nfile} million stars.",
        "1.34 million stars without a known orbit or catalogued variability, 10 or more valid transits each, tested at random "
        "periods. Each trial uses one period and one zero time fixed beforehand, with 2 km/s added in quadrature to every "
        "quoted error. A search over many periods needs much higher limits.",
        "A sinusoid of 5 or more times its error appears at a random period of 1-10 days in about 1 of {f9} trials at G_RVS "
        "9-9.5 with 30 or more visits, 1 of {f12} at 12-12.5 and 1 of {f13} at 13-13.5. Correct errors would give fewer than 1 "
        "in a million.",
        "the amplitude must reach roughly {a10} km/s at 10-10.5, {a12} km/s at 12-12.5 and {a13} km/s at 13-13.5 (30 or more "
        "visits). With 10-19 visits it is {b12} km/s at 12-12.5. Fainter than 13.5 it is above 170 km/s.",
        "These rates include undetected binaries. They are false-alarm rates for a search, not a binary fraction.",
        "({s12} at G_RVS 12-13 and {s13} at 13-13.5), at most about 15 % and 10 % show a real change of the size DR4 suggests. "
        "Counting every ground change above 5 sigma as real gives {r12} % and {r13} % for the assumed mix of orbits (figure "
        "2); 15 % allows for other mixes. If every real orbit were longer than 1,000 days, the limit at 12-13 would be 22 %.",
        "DR4's test uses the transits that were valid after the main processing, as Sartoretti et al. (2026, Sect. 6.1.4) "
        "state. Many of them were marked invalid later (rv_validity_flag false), mostly by the cut on the outlier probability "
        "(Blomme et al. 2026).",
        "At 12-13, {k12} % of the flags survive, {i12} % are no longer significant and {w12} % have fewer than 10 valid "
        "transits left.",
        "At 13-13.5, {k13} % survive, {i13} % are no longer significant and {w13} % have too few valid transits. Brighter than "
        "12 almost nothing changes.",
        "A surviving flag does not show that a star varies: only about 1 in 10 is real at 12-13 and 1 in 20 at 13-13.5.",
        "A lost flag does not show that a star is constant. At 12-13 the stars with too few valid transits are the richest in "
        "real changes (25-33 %).",
        "The file is not suited to binary fractions or complete samples.",
        "The ground test covers mostly cool stars, and its shares assume a mix of orbits. The shares for the three groups of "
        "flags are exploratory. The noise tables leave out stars that large ground surveys observed on several nights; for "
        "such stars the limits can be up to about a third higher.",
        "Katz et al. (2023) give false-alarm rates of the DR3 recipe for stars brighter than 12.",
        "which is empty at these magnitudes, and its papers warn that small p values of faint stars do not prove variability. "
        "We know of no published value for the share of flagged stars that really vary, or for the share of DR4 flags that rest "
        "on transits marked invalid.",
    ],
}

# ---------------------------------------------------------------- further tests outside the Gaia observing window
# The text follows the published description (desc_phrases, checked online); {n}, the number of scored orbits, is counted
# from the score table in the record's zip. No result of the paper the record belongs to is quoted.
POOS_KIND = "population tests: Gaia DR4 binary solutions outside the Gaia observing window"
POOS = {
    "key": "poos", "block": "poos-sections", "zip": "P_OOS_data_and_code.zip",
    "scores": "P_OOS_data_and_code/score/sb1_prob_catalogue_v2.csv.gz", "sums": "P_OOS_data_and_code/SHA256SUMS.txt",
    "title": "Testing the predictions of Gaia DR4 binary solutions outside the Gaia observing window: plans, results, "
             "per-star tables and code",
    "object": "population tests of Gaia DR4 binary solutions; a score for {n} single-lined orbits below 10 days; the stars "
              "are not entries",
    "summary": "population tests: plans, results, per-star tables and code of further tests of Gaia DR4 binary solutions "
               "outside the Gaia observing window, including tests that failed or were stopped, and a score for each of the "
               "{n} SB1 orbits with periods below 10 days (a ranking, not an exact probability); continues records 25178891, "
               "25192410 and 25210453",
    "what": "population tests: further tests of Gaia DR4 binary solutions outside the Gaia observing window, with plans, "
            "results and code; failed and stopped tests are included; continues entries 25, 26 and 27",
    "tests": "velocity changes between nights (APOGEE, BOSS); orbits below 10 days (APOGEE, BOSS, GALAH); a score for each "
             "single-lined orbit below 10 days (tested with LAMOST); later velocities against the Gaia mean velocity (APOGEE, "
             "BOSS, GALAH); positions from Euclid, 2MASS, NEOWISE and Hubble; a comparison of ways to predict positions; the "
             "eclipse check at 6-8 years; two eclipse tests that were stopped (ZTF, MACHO); and the assumed populations of "
             "binaries",
    "contents": "for each test, the analysis plan as committed before the comparison data were examined, with the date of the "
                "commit, the result files and the code; for the orbit tests, one row per star with the predicted change, the "
                "observed change and its error",
    "score": "one row for each of the {n} SB1 orbits of DR4 with periods below 10 days. The score ranks orbits well; it is not "
             "an exact probability: of the orbits scored 0.90-0.97, 85 % were right (95 % interval 79-90 %)",
    "caveat": "tests that failed or were stopped are included; in the NEOWISE test a programming error left the planned ratio "
              "undefined, and the files show this; the score is not an exact probability; in the plans and the code a few "
              "passages on other work and the names of a few stars are cut and marked; the record holds the files behind a "
              "paper, whose results are not quoted here",
    "desc_phrases": [
        "that are not in three earlier records (10.5281/zenodo.25178891, Roman positions; 10.5281/zenodo.25192410, velocity "
        "trends; 10.5281/zenodo.25210453, TESS eclipse times).",
        "the analysis plan as committed before the comparison data were examined, with the date of the commit; the result "
        "files; the code; and, for the orbit tests, one row per star with the predicted change, the observed change and its "
        "error.",
        "velocity changes between nights (APOGEE, BOSS), orbits below 10 days (APOGEE, BOSS, GALAH), a score for each "
        "single-lined orbit below 10 days (tested with LAMOST), later velocities against the Gaia mean velocity (APOGEE, BOSS, "
        "GALAH), positions from Euclid, 2MASS, NEOWISE and Hubble, a comparison of ways to predict positions, the eclipse "
        "check at 6-8 years, two eclipse tests that were stopped (ZTF, MACHO), and the assumed populations of binaries. Tests "
        "that failed or were stopped are included. In the NEOWISE test a programming error left the planned ratio undefined; "
        "the files show this. The catalogue of scores has one row for each of the {n} SB1 orbits of DR4 with periods below 10 "
        "days. The score ranks orbits well; it is not an exact probability (of the orbits scored 0.90-0.97, 85 per cent were "
        "right, 95 per cent interval 79-90).",
        "a few passages on other work and the names of a few stars are cut and marked.",
    ],
}
# RVEPH_candidates.csv columns kept per TOI in values.json
RVEPH_COLS = ["tier", "class", "toi", "toi_full", "tic_id", "gaia_dr4_source_id", "gaia_dr3_source_id",
              "tfopwg_disposition", "P_d", "T0_BJD", "best_period", "G_mag", "n_epochs", "noise_cell", "K_kms",
              "K_err_kms", "S_best", "FAP_L", "dphi_free_cycles", "periodogram_rank", "M1_msun", "M1_source",
              "m2sini_MJ", "m2sini_16_MJ", "m2sini_84_MJ", "mass_statement_MJ", "lower_limit_reason", "R_depth_RJ",
              "tess_contratio", "ruwe_dr3", "ipd_frac_multi_peak", "wds_sep_arcsec", "gaia_transit_P_d",
              "S_best_at_gaia_transit_P", "FAP_at_gaia_transit_P", "noise_audit", "prior_context", "statement"]


# ---------------------------------------------------------------- helpers
def die(msg):
    sys.exit("gen_tables: " + msg)


def parse_macros(tex):
    out = {}
    for line in tex.splitlines():
        m = re.match(r"\\newcommand\{\\(\w+)\}\{(.*)\}\s*$", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def flat(text):
    return " ".join(text.split())


class Package:
    def __init__(self, key, path):
        self.key = key
        self.path = path
        self.zip_name = RECORDS[key]["zip"]
        self.doi = "10.5281/zenodo." + RECORDS[key]["record"]
        self.z = zipfile.ZipFile(path)
        self.root = self.z.namelist()[0].split("/")[0] + "/"
        self.macros = parse_macros(self.text("note/numbers.tex"))
        self.readme = self.text("README.md")
        self.readme_flat = flat(self.readme)
        self.checksums = {}
        for line in self.text("CHECKSUMS.sha256").splitlines():
            if line.strip():
                digest, name = line.split(None, 1)
                self.checksums[name.strip().lstrip("*")] = digest.lower()
        self.used = {}
        self.description = None  # the record's published description (Zenodo API), when run online

    def read(self, rel):
        return self.z.read(self.root + rel)

    def text(self, rel):
        return self.read(rel).decode("utf-8")

    def src(self, rel):
        return "doi:%s %s/%s" % (self.doi, self.zip_name, rel)

    def m(self, name):
        if name not in self.macros:
            die("%s: macro %s not in note/numbers.tex" % (self.key, name))
        v = self.macros[name]
        if "\\" in v or "{" in v:
            die("%s: macro %s has TeX markup: %r" % (self.key, name, v))
        self.used[name] = v
        return v

    def fill(self, template):
        return re.sub(r"\{(\w+)\}", lambda mm: self.m(mm.group(1)), template)

    def require(self, template):
        phrase = flat(self.fill(template))
        if phrase not in self.readme_flat:
            die("%s: phrase not in the package README: %r" % (self.key, phrase))


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def get_packages(pkgdir, offline):
    pkgdir.mkdir(parents=True, exist_ok=True)
    pkgs, meta = {}, {}
    for key, rec in RECORDS.items():
        path = pkgdir / rec["zip"]
        api = None
        if not offline:
            req = urllib.request.Request(ZENODO_API.format(rec=rec["record"]), headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                api = json.load(r)
            files = {f["key"]: f for f in api["files"]}
            if rec["zip"] not in files:
                die("%s not in Zenodo record %s" % (rec["zip"], rec["record"]))
            if not path.exists():
                url = files[rec["zip"]]["links"]["self"]
                print("downloading", url)
                req = urllib.request.Request(url, headers=UA)
                with urllib.request.urlopen(req, timeout=600) as r:
                    path.write_bytes(r.read())
            want = files[rec["zip"]]["checksum"].split(":", 1)[1]
            if md5(path) != want:
                die("%s: md5 does not match the Zenodo record" % rec["zip"])
            if api["metadata"]["publication_date"] != PUBLISHED_UTC[key]:
                die("%s: Zenodo publication date changed" % key)
        elif not path.exists():
            die("%s missing and --offline given" % path)
        pkgs[key] = Package(key, path)
        if api:
            pkgs[key].description = desc_text(api)
        meta[key] = {"doi": pkgs[key].doi, "zip": rec["zip"], "zip_md5": md5(path),
                     "checked_against_zenodo": not offline,
                     "title": api["metadata"]["title"] if api else None}
    return pkgs, meta


def other_names(pkg, source_id):
    m = re.search(r"Other names: (.*?)(?:\n\s*\n|\n-)", pkg.readme, re.S)
    if not m:
        die("%s: no 'Other names' line in the README" % pkg.key)
    text = re.sub(r"\([^)]*\)", "", flat(m.group(1))).strip().rstrip(".")
    names = [n.strip() for n in re.split(r",| and ", text) if n.strip()]
    if "Gaia DR2, DR3 and DR4 give it the same source_id" in pkg.readme_flat:
        names = ["Gaia DR3 " + source_id, "Gaia DR2 " + source_id] + names
    return names


def coord_rows(pkg):
    rows = list(csv.DictReader(io.StringIO(pkg.text("data/coordinates.csv"))))
    out = {}
    for r in rows:
        ep = (r.get("epoch_jyear") or r.get("epoch") or "").lstrip("J")
        sexa = r.get("ra_dec_sexagesimal") or "%s %s" % (r["ra_hms"], r["dec_dms"])
        out[float(ep)] = {"ra": r["ra_deg"], "dec": r["dec_deg"], "sexa": sexa}
    if 2017.5 not in out or 2000.0 not in out:
        die("%s: coordinates.csv lacks the J2017.5 or J2000.0 row" % pkg.key)
    return out


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def sexagesimal(ra, dec, ra_dp=3, dec_dp=2):
    """RA, Dec in degrees -> 'hh:mm:ss.sss +dd:mm:ss.ss' (ra_dp, dec_dp decimals of the seconds)."""
    s = round(ra / 15.0 * 3600.0, ra_dp)
    h, rem = divmod(s, 3600.0)
    mi, se = divmod(rem, 60.0)
    sign = "-" if dec < 0 else "+"
    d = round(abs(dec) * 3600.0, dec_dp)
    dd, drem = divmod(d, 3600.0)
    dm, ds = divmod(drem, 60.0)
    return "%02d:%02d:%0*.*f %s%02d:%02d:%0*.*f" % (h, mi, ra_dp + 3, ra_dp, se, sign, dd, dm, dec_dp + 3, dec_dp, ds)


def rnd(s, dp):
    """The decimal string s rounded half up to dp decimals (no binary-float rounding)."""
    return str(Decimal(s).quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP))


def rnd_err(v, e):
    """Value and error, the error to 2 significant digits if it starts with 1, else 1; the value to match."""
    d = Decimal(e)
    exp = d.adjusted()
    dp = max(0, (2 if d.scaleb(-exp) < 2 else 1) - 1 - exp)
    return rnd(v, dp), rnd(e, dp), dp


def eb_names(pkg, tic, source_id):
    """The names in the package README's opening line: 'TIC n (name; name; ...) is ...'."""
    m = re.search(r"TIC %s \(([^)]*)\) is an" % tic, pkg.readme_flat)
    if not m:
        die("%s: no 'TIC %s (...)' names in the README summary" % (pkg.key, tic))
    names = ["TIC " + tic]
    for n in (x.strip() for x in m.group(1).split(";")):
        g = re.fullmatch(r"Gaia DR3 / DR4 (\d+)", n)
        if g:
            if g.group(1) != source_id:
                die("%s: README Gaia id %s is not %s" % (pkg.key, g.group(1), source_id))
            n = "Gaia DR3 " + source_id
        names.append(n)
    return names


def figure_out(pkg, name, write_figures):
    fig_rel = "figure/" + name
    fig = pkg.read(fig_rel)
    if sha256(fig) != pkg.checksums.get(fig_rel):
        die("%s: %s does not match the package CHECKSUMS.sha256" % (pkg.key, fig_rel))
    if len(fig) > 400 * 1024:
        die("%s: figure over 400 KB" % pkg.key)
    out = HERE / "figures" / name
    if write_figures:
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(fig)
    return fig_rel, fig, out


# ---------------------------------------------------------------- records of loose files
def capture_regex(template):
    """'text {name} text {name:kind}' -> a regex with one named group per placeholder."""
    out, pos = [], 0
    for mm in re.finditer(r"\{(\w+)(?::(\w+))?\}", template):
        out.append(re.escape(template[pos:mm.start()]))
        out.append("(?P<%s>%s)" % (mm.group(1), CAPTURE[mm.group(2) or "num"]))
        pos = mm.end()
    out.append(re.escape(template[pos:]))
    return "".join(out)


class FileRecord:
    def __init__(self, key, folder):
        self.key = key
        self.folder = folder
        self.doi = "10.5281/zenodo." + FILE_RECORDS[key]["record"]
        self.version = FILE_RECORDS[key].get("version")  # set for a record read in a later version
        self.earlier_dois = ["10.5281/zenodo." + r for r in FILE_RECORDS[key].get("earlier_versions", [])]
        self.flat = {n: flat(self.text(n)) for n in FILE_RECORDS[key]["files"] if n.endswith(".md")}
        self.captured = {}
        self.title = None        # the record's title and description (Zenodo API), when run online
        self.description = None

    def path(self, name):
        return self.folder / name

    def text(self, name):
        return self.path(name).read_text(encoding="utf-8")

    def src(self, name):
        return "doi:%s %s" % (self.doi, name)

    def capture(self, name, template):
        """Capture the values of a phrase of the published file `name`; stop if it is not there."""
        hits = [h.groupdict() for h in re.finditer(capture_regex(template), self.flat[name])]
        if not hits:
            die("%s: phrase not in the published %s: %r" % (self.key, name, template))
        if any(h != hits[0] for h in hits):
            die("%s: phrase %r has differing values in %s" % (self.key, template, name))
        for k, v in hits[0].items():
            if self.captured.setdefault(k, v) != v:
                die("%s: %s is %s in one phrase and %s in another" % (self.key, k, self.captured[k], v))

    def v(self, name):
        if name not in self.captured:
            die("%s: value %s was not captured from the published text" % (self.key, name))
        return self.captured[name]

    def fill(self, template):
        return re.sub(r"\{(\w+)\}", lambda mm: self.v(mm.group(1)), template)

    def require(self, name, template):
        phrase = flat(self.fill(template))
        if phrase not in self.flat[name]:
            die("%s: phrase not in the published %s: %r" % (self.key, name, phrase))


def desc_text(api):
    """A record's published description (Zenodo API, HTML) as plain, whitespace-flattened text."""
    return flat(html.unescape(re.sub(r"<[^>]+>", " ", api["metadata"].get("description") or "")))


def disclosure_text(pkg, d):
    """A disclosure paragraph of a record's published description (checked against it when online), as an earlier
    mentions phrase in the record's own words: 'disclosure added to the record's description on <date>: <text>'."""
    if pkg.description is not None and flat(d) not in pkg.description:
        die("%s: disclosure not in the published description: %r" % (pkg.key, d))
    m = re.fullmatch(r"Disclosure \(added (\d{1,2} [A-Z][a-z]+ \d{4})\): (.+)\.", d)
    if not m:
        die("%s: cannot read the disclosure %r" % (pkg.key, d))
    text = re.sub(r"\. ([A-Z])", lambda mm: "; " + mm.group(1).lower(), m.group(2))
    return "disclosure added to the record's description on %s: %s" % (m.group(1), text)


def get_file_records(pkgdir, offline):
    recs, meta = {}, {}
    for key, rec in FILE_RECORDS.items():
        folder = pkgdir / rec["record"]
        folder.mkdir(parents=True, exist_ok=True)
        api = None
        if not offline:
            req = urllib.request.Request(ZENODO_API.format(rec=rec["record"]), headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                api = json.load(r)
            live = rec.get("live_utc", PUBLISHED_UTC[key])  # a later version went live after the entry's first one
            if api["created"][:10] != live:
                die("%s: Zenodo record went live on %s, not %s" % (key, api["created"], live))
            # the record's version label, read without a leading "v" (25296125 is labelled "v2")
            if "version" in rec and (api["metadata"].get("version") or "").lstrip("vV") != rec["version"]:
                die("%s: Zenodo record %s is version %s, not %s" % (
                    key, rec["record"], api["metadata"].get("version"), rec["version"]))
            files = {f["key"]: f for f in api["files"]}
        for name, want in rec["files"].items():
            path = folder / name
            if api:
                if name not in files:
                    die("%s not in Zenodo record %s" % (name, rec["record"]))
                if files[name]["checksum"] != "md5:" + want:
                    die("%s: md5 of %s on Zenodo is not the pinned one" % (key, name))
                if not path.exists():
                    url = files[name]["links"]["self"]
                    print("downloading", url)
                    req = urllib.request.Request(url, headers=UA)
                    with urllib.request.urlopen(req, timeout=600) as r:
                        path.write_bytes(r.read())
            elif not path.exists():
                die("%s missing and --offline given" % path)
            if md5(path) != want:
                die("%s: %s does not match its pinned md5" % (key, name))
        recs[key] = FileRecord(key, folder)
        if api:
            recs[key].title = api["metadata"]["title"]
            recs[key].description = desc_text(api)
        meta[key] = {"doi": recs[key].doi, "files_md5": dict(rec["files"]), "checked_against_zenodo": not offline,
                     "title": api["metadata"]["title"] if api else None,
                     "live_utc": api["created"] if api else None}
        if "version" in rec:
            meta[key].update({"version": rec["version"], "earlier_versions": recs[key].earlier_dois})
        if offline and "offline_note" in rec:
            meta[key]["offline_note"] = rec["offline_note"]
    return recs, meta


def twomass_offset_arcsec(name, ra, dec):
    """Offset of (ra, dec) from the J2000 position a '2MASS Jhhmmssss+ddmmsss' designation encodes
    (hh mm ss.ss, dd mm ss.s, truncated)."""
    m = re.fullmatch(r"2MASS J(\d\d)(\d\d)(\d\d\d\d)([-+])(\d\d)(\d\d)(\d\d\d)", name)
    if not m:
        die("cannot read the 2MASS designation %r" % name)
    ra2 = 15.0 * (int(m.group(1)) + int(m.group(2)) / 60.0 + int(m.group(3)) / 100.0 / 3600.0)
    dec2 = (-1 if m.group(4) == "-" else 1) * (int(m.group(5)) + int(m.group(6)) / 60.0
                                               + int(m.group(7)) / 10.0 / 3600.0)
    return 3600.0 * math.hypot((ra - ra2) * math.cos(math.radians(dec)), dec - dec2)


def check_ephemeris(rec, name):
    """Every row of the record's ephemeris table must lie at T_mid + (n + phase) P."""
    tmid, p = float(rec.v("tmid")), float(rec.v("P"))
    rows = list(csv.DictReader(io.StringIO(rec.text(name))))
    for r in rows:
        ph = 0.0 if r["event"] == "transit mid" else float(re.match(r"quadrature phase (0\.\d+)", r["event"]).group(1))
        if abs(float(r["bjd_tdb"]) - (tmid + (int(r["epoch_n"]) + ph) * p)) > 2e-4:
            die("%s: %s row %s is off the captured ephemeris" % (rec.key, name, r["epoch_n"]))
    tr = [r for r in rows if r["event"] == "transit mid"]
    if not tr:
        die("%s: no transit rows in %s" % (rec.key, name))
    sig = sorted({float(r["sigma_realistic_min"]) for r in rows})
    return {"n_transits": len(tr), "first": tr[0]["utc_geocentric"][:10], "last": tr[-1]["utc_geocentric"][:10],
            "sigma": "%g" % sig[0] if len(sig) == 1 else "%g-%g" % (sig[0], sig[-1])}


def fit_values(rec, spec):
    """The note's quoted values from V2874Cyg_fit_results.csv, rounded (half up) as the note prints them."""
    rows = {r["parameter"]: r for r in csv.DictReader(io.StringIO(rec.text("V2874Cyg_fit_results.csv")))}
    out = {}
    for name, (param, dp, dpe) in spec["fit"].items():
        if param not in rows or not rows[param]["quoted_value"]:
            die("%s: no quoted value for %r in the fit results" % (rec.key, param))
        out[name] = rnd(rows[param]["quoted_value"], dp)
        if dpe is not None:
            if not rows[param]["quoted_err"]:
                die("%s: no quoted error for %r" % (rec.key, param))
            out[name + "_e"] = rnd(rows[param]["quoted_err"], dpe)
    for param in spec["fit_rows_required"]:
        if rec.fill(param) not in rows:
            die("%s: no row %r in the fit results" % (rec.key, rec.fill(param)))
    return out


def code_position(rec, member="code/fetch_phot.py"):
    """RA, Dec (degrees, as strings) of the query centre in the record's code zip."""
    with zipfile.ZipFile(rec.path("V2874Cyg_code.zip")) as z:
        text = z.read(member).decode("utf-8")
    m = re.search(r"^RA, DEC = (\d+\.\d+), ([-+]?\d+\.\d+)$", text, re.M)
    if not m:
        die("%s: no 'RA, DEC = ...' line in %s" % (rec.key, member))
    return m.group(1), m.group(2), "doi:%s V2874Cyg_code.zip/%s" % (rec.doi, member)


def pdf_phrases(rec, pdf, phrases, values, render):
    """Each phrase (with {name} values filled) must be in the note's text layer (pdftotext). Only with
    --render-pdf-figures, as poppler is then needed anyway; returns whether the check ran."""
    if not render:
        return False
    exe = shutil.which("pdftotext")
    if not exe:
        die("--render-pdf-figures needs poppler's pdftotext on PATH")
    text = flat(subprocess.run([exe, "-enc", "UTF-8", str(rec.path(pdf)), "-"], check=True,
                               capture_output=True).stdout.decode("utf-8")).replace("\u2212", "-")  # TeX minus
    for p in phrases:
        phrase = flat(re.sub(r"\{(\w+)\}", lambda mm: values[mm.group(1)], p))
        if phrase not in text:
            die("%s: phrase not in the note PDF: %r" % (rec.key, phrase))
    return True


def pdf_figure(rec, spec, render):
    """A figure of the record's PDF, rendered by pdftoppm; the PNG is pinned by its sha256."""
    out = HERE / "figures" / spec["name"]
    if render:
        exe = shutil.which("pdftoppm")
        if not exe:
            die("--render-pdf-figures needs poppler's pdftoppm on PATH")
        x, y, w, h = spec["crop_px"]
        out.parent.mkdir(exist_ok=True)
        subprocess.run([exe, "-f", str(spec["page"]), "-l", str(spec["page"]), "-r", str(spec["dpi"]),
                        "-x", str(x), "-y", str(y), "-W", str(w), "-H", str(h), "-png", "-singlefile",
                        str(rec.path(spec["pdf"])), str(out.with_suffix(""))], check=True)
    if not out.exists():
        die("%s missing: run with --render-pdf-figures" % out)
    fig = out.read_bytes()
    if sha256(fig) != spec["sha256"]:
        die("%s: sha256 %s is not the pinned render" % (out.name, sha256(fig)))
    if len(fig) > 400 * 1024:
        die("%s: figure over 400 KB" % rec.key)
    src = "%s, page %d (%s), rendered with pdftoppm -r %d, crop x %d y %d W %d H %d px" % (
        rec.src(spec["pdf"]), spec["page"], spec["label"], spec["dpi"], *spec["crop_px"])
    return fig, out, src


# ---------------------------------------------------------------- build entries
def build(pkgs, write_figures=True, recs=None, render=False):
    entries = []
    figdir = HERE / "figures"
    for spec in DARK:
        pkg = pkgs[spec["key"]]
        for a in spec["anchors"]:
            pkg.require(a)
        sid = spec["source_id"]
        c = coord_rows(pkg)
        m2, lo, hi, b2 = (pkg.m(x) for x in spec["mass"])
        pd, pde, pyr = (pkg.m(x) if x else "" for x in spec["period"])
        fig_rel = "figure/fig_%s.png" % spec["key"]
        fig = pkg.read(fig_rel)
        if sha256(fig) != pkg.checksums.get(fig_rel):
            die("%s: %s does not match the package CHECKSUMS.sha256" % (pkg.key, fig_rel))
        fig_out = figdir / ("fig_%s.png" % spec["key"])
        if write_figures:
            figdir.mkdir(exist_ok=True)
            fig_out.write_bytes(fig)
        if len(fig) > 400 * 1024:
            die("%s: figure over 400 KB" % pkg.key)
        st = STATUS[spec["key"]]
        earlier = [spec["earlier"]] if spec.get("earlier") else []
        sources = {"numbers": pkg.src("note/numbers.tex"), "coordinates": pkg.src("data/coordinates.csv"),
                   "aliases": pkg.src("README.md")}
        if spec.get("disclosure"):
            earlier.append(disclosure_text(pkg, spec["disclosure"]))
            sources["disclosure"] = "the record's published description (gen_tables.py DARK; %s)" % (
                "checked against the Zenodo API in this run" if pkg.description is not None else
                "not checked: run offline")
        entries.append({
            "id": spec["key"], "kind": "candidate dark companion",
            "object": "Gaia DR4 " + sid, "gaia_dr4_source_id": sid,
            "summary": pkg.fill(spec["summary"]),
            "zenodo_doi": pkg.doi, "published_utc": PUBLISHED_UTC[spec["key"]],
            "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
            "ra_deg": c[2017.5]["ra"], "dec_deg": c[2017.5]["dec"], "radec_sexagesimal": c[2017.5]["sexa"],
            "coord_epoch": "J2017.5",
            "ra_deg_j2000": c[2000.0]["ra"], "dec_deg_j2000": c[2000.0]["dec"],
            "gaia_g": pkg.m(spec["G"]), "aliases": other_names(pkg, sid),
            "companion_mass_msun": m2, "companion_mass_68_lo": lo, "companion_mass_68_hi": hi,
            "companion_mass_2sigma_lower": b2, "companion_mass_note": pkg.fill(spec["mass_note"]),
            "period_days": pd, "period_days_err": pde, "period_yr": pyr, "period_basis": spec["period_basis"],
            "host": pkg.fill(spec["host"]), "main_caveat": pkg.fill(spec["caveat"]),
            **({"earlier_mentions": "; ".join(earlier)} if earlier else {}),
            "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
            "figure_source": pkg.src(fig_rel), "caption": spec["caption"],
            "sources": sources,
        })

    pkg = pkgs["trackb"]
    for a in EVENT_ANCHORS:
        pkg.require(a)
    for spec in EVENTS:
        ev = spec["ev"]
        for a in spec["anchors"]:
            pkg.require(a)
        lens, src = pkg.m("Qb%sLens" % ev), pkg.m("Qb%sSrc" % ev)
        rows = [r for r in csv.DictReader(io.StringIO(pkg.text(spec["rows"]))) if r["lens_id"] == lens]
        if len(rows) != 1 or rows[0]["source_id"] != src:
            die("event %s: Gaia row not found once in %s" % (ev, spec["rows"]))
        r = rows[0]
        if r["lens_ref_epoch"] != "2017.5" or r["src_ref_epoch"] != "2017.5":
            die("event %s: reference epoch is not 2017.5" % ev)
        aliases = ["Gaia DR3 " + lens]
        lm = re.search(re.escape(lens) + r" \((LSPM J[0-9+\-]+)\)", pkg.readme)
        if lm:
            aliases.append(lm.group(1))
        sh, shlo, shhi = (pkg.m(x) for x in spec["shift"])
        s2, s5 = (pkg.m(x) for x in spec["surv"]) if spec["surv"] else ("", "")
        st = STATUS[ev]
        entries.append({
            "id": ev, "kind": "predicted astrometric microlensing event " + ev,
            "object": "lens %s%s / source %s" % (lens, " (%s)" % aliases[1] if len(aliases) > 1 else "", src),
            "gaia_dr4_source_id": lens,
            "summary": pkg.fill(spec["summary"]),
            "zenodo_doi": pkg.doi, "published_utc": PUBLISHED_UTC["trackb"],
            "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
            "ra_deg": "%.7f" % float(r["lens_ra"]), "dec_deg": "%.7f" % float(r["lens_dec"]),
            "coord_epoch": "J2017.5", "gaia_g": pkg.m("Qb%sGl" % ev), "aliases": aliases,
            "source_gaia_dr4_id": src,
            "source_ra_deg": "%.7f" % float(r["src_ra"]), "source_dec_deg": "%.7f" % float(r["src_dec"]),
            "source_gaia_g": pkg.m("Qb%sGs" % ev),
            "closest_approach": pkg.m("Qb%sIso" % ev), "closest_approach_sigma_days": pkg.m("Qb%sTsig" % ev),
            "d_min_mas": pkg.m("Qb%sDmin" % ev), "d_min_sigma_mas": pkg.m("Qb%sDsig" % ev),
            "lens_class": spec["lens_class"],
            "peak_shift_mas": sh, "peak_shift_lo_mas": shlo, "peak_shift_hi_mas": shhi,
            "peak_shift_note": pkg.fill(spec["shift_note"]),
            "observing_window": pkg.fill(spec["window"]),
            "shift_left_pm_fit_2yr_mas": s2, "shift_left_pm_fit_5yr_mas": s5,
            "precision_needed_mas": PRECISION_MAS, "how_to_observe": pkg.fill(spec["how"]),
            "sources": {"numbers": pkg.src("note/numbers.tex"), "positions": pkg.src(spec["rows"]),
                        "aliases": pkg.src("README.md")},
        })
    for spec in EBS:
        pkg = pkgs[spec["key"]]
        for a in spec["anchors"]:
            pkg.require(a)
        sid = spec["source_id"]
        rows = [r for r in csv.DictReader(io.StringIO(pkg.text("gaia_dr4/gaia_source.csv")))
                if r["source_id"] == sid]
        if len(rows) != 1:
            die("%s: Gaia DR4 row of %s not found once" % (pkg.key, sid))
        r = rows[0]
        if r["ref_epoch"] != "2017.5":
            die("%s: reference epoch is not 2017.5" % pkg.key)
        ra, dec = float(r["ra"]), float(r["dec"])
        fig_rel, fig, fig_out = figure_out(pkg, "fig_%s.png" % spec["key"], write_figures)
        st = STATUS[spec["key"]]
        entries.append({
            "id": spec["key"], "kind": EB_KIND,
            "object": "Gaia DR4 " + sid, "gaia_dr4_source_id": sid,
            "summary": pkg.fill(spec["summary"]), "what": pkg.fill(spec["what"]), "tic": spec["tic"],
            "zenodo_doi": pkg.doi, "published_utc": PUBLISHED_UTC[spec["key"]],
            "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
            "ra_deg": "%.7f" % ra, "dec_deg": "%.7f" % dec, "radec_sexagesimal": sexagesimal(ra, dec),
            "coord_epoch": "J2017.5",
            "gaia_g": "%.2f" % float(r["phot_g_mean_mag"]), "aliases": eb_names(pkg, spec["tic"], sid),
            "period_days": pkg.m("TqP"), "period_days_err": pkg.m("TqeP"), "period_yr": "",
            "period_basis": spec["period_basis"],
            "eccentricity": pkg.m("Tqecc"), "eccentricity_err": pkg.m("Tqeecc"),
            "eclipse_drift_min_per_yr": pkg.m("TqRate"), "eclipse_drift_err_min_per_yr": pkg.m("TqeRate"),
            "de_dt_1e-3_per_yr": pkg.m("TqEdot"), "de_dt_err_1e-3_per_yr": pkg.m("TqeEdot"),
            "ltte_semi_amplitude_min": pkg.m("TqAltte"), "ltte_semi_amplitude_err_min": pkg.m("TqeAltte"),
            "ltte_without_s101_min": pkg.m("TqAltteNo"), "ltte_without_s101_err_min": pkg.m("TqeAltteNo"),
            "outer_period_days": pkg.m("TqPout"), "outer_period_days_err": pkg.m("TqePout"),
            "distance_pc": pkg.m("TqDist"),
            "pair": pkg.fill(spec["pair"]), "timing": pkg.fill(spec["timing"]),
            "third_body": pkg.fill(spec["third"]), "distance": pkg.fill(spec["distance"]),
            "main_caveat": pkg.fill(spec["caveat"]),
            "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
            "figure_source": pkg.src(fig_rel), "caption": spec["caption"],
            "sources": {"numbers": pkg.src("note/numbers.tex"),
                        "position_and_g": pkg.src("gaia_dr4/gaia_source.csv") + " (ra, dec, ref_epoch; "
                                          "phot_g_mean_mag rounded to 0.01)",
                        "aliases": pkg.src("README.md")},
        })
    for spec in TRANSITS:
        rec = recs[spec["key"]]
        for name, template in spec["capture"]:
            rec.capture(name, template)
        for name, template in spec["anchors"]:
            rec.require(name, template)
        sid, tic = spec["source_id"], spec["tic"]
        if rec.v("gaia") != sid or rec.v("tic") != tic:
            die("%s: the record's ids are TIC %s / Gaia %s" % (rec.key, rec.v("tic"), rec.v("gaia")))
        ra, dec = float(rec.v("ra")), float(rec.v("dec"))
        off = twomass_offset_arcsec(rec.v("tmass"), ra, dec)
        if off > 1.0:
            die("%s: position is %.2f arcsec from its 2MASS (J2000) designation" % (rec.key, off))
        eph = check_ephemeris(rec, spec["ephemeris"])
        fig, fig_out, fig_src = pdf_figure(rec, spec["figure"], render)
        sectors = re.split(r", | and ", rec.v("sectors"))
        st = STATUS[spec["key"]]
        entries.append({
            "id": spec["key"], "kind": TC_KIND,
            "object": "Gaia DR4 " + sid, "gaia_dr4_source_id": sid,
            "summary": rec.fill(spec["summary"]), "what": rec.fill(spec["what"]), "tic": tic,
            "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[spec["key"]],
            "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
            "ra_deg": rec.v("ra"), "dec_deg": rec.v("dec"), "radec_sexagesimal": sexagesimal(ra, dec, 2, 1),
            "coord_epoch": "J2000", "ra_deg_j2000": rec.v("ra"), "dec_deg_j2000": rec.v("dec"),
            "position_vs_2mass_arcsec": "%.2f" % off,
            "gaia_g": rec.v("gmag"), "v_mag": rec.v("vmag"),
            "aliases": ["TIC " + tic, "Gaia DR3 " + sid, rec.v("tmass")],
            "period_days": rec.v("P"), "period_days_err": rec.v("Pe"), "period_yr": "",
            "period_basis": rec.fill(spec["period_basis"]),
            "t_mid_bjd_tdb": rec.v("tmid"), "t_mid_err_d": rec.v("tmid_e"),
            "transit_depth_ppm": rec.v("depth"), "transit_depth_err_ppm": rec.v("depth_e"),
            "transit_depth_systematic_ppm": "+%s/-%s" % (rec.v("dsys_hi"), rec.v("dsys_lo")),
            "transit_duration_h": rec.v("dur"), "tess_sectors": "; ".join(sectors),
            "companion_radius_rjup": rec.v("rp"), "companion_radius_err_rjup": rec.v("rp_e"),
            "companion_radius_range_rjup": "%s-%s" % (rec.v("rp_lo"), rec.v("rp_hi")),
            "companion_mass_if_star_msun": "%s-%s" % (rec.v("ms_lo"), rec.v("ms_hi")),
            "host_teff_k": rec.v("teff"), "host_radius_rsun": rec.v("rstar"), "host_radius_err_rsun": rec.v("rstar_e"),
            "host_mass_msun": rec.v("mstar"), "host_mass_err_msun": rec.v("mstar_e"),
            "distance_kpc": rec.v("dist_kpc"),
            "transit": rec.fill(spec["transit"]), "companion": rec.fill(spec["companion"]),
            "host": rec.fill(spec["host"]), "main_caveat": rec.fill(spec["caveat"]),
            "ephemeris": "predicted times of %d transits (%s to %s) and of the quadratures (phases 0.25 and 0.75) "
                         "are in the record's `%s` (realistic error %s min)" % (
                             eph["n_transits"], eph["first"], eph["last"], spec["ephemeris"], eph["sigma"]),
            "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
            "figure_source": fig_src, "caption": spec["caption"],
            "erratum": erratum(rec),
            "sources": {"values": "%s and %s (phrases in gen_tables.py TRANSITS, each found in the published text)"
                                  % (rec.src("README.md"), rec.src("vetting_summary.md")),
                        "position": rec.src("vetting_summary.md") + " (5 decimals, no epoch given; labelled J2000, "
                                    "%.2f arcsec from the record's 2MASS J2000 designation)" % off,
                        "ephemeris": rec.src(spec["ephemeris"]) + " (every row checked against T_mid and P)"},
        })
    if recs and DCN["key"] in recs:
        entries += build_dcn(recs[DCN["key"]])
    # after the re-fit note's entries: entries are listed in the order their records went live
    for spec in TRIPLES:
        rec = recs[spec["key"]]
        for name, template in spec["capture"]:
            rec.capture(name, template)
        for name, template in spec["anchors"]:
            rec.require(name, template)
        sid, tic = spec["source_id"], spec["tic"]
        if rec.v("gaia") != sid or rec.v("tic") != tic:
            die("%s: the record's ids are TIC %s / Gaia %s" % (rec.key, rec.v("tic"), rec.v("gaia")))
        n_rows = len(list(csv.DictReader(io.StringIO(rec.text("V2874Cyg_eclipse_timing.csv")))))
        if str(n_rows) != rec.v("n_oc"):
            die("%s: %d O-C rows, the README says %s" % (rec.key, n_rows, rec.v("n_oc")))
        fv = fit_values(rec, spec)
        if fv["P3"] != rec.v("P3"):
            die("%s: P3 is %s in the fit results and %s in the README" % (rec.key, fv["P3"], rec.v("P3")))
        vals = dict(rec.captured, **fv)

        def fill(t):
            return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
        if rec.title is not None and "title" in spec and rec.title != spec["title"]:
            die("%s: the record's title is %r, not %r" % (rec.key, rec.title, spec["title"]))
        rg = spec.get("regrade")
        if rg:  # a later version's re-grade table: the results and the amplitude the erratum quotes
            rows = {r["variant"]: r for r in csv.DictReader(io.StringIO(rec.text(rg["csv"])))}
            for variant, want in rg["results"].items():
                if variant not in rows or rows[variant]["result"] != want:
                    die("%s: %s: %r is not %r in the re-grade table" % (rec.key, rg["csv"], variant, want))
            variant, template = rg["amplitude"]
            amp = template.format(A=rnd(rows[variant]["A_s"], 0), eA=rnd(rows[variant]["eA_s"], 0))
            if amp not in ERRATA[spec["key"]]["note"]:
                die("%s: the erratum does not quote %r (%s, %r)" % (rec.key, amp, rg["csv"], variant))
        checked = pdf_phrases(rec, spec["pdf"], spec["pdf_phrases"], vals, render)
        ra_s, dec_s, pos_src = code_position(rec)
        ra, dec = float(ra_s), float(dec_s)
        fig, fig_out, fig_src = pdf_figure(rec, spec["figure"], render)
        st = STATUS[spec["key"]]
        entries.append({
            "id": spec["key"], "kind": EB_KIND, "name": spec["name"], "ltte_fit": True,
            "object": "Gaia DR4 " + sid, "gaia_dr4_source_id": sid,
            "summary": fill(spec["summary"]), "what": fill(spec["what"]), "tic": tic,
            "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[spec["key"]],
            "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
            "ra_deg": ra_s, "dec_deg": dec_s, "radec_sexagesimal": sexagesimal(ra, dec, 2, 1),
            "coord_epoch": "J2000 (approximate)", "ra_deg_j2000": ra_s, "dec_deg_j2000": dec_s,
            "gaia_g": spec["gaia_g"],
            "aliases": [spec["name"], "TIC " + tic, "Gaia DR3 " + sid, "HAT " + rec.v("hat")],
            "period_days": rec.v("Pin"), "period_days_err": "", "period_yr": "",
            "period_basis": spec["period_basis"],
            "outer_period_yr": fv["P3"], "outer_period_yr_err": fv["P3_e"],
            "outer_eccentricity": fv["e"], "outer_eccentricity_err": fv["e_e"],
            "ltte_semi_amplitude_s": fv["A"], "ltte_semi_amplitude_err_s": fv["A_e"],
            "a12_sini_au": fv["a12"], "a12_sini_err_au": fv["a12_e"],
            "periastron_passages_yr": "%s; %s" % (fv["T1"], fv["T2"]),
            "outer_inclination_deg": fv["inc"], "outer_inclination_err_deg": fv["inc_e"],
            "photocentre_a0_mas": fv["a0"],
            "timing_amplitude_ratio": fv["ratio"], "timing_amplitude_ratio_err": fv["ratio_e"],
            "eclipse_photocentre_ratio": fv["kappa"], "eclipse_photocentre_ratio_err": fv["kappa_e"],
            "mass_function_msun": fv["fm"], "m3_msun_for_1p5_inner": fv["m3"], "m3_err_msun": fv["m3_e"],
            "m3_min_msun_for_1p5_inner": fv["m3min"], "n_oc_points": rec.v("n_oc"),
            "pair": fill(spec["pair"]), "timing": fill(spec["timing"]), "third_body": fill(spec["third"]),
            "new": spec["new"], "earlier_mentions": spec["earlier"], "main_caveat": spec["caveat"],
            "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
            "figure_source": fig_src, "caption": spec["caption"],
            "sources": {"names_and_periods": rec.src("README.md") + " (phrases in gen_tables.py TRIPLES)",
                        "orbit_values": rec.src("V2874Cyg_fit_results.csv") + " (quoted_value, quoted_err; "
                                        "rounded half up as the note prints them)",
                        "position": pos_src + " (query centre, 5 decimals; approximate, J2000)",
                        "g_caveats_earlier_mentions": rec.src(spec["pdf"]) + " (phrases in gen_tables.py TRIPLES; "
                                                      "%s)" % ("checked with pdftotext in this run" if checked else
                                                               "checked with pdftotext only with "
                                                               "--render-pdf-figures")},
        })
        e = entries[-1]
        if rec.version:  # a record read in a later version
            e.update({"zenodo_version": rec.version, "earlier_versions": rec.earlier_dois})
        if spec["key"] in ERRATA:
            e["erratum"] = erratum(rec)
        if rg:
            e["sources"]["regrade"] = "%s (column result, and the amplitude the erratum quotes)" % rec.src(rg["csv"])
    if recs and ETV["key"] in recs:  # went live after V2874 Cyg
        entries.append(build_etv(recs[ETV["key"]], ETV, render))
    if recs and E17["key"] in recs:  # went live after the eclipse-timing record
        entries.append(build_e17(recs[E17["key"]], render))
    if recs and ETV2["key"] in recs:  # went live after the wide-pairs record
        entries.append(build_etv(recs[ETV2["key"]], ETV2, render))
    if recs and RVEPH["key"] in recs:  # went live after the second eclipse-timing record
        entries.append(build_rveph(recs[RVEPH["key"]], render))
    if recs and ETV3["key"] in recs:  # went live after the RV-companion record
        entries.append(build_etv(recs[ETV3["key"]], ETV3, render))
    if recs and RVEPHADD["key"] in recs:  # went live after the second eclipse-timing addendum
        entries.append(build_rvephadd(recs[RVEPHADD["key"]], render))
    if recs and RVEPHADD2["key"] in recs:  # went live after the RV-companion addendum
        entries.append(build_rvephadd2(recs[RVEPHADD2["key"]], render))
    if recs and ELSWR["key"] in recs:  # went live after the second RV-companion addendum
        entries.append(build_elswr(recs[ELSWR["key"]], render))
    if recs and BAFE["key"] in recs:  # went live after the Wolf-Rayet candidates record
        entries.append(build_bafe(recs[BAFE["key"]], render))
    if recs and DROP["key"] in recs:  # went live after the [Ba/Fe] companion-mass record
        entries.append(build_drop(recs[DROP["key"]], render))
    if recs and ACC["key"] in recs:  # went live after the dropped-orbits record
        entries.append(build_acc(recs[ACC["key"]], render))
    if recs and RVT["key"] in recs:  # went live after the Roman out-of-sample record
        entries.append(build_rvt(recs[RVT["key"]], render))
    if recs and EPH["key"] in recs:  # went live after the RV-trend out-of-sample record
        entries.append(build_eph(recs[EPH["key"]], render))
    if recs and PF["key"] in recs:  # went live after the eclipsing-binary ephemeris out-of-sample record
        entries.append(build_pf(recs[PF["key"]], render))
    if recs and EPHRV["key"] in recs:  # went live after the PF-DR4 prediction list
        entries.append(build_ephrv(recs[EPHRV["key"]], render))
    if recs and EBCHAR["key"] in recs:  # went live after the eclipse-ephemeris RV record
        entries.append(build_ebchar(recs[EBCHAR["key"]], render))
    if recs and MCAPSE["key"] in recs:  # went live after the TIC 137580206 record
        entries.append(build_mcapse(recs[MCAPSE["key"]], render))
    if recs and MCTILT["key"] in recs:  # went live after the Magellanic apsidal-motion record
        entries.append(build_mctilt(recs[MCTILT["key"]]))
    if recs and RVNOISE["key"] in recs:  # went live after the changing-depth record
        entries.append(build_rvnoise(recs[RVNOISE["key"]]))
    if recs and POOS["key"] in recs:  # went live after the velocity-noise record
        entries.append(build_poos(recs[POOS["key"]]))
    for e in entries:
        if e["status"] not in STATUS_VOCAB:
            die("%s: status %r not in the vocabulary" % (e["id"], e["status"]))
        if e["status"] == "refuted" and not REFUTED_REASON.get(e["id"]):
            die("%s: a refuted entry needs its reason" % e["id"])
    return entries


def dcn_reports(r):
    """The earlier reports named in a CSV row's prior_public_reports, earliest first."""
    reps = [mm.groupdict() for mm in (DCN_REPORT.match(s) for s in r["prior_public_reports"].split("; ")) if mm]
    return sorted(reps, key=lambda x: x["when"])


def build_dcn(rec):
    """The four entries of the re-fit note's Table 1; its Table 2 and appendix systems go to DCN_CHECKS."""
    for name, template in DCN["anchors"]:
        rec.require(name, template)
    rows = list(csv.DictReader(io.StringIO(rec.text(DCN["csv"]))))
    by_id = {r["gaia_dr4_source_id"]: r for r in rows}
    by_table = {}
    for r in rows:
        by_table.setdefault(r["table"], []).append(r)
    if len(by_id) != len(rows) or {k: len(v) for k, v in by_table.items()} != DCN["groups"]:
        die("dcn: the CSV's tables are %s" % {k: len(v) for k, v in by_table.items()})

    def m(r, col):
        return rnd(r[col], 2)

    main = by_table["new_main"][0]
    rec.require("README.md", DCN["main_phrase"].format(m2=m(main, "M2_med"), floor=m(main, "M2_floor_2sigma")))
    low = by_table["new_lower"]
    ms = sorted((Decimal(m(r, "M2_med")) for r in low))
    fl = sorted((Decimal(m(r, "M2_floor_2sigma")) for r in low))
    rec.require("README.md", DCN["lower_phrase"].format(m2_lo=ms[0], m2_hi=ms[-1], fl_lo=fl[0], fl_hi=fl[-1]))

    entries = []
    for spec in DCN["entries"]:
        sid = spec["source_id"]
        r = by_id.get(sid)
        if r is None or r["table"] != spec["table"]:
            die("dcn: %s is not in the CSV's %s" % (sid, spec["table"]))
        if dcn_reports(r):
            die("dcn: %s has an earlier report in the CSV, so it cannot be an entry" % sid)
        aliases = r["other_ids"].split("; ")
        if spec.get("name") and aliases[0] != spec["name"]:
            die("dcn: %s's first other id is %s, not %s" % (sid, aliases[0], spec["name"]))
        m1 = re.fullmatch(r"uniform (\d\.\d+)-(\d\.\d+) \(DPAC nss_masses m1 range\)", r["M1_prior"])
        if not m1:
            die("dcn: %s: unexpected M1 prior %r" % (sid, r["M1_prior"]))
        p, pe, pdp = rnd_err(r["dpac_P_d"], r["dpac_P_err_d"])
        ra, dec = rnd(r["ra_deg"], 7), rnd(r["dec_deg"], 7)
        lower = r["table"] == "new_lower"
        light = rnd(str(Decimal(r["light_fraction_max_2sigma"]) * 100), 1)
        st = STATUS[spec["key"]]
        entries.append({
            "id": spec["key"], "kind": "candidate dark companion", "dcn": True, "name": spec.get("name", ""),
            "object": "Gaia DR4 " + sid, "gaia_dr4_source_id": sid,
            "summary": "M2 = %s Msun dark companion%s, %s-d orbit, %s" % (
                m(r, "M2_med"), " (secondary list, lower 2-sigma floor)" if lower else "", p, r["description"]),
            "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[DCN["key"]],
            "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
            "ra_deg": ra, "dec_deg": dec, "radec_sexagesimal": sexagesimal(float(ra), float(dec)),
            "coord_epoch": "J2017.5", "gaia_g": rnd(r["G_mag"], 2), "aliases": aliases,
            "note_table": DCN_TABLE[r["table"]],
            "companion_mass_msun": m(r, "M2_med"), "companion_mass_68_lo": m(r, "M2_lo1"),
            "companion_mass_68_hi": m(r, "M2_hi1"), "companion_mass_2sigma_lower": m(r, "M2_floor_2sigma"),
            "companion_mass_note": r["M2_mass_kind"],
            "dpac_m2_msun": m(r, "dpac_m2"), "dpac_m2_lower": m(r, "dpac_m2_lower"),
            "dpac_m2_upper": m(r, "dpac_m2_upper"),
            "period_days": p, "period_days_err": pe, "period_yr": "",
            "period_basis": "Gaia DR4 DPAC %s orbit; this project's re-fit: %s d" % (
                r["dpac_solution_types"], rnd(r["fit_P_d"], pdp)),
            "host": "%s; M1 prior uniform %s-%s Msun (DPAC nss_masses m1 range)" % (
                r["description"], m1.group(1), m1.group(2)),
            "a0_over_a1": m(r, "a0_over_a1_med"), "a0_over_a1_2sigma_lo": m(r, "a0_over_a1_lo2"),
            "a0_over_a1_2sigma_hi": m(r, "a0_over_a1_hi2"), "companion_light_max_2sigma_pct": light,
            "single_star_margin_2sigma": m(r, "a0_over_max_single_lo2"),
            "pair_margin_2sigma": m(r, "a0_over_max_pair_lo2"),
            "dark_test": "photocentre orbit / primary's orbit a0/a1 = %s (2 sigma: %s-%s), so the companion gives "
                         "at most %s %% of the G-band light (2 sigma); one main-sequence star of mass M2 is "
                         "excluded by a factor %s and an equal pair of them by %s (2-sigma lower bounds)" % (
                             m(r, "a0_over_a1_med"), m(r, "a0_over_a1_lo2"), m(r, "a0_over_a1_hi2"), light,
                             m(r, "a0_over_max_single_lo2"), m(r, "a0_over_max_pair_lo2")),
            "main_caveat": r["caveats"], "earlier_mentions": r["prior_public_reports"],
            "sources": {"values": rec.src(DCN["csv"]) + " (row %s; rounded half up as the note prints them)" % sid,
                        "phrases": rec.src("README.md")},
        })

    DCN_CHECKS.clear()
    for r in by_table["prior_reported"] + by_table["appendix_dpac"]:
        sid = r["gaia_dr4_source_id"]
        reps = dcn_reports(r)
        if not reps:
            die("dcn: %s (%s) names no earlier report in the CSV" % (sid, r["table"]))
        if sid not in rec.flat["README.md"]:
            die("dcn: %s is not in the record README" % sid)
        if r["table"] == "appendix_dpac" and DCN["appendix_phrase"] not in r["caveats"]:
            die("dcn: %s's caveats lack %r" % (sid, DCN["appendix_phrase"]))
        DCN_CHECKS.append({
            "table": r["table"], "gaia_dr4_source_id": sid, "description": r["description"],
            "refit_m2": m(r, "M2_med"), "refit_m2_68_lo": m(r, "M2_lo1"), "refit_m2_68_hi": m(r, "M2_hi1"),
            "dpac_m2": m(r, "dpac_m2"), "dpac_m2_lower": m(r, "dpac_m2_lower"), "dpac_m2_upper": m(r, "dpac_m2_upper"),
            "reports": reps, "source": rec.src(DCN["csv"]) + " (row %s)" % sid,
        })
    return entries


def and_list(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def build_e17(rec, render):
    """The one entry of the wide co-moving pairs record: its pairs, numbered as the record numbers them."""
    spec = E17
    for name, template in spec["anchors"]:
        rec.require(name, template)
    rows = list(csv.DictReader(io.StringIO(rec.text(spec["csv"]))))
    if len({r["rank"] for r in rows}) != len(rows):
        die("e17: pair numbers are not unique")
    for r in rows:
        if r["companion_type"] not in spec["types"] or r["primary_class"] not in spec["primary_class"]:
            die("e17: #%s: unexpected companion type or primary class" % r["rank"])
        if r["verdict"] != "CREDIBLE" or r["grade"] != "NEW":
            die("e17: #%s has verdict %s, grade %s" % (r["rank"], r["verdict"], r["grade"]))
    by_rank = {r["rank"]: r for r in rows}
    l0 = [r for r in rows if spec["types"][r["companion_type"]] == "l0"]
    if len(l0) != 1 or {k: l0[0][k] for k in spec["l0"]} != spec["l0"]:
        die("e17: the L0 row is not %s" % spec["l0"])
    l0 = l0[0]
    dp = by_rank.get(spec["dpac_primary"]["rank"])
    if dp is None or dp["primary"] != spec["dpac_primary"]["primary"] or dp["primary_dr4_orbit_dpac"] == "none":
        die("e17: #%s is not %s with a DPAC orbit" % (spec["dpac_primary"]["rank"], spec["dpac_primary"]["primary"]))
    cwd = [r for r in rows if spec["types"][r["companion_type"]] == "cwd"]
    wdwd = [r for r in cwd if r["primary_class"] == "WD"]
    comp_ids = [r["companion_gaia_dr4_id"] for r in rows]
    shared = [r["rank"] for r in rows if comp_ids.count(r["companion_gaia_dr4_id"]) > 1]
    systems = {r["system"] for r in rows}
    if len(systems) != len({c for c in comp_ids}):
        die("e17: %d systems but %d distinct companions" % (len(systems), len(set(comp_ids))))
    for r in rows:
        if r["primary_ruwe"] and float(r["primary_ruwe"]) > 1.4:
            die("e17: #%s has a DR4 RUWE above 1.4" % r["rank"])
    no_ruwe = [r for r in rows if not r["primary_ruwe"]]
    dpac = [r for r in rows if r["primary_dr4_orbit_dpac"] != "none"]

    def h(rs):
        return and_list(["#" + r["rank"] for r in rs])

    def au(s):
        return "{:,.0f}".format(float(s))
    vals = {
        "n_pairs": str(len(rows)), "n_sys": str(len(systems)), "n_cwd": str(len(cwd)), "n_wdwd": str(len(wdwd)),
        "n_wd_far": str(sum(float(r["plx_companion_mas"]) > float(r["plx_primary_mas"]) for r in wdwd)),
        "l0_name": l0["companion"], "l0_primary": l0["primary"], "l0_rank": l0["rank"], "l0_rank_h": "#" + l0["rank"],
        "l0_theta": "%.1f" % float(l0["sep_arcsec"]), "l0_s": au(l0["proj_sep_au"]),
        "l0_plx_sig": "%.1f" % (float(l0["plx_companion_mas"]) / float(l0["plx_err_companion_mas"])),
        "dpac_primary": dp["primary"], "dpac_rank_h": "#" + dp["rank"],
        "n_dpac": str(len({r["primary_gaia_dr4_id"] for r in dpac})), "dpac_ranks": h(dpac),
        "s_max": au(max(float(r["proj_sep_au"]) for r in rows)),
        "g_lo": "%.1f" % min(float(r["companion_G"]) for r in cwd),
        "g_hi": "%.1f" % max(float(r["companion_G"]) for r in cwd),
        "ce_lo": "%.2f" % min(float(r["companion_bp_rp_err_dr3"]) for r in cwd),
        "ce_hi": "%.2f" % max(float(r["companion_bp_rp_err_dr3"]) for r in cwd),
        "low_b": h([r for r in rows if abs(float(r["gal_b_deg"])) < 10]),
        "no_ruwe": and_list(["#%s (%s%.1f)" % (r["rank"], "DR3: " if i == 0 else "", float(r["primary_ruwe_dr3"]))
                             for i, r in enumerate(no_ruwe)]),
        "shared": h([by_rank[k] for k in shared]),
    }

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    title = fill(spec["title"])
    if rec.title is not None and rec.title != title:
        die("e17: the record's title is %r, not %r" % (rec.title, title))
    if rec.description is not None:
        for p in spec["desc_phrases"]:
            if flat(fill(p)) not in rec.description:
                die("e17: phrase not in the published description: %r" % fill(p))

    def named(n):
        return not n.startswith("Gaia DR")
    letters, pairs = iter("abcdefghijklmnopqrstuvwxyz"), []
    for r in rows:
        mc = next(letters) if named(r["companion"]) else ""
        mp = next(letters) if named(r["primary"]) else ""
        pairs.append({
            **{c: r[c] for c in E17_COLS},
            "printed": {"theta_arcsec": "%.1f" % float(r["sep_arcsec"]), "s_au": au(r["proj_sep_au"]),
                        "primary_class": spec["primary_class"][r["primary_class"]], "mark_c": mc, "mark_p": mp},
            "source": "%s (row #%s)" % (rec.src(spec["csv"]), r["rank"]),
        })
    # the note's Table 1 as pdftotext reads it: the "#" and companion column, the primary column, then row by row
    phrases = [fill(p) for p in spec["pdf_phrases"]] + [
        " ".join("%s %s%s" % (p["rank"], p["companion_gaia_dr4_id"], p["printed"]["mark_c"]) for p in pairs),
        " ".join("%s%s" % (p["primary_gaia_dr4_id"], p["printed"]["mark_p"]) for p in pairs)] + [
        "%s %s %s " % (p["printed"]["primary_class"], p["printed"]["theta_arcsec"], p["printed"]["s_au"]) for p in pairs]
    checked = pdf_phrases(rec, spec["pdf"], phrases, {}, render)

    st = STATUS[spec["key"]]
    names = []
    for r in rows:
        for n in (r["companion"], r["primary"]):
            if named(n) and n not in names:
                names.append(n)
    return {
        "id": spec["key"], "kind": E17_KIND, "e17": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "; ".join(comp_ids),
        "primary_source_ids": "; ".join(r["primary_gaia_dr4_id"] for r in rows),
        "pair_numbers": "; ".join(r["rank"] for r in rows),
        "summary": fill(spec["summary"]), "what": fill(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[spec["key"]],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": names, "n_pairs": len(rows), "n_systems": len(systems),
        "systems_text": fill(spec["systems"]), "new": spec["new"], "earlier_mentions": fill(spec["not_new"]),
        "controls": spec["controls"], "main_caveat": fill(spec["caveat"]), "flags": fill(spec["flags"]),
        "pairs": pairs,
        "sources": {"per_pair_values": "%s (printed as the note's Table 1 prints them; %s)" % (
                        rec.src(spec["csv"]), "checked against the note's text with pdftotext in this run" if checked
                        else "checked with pdftotext only with --render-pdf-figures"),
                    "text": "the record's published description (phrases in gen_tables.py E17; %s) and %s" % (
                        "checked against the Zenodo API in this run" if rec.description is not None else
                        "checked only when run online", rec.src("README.md"))},
    }


WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
         10: "ten", 11: "eleven", 12: "twelve"}


def build_etv(rec, spec, render):
    """The one entry of an eclipse-timing record: its tier-A and tier-B systems (and, for Paper I, the one
    previously reported system it confirms, listed with them)."""
    key = spec["key"]
    for name, template in spec["anchors"]:
        rec.require(name, template)
    rows = list(csv.DictReader(io.StringIO(rec.text(spec["csv"]))))
    by_name = {r["main_name"]: r for r in rows}
    if len(by_name) != len(rows) or len({r["source_id"] for r in rows}) != len(rows):
        die("%s: the final set does not list each system once" % key)
    grp = None
    if spec.get("groups_csv"):
        grp = {r["source_id"]: r for r in csv.DictReader(io.StringIO(rec.text(spec["groups_csv"])))}
        if {r["source_id"] for r in rows} != set(grp):
            die("%s: the final set and the prior-catalogue table do not list the same systems" % key)

    def f(s, dp):  # as the note's tables print a CSV value
        return "%.*f" % (dp, float(s))

    systems = []
    row_phrases = []
    for g in spec["groups"]:
        for name in g["names"]:
            r = by_name.get(name)
            if r is None:
                die("%s: %s is not in the final set" % (key, name))
            sid = r["source_id"]
            p = grp[sid] if grp else None
            if r["tier"] != g["tier"] or (p and (p["main_name"] != name or p["group"] != g["group"])):
                die("%s: %s is not in group %s / tier %s" % (key, name, g["group"], g["tier"]))
            for col, want in g["require"].items():
                if r[col] != want:
                    die("%s: %s has %s = %s, not %s" % (key, name, col, r[col], want))
            if (p and p["prior"] not in spec["prior"]) or r["photocentre"] not in spec["photocentre"] \
                    or r["dr4_solution_type"] not in spec["sol"]:
                die("%s: %s: unexpected prior / photocentre / solution type" % (key, name))
            route = None
            if spec.get("route"):
                route = spec["route"].get((r["route"], r["batch"], r["promoted_on_added_data"]))
                if route is None:
                    die("%s: %s: unexpected route %s / batch %s" % (key, name, r["route"], r["batch"]))
            ratio, ratio_e = r["joint_ratio_kappa_free"], r["e_joint_ratio"]
            rdp = spec.get("ratio_dp", 2)
            s = {
                "group": g["short"], "group_label": g.get("label_shown", g["label"]), "tier": r["tier"], "name": name,
                "gaia_dr4_source_id": sid, "other_names": [n for n in r["names"].split(";") if n != name],
                "dr4_solution_type": r["dr4_solution_type"], "joint_branch": r["joint_branch"],
                "p_in_d": r["P_in_d"], "p_out_dr4_d": r["P_out_dr4_d"], "p_out_dr4_err_d": r["e_P_out_dr4_d"],
                "a_ltt_s": r["A_elements_free_s"], "a_ltt_err_s": r["e_A_elements_free_s"],
                "a_over_a_pred": ratio, "a_over_a_pred_err": ratio_e,
                "photocentre": r["photocentre"]}
            if p:
                s["prior"] = p["prior"]
            if route:
                s["route"] = route
            s[spec["support_col"]] = r[spec["support_col"]].split(":", 1)[0]
            s["printed"] = {
                "p_in_d": f(r["P_in_d"], 5),
                "p_out_d": "%s ± %s" % (f(r["P_out_dr4_d"], 0), f(r["e_P_out_dr4_d"], 0)),
                "a_s": "%s ± %s" % (f(r["A_elements_free_s"], 0), f(r["e_A_elements_free_s"], 0)),
                "a_over_a_pred": ("%s ± %s" % (f(ratio, 1), f(ratio_e, 0)) if float(ratio_e) >= 10
                                  else "%s ± %s" % (f(ratio, rdp), f(ratio_e, rdp))),
                "photocentre": spec["photocentre"][r["photocentre"]]}
            if p:
                s["printed"]["prior"] = spec["prior"][p["prior"]]
            s["printed"]["sol"] = spec["sol"][r["dr4_solution_type"]]
            if route:
                s["printed"]["route"] = route
            s["source"] = ("%s and %s (row %s)" % (rec.src(spec["csv"]), rec.src(spec["groups_csv"]), sid) if p
                           else "%s (row %s)" % (rec.src(spec["csv"]), sid))
            if spec.get("row_pdf"):  # a note that prints Table 1 row by row: the whole row is one phrase
                row_phrases.append(" ".join([
                    name, sid, s["printed"]["p_in_d"], s["printed"]["p_out_d"], f(r["e_dr4"], 2), s["printed"]["a_s"],
                    f(r["A_pred_dark_s"], 0), f(r["span_over_P_out"], 2), r["n_oc"],
                    "%s / %s" % (f(r["p_scramble"], 4), f(r["p_donor"], 4)), r["joint_branch"],
                    s["printed"]["a_over_a_pred"], s["printed"]["photocentre"]]))
            systems.append(s)
    if len(systems) != len(rows):
        die("%s: %d systems in the final set, %d in the groups" % (key, len(rows), len(systems)))
    tier_a = [s for s in systems if s["tier"] == "A"]
    tier_b = [s for s in systems if s["tier"] == "B" and s.get("prior") != "reported"]
    prev = [s for s in systems if s.get("prior") == "reported"]
    if len(prev) != spec["n_prev"]:
        die("%s: %d previously reported systems, the record says %d" % (key, len(prev), spec["n_prev"]))
    sup = {}
    for s in systems:
        sup.setdefault(s[spec["support_col"]], []).append(s["name"])
    if {k: len(v) for k, v in sup.items()} != spec["support_counts"]:
        die("%s: %s counts are %s" % (key, spec["support_col"], {k: len(v) for k, v in sup.items()}))
    if set(sup.get("no", [])) != set(spec["support_not"]["A"] + spec["support_not"]["B"]) \
            or any(by_name[n]["tier"] != t for t in "AB" for n in spec["support_not"][t]):
        die("%s: the systems without support from the non-selection times alone are %s" % (key, sup.get("no")))
    p_out = [float(s["p_out_dr4_d"]) / 365.25 for s in systems]
    amp = [abs(float(s["a_ltt_s"])) for s in systems]
    vals = {
        "n_all": str(len(systems)), "n_a": str(len(tier_a)), "n_b": str(len(tier_b)),
        "n_ab": str(len(tier_a) + len(tier_b)),
        "p_lo": "%.1f" % min(p_out), "p_hi": "%.1f" % max(p_out), "a_lo": "%.0f" % min(amp), "a_hi": "%.0f" % max(amp),
        "tier_a_desc": "; ".join("%s: %s" % (g["desc"], and_list(g["names"])) for g in spec["groups"] if g["desc"]),
        "tier_a_shown": "; ".join("%s: %s" % (g.get("desc_shown", g["desc"]), and_list(g["names"]))
                                  for g in spec["groups"] if g["desc"]),
        "tier_b_desc": "; ".join(s["name"] for s in tier_b),
        "support_not": ("%s in tier A; %s in tier B" % (and_list(spec["support_not"]["A"]),
                                                        and_list(spec["support_not"]["B"]))
                        if sup.get("no") else "none"),
        "w_not": WORDS.get(len(sup.get("no", [])), "none"),
    }
    if prev:
        vals["prev"] = prev[0]["name"]
    if spec.get("route"):
        routes = [s["route"] for s in systems]
        vals.update({"w_b3": WORDS.get(routes.count("B3"), "none"), "w_ffi": WORDS.get(routes.count("FFI"), "none"),
                     "w_2l": WORDS.get(sum(x.startswith("2L") for x in routes), "none")})

    # a later version's re-grade (ETV, ETV2 "regrade"): which systems keep their published grade on Gaia-independent
    # data
    rg = spec.get("regrade")
    kept_a, kept_b, not_kept = tier_a, tier_b, []
    if rg:
        by_sid = {s["gaia_dr4_source_id"]: s for s in systems}
        regraded = []
        for r in csv.DictReader(io.StringIO(rec.text(rg["csv"]))):
            s = by_sid.get(r["gaia_dr4_source_id"])
            if s is None or s["name"] != r["system"] or s["tier"] != r["tier"] or s in regraded:
                die("%s: %s: the re-grade table does not match the final set" % (key, r["system"]))
            # "kept" or "not kept", with an optional note in brackets ("kept (amplitude shift within the 3-sigma
            # limit)"); kept = the published grade is kept and, with a shift limit, the amplitude moves by no more than
            # that limit
            res = re.fullmatch(r"(kept|not kept)(?: \((.+)\))?", r["gaia_free_result"])
            want = r["gaia_free_grade"] == r["published_grade"] and (
                "shift_limit" not in rg or abs(float(r["amplitude_shift_sigma"])) <= rg["shift_limit"])
            if res is None or (res.group(1) == "kept") != want:
                die("%s: %s: unexpected re-grade %s / %s" % (key, r["system"], r["gaia_free_grade"],
                                                             r["gaia_free_result"]))
            s.update({"gaia_free_grade": r["gaia_free_grade"], "gaia_free_result": res.group(1)})
            more = [res.group(2)] if res.group(2) else []
            if "shift_limit" in rg:
                s["amplitude_shift_sigma"] = r["amplitude_shift_sigma"]
                if res.group(1) == "not kept" and r["gaia_free_grade"] == r["published_grade"]:
                    more.append("amplitude shift %s sigma" % r["amplitude_shift_sigma"])
            s["printed"]["recheck"] = "%s (%s)" % (res.group(1), "; ".join([r["gaia_free_grade"]] + more))
            s["source"] += " and %s (row %s)" % (rec.src(rg["csv"]), s["gaia_dr4_source_id"])
            regraded.append(s)
        unaffected = [s for s in systems if s not in regraded]
        if unaffected and (rg["unaffected_route"] is None
                           or any(s.get("route") != rg["unaffected_route"] for s in unaffected)):
            die("%s: a system missing from the re-grade table is not an %s system" % (key, rg["unaffected_route"]))
        for s in unaffected:
            s["gaia_free_result"] = "not affected"
            s["printed"]["recheck"] = "not affected (%s)" % rg["unaffected_route"]
        kept_a = [s for s in tier_a if s["gaia_free_result"] != "not kept"]
        kept_b = [s for s in tier_b if s["gaia_free_result"] != "not kept"]
        not_kept = [s for s in systems if s["gaia_free_result"] == "not kept"]
        vals.update({
            "record": FILE_RECORDS[key]["record"],
            "n_a_kept": str(len(kept_a)), "n_b_kept": str(len(kept_b)), "n_not_kept": str(len(not_kept)),
            "w_not_kept": WORDS.get(len(not_kept), "none"), "n_unaffected": str(len(unaffected)),
            "n_regraded": str(len(regraded)),
            "w_kept": WORDS.get(sum(s["gaia_free_result"] == "kept" for s in regraded), "none"),
            "kept_remeasured": and_list([s["name"] for s in regraded if s["gaia_free_result"] == "kept"]),
            "kept_a": and_list([s["name"] for s in kept_a]), "kept_b": and_list([s["name"] for s in kept_b]),
            "not_kept_a": and_list([s["name"] for s in not_kept if s["tier"] == "A"]),
            "not_kept_b": and_list([s["name"] for s in not_kept if s["tier"] == "B"])})

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    title = fill(spec["title"])
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    if rec.description is not None:
        for p in spec["desc_phrases"] + (rg["desc_phrases"] if rg else []):
            if flat(fill(p)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(p)))

    # the note's tables as pdftotext reads them: Table 1 column by column, Table 2 row by row for its first columns
    def col(head, k):
        return head + " " + " ".join(s["printed"][k] for s in systems)
    t2 = spec.get("table2") or {"head": "", "fields": [], "cols": []}
    table1 = "Name Gaia DR4 source_id " + " ".join(
        g["label"] + " " + " ".join("%s %s" % (s["name"], s["gaia_dr4_source_id"]) for s in systems
                                    if s["group"] == g["short"]) for g in spec["groups"])
    table2 = t2["head"] + " " + " ".join(
        g["label"] + " " + " ".join(" ".join([s["name"]] + [s["joint_branch"] if k == "branch" else s["printed"][k]
                                                            for k in t2["fields"]])
                                    for s in systems if s["group"] == g["short"]) for g in spec["groups"])
    phrases = [fill(p) for p in spec["pdf_phrases"]]
    if spec.get("row_pdf"):
        phrases += row_phrases
    else:
        phrases += [table1, col("Pin (d)", "p_in_d"), col("Pout (d)", "p_out_d"), col("A (s)", "a_s"), table2] + [
            col(head, k) for head, k in t2["cols"]]
    checked = pdf_phrases(rec, spec["pdf"], phrases, {}, render)

    fs = spec["figure"]
    fig = rec.path(fs["file"]).read_bytes()
    if len(fig) > fs["max_kb"] * 1024:
        die("%s: figure over %d KB" % (key, fs["max_kb"]))
    fig_out = HERE / "figures" / fs["name"]
    fig_out.parent.mkdir(exist_ok=True)
    fig_out.write_bytes(fig)

    st = STATUS[key]
    ab = tier_a + tier_b
    e = {
        "id": key, "kind": ETV_KIND, "etv": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "; ".join(s["gaia_dr4_source_id"] for s in ab),
        "summary": fill(spec["summary"]) + (fill(rg["summary"]) if rg else ""), "what": fill(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [s["name"] for s in ab],
        # after a re-grade: the systems that keep their confirmation (the others stay in gaia_dr4_source_id)
        "tier_a_source_ids": "; ".join(s["gaia_dr4_source_id"] for s in kept_a),
        "tier_b_source_ids": "; ".join(s["gaia_dr4_source_id"] for s in kept_b),
        "previously_reported_source_ids": "; ".join(s["gaia_dr4_source_id"] for s in prev),
        "n_tier_a": len(kept_a), "n_tier_b": len(kept_b),
    }
    if rec.version:
        e.update({"zenodo_version": rec.version, "earlier_versions": rec.earlier_dois})
    if rg:
        e.update({"not_kept_source_ids": "; ".join(s["gaia_dr4_source_id"] for s in not_kept),
                  "n_not_kept": len(not_kept),
                  "regrade_bullets": [[label, fill(t)] for label, t in rg["bullets"]]})
    if key in ERRATA:
        e["erratum"] = erratum(rec)
    for _label, ekey, tkey in spec["bullets"]:
        e[ekey] = (typo if spec.get("typo") else str)(fill(spec[tkey]))
    e.update({
        "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
        "figure_source": rec.src(fs["file"]) + " (Figure 1 of the note, copied unchanged)",
        "caption": fill(spec["caption"]),
        "systems": systems,
        "sources": {"per_system_values": "%s (printed as the note's Tables 1 and 2 print them; %s)" % (
                        rec.src(spec["csv"]), "checked against the note's text with pdftotext in this run" if checked
                        else "checked with pdftotext only with --render-pdf-figures"),
                    "groups": (rec.src(spec["groups_csv"]) + " (column group; names and order as the note's tables)"
                               if spec.get("groups_csv") else rec.src(spec["csv"]) + " (column tier; photocentre "
                               "groups, names and order as the note's tables)"),
                    "text": "the record's published description (phrases in gen_tables.py %s; %s) and %s" % (
                        spec["name"], "checked against the Zenodo API in this run" if rec.description is not None
                        else "checked only when run online", rec.src("README.md"))},
    })
    if rg:
        e["sources"]["regrade"] = "%s (columns gaia_free_grade, gaia_free_result; counts checked against the record's " \
            "published description, %s)" % (rec.src(rg["csv"]), "online in this run" if rec.description is not None
                                             else "only when run online")
    return e


def typo(s):
    """The description's plain-text "+-" and ">=" as the README prints them."""
    return s.replace(" +- ", " ± ").replace(">= ", "≥ ")


def build_rveph(rec, render):
    """The one entry of the RV-companion record: its TOIs, in the record's order (the note's Table 1)."""
    spec = RVEPH
    key = spec["key"]
    rows = list(csv.DictReader(io.StringIO(rec.text(spec["csv"]))))
    ctl_rows = list(csv.DictReader(io.StringIO(rec.text(spec["controls_csv"]))))
    ctl = {r["toi"]: r for r in ctl_rows}
    num = {r["key"]: r["value"] for r in csv.DictReader(io.StringIO(rec.text(spec["numbers_csv"])))}
    by_toi = {r["toi"]: r for r in rows}
    if len(by_toi) != len(rows) or len({r["gaia_dr4_source_id"] for r in rows}) != len(rows):
        die("%s: the candidate table does not list each TOI once" % key)
    if set(by_toi) & set(ctl):
        die("%s: a control is also a candidate" % key)
    for r in rows:
        t, ms = r["toi"], r["mass_statement_MJ"]
        if spec["classes"].get(r["class"]) != r["tier"]:
            die("%s: %s: class %r is not a tier-%s class" % (key, t, r["class"], r["tier"]))
        if r["tfopwg_disposition"] != "PC":
            die("%s: %s: disposition %s, not PC" % (key, t, r["tfopwg_disposition"]))
        if not t.startswith("TOI-") or r["toi_full"].split(".")[0] != t[4:]:
            die("%s: %s: toi and toi_full disagree" % (key, t))
        if ms.startswith(">= ") != bool(r["lower_limit_reason"]):
            die("%s: %s: a lower limit without its reason, or a reason without a lower limit" % (key, t))
        if (ms == "") != (r["class"] == "large-amplitude SB"):
            die("%s: %s: a mass is quoted for a large-amplitude row, or missing for another row" % (key, t))

    tests = {"LL": lambda r: bool(r["lower_limit_reason"]), "A": lambda r: bool(r["noise_audit"]),
             "B": lambda r: "Binnenfeld+2026 Table 2" in r["prior_context"],
             "K": lambda r: "Kostov+2025" in r["prior_context"]}

    def flags(r):
        return [x for x, _label in spec["flags"] if tests[x](r)]
    tiers = {t: [r for r in rows if r["tier"] == t] for t in "123"}
    cls = {c: [r for r in rows if r["class"] == c] for c in spec["classes"]}
    flagged = {x: [r for r in rows if tests[x](r)] for x, _label in spec["flags"]}
    if any(bool(r["gaia_transit_P_d"]) != tests["B"](r) for r in rows) or len(flagged["B"]) != 3:
        die("%s: the Binnenfeld Table 2 rows are not the three with a Gaia transit-pipeline period" % key)
    dphi = [float(r["dphi_free_cycles"]) for r in rows]
    rank = [int(r["periodogram_rank"]) for r in rows]
    counted = {"Npost": len(rows), "NtierOne": len(tiers["1"]), "NtierTwo": len(tiers["2"]),
               "NtierThree": len(tiers["3"]), "Nlms": len(cls["low-mass-star EB"]),
               "Nlmsll": len(cls["low-mass-star EB (lower limit)"]), "Nfp": len(cls["diluted stellar EB"]),
               "Nsb": len(cls["large-amplitude SB"]), "Nll": len(flagged["LL"]), "NauditRone": len(flagged["A"]),
               "MaxAbsDphi": "%.3f" % max(abs(x) for x in dphi), "MaxRank": max(rank), "NrankOne": rank.count(1)}
    if sorted(counted) != sorted(spec["count_keys"]):
        die("%s: the counted keys are not RVEPH count_keys" % key)
    for k, v in counted.items():
        if num.get(k) != str(v):
            die("%s: %s is %s in %s but %s in the candidate table" % (key, k, num.get(k), spec["numbers_csv"], v))
    if {r["toi"] for r in tiers["1"]} != set(spec["t1"].values()) or {r["toi"] for r in tiers["2"]} != set(spec["t2"]):
        die("%s: tiers 1 and 2 are not %s and %s" % (key, sorted(spec["t1"].values()), spec["t2"]))
    if any(spec["ctl"][k] not in ctl for k in spec["ctl"]):
        die("%s: a control quoted in the text is not in %s" % (key, spec["controls_csv"]))
    cb, cl, cn = (ctl[spec["ctl"][k]] for k in ("bd", "lambert", "binnenfeld"))
    if float(cl["K_diff_sigma"]) <= 0:
        die("%s: %s is not high against its published K" % (key, cl["toi"]))

    def f2(s):
        return "%.2f" % float(s)

    def thou(s):
        return "{:,}".format(int(s))

    def names(rs):
        return ", ".join(r["toi"] for r in rs)
    t1l, t1b = by_toi[spec["t1"]["limit"]], by_toi[spec["t1"]["bd_mass"]]
    t2a, t2b = (by_toi[t] for t in spec["t2"])
    vals = {
        "n_post": str(len(rows)), "n1": str(len(tiers["1"])), "n2": str(len(tiers["2"])), "n3": str(len(tiers["3"])),
        "t1_limit": t1l["toi"], "t1_limit_m": t1l["mass_statement_MJ"],
        "t1_bd": t1b["toi"], "t1_bd_m": t1b["mass_statement_MJ"].split(" ")[0],
        "t1_bd_radius": "depth-implied radius %s RJ, below the BD radius range" % t1b["R_depth_RJ"],
        "t2a": t2a["toi"], "t2a_m": t2a["mass_statement_MJ"][3:], "t2b": t2b["toi"],
        "t2b_m": t2b["mass_statement_MJ"][3:], "t2_ll": "%s, %s" % (t2a["toi"], t2b["toi"]),
        "lms": names(cls["low-mass-star EB"]), "lmsll": names(cls["low-mass-star EB (lower limit)"]),
        "fp": names(cls["diluted stellar EB"]), "sb": names(cls["large-amplitude SB"]),
        "max_dphi": counted["MaxAbsDphi"], "max_rank": str(counted["MaxRank"]),
        "c_bd": cb["toi"], "c_bd_k": f2(cb["K_kms"]), "c_bd_e": f2(cb["K_err_kms"]), "c_bd_p": cb["K_published_kms"],
        "c_l": cl["toi"], "c_l_k": f2(cl["K_kms"]), "c_l_e": f2(cl["K_err_kms"]), "c_l_p": cl["K_published_kms"],
        "c_l_pe": cl["K_published_err_kms"], "c_l_sig": cl["K_diff_sigma"],
        "c_b": cn["toi"], "c_b_k": f2(cn["K_kms"]), "c_b_p": cn["K_published_kms"],
        "dk_n": num["DkN"], "dk_med": num["DkMed"], "dk_medc": num["DkMedc"], "dk_nc": num["DkNc"],
        "gone_trials": thou(num["GoneTrials"]), "gone_rate": num["GoneRate"], "g2b_n": thou(num["GtwobN"]),
        "g2b_rate": num["GtwobRate"], "rec_pct": num["RecPct"], "n_rows": thou(num["NTrows"]),
        "n_graded": thou(num["Ngraded"]), "n_det": thou(num["Ndetected"]), "n_leads": thou(num["Nleads"]),
        "n_expfalse": num["Nexpfalseleads"], "b_list": and_list([r["toi"] for r in flagged["B"]]),
        "ctl_list": ", ".join(r["toi"] for r in ctl_rows),
    }
    unrefit = [(r["toi"], re.search(r"own cell has (\d) stars \(not re-evaluable\)", r["noise_audit"]))
               for r in flagged["A"]]
    unrefit = [(t, m.group(1)) for t, m in unrefit if m]
    if len(unrefit) != 1 or int(unrefit[0][1]) >= 3:
        die("%s: the audited rows that could not be refitted are %s" % (key, unrefit))
    vals["a_unrefit"], vals["a_unrefit_n"] = unrefit[0]
    if "(%s)" % vals["t1_bd_radius"] not in t1b["statement"]:
        die("%s: %s: the radius phrase is not in its record statement" % (key, t1b["toi"]))
    for x, label in spec["flags"]:
        note = {"LL": "lower_limit_reason", "A": "noise_audit"}.get(x)
        vals["f_" + x] = "%s, %s: %s" % (x, label, and_list(
            ["%s (%s)" % (r["toi"], r[note]) if note else r["toi"] for r in flagged[x]]))

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    for k in ("tier1", "tier2", "tier3", "checks", "controls", "binnenfeld"):  # pieces of the description
        vals[k] = fill(spec[k])
    title = fill(spec["title"])
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    for t in spec["anchors"] + ["| `%s` | the fit for TOIs with published or reported orbits ({ctl_list}) |"
                                % spec["controls_csv"]]:
        if flat(fill(t)) not in rec.flat["README.md"]:
            die("%s: phrase not in the published README.md: %r" % (key, fill(t)))
    if rec.description is not None:
        for p in spec["desc_phrases"]:
            if flat(fill(p)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(p)))

    def printed(r):
        ms = r["mass_statement_MJ"]
        return {"p_d": "%.4f" % float(r["P_d"]), "k": "%s ± %s" % (f2(r["K_kms"]), f2(r["K_err_kms"])),
                "s": "%.1f" % float(r["S_best"]), "dphi": "%+.3f" % float(r["dphi_free_cycles"]),
                "m1": f2(r["M1_msun"]), "m2": ("≥ " + ms[3:]) if ms.startswith(">= ") else (ms or "–"),
                "flags": ",".join(flags(r))}
    tois = [{**{c: r[c] for c in RVEPH_COLS}, "flags": flags(r), "printed": printed(r),
             "source": "%s (row %s)" % (rec.src(spec["csv"]), r["toi"])} for r in rows]
    # the note's Table 1 as pdftotext reads it, row by row; Table 2 up to its published / reported column
    table1 = " ".join(" ".join([r["tier"], r["toi"][4:], r["tic_id"], p["p_d"], r["n_epochs"], p["k"], p["s"],
                                p["dphi"], r["periodogram_rank"], p["m1"], p["m2"]] + ([p["flags"]] if p["flags"] else []))
                      for r, p in ((r, printed(r)) for r in rows))
    table2 = ["%s %.4f %s %s ± %s %.1f %+.3f %s %.0f " % (
        c["toi"][4:], float(c["P_d"]), c["n_epochs"], f2(c["K_kms"]), f2(c["K_err_kms"]), float(c["S_best"]),
        float(c["dphi_free_cycles"]), c["periodogram_rank"], float(c["m2sini_MJ"])) for c in ctl_rows]
    checked = pdf_phrases(rec, spec["pdf"], spec["pdf_phrases"] + [table1] + table2, {}, render)

    st = STATUS[key]
    return {
        "id": key, "kind": RVEPH_KIND, "rveph": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "; ".join(r["gaia_dr4_source_id"] for r in rows),
        "tic_ids": "; ".join(r["tic_id"] for r in rows), "tiers": "; ".join(r["tier"] for r in rows),
        "summary": fill(spec["summary"]), "what": spec["what"],
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [r["toi"] for r in rows], "n_tois": len(rows), "n_tiers": [len(tiers[t]) for t in "123"],
        "systems_text": typo(fill(spec["systems"])).rstrip("."), "new": spec["new"],
        "earlier_mentions": spec["not_new"],
        "controls": typo(fill(spec["controls_text"])).replace("). For ", "); for "), "main_caveat": fill(spec["caveat"]),
        "flags": fill(spec["flags_text"]), "legend": fill(spec["legend"]), "erratum": erratum(rec),
        "note_added": note_added(rec), "note_mark": NOTES_ADDED[rec.key].get("mark", {}),
        "note_in_csv": NOTES_ADDED[rec.key].get("in_csv", False),
        "tois": tois,
        "controls_not_entries": [dict(c, source="%s (row %s)" % (rec.src(spec["controls_csv"]), c["toi"]))
                                 for c in ctl_rows],
        "sources": {"per_toi_values": "%s (printed as the note's Table 1 prints them; %s)" % (
                        rec.src(spec["csv"]), "checked against the note's text with pdftotext in this run" if checked
                        else "checked with pdftotext only with --render-pdf-figures"),
                    "controls": rec.src(spec["controls_csv"]) + " (quoted in the text; not entries of this list)",
                    "counts": rec.src(spec["numbers_csv"]) + " (the row counts checked against the candidate table)",
                    "text": "the record's published description (phrases in gen_tables.py RVEPH; %s) and %s" % (
                        "checked against the Zenodo API in this run" if rec.description is not None else
                        "checked only when run online", rec.src("README.md"))},
    }


def build_rvephadd(rec, render):
    """The one entry of the addendum to the RV-companion record: its six TOIs, in the record's order."""
    spec = RVEPHADD
    key = spec["key"]
    rows = list(csv.DictReader(io.StringIO(rec.text(spec["csv"]))))
    num = {r["key"]: r["value"] for r in csv.DictReader(io.StringIO(rec.text(spec["numbers_csv"])))}
    by_toi = {r["toi"]: r for r in rows}
    if len(by_toi) != len(rows) or len({r["gaia_dr4_source_id"] for r in rows}) != len(rows):
        die("%s: the candidate table does not list each TOI once" % key)
    if set(by_toi) != set(spec["kq"]):
        die("%s: the TOIs are %s, not %s" % (key, sorted(by_toi), sorted(spec["kq"])))
    for r in rows:
        t, ms = r["toi"], r["mass_statement_MJ"]
        if r["tfopwg_disposition"] != "PC":
            die("%s: %s: disposition %s, not PC" % (key, t, r["tfopwg_disposition"]))
        if r["toi_full"].split(".")[0] != t[4:]:
            die("%s: %s: toi and toi_full disagree" % (key, t))
        if ms.startswith(">= ") != bool(r["lower_limit_reason"]) or (ms != "") != (t == spec["lead"]):
            die("%s: %s: a mass or a lower-limit reason where the record gives none, or the reverse" % (key, t))
        k, e = spec["kq"][t]
        if abs(abs(float(r["K_kms"])) - float(k)) > 0.06 or abs(float(r["K_err_kms"]) - float(e)) > 0.06:
            die("%s: %s: K %s +- %s in the table is not the description's %s +- %s" % (
                key, t, r["K_kms"], r["K_err_kms"], k, e))
    tests = {"LL": lambda r: bool(r["lower_limit_reason"]), "AP": lambda r: r["class"].startswith("anti-phase"),
             "EC": lambda r: "ephemeris corrected post hoc" in r["statement"],
             "PH": lambda r: "POST HOC" in r["class"], "K": lambda r: "Kostov+2025" in r["prior_context"]}

    def flags(r):
        return [x for x, _label in spec["flags"] if tests[x](r)]
    tiers = {t: [r for r in rows if r["tier"] == t] for t in "23"}
    flagged = {x: [r["toi"] for r in rows if tests[x](r)] for x, _label in spec["flags"]}
    counted = {"Nadded": len(rows), "NaddTierTwo": len(tiers["2"]), "NaddTierThree": len(tiers["3"]),
               "NaddAnti": len(flagged["AP"]), "NaddPostHoc": len(flagged["PH"])}
    if sorted(counted) != sorted(spec["count_keys"]) or len(tiers["2"]) + len(tiers["3"]) != len(rows):
        die("%s: the counted keys are not RVEPHADD count_keys" % key)
    for k, v in counted.items():
        if num.get(k) != str(v):
            die("%s: %s is %s in %s but %s in the candidate table" % (key, k, num.get(k), spec["numbers_csv"], v))
    if [r["toi"] for r in tiers["2"]] != [spec["lead"]] or flagged["AP"] != spec["anti"] + [spec["softened"]] \
            or flagged["PH"] != [spec["posthoc"]] or flagged["EC"] != ["TOI-346"]:
        die("%s: the tiers and flags are not those quoted in the text" % key)
    kq = spec["kq"]
    lead = by_toi[spec["lead"]]
    vals = {"n": str(len(rows)), "n_words": "six", "lead": spec["lead"],
            "lead_k": kq[spec["lead"]][0], "lead_e": kq[spec["lead"]][1],
            "lead_m": lead["mass_statement_MJ"], "anti_list": and_list(spec["anti"]),
            "anti_k": "%s +- %s, %s +- %s and %s +- %s km/s" % tuple(x for t in spec["anti"] for x in kq[t]),
            "soft": spec["softened"], "soft_k": kq[spec["softened"]][0], "soft_e": kq[spec["softened"]][1],
            "ph": spec["posthoc"], "ph_k": kq[spec["posthoc"]][0], "ph_e": kq[spec["posthoc"]][1]}
    if num["Nadded"] != "6" or num["VoneNpost"] != "26" or num["VoneNheldTOI"] != "10":
        die("%s: the counts quoted in the text (6 of 10 held, 26 in the parent) are not those of %s" % (
            key, spec["numbers_csv"]))

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    for k, t in spec["pieces"].items():
        vals[k] = fill(t)
    title = fill(spec["title"])
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    for t in spec["anchors"]:
        if flat(fill(t)) not in rec.flat["README.md"]:
            die("%s: phrase not in the published README.md: %r" % (key, fill(t)))
    if rec.description is not None:
        for p in spec["desc_phrases"]:
            if flat(fill(p)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(p)))

    def printed(r):
        ms = r["mass_statement_MJ"]
        return {"p_d": "%.4f" % float(r["P_d"]), "k": "%.2f ± %.2f" % (float(r["K_kms"]), float(r["K_err_kms"])),
                "s": "%.1f" % float(r["S_best"]), "dphi": "%+.3f" % float(r["dphi_free_cycles"]),
                "m1": "%.2f" % float(r["M1_msun"]), "m2": ("≥ " + ms[3:]) if ms.startswith(">= ") else "–",
                "flags": ",".join(flags(r))}
    tois = [{**{c: r[c] for c in RVEPH_COLS}, "flags": flags(r), "printed": printed(r),
             "source": "%s (row %s)" % (rec.src(spec["csv"]), r["toi"])} for r in rows]
    # the note's Table 1 as pdftotext reads it, row by row
    table1 = ["%s %s %s %s %s %s %s %s %s %s %s %s" % (
        r["tier"], r["toi"][4:], r["tic_id"], p["p_d"], r["n_epochs"], p["k"], p["s"], p["dphi"],
        r["periodogram_rank"], p["m1"], p["m2"], p["flags"]) for r, p in ((r, printed(r)) for r in rows)]
    checked = pdf_phrases(rec, spec["pdf"], spec["pdf_phrases"] + table1, {}, render)

    st = STATUS[key]
    return {
        "id": key, "kind": RVEPHADD_KIND, "rvephadd": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "; ".join(r["gaia_dr4_source_id"] for r in rows),
        "tic_ids": "; ".join(r["tic_id"] for r in rows), "tiers": "; ".join(r["tier"] for r in rows),
        "summary": fill(spec["summary"]), "what": spec["what"],
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [r["toi"] for r in rows], "n_tois": len(rows), "n_tiers": [len(tiers[t]) for t in "23"],
        "systems_text": typo(fill(spec["systems"])).rstrip("."), "new": spec["new"],
        "earlier_mentions": spec["not_new"], "main_caveat": spec["caveat"],
        "flags": "; ".join("%s, %s: %s" % (x, label, ", ".join(flagged[x])) for x, label in spec["flags"]),
        "legend": spec["legend"], "erratum": erratum(rec), "note_added": note_added(rec), "tois": tois,
        "sources": {"per_toi_values": "%s (printed as the note's Table 1 prints them; %s)" % (
                        rec.src(spec["csv"]), "checked against the note's text with pdftotext in this run" if checked
                        else "checked with pdftotext only with --render-pdf-figures"),
                    "counts": rec.src(spec["numbers_csv"]) + " (the row counts checked against the candidate table)",
                    "text": "the record's published description (phrases in gen_tables.py RVEPHADD; %s) and %s" % (
                        "checked against the Zenodo API in this run" if rec.description is not None else
                        "checked only when run online", rec.src("README.md"))},
    }


def erratum(rec):
    """The erratum note of a record (ERRATA), its phrases checked against the published description when online."""
    er = ERRATA[rec.key]
    if rec.description is not None:
        for p in er["desc_phrases"]:
            if flat(p) not in rec.description:
                die("%s: erratum phrase not in the published description: %r" % (rec.key, p))
    return er["note"]


def note_added(rec):
    """A note added to a record's published description (NOTES_ADDED), its phrases checked when online."""
    na = NOTES_ADDED[rec.key]
    if rec.description is not None:
        for p in na["desc_phrases"]:
            if flat(p) not in rec.description:
                die("%s: added-note phrase not in the published description: %r" % (rec.key, p))
    return na["note"]


def build_rvephadd2(rec, render):
    """The one entry of the second addendum to the RV-companion record: one TOI."""
    spec = RVEPHADD2
    key = spec["key"]
    rows = list(csv.DictReader(io.StringIO(rec.text(spec["csv"]))))
    num = {r["key"]: r["value"] for r in csv.DictReader(io.StringIO(rec.text(spec["numbers_csv"])))}
    if len(rows) != 1:
        die("%s: the record row table has %d rows, not 1" % (key, len(rows)))
    r = rows[0]
    if r["tfopwg_disposition"] != "PC" or r["verdict"] != "ONE-ORBIT":
        die("%s: disposition %s, verdict %s" % (key, r["tfopwg_disposition"], r["verdict"]))
    if r["gaia_dr3_source_id"] != r["gaia_dr4_source_id"] or r["toi_full"].split(".")[0] != r["toi"][4:]:
        die("%s: the Gaia DR3/DR4 ids or the TOI names disagree" % key)
    toi_full = "TOI-" + r["toi_full"]

    def hund(s):
        return str(Decimal(s) * 100)
    # each numbers.csv value used, against the record row: (row value, decimals as the note prints it)
    tie = {"Pa": (r["P_d"], 3), "Pafive": (r["P_d"], 5), "Ka": (r["K_kms"], 2), "sKa": (r["K_err_kms"], 2),
           "Nep": (r["n_epochs"], 0), "Nnull": (r["n_null"], 0), "Tspan": (r["T_span_d"], 0),
           "Gam": (r["gamma_kms"], 1), "sGam": (r["gamma_err_kms"], 1),
           "Mmed": (r["m2sini_MJ_median"], 0), "Mlo": (r["m2sini_MJ_16"], 0), "Mhi": (r["m2sini_MJ_84"], 0),
           "MFL": (r["m2sini_MJ_FLAME"], 0), "MfixLo": (r["m2sini_MJ_fixed_phase_TIC"], 0),
           "MfixHi": (r["m2sini_MJ_fixed_phase_FLAME"], 0), "MoneTIC": (r["M1_TIC_msun"], 2),
           "sMoneTIC": (r["M1_TIC_err_msun"], 2), "MoneFL": (r["M1_FLAME_msun"], 2), "Eeight": (r["e84_A"], 1),
           "Pdpac": (r["dpac_sb1_P_d"], 3), "TrRV": (r["tres_rv_kms"], 2), "RecEight": (hund(r["recall_K8"]), 0)}
    for k, (v, dp) in tie.items():
        if num.get(k) != rnd(v, dp):
            die("%s: %s is %s in %s but %s in the record row" % (key, k, num.get(k), spec["numbers_csv"], rnd(v, dp)))
    if "recall_K%s" % num["KinjEight"] not in r:
        die("%s: no recall column for K = %s km/s in the record row" % (key, num["KinjEight"]))
    fars = [float(r[c]) for c in ("FAR_A_nominal", "FAR_A_errors_x1p5", "FAR_A_free_jitter")]
    if max(fars) > float(num["FARa"]) or float(num["FARa"]) != 1 / int(r["n_null"]):
        die("%s: the FAR of orbit A is not <= %s (1 / %s nulls) in every noise variant" % (key, num["FARa"], r["n_null"]))
    vals = dict(num, toi_full=toi_full, tic=r["tic_id"], gaia=r["gaia_dr4_source_id"], csv=spec["csv"],
                Nnull_c="{:,}".format(int(num["Nnull"])), Tspan_c="{:,}".format(int(num["Tspan"])))

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    title = fill(spec["title"])
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    for t in spec["anchors"]:
        if flat(fill(t)) not in rec.flat["README.md"]:
            die("%s: phrase not in the published README.md: %r" % (key, fill(t)))
    if rec.description is not None:
        for p in spec["desc_phrases"]:
            if flat(fill(p)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(p)))
    checked = pdf_phrases(rec, spec["pdf"], [fill(p) for p in spec["pdf_phrases"]], {}, render)
    printed = {"p_d": num["Pafive"], "n_epochs": num["Nep"], "k": "%s ± %s" % (num["Ka"], num["sKa"]),
               "m2_tic": "%s (%s-%s)" % (num["Mmed"], num["Mlo"], num["Mhi"]), "m2_flame": num["MFL"]}

    st = STATUS[key]
    return {
        "id": key, "kind": RVEPHADD2_KIND, "rvephadd2": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": r["gaia_dr4_source_id"], "tic_ids": r["tic_id"],
        "summary": fill(spec["summary"]), "what": fill(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [toi_full], "period_days": num["Pafive"],
        "systems_text": typo(fill(spec["systems"])).rstrip("."), "new": spec["new"],
        "earlier_mentions": fill(spec["not_new"]), "main_caveat": fill(spec["caveat"]),
        "legend": fill(spec["legend"]),
        "toi": {**r, "printed": printed, "source": rec.src(spec["csv"])},
        "sources": {"values": "%s (as the note prints them; each one checked against %s; the quoted cells %s)" % (
                        rec.src(spec["numbers_csv"]), rec.src(spec["csv"]),
                        "checked against the note's text with pdftotext in this run" if checked
                        else "checked with pdftotext only with --render-pdf-figures"),
                    "text": "the record's published description (phrases in gen_tables.py RVEPHADD2; %s) and %s" % (
                        "checked against the Zenodo API in this run" if rec.description is not None else
                        "checked only when run online", rec.src("README.md"))},
    }


def galactic_b(ra, dec):
    """Galactic latitude (deg) of an ICRS position (deg); the north Galactic pole at RA 192.85948, Dec 27.12825."""
    ra, dec, ra_p, dec_p = (math.radians(x) for x in (ra, dec, 192.85948, 27.12825))
    return math.degrees(math.asin(math.sin(dec) * math.sin(dec_p)
                                  + math.cos(dec) * math.cos(dec_p) * math.cos(ra - ra_p)))


def build_elswr(rec, render):
    """The one entry of the Wolf-Rayet candidates record: its primary and secondary lists, in the record's order."""
    spec = ELSWR
    key = spec["key"]
    rows = list(csv.DictReader(io.StringIO(rec.text(spec["csv"]))))
    side = list(csv.DictReader(io.StringIO(rec.text(spec["side_csv"]))))
    ids = [r["gaia_dr4_source_id"] for r in rows]
    if len(set(ids)) != len(ids) or set(ids) & {r["gaia_dr4_source_id"] for r in side}:
        die("%s: a source_id is repeated in the candidate or side lists" % key)
    if [r["list"] for r in rows] != sorted((r["list"] for r in rows), key=spec["lists"].index):
        die("%s: the candidates are not in list order (primary, then secondary)" % key)
    by_list = {k: [r for r in rows if r["list"] == k] for k in spec["lists"]}
    if sum(len(v) for v in by_list.values()) != len(rows):
        die("%s: a candidate is on no list %s" % (key, spec["lists"]))
    if [r["gaia_dr4_source_id"] for r in by_list["primary"]] != spec["primary_ids"]:
        die("%s: the primary list is not %s" % (key, spec["primary_ids"]))
    for r in rows:
        if r["label"] not in ("wC", "wN") or r["ir_faherty"] != "pass":
            die("%s: %s has label %s, IR %s" % (key, r["gaia_dr4_source_id"], r["label"], r["ir_faherty"]))
        if abs(Decimal(r["p_wc"]) + Decimal(r["p_wn"]) - Decimal(r["p_wr"])) > Decimal("0.011"):
            die("%s: %s: pWC + pWN is not P_WR" % (key, r["gaia_dr4_source_id"]))
        if Decimal(r["p_wr"]) < Decimal("0.60") or Decimal(r["phot_g_mean_mag"]) >= Decimal("17.65"):
            die("%s: %s is outside the selection (P_WR >= 0.60, G < 17.65)" % (key, r["gaia_dr4_source_id"]))
        if bool(r["followup_priority"]) != (r["list"] == "primary"):
            die("%s: %s: a follow-up priority is given outside the primary list" % (key, r["gaia_dr4_source_id"]))
        if r["xray_match"] and not r["xray_match"].startswith("Swift LSXPS "):
            die("%s: %s: unexpected X-ray match %r" % (key, r["gaia_dr4_source_id"], r["xray_match"]))
        b = galactic_b(float(r["ra_deg"]), float(r["dec_deg"]))
        if abs(b) >= spec["max_abs_b_deg"]:
            die("%s: %s lies at b = %.2f deg" % (key, r["gaia_dr4_source_id"], b))
    sides = {k: [r for r in side if r["list"] == k] for k in spec["side_lists"]}
    if sum(len(v) for v in sides.values()) != len(side):
        die("%s: a side-list source is on no list %s" % (key, spec["side_lists"]))
    nv_sel = [r for r in sides["not_vetted"] if r["reason"].startswith("Unchecked at the selection stage")]
    nv_faint = [r for r in sides["not_vetted"] if r["reason"].startswith("Outside the validated magnitude range")]
    if len(nv_sel) != 1 or len(nv_sel) + len(nv_faint) != len(sides["not_vetted"]):
        die("%s: the not-vetted side list is not 1 unchecked at selection plus faint sources" % key)
    for r in nv_faint:
        if not Decimal("17.65") <= Decimal(r["phot_g_mean_mag"]) < Decimal("18.25"):
            die("%s: %s is not at 17.65 <= G < 18.25" % (key, r["gaia_dr4_source_id"]))
    prio = sorted({r["followup_priority"] for r in by_list["primary"]})
    if len(prio) != 2:
        die("%s: the primary list has %d follow-up priorities, not 2" % (key, len(prio)))

    def ids_of(rs):
        return and_list([r["gaia_dr4_source_id"] for r in rs])
    n = {k: len(v) for k, v in by_list.items()}
    vals = {
        "n_cand": str(len(rows)), "n_prim": str(n["primary"]), "n_sec": str(n["secondary"]),
        "Prim_w": WORDS[n["primary"]].capitalize(), "sec_w": WORDS[n["secondary"]],
        "n_wc": str(sum(r["label"] == "wC" for r in rows)), "n_wn": str(sum(r["label"] == "wN" for r in rows)),
        "n_kept": str(len(rows) + len(sides["not_advanced"])), "n_na": str(len(sides["not_advanced"])),
        "n_na_w": WORDS[len(sides["not_advanced"])], "n_listed": str(len(sides["known_listed"])),
        "n_unch": str(len(sides["unchecked"])), "n_rem": str(len(sides["removed_by_rule"])),
        "n_nv": str(len(sides["not_vetted"])), "n_nv_faint": str(len(nv_faint)), "n_side": str(len(side)),
        "nv_sel_id": nv_sel[0]["gaia_dr4_source_id"], "nv_sel_g": rnd(nv_sel[0]["phot_g_mean_mag"], 2),
        "nv_sel_p": rnd(nv_sel[0]["p_wr"], 2),
        "ids_na": ids_of(sides["not_advanced"]), "ids_listed": ids_of(sides["known_listed"]),
        "ids_unch": ids_of(sides["unchecked"]), "ids_rem": ids_of(sides["removed_by_rule"]),
        "prio_first": ids_of([r for r in by_list["primary"] if r["followup_priority"] == prio[0]]),
        "prio_next": ids_of([r for r in by_list["primary"] if r["followup_priority"] == prio[1]]),
        "csv": spec["csv"], "side_csv": spec["side_csv"], "caption": spec["caption"],
    }

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    title = fill(spec["title"])
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    for t in spec["anchors"]:
        if flat(fill(t)) not in rec.flat["README.md"]:
            die("%s: phrase not in the published README.md: %r" % (key, fill(t)))

    dash = "–"
    cands = []
    for r in rows:
        printed = {"ra": rnd(r["ra_deg"], 4), "dec": "%s%s" % ("" if r["dec_deg"].startswith("-") else "+",
                                                                rnd(r["dec_deg"], 4)),
                   "g": rnd(r["phot_g_mean_mag"], 2),
                   "p_wr": "%s (%s/%s)" % (rnd(r["p_wr"], 2), rnd(r["p_wc"], 2), rnd(r["p_wn"], 2)),
                   "xray": r["xray_match"].split()[1] if r["xray_match"] else dash,
                   "prio": r["followup_priority"] or dash}
        cands.append({**r, "printed": printed, "source": "%s (row %s)" % (rec.src(spec["csv"]), r["gaia_dr4_source_id"]),
                      "description_line": "%s | %s | G %s | %s %s f%s" % (
                          r["gaia_dr4_source_id"],
                          sexagesimal(float(r["ra_deg"]), float(r["dec_deg"]), 2, 1).replace(":", " "),
                          printed["g"], r["label"], rnd(r["p_wr"], 2), r["classlabel_flag"])})
    if rec.description is not None:
        for p in spec["desc_phrases"]:
            if flat(fill(p)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(p)))
        for c in cands:  # each candidate's line of the description (position, G, label, P_WR, flag)
            if c["description_line"] not in rec.description:
                die("%s: not in the published description: %r" % (key, c["description_line"]))
        for k in ("not_advanced", "known_listed", "unchecked"):
            for r in sides[k]:
                p = "%s (G %s, %s %s" % (r["gaia_dr4_source_id"], rnd(r["phot_g_mean_mag"], 2), r["label"],
                                         rnd(r["p_wr"], 2))
                if p not in rec.description:
                    die("%s: side-list source not in the published description: %r" % (key, p))
        for r in sides["removed_by_rule"]:
            if r["gaia_dr4_source_id"] not in rec.description:
                die("%s: removed source %s not in the published description" % (key, r["gaia_dr4_source_id"]))

    # version 2: the SPHEREx look at the primary candidates with the WC-like XP pattern (phrases checked against the
    # version-2 README and, online, the version-2 description)
    v2 = spec["v2"]
    wc_like = [r["gaia_dr4_source_id"] for r in by_list["primary"] if r["xp_wc_pattern_posthoc"] == "yes"]
    if sorted(wc_like) != sorted(v2["ids"].values()):
        die("%s: the primary candidates with the WC-like XP pattern are %s, not %s" % (key, wc_like, v2["ids"]))
    v2vals = dict(v2["ids"], wc_ids=and_list(wc_like), doi=rec.doi)

    def v2fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: v2vals[mm.group(1)], t)
    for t in v2["readme_phrases"]:
        if flat(v2fill(t)) not in rec.flat[v2["readme"]]:
            die("%s: phrase not in the published %s: %r" % (key, v2["readme"], v2fill(t)))
    if rec.description is not None:
        for t in v2["desc_phrases"]:
            if flat(v2fill(t)) not in rec.description:
                die("%s: version-2 phrase not in the published description: %r" % (key, v2fill(t)))

    # the note's Table 1 as pdftotext reads it: each list's header, then its rows
    def row_text(c):
        p = c["printed"]
        return " ".join([c["gaia_dr4_source_id"], p["ra"], p["dec"], p["g"], c["label"], p["p_wr"],
                         c["classlabel_flag"], c["ir_faherty"], p["xray"], c["dr3_xp"], c["xp_wc_pattern_posthoc"],
                         p["prio"]])
    table1 = " ".join(spec["list_heads"][k].format(n=n[k]) + " " + " ".join(row_text(c) for c in cands
                                                                            if c["list"] == k)
                      for k in spec["lists"])
    checked = pdf_phrases(rec, spec["pdf"], [fill(p) for p in spec["pdf_phrases"]] + [table1], {}, render)

    fs = spec["figure"]
    fig = rec.path(fs["file"]).read_bytes()
    if len(fig) > fs["max_kb"] * 1024:
        die("%s: figure over %d KB" % (key, fs["max_kb"]))
    fig_out = HERE / "figures" / fs["name"]
    fig_out.parent.mkdir(exist_ok=True)
    fig_out.write_bytes(fig)

    st = STATUS[key]
    return {
        "id": key, "kind": ELSWR_KIND, "elswr": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "; ".join(ids),
        "tiers": "; ".join(r["list"] for r in rows),
        "summary": fill(spec["summary"]) + v2fill(v2["summary"]), "what": fill(spec["what"]),
        "zenodo_version": rec.version, "earlier_versions": rec.earlier_dois,
        "version_2": v2fill(v2["line"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "n_candidates": len(rows), "n_primary": n["primary"], "n_secondary": n["secondary"],
        "systems_text": typo(fill(spec["candidates"])), "new": fill(spec["new"]),
        "earlier_mentions": spec["not_new"], "controls": fill(spec["controls"]), "main_caveat": fill(spec["caveat"]),
        "side_lists": typo(fill(spec["side"])), "legend": fill(spec["legend"]),
        "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
        "figure_source": rec.src(fs["file"]) + " (Figure 1 of the note, copied unchanged)",
        "caption": spec["caption"],
        "candidates": cands,
        "side_list_sources_not_entries": [
            {"gaia_dr4_source_id": r["gaia_dr4_source_id"], "list": r["list"],
             "source": "%s (row %s)" % (rec.src(spec["side_csv"]), r["gaia_dr4_source_id"])} for r in side],
        "sources": {"per_candidate_values": "%s (printed as the note's Table 1 prints them; %s)" % (
                        rec.src(spec["csv"]), "checked against the note's text with pdftotext in this run" if checked
                        else "checked with pdftotext only with --render-pdf-figures"),
                    "side_lists": rec.src(spec["side_csv"]) + " (column list; counts and ids)",
                    "text": "the record's published description (phrases in gen_tables.py ELSWR; %s) and %s" % (
                        "checked against the Zenodo API in this run" if rec.description is not None else
                        "checked only when run online", rec.src("README.md")),
                    "version_2": "%s and the version-2 description (phrases in gen_tables.py ELSWR v2; %s)" % (
                        rec.src(v2["readme"]), "checked against the Zenodo API in this run"
                        if rec.description is not None else "checked only when run online")},
    }


def build_bafe(rec, render):
    """The one entry of the [Ba/Fe] companion-mass record: a population comparison; its systems are not entries."""
    spec = BAFE
    key = spec["key"]
    rows = list(csv.DictReader(io.StringIO(rec.text(spec["csv"]))))
    grp = {k: [r for r in rows if r["group"] == g] for k, g in spec["groups"].items()}
    if sum(len(v) for v in grp.values()) != len(rows):
        die("%s: a row of %s is in no group %s" % (key, spec["csv"], list(spec["groups"].values())))
    for k, rs in grp.items():
        ids = [r["gaia_dr4_source_id"] for r in rs]
        if len(set(ids)) != len(ids):
            die("%s: a source_id is repeated in group %s" % (key, spec["groups"][k]))
        for r in rs:
            if r["m2_range"] not in (spec["window"], spec["low"]):
                die("%s: %s has mass range %r" % (key, r["gaia_dr4_source_id"], r["m2_range"]))
            if (r["m2_range"] == spec["low"]) != (Decimal(r["m2_p50_msun"]) < Decimal("0.45")):
                die("%s: %s: the mass range does not match M2" % (key, r["gaia_dr4_source_id"]))
            if Decimal(r["m2_p50_msun"]) >= Decimal(spec["max_m2_msun"]):
                die("%s: %s has M2 >= %s Msun" % (key, r["gaia_dr4_source_id"], spec["max_m2_msun"]))
            if Decimal(r["period_d"]) > Decimal(spec["max_period_d"]):
                die("%s: %s has P > %s d" % (key, r["gaia_dr4_source_id"], spec["max_period_d"]))
            if (r["subgiant"] == "True") != (Decimal(r["logg"]) < 4):
                die("%s: %s: the subgiant flag is not log g < 4" % (key, r["gaia_dr4_source_id"]))
    if set(r["gaia_dr4_source_id"] for r in grp["b"]) & set(r["gaia_dr4_source_id"] for r in grp["c"]):
        die("%s: a system is in both groups" % key)

    def med(xs, dp):
        return rnd(str(statistics.median(Decimal(x) for x in xs)), dp)

    def pct(n, d):
        return rnd(str(Decimal(n) * 100 / Decimal(d)), 0)

    def count(rs, col, val="True"):
        return sum(r[col] == val for r in rs)
    par = {k: int(v.replace(",", "")) for k, v in spec["parents"].items()}
    frac = {k: Decimal(len(grp[k])) * 100 / par[k] for k in grp}
    low = sorted((r for r in grp["b"] if r["m2_range"] == spec["low"]), key=lambda r: Decimal(r["m2_p50_msun"]))
    if any(r["amrf_class"] != "I" for r in low):
        die("%s: a low-mass [Ba/Fe] >= +1 system is not AMRF class I" % key)
    lg = {k: [r for r in grp[k] if Decimal(r["logg"]) >= 4] for k in grp}
    vals = {"csv": spec["csv"]}
    for k in grp:
        rs = grp[k]
        vals.update({
            "n_" + k: str(len(rs)), "par_" + k: spec["parents"][k], "frac_" + k: rnd(str(frac[k]), 1),
            "sg_" + k: str(count(rs, "subgiant")),
            "med_" + k: med([r["m2_p50_msun"] for r in rs], 3), "ci_" + k: spec["ci"][k],
            "max_" + k: rnd(max((r["m2_p50_msun"] for r in rs), key=Decimal), 3),
            "win_" + k: str(count(rs, "m2_range", spec["window"])),
            "e_" + k: med([r["eccentricity"] for r in rs], 2),
            "round_" + k: pct(sum(Decimal(r["eccentricity"]) < Decimal("0.2") for r in rs), len(rs)),
            "lg_" + k: str(len(lg[k])), "lg_med_" + k: med([r["m2_p50_msun"] for r in lg[k]], 3),
            "dr3_" + k: str(count(rs, "dr3_nss_orbit")), "rekhi_" + k: str(count(rs, "in_rekhi2026")),
            "esc_" + k: str(count(rs, "in_escorza2026")), "yang_" + k: str(count(rs, "in_yang2026")),
            "iddiff_" + k: str(sum(r["gaia_dr3_source_id"] != r["gaia_dr4_source_id"] for r in rs)),
        })
    if vals["yang_b"] != "0" or vals["yang_c"] != "0":
        die("%s: a system is in the table of Yang et al. (2026)" % key)
    vals.update({
        "fac": rnd(str(frac["b"] / frac["c"]), 1), "win_c_pct": pct(vals["win_c"], vals["n_c"]),
        "low_b": str(len(low)), "low_min": rnd(low[0]["m2_p50_msun"], 2), "low_max": rnd(low[-1]["m2_p50_msun"], 2),
        "low_e_min": rnd(min((r["eccentricity"] for r in low), key=Decimal), 2),
        "low_e_max": rnd(max((r["eccentricity"] for r in low), key=Decimal), 2),
        "esc_low_b": str(count(low, "in_escorza2026")),
    })
    vals["caption"] = re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], spec["caption"])

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    title = fill(spec["title"])
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    for t in spec["anchors"]:
        if flat(fill(t)) not in rec.flat["README.md"]:
            die("%s: phrase not in the published README.md: %r" % (key, fill(t)))
    if rec.description is not None:
        for p in spec["desc_phrases"]:
            if flat(fill(p)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(p)))

    # the note's Table 1 (the low-mass [Ba/Fe] >= +1 systems) as pdftotext reads it: its header, then its rows. The
    # note's table code formats its cells with binary-float "%.Nf" (M1 0.835 prints as 0.83), so they are formatted
    # the same way here, not rounded half up.
    def f(s, dp):
        return "%.*f" % (dp, float(s))
    table1 = " ".join([fill(spec["table1_head"])] + [" ".join(
        [r["gaia_dr3_source_id"], f(r["m2_p50_msun"], 2), f(r["m1_galah_msun"], 2), f(r["period_d"], 0),
         f(r["eccentricity"], 2), f(r["logg"], 2), f(r["ba_fe"], 2), r["amrf_class"]]
        + (["yes"] if r["in_escorza2026"] == "True" else [])) for r in low])
    checked = pdf_phrases(rec, spec["pdf"], [fill(p) for p in spec["pdf_phrases"]] + [table1], {}, render)

    fs = spec["figure"]
    fig = rec.path(fs["file"]).read_bytes()
    if len(fig) > fs["max_kb"] * 1024:
        die("%s: figure over %d KB" % (key, fs["max_kb"]))
    fig_out = HERE / "figures" / fs["name"]
    fig_out.parent.mkdir(exist_ok=True)
    fig_out.write_bytes(fig)

    def readme(t):
        return typo(fill(t)).replace("<= ", "≤ ")
    groups = []
    for k, name in (("b", "[Ba/Fe] ≥ +1"), ("c", "control")):
        groups.append({
            "group": name, "csv_group": spec["groups"][k], "parents": vals["par_" + k],
            "with_orbit": "%s (%s%%)" % (vals["n_" + k], vals["frac_" + k]), "subgiants": vals["sg_" + k],
            "median_m2_msun": "%s (%s)" % (vals["med_" + k], vals["ci_" + k]),
            "in_window": vals["win_" + k] + (" (%s%%)" % vals["win_c_pct"] if k == "c" else ""),
            "max_m2_msun": vals["max_" + k], "median_e": vals["e_" + k],
            "median_m2_logg_ge_4_msun": "%s (%s)" % (vals["lg_med_" + k], vals["lg_" + k])})
    st = STATUS[key]
    return {
        "id": key, "kind": BAFE_KIND, "bafe": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "",
        "summary": fill(spec["summary"]), "what": readme(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "n_systems": len(grp["b"]), "n_controls": len(grp["c"]),
        "systems_text": readme(spec["sample"]), "result": readme(spec["result"]), "new": readme(spec["new"]),
        "earlier_mentions": readme(spec["not_new"]), "main_caveat": readme(spec["caveat"]),
        "legend": fill(spec["legend"]), "groups": groups,
        "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
        "figure_source": rec.src(fs["file"]) + " (Figure 1 of the note, copied unchanged)",
        "caption": vals["caption"],
        "values": {k: v for k, v in vals.items() if k not in ("csv", "caption")},
        "sources": {"values": "%s (column group: %s; counts, medians, mass windows, eccentricities and overlaps "
                              "computed from it; the parent counts and the 95%% intervals of the medians are fixed "
                              "text in gen_tables.py BAFE; %s)" % (
                        rec.src(spec["csv"]), " and ".join(spec["groups"].values()),
                        "all checked against the note's text, and its Table 1 row by row, with pdftotext in this run"
                        if checked else "checked with pdftotext only with --render-pdf-figures"),
                    "text": "the record's published description (phrases in gen_tables.py BAFE; %s) and %s" % (
                        "checked against the Zenodo API in this run" if rec.description is not None else
                        "checked only when run online", rec.src("README.md"))},
    }


def binom_sf(k, n, p):
    """P(X >= k) for X ~ Binomial(n, p)."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def clopper_pearson(k, n, a=0.05):
    """The exact (Clopper-Pearson) two-sided 1 - a interval of the binomial share k / n, by bisection."""
    def smallest(f):  # the smallest p in [0, 1] with f(p) true, f monotone
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if f(mid) else (mid, hi)
        return hi
    lo = smallest(lambda p: binom_sf(k, n, p) >= a / 2) if k > 0 else 0.0
    hi = smallest(lambda p: 1 - binom_sf(k + 1, n, p) <= a / 2) if k < n else 1.0
    return lo, hi


def sci(x):
    """A p-value as the description prints it ('1.6e-8') and as the note's text layer gives it ('1.6 × 10-8')."""
    m, ex = ("%.1e" % x).split("e")
    return "%se%d" % (m, int(ex)), "%s × 10%d" % (m, int(ex))


def build_drop(rec, render):
    """The one entry of the dropped-orbits record: a population test; its tested orbits are not entries."""
    spec = DROP
    key = spec["key"]
    sums = {}  # the record's SHA256SUMS: file name -> sha256
    for ln in rec.text(spec["sums"]).splitlines():
        if ln.strip():
            digest, name = ln.split(None, 1)
            sums[name.strip().lstrip("*")] = digest.lower()
    for name in FILE_RECORDS[key]["files"]:
        if name != spec["sums"] and sums.get(name) != sha256(rec.path(name).read_bytes()):
            die("%s: %s does not match the record's %s" % (key, name, spec["sums"]))

    rows = list(csv.DictReader(io.StringIO(rec.text(spec["csv"]))))
    ev = {r["dr4_id"]: r for r in csv.DictReader(io.StringIO(rec.text(spec["evidence"])))}
    D = Decimal
    hit_max, frozen_max, chance = D(spec["hit_max"]), D(spec["frozen_max"]), D(spec["chance"])
    y0, y1 = (D(x) for x in spec["year_range_d"])
    if len({r["dr4_id"] for r in rows}) != len(rows):
        die("%s: a dr4_id is repeated in %s" % (key, spec["csv"]))
    for r in rows:
        sid = r["dr4_id"]
        if r["typ"] != "SB1":
            die("%s: %s is not a single-lined (SB1) orbit" % (key, sid))
        cov, per, pp = D(r["phase_coverage"]), D(r["p"]), D(r["p_pred"])
        want = ("uninformative" if cov < D(spec["uninformative_below"]) else "near 1-yr artefact" if y0 <= per <= y1
                else "lead (p<=0.01)" if pp <= frozen_max else "lead (p<=0.05)" if pp <= hit_max else "not supported")
        if r["class"] != want:
            die("%s: %s has class %r, but the record's rules give %r" % (key, sid, r["class"], want))
        if pp <= hit_max:
            if r["status"] not in spec["statuses"] or sid not in ev or ev[sid]["status"] != r["status"] \
                    or ev[sid]["dr3_id"] != r["dr3_id"]:
                die("%s: %s: status %r does not match %s" % (key, sid, r["status"], spec["evidence"]))
        elif r["status"] != spec["not_checked"]:
            die("%s: %s (p_pred > %s) has status %r" % (key, sid, hit_max, r["status"]))
        if r["timing"] not in spec["timing"]:
            die("%s: %s has timing %r" % (key, sid, r["timing"]))
    hits = [r for r in rows if D(r["p_pred"]) <= hit_max]
    if set(ev) != {r["dr4_id"] for r in hits}:
        die("%s: %s does not list exactly the stars with p_pred <= %s" % (key, spec["evidence"], hit_max))
    frozen = [r for r in rows if D(r["p_pred"]) <= frozen_max]
    if any(r["class"] not in ("lead (p<=0.01)", "uninformative") for r in frozen):
        die("%s: a frozen (p_pred <= %s) star is neither a candidate nor uninformative" % (key, frozen_max))
    cand = sorted((r for r in rows if r["class"].startswith("lead")), key=lambda r: D(r["p_pred"]))
    if len({r["p_pred"] for r in cand}) != len(cand):
        die("%s: two candidates share p_pred, so the order of Table 1 is not defined" % key)
    inf = [r for r in rows if r["class"] not in ("uninformative", "near 1-yr artefact")]
    yrr = [r for r in rows if y0 <= D(r["p"]) <= y1]

    def pct(k, n):
        return rnd(str(D(k) * 100 / D(n)), 1)

    def mean_e(rs):
        return sum(D(r["E"]) for r in rs) / len(rs)

    def n_hit(rs):
        return sum(D(r["p_pred"]) <= hit_max for r in rs)

    def r_ratio(rs):  # (hit share - chance) / (expected share - chance)
        return (D(n_hit(rs)) / len(rs) - chance) / (mean_e(rs) - chance)

    vals = dict(spec["fixed"])
    vals.update({"csv": spec["csv"], "evidence": spec["evidence"],
                 "r1_ci_pdf": spec["fixed"]["r1_ci"].replace("-", "–"),
                 "ratio_ci_pdf": spec["fixed"]["ratio_ci"].replace("-", "–")})
    lo, hi = clopper_pearson(len(hits), len(rows))
    bp, bp_pdf = sci(binom_sf(len(hits), len(rows), float(chance)))
    ibp, ibp_pdf = sci(binom_sf(n_hit(inf), len(inf), float(chance)))
    vals.update({
        "n2": str(len(rows)), "hits": str(len(hits)), "hit_pct": pct(len(hits), len(rows)),
        "exp_pct": rnd(str(mean_e(rows) * 100), 1), "ci_lo": rnd(repr(lo * 100), 1), "ci_hi": rnd(repr(hi * 100), 1),
        "binom_p": bp, "binom_pdf": bp_pdf, "r2": rnd(str(r_ratio(rows)), 2),
        "frozen": str(len(frozen)), "frozen_exp": rnd(str(frozen_max * len(rows)), 1),
        "hits_uninf": str(sum(r["class"] == "uninformative" for r in hits)),
        "hits_yr": str(sum(r["class"] == "near 1-yr artefact" for r in hits)),
        "n_yrr": str(len(yrr)), "h_yrr": str(n_hit(yrr)), "yrr_exp_pct": rnd(str(mean_e(yrr) * 100), 1),
        "n_inf": str(len(inf)), "hits_inf": str(n_hit(inf)), "inf_pct": pct(n_hit(inf), len(inf)),
        "inf_exp_pct": rnd(str(mean_e(inf) * 100), 1), "inf_r": rnd(str(r_ratio(inf)), 2),
        "inf_binom_p": ibp, "inf_binom_pdf": ibp_pdf,
        "n_uninf": str(sum(r["class"] == "uninformative" for r in rows)),
        "n_yr": str(sum(r["class"] == "near 1-yr artefact" for r in rows)),
        "n_notsup": str(sum(r["class"] == "not supported" for r in rows)),
        "n_cand": str(len(cand)), "n_lead1": str(sum(r["class"] == "lead (p<=0.01)" for r in cand)),
        "cand_exp": rnd(str(chance * len(inf)), 1),
        "n_fit": str(sum(D(r["chi2_dof"]) < D(spec["fit_chi2_below"]) for r in cand)),
        "n_moves": str(sum(D(r["p_pred_check"]) > hit_max for r in cand)),
    })
    for t, k in spec["timing"].items():
        rs = [r for r in rows if r["timing"] == t]
        vals.update({"t_" + k: str(len(rs)), "h_" + k: str(n_hit(rs))})
    for st, word in spec["statuses"].items():
        vals[{"KNOWN_ORBIT": "n_joker", "KNOWN_BINARY": "n_bin", "MENTIONED": "n_ment",
              "NOT_FOUND": "n_none"}[st]] = str(sum(r["status"] == st for r in cand))

    # the fixed (Test 1 and kept-orbit) numbers, checked against each other and against the computed Test 2 values
    f = {k: D(v.replace(",", "")) for k, v in spec["fixed"].items() if not k.endswith("_ci")}
    if rnd(str(f["n_dropped"] * 100 / f["n_dr3"]), 1) != vals["pct_dropped"]:
        die("%s: %s of %s is not %s%%" % (key, vals["n_dropped"], vals["n_dr3"], vals["pct_dropped"]))
    if rnd(str((f["f_drop"] - f["f_ord"]) / (f["f_kept"] - f["f_ord"])), 2) != vals["r1"]:
        die("%s: Test 1 R does not follow from the three shares" % key)
    if abs(f["f_drop"] / f["f_kept"] - D(2) / 3) > D("0.05") or f["f_drop"] / f["f_ord"] <= 100:
        die("%s: 'about two-thirds' or 'over 100 times' does not follow from the shares" % key)
    if abs((f["kept_hit_pct"] - 5) / (f["kept_exp_pct"] - 5) - f["r_kept"]) > D("0.01"):
        die("%s: the kept-orbit R does not follow from its shares" % key)
    if rnd(str(r_ratio(rows) / f["r_kept"]), 2) != vals["ratio"]:
        die("%s: the dropped R over the kept R is not %s" % (key, vals["ratio"]))
    if int(f["movers"]) > len(cand):
        die("%s: more Test 1 movers than candidates" % key)

    # Table 1 of the note: the Literature cells (fixed text) against the statuses and published periods
    if set(spec["literature"]) != {r["dr3_id"] for r in cand}:
        die("%s: the Literature cells are not the candidates' ids" % key)
    agree, conflicts = 0, []
    for r in cand:
        cell, st = spec["literature"][r["dr3_id"]], r["status"]
        if cell.split()[0].rstrip(",") != spec["statuses"][st]:
            die("%s: %s: Literature %r does not match status %s" % (key, r["dr3_id"], cell, st))
        if st == "KNOWN_ORBIT":
            pub = ev[r["dr4_id"]]["published_p_d"]
            if abs(D(pub) / D(r["p"]) - 1) <= D(spec["agree_frac"]):
                agree += 1
                want = "Joker, P %s d" % pub
            else:
                conflicts.append(r)
                want = "Joker conflicts: P %s d" % rnd(pub, 1)
            if cell != want:
                die("%s: %s: Literature %r, but the evidence gives %r" % (key, r["dr3_id"], cell, want))
    if len(conflicts) != 1:
        die("%s: %d published orbits conflict with DR3, not one" % (key, len(conflicts)))
    c = conflicts[0]
    vals.update({"n_agree": str(agree), "conf_pub": rnd(ev[c["dr4_id"]]["published_p_d"], 1),
                 "conf_dr3": rnd(c["p"], 1), "conf_id": c["dr3_id"]})

    def fl(s, dp):  # the note's table code formats its cells with binary-float "%.Nf"
        return "%.*f" % (dp, float(s))
    table1 = [
        " ".join(r["dr3_id"] + ("∗" if D(r["p_pred"]) <= frozen_max else "") for r in cand),
        " ".join(ev[r["dr4_id"]]["main_id"] for r in cand),
        " ".join(fl(r["g"], 2) for r in cand),
        " ".join(fl(r["p"], 2) for r in cand),
        " ".join("%s %s %s %s %s" % (fl(r["k"], 1), fl(r["e"], 2), r["n_use"], fl(r["phase_coverage"], 2),
                                     fl(r["p_pred"], 4)) for r in cand),
        " ".join(fl(r["p_pred_check"], 4) for r in cand),
        " ".join(fl(r["chi2_dof"], 2) + ("†" if D(r["chi2_dof"]) < D(spec["fit_chi2_below"]) else "") for r in cand),
        " ".join(spec["literature"][r["dr3_id"]] for r in cand),
    ]
    vals["caption"] = spec["caption"]

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    title = fill(spec["title"])
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    for t in spec["anchors"]:
        if flat(fill(t)) not in rec.flat["README.md"]:
            die("%s: phrase not in the published README.md: %r" % (key, fill(t)))
    if rec.description is not None:
        for p in spec["desc_phrases"]:
            if flat(fill(p)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(p)))
    checked = pdf_phrases(rec, spec["pdf"], [fill(p) for p in spec["pdf_phrases"]] + table1, {}, render)

    fs = spec["figure"]
    fig = rec.path(fs["file"]).read_bytes()
    if len(fig) > fs["max_kb"] * 1024:
        die("%s: figure over %d KB" % (key, fs["max_kb"]))
    fig_out = HERE / "figures" / fs["name"]
    fig_out.parent.mkdir(exist_ok=True)
    fig_out.write_bytes(fig)

    def readme(t):
        return typo(fill(t)).replace("<= ", "≤ ")
    tests = [
        {"test": "1: share of stars whose velocity changes between APOGEE visits",
         "dropped": "%s%% of %s" % (vals["f_drop"], vals["n1"]), "kept": vals["f_kept"] + "%",
         "ordinary": vals["f_ord"] + "%", "ratio": "R = %s (%s)" % (vals["r1"], vals["r1_ci_pdf"])},
        {"test": "2: share of DR3 orbits that fit the visits better than 95% of random phases (observed; expected if "
                 "every orbit were right)",
         "dropped": "%s%% of %s (%s–%s%%); %s%%" % (vals["hit_pct"], vals["n2"], vals["ci_lo"], vals["ci_hi"],
                                                   vals["exp_pct"]),
         "kept": "%s%% of %s; %s%%" % (vals["kept_hit_pct"], vals["n_kept2"], vals["kept_exp_pct"]),
         "ordinary": "–", "ratio": "%s (about %s)" % (vals["ratio"], vals["ratio_ci_pdf"])},
    ]
    st = STATUS[key]
    return {
        "id": key, "kind": DROP_KIND, "drop": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "",
        "summary": fill(spec["summary"]), "what": readme(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "n_test1": int(f["n1"]), "n_test2": len(rows),
        "systems_text": readme(spec["sample"]), "result": readme(spec["result"]), "new": readme(spec["new"]),
        "earlier_mentions": readme(spec["not_new"]), "main_caveat": readme(spec["caveat"]),
        "legend": fill(spec["legend"]), "tests": tests,
        "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
        "figure_source": rec.src(fs["file"]) + " (Figure 1 of the note, copied unchanged)",
        "caption": vals["caption"],
        "values": {k: v for k, v in vals.items() if k not in ("csv", "evidence", "caption")},
        "sources": {"values": "%s (Test 2 counts, rates, the Clopper-Pearson interval, binomial p-values against %s "
                              "chance, classes, timing groups and Table 1 computed from it) and %s (names and "
                              "literature status); the Test 1, kept-orbit and ratio values and the Literature cells "
                              "are fixed text in gen_tables.py DROP, checked against each other and the computed "
                              "values; each file's sha256 checked against the record's %s; %s" % (
                        rec.src(spec["csv"]), spec["chance"], rec.src(spec["evidence"]), spec["sums"],
                        "all checked against the note's text, and its Table 1 column by column, with pdftotext in "
                        "this run" if checked else "checked with pdftotext only with --render-pdf-figures"),
                    "text": "the record's published description (phrases in gen_tables.py DROP; %s) and %s" % (
                        "checked against the Zenodo API in this run" if rec.description is not None else
                        "checked only when run online", rec.src("README.md"))},
    }


def build_acc(rec, render):
    """The one entry of the Roman out-of-sample record: a population result; its stars are not entries."""
    spec = ACC
    key = spec["key"]
    zpath = rec.path(spec["zip"])
    z = zipfile.ZipFile(zpath)
    sums = {}
    for line in z.read(spec["sums"]).decode("utf-8").splitlines():
        if line.strip():
            h, name = line.split(None, 1)
            sums[name.strip().lstrip("*")] = h

    def member(name):
        b = z.read(name)
        if sums.get(name) != sha256(b):
            die("%s: %s does not match the zip's %s" % (key, name, spec["sums"]))
        return b

    res = json.loads(member(spec["results"]))
    post = json.loads(member(spec["posthoc"]))
    held = json.loads(member(spec["heldout"]))
    fig_rows = list(csv.DictReader(io.StringIO(member(spec["figdata"]).decode("utf-8"))))
    readme_flat = flat(z.read("README.md").decode("utf-8"))  # README.md is not listed in its own SHA256SUMS
    main, null = res["S1_S2_primary_full_model"], res["S4_controls_null"]
    pm = post["perfect_model"]

    def r(x, dp):
        return rnd(repr(float(x)), dp)
    free = [x for x in fig_rows if x["group"] == "free"]
    if len(free) != spec["n_free"]:
        die("%s: %d free-amplitude rows in %s, not %d" % (key, len(free), spec["figdata"], spec["n_free"]))
    for x in fig_rows:  # each plotted value must be the result file's value
        src = x["source"].split()
        if src[0] == "acc_oos_results.json":
            want = res[src[1]][src[2]]
            if float(x["rho"]) != want or [float(x["lo"]), float(x["hi"])] != res[src[1]][src[2] + "_ci95"]:
                die("%s: figure row %r is not %s" % (key, x["label"], x["source"]))
        elif src[0] == "posthoc_sensitivity.json":
            if float(x["rho"]) != post[src[1]][src[2]]:
                die("%s: figure row %r is not %s" % (key, x["label"], x["source"]))
        else:
            die("%s: figure row %r has an unknown source" % (key, x["label"]))
    h10 = held["H10_mean"]
    n_hold, n_train = held["split"]["n_holdout"], held["split"]["n_train"]
    if n_hold + n_train != main["n"]:
        die("%s: the held-out split does not add up to the %d stars" % (key, main["n"]))
    if res["per_star"]["n_candidates"] != 0:
        die("%s: the per-star rule flagged stars; the text says none" % key)
    vals = {
        "n": "{:,}".format(main["n"]), "n_dr4": spec["fixed"]["n_dr4"], "verdict": res["verdict"],
        "Z": r(main["Z"], 1), "Z0": r(null["Z"], 1),
        "f": r(main["f_conf"], 3), "f_lo": r(main["f_conf_ci95"][0], 3), "f_hi": r(main["f_conf_ci95"][1], 3),
        "perfect": r(pm["f_sim_perfect_model"], 2),
        "rp": r(pm["rho_perfect_model"], 3), "rp_lo": r(pm["rho_perfect_model_ci95"][0], 3),
        "rp_hi": r(pm["rho_perfect_model_ci95"][1], 3),
        "over": r(post["overshoot_factor_like_for_like"], 0), "over_lo": r(post["overshoot_factor_ci95"][0], 0),
        "over_hi": r(post["overshoot_factor_ci95"][1], 0),
        "rho": r(main["rho_kepler"], 2), "rho_lo": r(main["rho_kepler_ci95"][0], 2),
        "rho_hi": r(main["rho_kepler_ci95"][1], 2),
        "free_lo": r(min(float(x["rho"]) for x in free), 2), "free_hi": r(max(float(x["rho"]) for x in free), 2),
        "n_tested": str(res["per_star"]["N_tested"]),
        "n_hold": "{:,}".format(n_hold), "n_train": "{:,}".format(n_train),
        "ratio": r(h10["P1"] / h10["P0"], 1), "k": r(held["k"], 3), "pct": r(abs(held["pct_of_P0_H10"]["P2"]), 1),
        "figdata": spec["figdata"],
    }
    if not (held["P2_vs_P0"]["H10"]["ci95"][1] < 0 < held["P1_vs_P0"]["H10"]["ci95"][0]):
        die("%s: the held-out intervals no longer support the text" % key)

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    title = spec["title"]
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    if flat("# " + title) not in readme_flat:
        die("%s: the zip's README.md does not carry the title" % key)
    for t in spec["desc_phrases"]:
        if flat(fill(t)) not in readme_flat:
            die("%s: phrase not in the zip's README.md: %r" % (key, fill(t)))
    if rec.description is not None:
        for t in spec["desc_phrases"] + spec["desc_only"]:
            if flat(fill(t)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(t)))
    pdf_out = rec.folder / Path(spec["pdf"]).name  # the note PDF, extracted from the zip for pdftotext
    pdf_out.write_bytes(member(spec["pdf"]))
    pdf_caption = fill(spec["caption"]).replace("'", "’").replace('"DR4', "“DR4").replace('exact"', "exact”")
    checked = pdf_phrases(rec, pdf_out.name, [fill(t) for t in spec["pdf_phrases"]] + [pdf_caption], {}, render)

    fs = spec["figure"]
    fig = member(fs["file"])
    if len(fig) > fs["max_kb"] * 1024:
        die("%s: figure over %d KB" % (key, fs["max_kb"]))
    fig_out = HERE / "figures" / fs["name"]
    fig_out.parent.mkdir(exist_ok=True)
    fig_out.write_bytes(fig)

    def readme(t):
        return typo(fill(t))

    def row(label, x):
        return {"model": label, "rho": "%s (%s to %s)" % (r(x["rho"], 2 if x["group"] != "perfect" else 3),
                                                        r(x["lo"], 2 if x["group"] != "perfect" else 3),
                                                        r(x["hi"], 2 if x["group"] != "perfect" else 3))}
    by = {x["group"]: x for x in fig_rows if x["group"] != "free"}
    models = [row("Single-star null, matched single stars (against the Kepler-law expectation)", by["control"]),
              row("Kepler-law orbits, companion light", by["kepler"]),
              {"model": "%d free-amplitude orbit priors (orbit size not tied to period and masses)" % len(free),
               "rho": "%s to %s" % (vals["free_lo"], vals["free_hi"])},
              row("DR4 polynomial exact (post hoc)", by["perfect"])]
    st = STATUS[key]
    e = {
        "id": key, "kind": ACC_KIND, "acc": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "",
        "summary": fill(spec["summary"]), "what": readme(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "n_stars": main["n"], "n_heldout": n_hold,
        "systems_text": readme(spec["sample"]), "result": readme(spec["result"]), "new": readme(spec["new"]),
        "earlier_mentions": readme(spec["not_new"]), "main_caveat": readme(spec["caveat"]),
        "legend": fill(spec["legend"]), "models": models,
        "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
        "figure_source": rec.src(spec["zip"]) + " " + fs["file"] + " (Figure 1 of the note, copied unchanged)",
        "caption": fill(spec["caption"]),
        "values": {k: v for k, v in vals.items() if k != "figdata"},
        "sources": {"values": "%s members %s, %s, %s and %s, each checked against the zip's %s; the number of DR4 "
                              "acceleration solutions is fixed text in gen_tables.py ACC; %s" % (
                        rec.src(spec["zip"]), spec["results"], spec["posthoc"], spec["heldout"], spec["figdata"],
                        spec["sums"], "all checked against the note's text with pdftotext in this run" if checked
                        else "checked with pdftotext only with --render-pdf-figures"),
                    "text": "the record's published description (phrases in gen_tables.py ACC; %s) and the zip's "
                            "README.md" % ("checked against the Zenodo API in this run" if rec.description is not None
                                           else "checked only when run online")},
    }
    if key in ERRATA:
        e["erratum"] = erratum(rec)
    return e


def build_rvt(rec, render):
    """The one entry of the RV-trend out-of-sample record: a population result; its stars are not entries."""
    spec = RVT
    key = spec["key"]
    z = zipfile.ZipFile(rec.path(spec["zip"]))
    sums = {}
    for line in z.read(spec["sums"]).decode("utf-8").splitlines():
        if line.strip():
            h, name = line.split(None, 1)
            sums[name.strip().lstrip("*")] = h

    def member(name):
        b = z.read(name)
        if sums.get(name) != sha256(b):
            die("%s: %s does not match the zip's %s" % (key, name, spec["sums"]))
        return b

    res = json.loads(member(spec["results"]))
    fig_rows = list(csv.DictReader(io.StringIO(member(spec["figdata"]).decode("utf-8"))))
    readme_flat = flat(member("README.md").decode("utf-8"))  # README.md is listed in this zip's SHA256SUMS.txt
    sets, prim = res["sets"], res["sets"]["primary"]
    kep, perf, null = prim["kepler"], prim["perf"], res["control_checks"]["S4"]

    def r(x, dp):
        return rnd(repr(float(x)), dp)

    def node(path):
        v = res
        for k in path.split("."):
            v = v[k]
        return v
    free = [x for x in fig_rows if x["group"] == "free"]
    if sorted(x["source"].rsplit(".", 1)[1] for x in free) != sorted(spec["free"]):
        die("%s: the figure's free-amplitude rows are not the six priors" % key)
    for x in fig_rows:  # each plotted value must be the result file's value
        v = node(x["source"])
        if float(x["rho"]) != v["rho"] or [float(x["lo"]), float(x["hi"])] != v["rho_q"][:2]:
            die("%s: figure row %r is not %s" % (key, x["label"], x["source"]))
    if res["verdict"]["verdict"] != "CONFIRMED" or res["verdict"]["grade"] != "FULL":
        die("%s: the verdict is not CONFIRMED / FULL" % key)
    if res["cross_survey"]["rave12 rho_kepler 95 % overlaps APOGEE's"] is not False:
        die("%s: the RAVE interval now overlaps APOGEE's; the text says it does not" % key)
    n, n_apo = prim["n"], sets["apogee12"]["n"]
    band = res["verdict"]["grade_band"]
    free_c = [prim[k]["rho"] for k in spec["free"]]
    free_p = [res["variants"]["V3_cpub"][k]["rho"] for k in spec["free"]]
    up, down = res["primary_splits"]["d>0"]["perf"]["rho"], res["primary_splits"]["d<0"]["perf"]["rho"]
    vals = {
        "n": "{:,}".format(n), "n_apogee": "{:,}".format(n_apo), "n_boss": "{:,}".format(n - n_apo),
        "n_both": str(sets["boss12"]["n"] - (n - n_apo)),
        "giants": r(100.0 * res["primary_splits"]["giant"]["n"] / n, 0),
        "verdict": res["verdict"]["verdict"], "grade": res["verdict"]["grade"],
        "Z": r(prim["Z"], 1), "Z0": r(null["Z"], 1), "E_Z": r(kep["E_Z"], 1),
        "f": r(perf["rho"], 2), "f_lo": r(perf["rho_q"][0], 2), "f_hi": r(perf["rho_q"][1], 2),
        "f_up": r(up, 2), "f_down": r(down, 2),
        "rho": r(kep["rho"], 2), "rho_lo": r(kep["rho_q"][0], 2), "rho_hi": r(kep["rho_q"][1], 2),
        "band_lo": r(band[0], 2), "band_hi": r(band[1], 1),
        "free_lo": r(min(free_c), 2), "free_hi": r(max(free_c), 2),
        "free_pub_lo": r(min(free_p), 2), "free_pub_hi": r(max(free_p), 2),
        "galah": r(sets["galah12"]["kepler"]["rho"], 2), "galah_lo": r(sets["galah12"]["kepler"]["rho_q"][0], 2),
        "galah_hi": r(sets["galah12"]["kepler"]["rho_q"][1], 2),
        "rave": r(sets["rave12"]["kepler"]["rho"], 2), "rave_lo": r(sets["rave12"]["kepler"]["rho_q"][0], 2),
        "rave_hi": r(sets["rave12"]["kepler"]["rho_q"][1], 2),
        "boss_lo": r(sets["boss12"]["kepler"]["rho_q"][0], 2), "boss_hi": r(sets["boss12"]["kepler"]["rho_q"][1], 2),
        "n_matched": str(res["analogue"]["population_matched_P_ge_4yr"]),
        "figdata": spec["figdata"],
    }
    if "fewer than 20" not in res["analogue"]["rule"]:
        die("%s: the analogue rule no longer says fewer than 20" % key)

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    title = spec["title"]
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    if flat("# " + title) not in readme_flat:
        die("%s: the zip's README.md does not carry the title" % key)
    for t in spec["desc_phrases"]:
        if flat(fill(t)) not in readme_flat:
            die("%s: phrase not in the zip's README.md: %r" % (key, fill(t)))
    if rec.description is not None:
        for t in spec["desc_phrases"] + spec["desc_only"]:
            if flat(fill(t)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(t)))
    pdf_out = rec.folder / Path(spec["pdf"]).name  # the note PDF, extracted from the zip for pdftotext
    pdf_out.write_bytes(member(spec["pdf"]))
    checked = pdf_phrases(rec, pdf_out.name, [fill(t) for t in spec["pdf_phrases"]], {}, render)

    fs = spec["figure"]
    fig = member(fs["file"])
    if len(fig) > fs["max_kb"] * 1024:
        die("%s: figure over %d KB" % (key, fs["max_kb"]))
    fig_out = HERE / "figures" / fs["name"]
    fig_out.parent.mkdir(exist_ok=True)
    fig_out.write_bytes(fig)

    def readme(t):
        return typo(fill(t))

    def row(label, x, dp=2):
        return {"model": label, "rho": "%s (%s to %s)" % (r(x["rho"], dp), r(x["lo"], dp), r(x["hi"], dp))}
    by = {x["group"]: x for x in fig_rows if x["panel"] == "a" and x["group"] != "free"}
    models = [row("Matched control stars, null (against the Kepler-law expectation)", by["control"], 3),
              row("Kepler-law orbits (the yardstick)", by["kepler"]),
              {"model": "%d free-amplitude orbit priors (orbit size not tied to period and masses)" % len(free),
               "rho": "%s to %s" % (vals["free_lo"], vals["free_hi"])},
              row("Extrapolated DR4 polynomial (a perfect model): the realised fraction", by["perfect"])]
    st = STATUS[key]
    return {
        "id": key, "kind": RVT_KIND, "rvt": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "",
        "summary": fill(spec["summary"]), "what": readme(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "n_stars": n, "n_apogee": n_apo,
        "systems_text": readme(spec["sample"]), "result": readme(spec["result"]), "new": readme(spec["new"]),
        "earlier_mentions": readme(spec["not_new"]), "main_caveat": readme(spec["caveat"]),
        "legend": fill(spec["legend"]), "models": models,
        "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
        "figure_source": rec.src(spec["zip"]) + " " + fs["file"] + " (Figure 1 of the note, copied unchanged)",
        "caption": fill(spec["caption"]),
        "values": {k: v for k, v in vals.items() if k != "figdata"},
        "sources": {"values": "%s members %s and %s, each checked against the zip's %s; %s" % (
                        rec.src(spec["zip"]), spec["results"], spec["figdata"], spec["sums"],
                        "key sentences checked against the note's text with pdftotext in this run" if checked
                        else "checked with pdftotext only with --render-pdf-figures"),
                    "text": "the record's published description (phrases in gen_tables.py RVT; %s) and the zip's "
                            "README.md" % ("checked against the Zenodo API in this run" if rec.description is not None
                                           else "checked only when run online")},
    }


def build_eph(rec, render):
    """The one entry of the eclipsing-binary ephemeris out-of-sample record: a population result; its systems are
    not entries."""
    spec = EPH
    key = spec["key"]
    z = zipfile.ZipFile(rec.path(spec["zip"]))
    sums = {}
    for line in z.read(spec["sums"]).decode("utf-8").splitlines():
        if line.strip():
            h, name = line.split(None, 1)
            sums[name.strip().lstrip("*")] = h

    def member(name):
        b = z.read(name)
        if sums.get(name) != sha256(b):
            die("%s: %s does not match the zip's %s" % (key, name, spec["sums"]))
        return b

    res = json.loads(member(spec["results"]))
    truth = json.loads(member(spec["truth"]))
    post = member(spec["posthoc"]).decode("utf-8")
    fig_rows = list(csv.DictReader(io.StringIO(member(spec["figdata"]).decode("utf-8"))))
    readme_flat = flat(member("README.md").decode("utf-8"))  # README.md is listed in this zip's SHA256SUMS.txt
    subs = res["subsets"]
    prim, rep, never = subs["primary_gating"], subs["replication_dev"], subs["never_looked_gating"]

    def r(x, dp):
        return rnd(repr(float(x)), dp)

    def pct(x, dp=1):
        return rnd(repr(100.0 * float(x)), dp)

    def node(path):
        v = res
        for k in path.split("."):
            v = v[k]
        return v

    def post_find(pattern, what):
        m = re.search(pattern, post)
        if not m:
            die("%s: %s not in %s" % (key, what, spec["posthoc"]))
        return m.groups()

    # the post-run diagnostics (not pre-registered): in-scope and untimed counts, the corrected validity ratio
    exp_untimed, n_obs = post_find(r"expected hosts with no valid unit \(model\): ([\d.]+) of (\d+)", "the model count")
    n_obs = int(n_obs)
    classes = {c: (int(a), int(b), int(w)) for c, a, b, w in re.findall(
        r"hosts in scope (\S+) (\d+) with no valid unit (\d+) \| timed within 0\.05: (\d+)", post)}
    if sorted(classes) != sorted(c for c in spec["classes"].values() if c):
        die("%s: the period classes of %s are %s" % (key, spec["posthoc"], sorted(classes)))
    validity = post_find(r"D3 UNCONDITIONED [^\n]*'ratio_obs_pred': ([\d.]+)\}", "the corrected validity ratio")[0]
    validity_513 = post_find(r"P5-13 \{[^}\n]*\} ratio ([\d.]+)", "the P5-13 validity ratio")[0]

    # panel (a): each count must follow from the result file and the diagnostics
    panel_a = {}
    for x in (x for x in fig_rows if x["panel"] == "a"):
        if x["label"] not in spec["classes"]:
            die("%s: unknown panel (a) row %r" % (key, x["label"]))
        cls = spec["classes"][x["label"]]
        m = re.fullmatch(r"subsets\.([^ ]+)\.n_eb x f_oc_lt_0p01 / f_oc_lt_0p05; posthoc_diagnostics\.txt in-scope "
                         r"(\d+)", x["source"])
        if not m or m.group(1) != ("primary_gating" if cls is None else "gating|" + cls):
            die("%s: panel (a) row %r has source %r" % (key, x["label"], x["source"]))
        s = subs[m.group(1)]
        n_in = int(m.group(2))
        n_t = s["n_eb"]
        w01, w05 = round(n_t * s["f_oc_lt_0p01"]), round(n_t * s["f_oc_lt_0p05"])
        want = {"within_0.01": w01, "within_0.01-0.05": w05 - w01, "timed_off_gt_0.05": n_t - w05,
                "no_valid_timing": n_in - n_t}
        if n_in != (n_obs if cls is None else classes[cls][0]) or float(x["n"]) != n_in:
            die("%s: panel (a) row %r: %s systems in scope" % (key, x["label"], x["n"]))
        if cls is not None and (classes[cls][1] != n_in - n_t or classes[cls][2] != w05):
            die("%s: panel (a) row %r does not match %s" % (key, x["label"], spec["posthoc"]))
        if float(x["count"]) != want[x["group"]] or float(x["value"]) != want[x["group"]] / n_in:
            die("%s: panel (a) row %r %s is not the result file's" % (key, x["label"], x["group"]))
        panel_a.setdefault(x["label"], {"n": n_in})[x["group"]] = want[x["group"]]
    if list(panel_a) != list(spec["classes"]) or any(sorted(v) != sorted(spec["outcomes"] + ["n"])
                                                     for v in panel_a.values()):
        die("%s: panel (a) of %s is not the four period rows by four outcomes" % (key, spec["figdata"]))
    # panel (b): each plotted value (and interval, where saved) must be the result file's value
    panel_b = [x for x in fig_rows if x["panel"] == "b"]
    for x in panel_b:
        if float(x["value"]) != node(x["source"]):
            die("%s: figure row %r is not %s" % (key, x["label"], x["source"]))
        if x["lo"] and [float(x["lo"]), float(x["hi"])] != node(x["source"] + "_ci"):
            die("%s: figure row %r interval is not %s_ci" % (key, x["label"], x["source"]))
    if len(fig_rows) != len(panel_b) + 16:
        die("%s: %s has rows outside panels (a) and (b)" % (key, spec["figdata"]))

    # the verdicts the text states
    vp = res["verdicts_primary"]
    if res["headline"]["verdict"] != "SUPPORTED" or res["headline"]["f_oc_lt_0p05"] != prim["f_oc_lt_0p05"]:
        die("%s: the headline verdict is not SUPPORTED on the primary half" % key)
    if not vp["V1_calibration"].startswith("INCONCLUSIVE") or vp["V2_frequency_errors"] != "UNDERESTIMATED" \
            or not vp["V3_time_offset"].startswith("FLAGGED"):
        die("%s: the primary verdicts are not INCONCLUSIVE / UNDERESTIMATED / FLAGGED" % key)
    if res["replication"]["REPLICATED"] is not True or res["P2_PASS"] is not True \
            or res["P2_strict_sensitivity_PASS"] is not False or truth["P2_PASS"] is not True:
        die("%s: replication, truth gate or strict-23 line is not as the text says" % key)
    if truth["n_p2_units"] != 49 or truth["n_p2_strict"] != 23:
        die("%s: the truth gate is not on 49 systems with a strict 23" % key)
    if prim["n_eb"] != n_obs - panel_a[next(iter(spec["classes"]))]["no_valid_timing"]:
        die("%s: timed systems do not add up" % key)

    n_untimed = n_obs - prim["n_eb"]
    c513 = classes["P5-13"]
    t1, t5 = truth["P2_item1"], truth["P2_item5_degraded"]
    clock = res["truth_clock_check"]
    vals = {
        "n_obs": "{:,}".format(n_obs), "n_timed": "{:,}".format(prim["n_eb"]), "n_untimed": "{:,}".format(n_untimed),
        "n_rep": "{:,}".format(rep["n_eb"]), "n_never": "{:,}".format(never["n_eb"]),
        "f_timed": pct(prim["n_eb"] / n_obs), "f_untimed": pct(n_untimed / n_obs),
        "untimed_513": pct(c513[1] / c513[0], 0), "within_513": pct(c513[2] / c513[0], 0),
        "exp_untimed": exp_untimed,
        "f05": pct(prim["f_oc_lt_0p05"]), "f01": pct(prim["f_oc_lt_0p01"]),
        "null05": pct(res["null_primary"]["f_oc_lt_0p05"]["mean"]),
        "null01": pct(res["null_primary"]["f_oc_lt_0p01"]["mean"]),
        "gross": pct(prim["f_abs_zs_gt5_all"]), "verdict": res["headline"]["verdict"],
        "kf": r(prim["k_f"], 2), "kf_lo": r(prim["k_f_ci"][0], 2), "kf_hi": r(prim["k_f_ci"][1], 2),
        "kf1": r(prim["k_f"], 1), "kf1_lo": r(prim["k_f_ci"][0], 1), "kf1_hi": r(prim["k_f_ci"][1], 1),
        "szf_p1": r(subs["gating|P<1"]["s_zf"], 2), "szf_p15": r(subs["gating|P1-5"]["s_zf"], 2),
        "szf_p513": r(subs["gating|P5-13"]["s_zf"], 2),
        "p1_share": pct(subs["gating|P<1"]["n_eb"] / prim["n_eb"], 0),
        "sz": r(prim["s_z"], 2), "sz_lo": r(prim["s_z_ci"][0], 2), "sz_hi": r(prim["s_z_ci"][1], 2),
        "score": r(prim["s_core"], 2),
        "kphi": r(prim["k_phi"], 2), "kphi_lo": r(prim["k_phi_ci"][0], 2), "kphi_hi": r(prim["k_phi_ci"][1], 2),
        "off": r(prim["median_oc_s"], 1), "off_lo": r(prim["median_oc_s_ci"][0], 1),
        "off_hi": r(prim["median_oc_s_ci"][1], 1), "off0": r(prim["median_oc_s"], 0),
        "clock": r(clock["median_s"], 0), "clock_lo": r(clock["ci_s"][0], 0), "clock_hi": r(clock["ci_s"][1], 0),
        "sz_rep": r(rep["s_z"], 3), "kf_rep": r(rep["k_f"], 2),
        "kf_rep_lo": r(rep["k_f_ci"][0], 2), "kf_rep_hi": r(rep["k_f_ci"][1], 2),
        "rat_sz": r(res["replication"]["s_z_ratio"], 3), "rat_kf": r(res["replication"]["k_f_ratio"], 3),
        "f05_never": pct(never["f_oc_lt_0p05"]), "kf_never": r(never["k_f"], 2),
        "kf_never_lo": r(never["k_f_ci"][0], 2), "kf_never_hi": r(never["k_f_ci"][1], 2),
        "gate_obs": r(t1["observed"], 3), "gate_pred": r(t1["predicted"], 3),
        "deg_obs": r(t5["observed"], 3), "deg_pred": r(t5["predicted"], 3),
        "validity": r(validity, 3), "validity_513": r(validity_513, 3),
        "validity_frozen": r(res["D3_validity"]["ratio_obs_pred"], 3),
        "figdata": spec["figdata"],
    }

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    title = spec["title"]
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    if flat("# " + title) not in readme_flat:
        die("%s: the zip's README.md does not carry the title" % key)
    for t in spec["desc_phrases"]:
        if flat(fill(t)) not in readme_flat:
            die("%s: phrase not in the zip's README.md: %r" % (key, fill(t)))
    if rec.description is not None:
        for t in spec["desc_phrases"] + spec["desc_only"]:
            if flat(fill(t)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(t)))
    pdf_out = rec.folder / Path(spec["pdf"]).name  # the note PDF, extracted from the zip for pdftotext
    pdf_out.write_bytes(member(spec["pdf"]))
    checked = pdf_phrases(rec, pdf_out.name, [fill(t) for t in spec["pdf_phrases"]], {}, render)

    fs = spec["figure"]
    fig = member(fs["file"])
    if len(fig) > fs["max_kb"] * 1024:
        die("%s: figure over %d KB" % (key, fs["max_kb"]))
    fig_out = HERE / "figures" / fs["name"]
    fig_out.parent.mkdir(exist_ok=True)
    fig_out.write_bytes(fig)

    def readme(t):
        return typo(fill(t))

    def plain(label):
        """A figure label without its TeX: '$k_f$' -> 'k_f', '$\\leq$' -> '≤'."""
        label = label.replace("$\\leq$", "≤")
        return re.sub(r"\$([^$]*)\$", lambda mm: re.sub(r"\\rm |[{}]", "", mm.group(1)), label)

    def count(c, n):
        return "{:,} ({}%)".format(c, pct(c / n))
    outcomes = [[plain(lab), "{:,}".format(v["n"])] + [count(v[o], v["n"]) for o in spec["outcomes"]]
                for lab, v in panel_a.items()]
    scales = [{"scale": plain(x["label"]),
               "value": ("%s (%s to %s)" % (r(x["value"], 2), r(x["lo"], 2), r(x["hi"], 2))) if x["lo"]
               else "%s (subgroup, no interval)" % r(x["value"], 2)} for x in panel_b]
    st = STATUS[key]
    e = {
        "id": key, "kind": EPH_KIND, "eph": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "",
        "summary": fill(spec["summary"]), "what": readme(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "n_systems": n_obs, "n_timed": prim["n_eb"],
        "systems_text": readme(spec["sample"]), "result": readme(spec["result"]), "new": readme(spec["new"]),
        "earlier_mentions": readme(spec["not_new"]), "main_caveat": readme(spec["caveat"]),
        "legend": fill(spec["legend"]), "outcomes": outcomes, "scales": scales,
        "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
        "figure_source": rec.src(spec["zip"]) + " " + fs["file"] + " (Figure 1 of the note, copied unchanged)",
        "caption": fill(spec["caption"]),
        "values": {k: v for k, v in vals.items() if k != "figdata"},
        "sources": {"values": "%s members %s, %s, %s and %s, each checked against the zip's %s; %s" % (
                        rec.src(spec["zip"]), spec["results"], spec["truth"], spec["posthoc"], spec["figdata"],
                        spec["sums"],
                        "key sentences checked against the note's text with pdftotext in this run" if checked
                        else "checked with pdftotext only with --render-pdf-figures"),
                    "text": "the record's published description (phrases in gen_tables.py EPH; %s) and the zip's "
                            "README.md" % ("checked against the Zenodo API in this run" if rec.description is not None
                                           else "checked only when run online")},
    }
    if key in ERRATA:
        e["erratum"] = erratum(rec)
    return e


def build_pf(rec, render):
    """The one entry of the PF-DR4 prediction list: its lens-source pairs are not entries. The record has no PDF and no
    figure, so render is not used."""
    spec = PF
    key = spec["key"]
    z = zipfile.ZipFile(rec.path(spec["zip"]))
    sums = {}
    for line in z.read(spec["sums"]).decode("utf-8").splitlines():
        if line.strip():
            h, name = line.split(None, 1)
            sums[name.strip().lstrip("*")] = h

    def member(name):
        b = z.read(name)
        if sums.get(name) != sha256(b):
            die("%s: %s does not match the zip's %s" % (key, name, spec["sums"]))
        return b

    rows = list(csv.DictReader(io.StringIO(member(spec["list"]).decode("utf-8"))))
    # version 2: the protocol columns sit in their own table, row for row with the list
    proto = list(csv.DictReader(io.StringIO(member(spec["protocol"]).decode("utf-8"))))
    if [(x["lens_id"], x["source_id"]) for x in proto] != [(x["lens_id"], x["source_id"]) for x in rows]:
        die("%s: %s and %s are not row for row" % (key, spec["protocol"], spec["list"]))
    for x, y in zip(rows, proto):
        for c in ("novelty", "new_status", "grade_status", "list_tier_label"):
            if c in x:
                die("%s: column %s is in the list, not only in the protocol table" % (key, c))
            x[c] = y[c]
    verified_tab = list(csv.DictReader(io.StringIO(member(spec["verified"]).decode("utf-8"))))
    # version 3: every column of the version-2 list that is still there is unchanged; roman_gps_wide_proxy comes from it
    rows2 = list(csv.DictReader(io.StringIO(member(spec["list_v2"]).decode("utf-8"))))
    # version 3 counts the pairs "set aside" in version 2 as new and fills their check columns; the text about versions 1 and 2 needs the old cells
    rows3 = [dict(x) for x in rows]  # the version-3 cells, for the counts the entry prints
    for x, y in zip(rows, rows2):
        if y["group"] == "set aside":
            diff = {c for c in y if c != "roman_gps_wide_proxy" and y[c] != x[c]}
            if not x["group"].startswith("new, ") or any(y[c] for c in diff - {"group", "cautions"}) or x["verified"] != "False":
                die("%s: unexpected change of a pair set aside in version 2" % key)
            x.update(y)
    if len(rows2) != len(rows) or any(y[c] != x[c] for x, y in zip(rows, rows2) for c in y if c != "roman_gps_wide_proxy"):
        die("%s: a version-2 value of the list changed" % key)
    for x, y in zip(rows, rows2):
        x["roman_gps_wide_proxy"] = y["roman_gps_wide_proxy"]
    second = list(csv.DictReader(io.StringIO(member(spec["second"]).decode("utf-8"))))
    targets = list(csv.DictReader(io.StringIO(member(spec["targets"]).decode("utf-8"))))
    pairs = {(x["lens_id"], x["source_id"]): x["new_status"] for x in rows}
    pairs.update({(x["lens_id"], x["source_id"]): "" for x in second if x["passes_cuts"] == "True"})
    if any(pairs.get((x["lens_id"], x["source_id"]), "?") for x in targets) or targets[0]["lens_name"] != "LAWD 45" \
            or targets[0]["t0_date"] != "2028-03-07" or any("kluter2022" not in x["earlier_lists"] for x in targets):
        die("%s: a best target is not a known event of the two lists, or the first is not LAWD 45" % key)
    addon = json.loads(member(spec["addon"]))
    addon_list = [x for x in member(spec["addon_list"]).decode("utf-8").splitlines() if x.strip()]
    # README.md is listed in this zip's SHA256SUMS.txt; read without its ** bold markers, as the description shows it
    readme_flat = flat(member("README.md").decode("utf-8").replace("**", ""))

    # every closest approach inside the record's window
    lo, hi = (Decimal(x) for x in spec["window"])
    if not all(lo <= Decimal(x["t0_jyr"]) < hi for x in rows):
        die("%s: a closest approach lies outside %s-%s" % (key, *spec["window"]))
    # the novelty groups
    earlier = {spec["earlier"] % ev for ev in spec["earlier_events"]}
    for x in rows:
        if x["novelty"] not in {"new", "in published list(s)"} | earlier:
            die("%s: unknown novelty %r" % (key, x["novelty"]))
    if {x["novelty"] for x in rows} & earlier != earlier or sum(x["novelty"] in earlier for x in rows) != 3:
        die("%s: the earlier record's events in the list are not A, C and D" % key)
    new = [x for x in rows if x["novelty"] == "new"]
    hl = [x for x in new if x["new_status"] == spec["status_hl"]]
    lp = [x for x in new if x["new_status"] == spec["status_lp"]]
    sep = [x for x in new if x["new_status"].startswith(spec["status_sep"])]
    if len(hl) + len(lp) + len(sep) != len(new) or any(x["new_status"] for x in rows if x["novelty"] != "new"):
        die("%s: new_status does not split the new pairs into headline, low-probability and named separately" % key)
    if any(Decimal(x["p_event"]) < Decimal("0.9") for x in hl) \
            or any(not Decimal("0.5") <= Decimal(x["p_event"]) < Decimal("0.9") for x in lp):
        die("%s: a headline or low-probability pair is outside its p range" % key)
    # version 2: the column group follows the protocol's novelty and new_status
    for x in rows:
        want = (spec["group_hl"] if x in hl else spec["group_lp"] if x in lp else spec["group_sep"] if x in sep
                else spec["group_old"] if x["novelty"] == "in published list(s)"
                else spec["group_earlier"] % x["novelty"].rsplit("(event ", 1)[1].rstrip(")"))
        if x["group"] != want:
            die("%s: group %r of %s / %s is not %r" % (key, x["group"], x["lens_id"], x["source_id"], want))
    if any(x["lens_contaminated"] not in ("True", "False") for x in rows):
        die("%s: lens_contaminated is not True / False" % key)
    for c in ("astrometrically_clean", "verified"):  # set for the new pairs only
        if any(x[c] not in ("True", "False") for x in hl + lp) or any(x[c] for x in rows if x not in hl + lp):
            die("%s: %s is not True / False on exactly the new pairs" % (key, c))
    clean = [x for x in rows if x["astrometrically_clean"] == "True"]
    ver = [x for x in rows if x["verified"] == "True"]
    if any(x not in hl for x in clean) or any(x not in clean for x in ver):
        die("%s: the clean pairs are not among the headline pairs, or the verified not among the clean" % key)
    if sorted((x["lens_id"], x["source_id"]) for x in verified_tab) != sorted((x["lens_id"], x["source_id"])
                                                                               for x in ver):
        die("%s: %s does not hold exactly the verified pairs" % (key, spec["verified"]))
    if any(x["verified_catalogue"] not in ("Pan-STARRS1 DR2", "DECaPS DR2") for x in ver) \
            or any(x["class_conditional"] not in ("True", "False") for x in ver):
        die("%s: a verified pair without a known catalogue or class_conditional flag" % key)
    g1 = spec["grade_v1"]
    if g1["n_elig"] + g1["n_inc"] != len(hl) + len(lp) or g1["inc_hl"] + g1["inc_lp"] != g1["n_inc"]:
        die("%s: the version-1 grade counts do not add up" % key)

    def ef(group, dp):
        """The expected false count from noise, sum(1 - p), rounded half up."""
        return rnd(str(sum(1 - Decimal(x["p_event"]) for x in group)), dp)

    def n_fid(group, cls):
        return sum(x["source_fidelity_class"] == cls for x in group)
    if any(x["source_fidelity_class"] not in ("pass", "fail", "") for x in rows) or n_fid(lp, "fail"):
        die("%s: source_fidelity_class is not pass / fail / empty, or a low-probability pair fails" % key)
    if any(x["observable"] not in ("True", "False") for x in rows):
        die("%s: observable is not True / False" % key)
    graded = hl + lp
    if any(x["grade_status"] != "ELIGIBLE" for x in graded) \
            or any(x["grade_status"] for x in rows if x not in graded):
        die("%s: the grade is not ELIGIBLE on exactly the headline and low-probability pairs (version 2)" % key)

    def n_bin(group):
        return sum(bool(x["binarity_caution"]) for x in group)
    if n_bin(rows) != n_bin(graded):
        die("%s: a binarity caution outside the new pairs" % key)
    # the robust add-on: every cell failed, nothing kept
    cells = addon["G2a_R"]
    if any(v["verdict"] != "FAIL" for v in cells.values()) or addon["n_claims"] != 0 or len(addon_list) != 1:
        die("%s: the robust add-on did not fail in every cell with an empty list" % key)
    recall = [100.0 * v["recall_uncond_w"] for v in cells.values()]
    n_sep = len(sep)
    if n_sep not in spec["words"] or n_bin(graded) not in spec["words"]:
        die("%s: no word for %d or %d" % (key, n_sep, n_bin(graded)))

    def cnt(group, c):
        return sum(x[c] == "True" for x in group)
    v2 = spec["v2"]
    vals = {
        "n_all": str(len(rows)), "n_new": str(len(graded)), "n_hl": str(len(hl)), "n_lp": str(len(lp)),
        "n_sep": str(n_sep), "n_sep_word": spec["words"][n_sep], "n_old": str(len(rows) - len(new)),
        "win_lo": spec["window"][0], "win_hi": spec["window"][1],
        "ef_hl": ef(hl, 1), "ef_lp": ef(lp, 0), "ef_all": ef(rows, 0),
        "fid_pass": str(n_fid(hl, "pass")), "fid_fail": str(n_fid(hl, "fail")), "fid_none": str(n_fid(hl, "")),
        "obs_pass": str(sum(x["source_fidelity_class"] == "pass" and x["observable"] == "True" for x in hl)),
        "lp_pass": str(n_fid(lp, "pass")), "lp_none": str(n_fid(lp, "")),
        "n_bin": str(n_bin(graded)), "n_bin_word": spec["words"][n_bin(graded)],
        "bin_hl": str(n_bin(hl)), "bin_lp": str(n_bin(lp)),
        # the version-1 grade (its description and README section, printed unchanged) and the version-2 one
        "n_elig": str(g1["n_elig"]), "n_inc": str(g1["n_inc"]), "inc_hl": str(g1["inc_hl"]),
        "inc_lp": str(g1["inc_lp"]), "n_elig_v2": str(sum(x["grade_status"] == "ELIGIBLE" for x in graded)),
        # version 2: contamination, clean and verified pairs
        "n_cont": str(cnt(hl, "lens_contaminated")), "n_snc": str(cnt(hl, "source_not_confirmed")),
        "n_clean": str(len(clean)), "n_ver": str(len(ver)), "n_clean_nodet": str(len(clean) - len(ver)),
        "n_notver": str(len(graded) - len(ver)), "n_cand_hl": str(len(hl) - len(clean)),
        "n_cand": str(len(graded) - len(clean)),
        "n_ps1": str(sum(x["verified_catalogue"] == "Pan-STARRS1 DR2" for x in ver)),
        "n_dec": str(sum(x["verified_catalogue"] == "DECaPS DR2" for x in ver)),
        "n_cond": str(cnt(ver, "class_conditional")), **v2["k22"], "doi": rec.doi,
        "n_robust": str(sum(x["list_tier_label"] == spec["robust_label"] for x in rows)),
        "n_cells": str(len(cells)), "rec_lo": rnd(repr(min(recall)), 0), "rec_hi": rnd(repr(max(recall)), 0),
        "n_gps": str(sum(x["roman_gps_wide_proxy"] == "True" for x in rows)),
        "list": spec["list"], "protocol": spec["protocol"], "verified": spec["verified"],
        "second": spec["second"], "targets": spec["targets"], "n_sec": str(len(second)),
        "n_sec_ok": str(sum(x["passes_cuts"] == "True" for x in second)), "n_tgt": str(len(targets)),
        "n_tgt_wd": str(len({x["lens_id"] for x in targets})),
    }
    # the counts the entry prints: version 3, from the group and check columns of its list (vals holds those of version 2, which
    # the quoted version-1 and version-2 texts are checked against)
    hl3 = [x for x in rows3 if x["group"] == spec["group_hl"]]
    lp3 = [x for x in rows3 if x["group"] == spec["group_lp"]]
    new3, old3 = hl3 + lp3, [x for x in rows3 if x["novelty"] != "new"]
    clean3 = [x for x in rows3 if x["astrometrically_clean"] == "True"]
    ver3 = [x for x in rows3 if x["verified"] == "True"]
    if len(new3) + len(old3) != len(rows3) or any(x["novelty"] != "new" for x in new3) or n_fid(lp3, "fail") \
            or any(Decimal(x["p_event"]) < Decimal("0.9") for x in hl3) \
            or any(not Decimal("0.5") <= Decimal(x["p_event"]) < Decimal("0.9") for x in lp3) \
            or any((x[c] in ("True", "False")) != (x["novelty"] == "new") for x in rows3
                   for c in ("astrometrically_clean", "verified", "source_not_confirmed")) \
            or any(x not in hl3 for x in clean3) or any(x not in clean3 for x in ver3) or n_bin(rows3) != n_bin(new3) \
            or [(x["lens_id"], x["source_id"]) for x in ver3] != [(x["lens_id"], x["source_id"]) for x in ver]:
        die("%s: the version-3 groups or check columns are not consistent" % key)
    vals3 = {
        **vals, "n_new": str(len(new3)), "n_hl": str(len(hl3)), "n_lp": str(len(lp3)), "n_old": str(len(old3)),
        "fid_pass": str(n_fid(hl3, "pass")), "fid_fail": str(n_fid(hl3, "fail")), "fid_none": str(n_fid(hl3, "")),
        "lp_pass": str(n_fid(lp3, "pass")), "lp_none": str(n_fid(lp3, "")),
        "n_bin": str(n_bin(new3)), "bin_hl": str(n_bin(hl3)), "bin_lp": str(n_bin(lp3)),
        "n_cont": str(cnt(hl3, "lens_contaminated")), "n_snc": str(cnt(hl3, "source_not_confirmed")),
        "n_clean": str(len(clean3)), "n_ver": str(len(ver3)), "n_clean_nodet": str(len(clean3) - len(ver3)),
        "n_notver": str(len(new3) - len(ver3)), "n_cand_hl": str(len(hl3) - len(clean3)),
        "n_cand": str(len(new3) - len(clean3)), "n_cond": str(cnt(ver3, "class_conditional")),
        "v2_new": vals["n_new"], "v2_hl": vals["n_hl"], "v2_lp": vals["n_lp"], "v2_notver": vals["n_notver"],
    }

    def fill3(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals3[mm.group(1)], t)

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: vals[mm.group(1)], t)
    title = spec["title"]
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    if flat("# " + title) not in readme_flat:
        die("%s: the zip's README.md does not carry the title" % key)
    for t in spec["desc_phrases"] + spec["readme_only"]:
        if flat(fill(t)) not in readme_flat:
            die("%s: phrase not in the zip's README.md: %r" % (key, fill(t)))
    for t in v2["phrases"]:
        if flat(fill(t)) not in readme_flat:
            die("%s: version-2 phrase not in the zip's README.md: %r" % (key, fill(t)))
    if rec.description is not None:
        for t in spec["desc_phrases"] + spec["desc_only"] + v2["phrases"]:
            if flat(fill(t)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(t)))

    def readme(t):
        return typo(fill3(t))

    def grp(group):
        return [str(len(group)), str(cnt(group, "lens_contaminated"))]
    dash = "–"
    groups = [
        ["New, p ≥ 0.9"] + grp(hl3) + [vals3["n_clean"], vals3["n_ver"],
                                      "%s / %s / %s" % (vals3["fid_pass"], vals3["fid_fail"], vals3["fid_none"]),
                                      vals3["bin_hl"]],
        ["New, low-probability candidates (0.5 ≤ p < 0.9)"] + grp(lp3) + [
            "0", "0", "%s / 0 / %s" % (vals3["lp_pass"], vals3["lp_none"]), vals3["bin_lp"]],
        ["In published lists or the earlier record (events A, C and D)"] + grp(old3) + [dash] * 4,
        ["All"] + grp(rows3) + [vals3["n_clean"], vals3["n_ver"], dash, vals3["n_bin"]],
    ]
    if vals3["n_old"] != vals["n_old"] or int(vals3["n_new"]) != int(vals["n_new"]) + n_sep:
        die("%s: the table's groups do not add up" % key)
    st = STATUS[key]
    return {
        "id": key, "kind": PF_KIND, "pf": True, "name": title,
        "object": fill3(spec["object"]), "gaia_dr4_source_id": "",
        "summary": fill3(spec["summary"]), "what": readme(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "zenodo_version": rec.version, "earlier_versions": rec.earlier_dois, "version_2": typo(fill(v2["line"])),
        "version_3": readme(spec["line3"]), "version_3_date": "1 January 2027",
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "n_pairs": len(rows), "n_new": len(new3),
        "systems_text": readme(spec["sample"]), "new": readme(spec["new"]),
        "conditional": readme(spec["conditional"]), "earlier_mentions": readme(spec["not_new"]),
        "robust": readme(spec["robust"]), "main_caveat": readme(spec["caveat"]), "roman": readme(spec["roman"]),
        "legend": fill3(spec["legend"]), "groups": groups,
        "values": {k: v for k, v in vals3.items() if k != "list"},
        "sources": {"values": "%s members %s, %s, %s, %s and %s, each checked against the zip's %s" % (
                        rec.src(spec["zip"]), spec["list"], spec["protocol"], spec["verified"], spec["addon"],
                        spec["addon_list"], spec["sums"]),
                    "version_2": "the zip's README.md and the version-2 description (phrases in gen_tables.py PF "
                                 "v2; %s)" % ("checked against the Zenodo API in this run" if rec.description
                                              is not None else "checked only when run online"),
                    "text": "the record's published description (phrases in gen_tables.py PF; %s) and the zip's "
                            "README.md" % ("checked against the Zenodo API in this run" if rec.description is not None
                                           else "checked only when run online")},
    }


def build_ephrv(rec, render):
    """The one entry of the eclipse-ephemeris RV record: a population result; its stars are not entries."""
    spec = EPHRV
    key = spec["key"]
    num = {}
    for r in csv.DictReader(io.StringIO(rec.text(spec["numbers_csv"]))):
        if r["key"] in num:
            die("%s: key %s twice in %s" % (key, r["key"], spec["numbers_csv"]))
        num[r["key"]] = r["value"]
    used = set()

    def n(k):
        if k not in num:
            die("%s: key %s not in %s" % (key, k, spec["numbers_csv"]))
        used.add(k)
        return num[k]

    def count(k):
        return int(n(k).replace(",", ""))

    # Figure 1's plotted values (EPHRV_fig_data.csv): each one, rounded as the note prints it, is the numbers file's
    seen = set()
    for x in csv.DictReader(io.StringIO(rec.text(spec["figdata"]))):
        k = (x["panel"], x["label"], x["sample"])
        if k not in spec["fig_keys"] or k in seen:
            die("%s: unexpected row %r in %s" % (key, k, spec["figdata"]))
        seen.add(k)
        for col, nk in zip(("f", "lo", "hi"), spec["fig_keys"][k]):
            if nk is None:
                if x[col]:
                    die("%s: %s row %r has a %s the note does not print" % (key, spec["figdata"], k, col))
            elif rnd(x[col], 3) != n(nk):
                die("%s: %s row %r %s is %s, not %s" % (key, spec["figdata"], k, col, x[col], num[nk]))
    if seen != set(spec["fig_keys"]):
        die("%s: %s lacks rows %s" % (key, spec["figdata"], sorted(set(spec["fig_keys"]) - seen)))
    # Table 1: the three period classes of each sample add up to the sample
    for lab, p in spec["samples"].items():
        if sum(count(p + c) for c in ("Na", "Nb", "Nc")) != count(p + "N"):
            die("%s: the period classes of %s do not add up to its n" % (key, lab))
    if count("AsnGiN") + count("AsnNgN") > count("AsnNc") or count("AsnNebN") > count("AsnMfN") \
            or count("AsnSameN") > count("AsnN") or count("AsnMfN") > count("AsnN"):
        die("%s: an ASAS-SN cell is larger than the set it is drawn from" % key)
    if count("FilesFull") + count("FilesRv") != count("FilesAll"):
        die("%s: the DR4 epoch-RV file counts do not add up" % key)

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: n(mm.group(1)) if mm.group(1) in num else
                      {"numbers_csv": spec["numbers_csv"], "figdata": spec["figdata"]}[mm.group(1)], t)
    title = spec["title"]
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    if rec.description is not None:
        for p in spec["desc_phrases"]:
            if flat(fill(p)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(p)))
    checked = pdf_phrases(rec, spec["pdf"], [fill(p) for p in spec["desc_phrases"] + spec["pdf_phrases"]], {},
                          render)

    def fi(p):  # f [interval]
        return "%s [%s, %s]" % (n(p + "F"), n(p + "Flo"), n(p + "Fhi"))
    samples = [[lab, n(p + "N"), n(p + "Neff"), fi(p), n(p + "Fsd"), n(p + "Z"),
                "%s [%s, %s]" % (n(p + "R"), n(p + "Rlo"), n(p + "Rhi")),
                "%s (%s)" % (n(p + "Fa"), n(p + "Na")), "%s (%s)" % (n(p + "Fb"), n(p + "Nb")),
                "%s (%s)" % (n(p + "Fc"), n(p + "Nc"))] for lab, p in spec["samples"].items()]
    cells = [["all", n("AsnN"), fi("Asn")],
             ["DR4 eclipsing-binary period matches the ASAS-SN period", n("AsnSameN"),
              "%s [%s, %s]" % (n("AsnSameF"), n("AsnSameLo"), n("AsnSameHi"))],
             ["no DR4 RV orbit and no Gaia DR3 eclipsing classification", n("AsnMfN"),
              "%s [%s, %s]" % (n("AsnMfF"), n("AsnMfLo"), n("AsnMfHi"))],
             ["of these, no DR4 eclipsing-binary row", n("AsnNebN"),
              "%s [%s, %s]" % (n("AsnNebF"), n("AsnNebLo"), n("AsnNebHi"))],
             ["P ≥ 10 d, flagged giants (description only)", n("AsnGiN"),
              "%s [%s, %s]" % (n("AsnGiF"), n("AsnGiLo"), n("AsnGiHi"))],
             ["P ≥ 10 d, not flagged giants (description only)", n("AsnNgN"),
              "%s [%s, %s]" % (n("AsnNgF"), n("AsnNgLo"), n("AsnNgHi"))],
             ["frozen prediction (failed low)", "–", "%s (%s under stressed dilution)" % (
                 n("AsnFpred"), n("AsnFpredS"))]]
    st = STATUS[key]
    e = {
        "id": key, "kind": EPHRV_KIND, "ephrv": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "",
        "summary": fill(spec["summary"]), "what": fill(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "n_blg": count("BlgN"), "n_gd": count("GdN"), "n_asn": count("AsnN"),
        "systems_text": fill(spec["sample"]), "test": fill(spec["test"]), "result": fill(spec["result"]),
        "new": fill(spec["new"]), "earlier_mentions": fill(spec["not_new"]), "main_caveat": fill(spec["caveat"]),
        "legend": fill(spec["legend"]), "samples": samples, "cells": cells,
    }
    e["values"] = {k: num[k] for k in sorted(used)}
    e["sources"] = {
        "values": "%s (column value, as the note prints it); the plotted values in %s checked against it; %s" % (
            rec.src(spec["numbers_csv"]), rec.src(spec["figdata"]),
            "the quoted sentences and Table 1 checked against the note's text with pdftotext in this run" if checked
            else "checked with pdftotext only with --render-pdf-figures"),
        "text": "the record's published description (phrases in gen_tables.py EPHRV; %s) and %s" % (
            "checked against the Zenodo API in this run" if rec.description is not None else
            "checked only when run online", rec.src(spec["pdf"]))}
    return e


def build_ebchar(rec, render):
    """The entry of the TIC 137580206 record: a known eclipsing-binary candidate, characterised."""
    spec = EBCHAR
    key = spec["key"]
    par = {r["parameter"]: r for r in csv.DictReader(io.StringIO(rec.text(spec["params"])))}
    v = {k: spec[k] for k in ("tic", "source_id", "gaia_g", "distance_pc", "twomass")}
    for rows, col in ((spec["rows"], "adopted_fit"), (spec["gaia"], "gaia_dr4_AstroSpectroSB1")):
        for k, name in rows.items():
            m = re.fullmatch(r"([-+]?\d+(?:\.\d+)?) \+/- (\d+(?:\.\d+)?)", par[name][col])
            if not m:
                die("%s: cannot read %s %s: %r" % (key, name, col, par[name][col]))
            v[k], v[k + "_e"] = m.groups()
    v["T0full"] = str(Decimal(v["T0"]) + 2450000)
    # the eclipse times: counts, sectors, and each O-C against the ephemeris (to the rounding of the printed values)
    times = list(csv.DictReader(io.StringIO(rec.text(spec["times"]))))
    for r in times:
        phase = {"primary": 0.0, "secondary": float(v["ph"])}[r["eclipse"]]
        oc = 1440.0 * (float(r["bjd_tdb"]) - float(v["T0full"]) - (int(r["cycle"]) + phase) * float(v["P"]))
        if abs(oc - float(r["o_minus_c_min"])) > 0.05:
            die("%s: O-C of %r is %.3f min with the printed ephemeris" % (key, r, oc))
    for k, which in (("n_pri", "primary"), ("n_sec", "secondary")):
        v[k] = str(len({r["cycle"] for r in times if r["eclipse"] == which}))
    if (v["n_pri"], v["n_sec"]) != ("7", "8"):  # the note: seven primary and eight secondary eclipses
        die("%s: %s primary and %s secondary eclipses in %s" % (key, v["n_pri"], v["n_sec"], spec["times"]))
    sectors = sorted({int(r["sector"]) for r in times})
    v["n_sectors"], v["sectors"] = str(len(sectors)), ", ".join(map(str, sectors))
    v["sectors_and"] = and_list([str(s) for s in sectors])

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: v[mm.group(1)], t)
    if rec.title is not None and rec.title != spec["title"]:
        die("%s: the record's title is %r, not %r" % (key, rec.title, spec["title"]))
    if rec.description is not None:
        for p in spec["desc_phrases"]:
            if flat(p) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, p))
    checked = pdf_phrases(rec, spec["pdf"], spec["pdf_phrases"], v, render)
    m = re.fullmatch(r"2MASS J(\d\d)(\d\d)(\d\d\d\d)\+(\d\d)(\d\d)(\d\d\d)", spec["twomass"])
    h, mi, cs, d, dm, ds = (int(x) for x in m.groups())
    ra, dec = 15.0 * (h + mi / 60.0 + cs / 360000.0), d + dm / 60.0 + ds / 36000.0
    ra_s, dec_s = "%.4f" % ra, "%.5f" % dec
    fig, fig_out, fig_src = pdf_figure(rec, spec["figure"], render)
    st = STATUS[key]
    return {
        "id": key, "kind": EBCHAR_KIND, "ebchar": True, "tic": spec["tic"], "title": spec["title"],
        "object": "Gaia DR4 " + spec["source_id"], "gaia_dr4_source_id": spec["source_id"],
        "summary": fill(spec["summary"]), "what": fill(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "ra_deg": ra_s, "dec_deg": dec_s, "radec_sexagesimal": sexagesimal(ra, dec, 2, 1),
        "coord_epoch": "J2000 (approximate)", "ra_deg_j2000": ra_s, "dec_deg_j2000": dec_s,
        "gaia_g": spec["gaia_g"], "distance_pc": spec["distance_pc"],
        "aliases": ["TIC " + spec["tic"], spec["twomass"]] + spec["other"],
        "period_days": v["P"], "period_days_err": v["P_e"], "period_yr": "", "period_basis": spec["period_basis"],
        "t_mid_bjd_tdb": v["T0full"], "t_mid_err_d": v["T0_e"], "tess_sectors": "; ".join(map(str, sectors)),
        "eccentricity": v["e"], "eccentricity_err": v["e_e"],
        "companion_mass_msun": v["M2"], "companion_mass_note": fill(spec["mass_note"]), "host": fill(spec["host"]),
        "new": spec["added"], "earlier_mentions": fill(spec["known"]), "ephemeris": fill(spec["ephemeris"]),
        "geometry": fill(spec["geometry"]), "masses": fill(spec["masses"]), "main_caveat": spec["caveat"],
        "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
        "figure_source": fig_src, "caption": spec["caption"],
        "sources": {
            "values": "%s (columns adopted_fit and gaia_dr4_AstroSpectroSB1); eclipse counts and sectors from %s, each "
                      "O-C checked against the ephemeris" % (rec.src(spec["params"]), rec.src(spec["times"])),
            "position": "the 2MASS designation the note prints (approximate, J2000)",
            "text": "%s (phrases in gen_tables.py EBCHAR; %s); the record's published description (%s)" % (
                rec.src(spec["pdf"]), "checked with pdftotext in this run" if checked else
                "checked with pdftotext only with --render-pdf-figures",
                "checked against the Zenodo API in this run" if rec.description is not None else
                "not checked: run offline")},
    }


def build_mcapse(rec, render):
    """The one entry of the Magellanic apsidal-motion record: a candidate list; its stars are not entries."""
    spec = MCAPSE
    key = spec["key"]

    def table(z, name):
        return list(csv.DictReader(io.StringIO(z.read(name).decode("utf-8"))))
    with zipfile.ZipFile(rec.path(spec["zip"])) as z:
        rows = table(z, spec["table"])
    with zipfile.ZipFile(rec.path(spec["zip_v2"])) as z:
        both, faint, tests, searched = (table(z, spec[k]) for k in ("table_all", "table_faint", "table_test",
                                                                    "table_searched"))
    apart = [r["ogle_id"] for r in faint if r["status"] != "candidate"]
    new = [r for r in faint if r["status"] == "candidate"]
    if sorted(apart) != sorted(spec["apart"]):
        die("%s: the stars set apart are %s" % (key, apart))
    # the table of both versions holds exactly the two lists, with the same grades, classes and repository columns
    allrow = {r["ogle_id"]: r for r in both}
    if len(allrow) != len(both) or len({r["ogle_id"] for r in rows}) != len(rows) or len(both) != len(rows) + len(new):
        die("%s: an OGLE name twice, or the tables of the two versions do not add up" % key)
    for part, group in (("version 1", rows), ("version 2, fainter", new)):
        for r in group:
            x = allrow.get(r["ogle_id"])
            if x is None or x["part"] != part or any(
                    x[c] != r[c] for c in ("cloud", "grade", "u_class", "kepleris_screen", "kepleris_period")):
                die("%s: %s differs between %s and its version's table" % (key, r["ogle_id"], spec["table_all"]))
    for x in both:
        if (x["kepleris_screen"] == "yes") != (x["kepleris_tables"] == "list") \
                or x["kepleris_tables"] not in ("list", "fitted", "screened", "no") or x["fast_drift"] not in ("yes", "no"):
            die("%s: %s: unexpected kepleris or fast_drift columns" % (key, x["ogle_id"]))
    old, neu = ([x for x in both if x["part"] == p] for p in ("version 1", "version 2, fainter"))
    if any(x["fast_drift"] == "yes" for x in neu):
        die("%s: a fast drift among the stars of version 2" % key)
    used = [r for r in tests if r["used_in_test"] == "True"]
    if len({r["ogle_id"] for r in used}) != len(used) or any(
            (float(r["measured"]) - float(r["ogle_mean"])) * (float(r["predicted"]) - float(r["ogle_mean"])) <= 0
            for r in used):
        die("%s: a tested detection twice, or not on the predicted side" % key)
    listed = {r["ogle_id"] for r in new}

    def counts(small, full):  # small: rows of a version's own table; full: its rows in the table of both versions
        def c(group, col, *val):
            return sum(r[col] in val for r in group)
        d = {"n": len(small), "lmc": c(small, "cloud", "LMC"), "smc": c(small, "cloud", "SMC"),
             "a": c(small, "grade", "A"), "b": c(small, "grade", "B"), "per": c(small, "u_class", "period"),
             "ind": c(small, "u_class", "indicative"), "dri": c(small, "u_class", "drift only"),
             "k": c(small, "kepleris_screen", "yes"), "kp": c(small, "kepleris_period", "yes"),
             "s": c(full, "kepleris_tables", "fitted", "screened"), "f": c(full, "kepleris_tables", "fitted"),
             "kn": c(full, "kepleris_tables", "no"), "mult": sum(int(float(r["gaia_n_1p5as"] or 0)) > 1 for r in small),
             "com": c(small, "common_shift", "True")}
        for k, col in (("ma", "macho"), ("og", "ogle2"), ("g4", "dr4")):
            d[k] = sum(r["grade"] == "A" and r[col] == "confirms" for r in small)
        if d["a"] + d["b"] != d["n"] or d["lmc"] + d["smc"] != d["n"] or d["per"] + d["ind"] + d["dri"] != d["n"] \
                or d["k"] + d["s"] + d["kn"] != d["n"]:
            die("%s: the counts of a version do not add up" % key)
        return d

    def median(group):
        p = sorted(float(r["u_yr"]) for r in group if r["u_class"] == "period")
        return "%.0f" % ((p[len(p) // 2] + p[-(len(p) // 2) - 1]) / 2.0)
    c1, c2 = counts(rows, old), counts(new, neu)
    num = {k: c1[k] + c2[k] for k in c1}
    num.update({k + "1": x for k, x in c1.items()})
    num.update({k + "2": x for k, x in c2.items()})
    num.update({"o1": c1["n"] - c1["k"], "fast": sum(x["fast_drift"] == "yes" for x in both), "t2": len(used),
                "tl": sum(r["ogle_id"] in listed for r in used), "ns": len(searched)})
    num["tn"] = c2["n"] - num["tl"]
    v = {k: "{:,}".format(x) for k, x in num.items()}
    v["med"], v["apart"] = median(rows + new), ", ".join(apart)
    v.update(spec["note"])
    # version 1's values, for the phrases of its note
    v1 = {**{k: "{:,}".format(x) for k, x in c1.items()}, "med": median(rows), **spec["note"]}

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: v[mm.group(1)], t)
    title = fill(spec["title"])
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (key, rec.title, title))
    checked = pdf_phrases(rec, spec["pdf"], spec["pdf_phrases"], v1, render)
    pdf_phrases(rec, spec["pdf_v2"], spec["pdf_phrases_v2"], v, render)
    if rec.description is not None:
        for p in spec["desc_phrases"]:
            if flat(fill(p)) not in rec.description:
                die("%s: phrase not in the published description: %r" % (key, fill(p)))
    st = STATUS[key]
    return {
        "id": key, "kind": MCAPSE_KIND, "mcapse": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "",
        "summary": fill(spec["summary"]), "what": fill(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "zenodo_version": rec.version, "earlier_versions": rec.earlier_dois, "version_2": fill(spec["line2"]),
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "n_systems": num["n"], "n_grade_a": num["a"],
        "systems_text": fill(spec["sample"]), "result": fill(spec["result"]), "test": fill(spec["test"]),
        "earlier_mentions": fill(spec["earlier"]), "main_caveat": fill(spec["caveat"]),
        "values": dict(sorted(v.items())),
        "sources": {
            "values": "counted from %s in %s and %s, %s, %s and %s in %s; the keys %s from the version 1 note" % (
                spec["table"], rec.src(spec["zip"]), spec["table_all"], spec["table_faint"], spec["table_test"],
                spec["table_searched"], rec.src(spec["zip_v2"]), ", ".join(sorted(spec["note"]))),
            "text": "%s and %s (phrases in gen_tables.py MCAPSE; %s)" % (
                rec.src(spec["pdf"]), spec["pdf_v2"], "checked with pdftotext in this run" if checked else
                "checked with pdftotext only with --render-pdf-figures")},
    }


def zip_members(rec, spec, names):
    """Members of a record's zip as text, each checked against the zip's own checksum file."""
    with zipfile.ZipFile(rec.path(spec["zip"])) as z:
        base = spec["sums"].rpartition("/")[0]
        sums = dict(reversed(line.split(maxsplit=1)) for line in z.read(spec["sums"]).decode("utf-8").splitlines() if line)
        out = {}
        for name in names:
            data = z.read(name)
            if sums.get(name[len(base) + 1:] if base else name) != sha256(data):
                die("%s: %s does not match the zip's checksum file" % (rec.key, name))
            out[name] = data.decode("utf-8")
    return out


def check_description(rec, title, phrases):
    """The title and the quoted phrases against the published record (only online)."""
    if rec.title is not None and rec.title != title:
        die("%s: the record's title is %r, not %r" % (rec.key, rec.title, title))
    if rec.description is not None:
        for p in phrases:
            if flat(p) not in rec.description:
                die("%s: phrase not in the published description: %r" % (rec.key, p))


def build_mctilt(rec):
    """The one entry of the changing-depth record: a candidate list; its stars are not entries."""
    spec = MCTILT
    key = spec["key"]
    files = zip_members(rec, spec, (spec["table"], spec["readme"]))
    rows = list(csv.DictReader(io.StringIO(files[spec["table"]])))
    if len({r["name"] for r in rows}) != len(rows):
        die("%s: an OGLE name twice" % key)

    def c(test, group=rows):
        return sum(bool(test(r)) for r in group)
    tested = [r for r in rows if r["ogle3_test"] == "tested"]
    grow = [r for r in tested if float(r["ogle3_forecast"]) < 0]  # the record's METHOD: positive = deeper earlier
    vband = [r for r in rows if r["v_band_change"]]
    early = [r["earlier_public_indication"] for r in rows if r["earlier_public_indication"]]

    def closer(r):
        return float(r["score_ogle3"]) > 0
    num = {"n": len(rows), "lmc": c(lambda r: r["cloud"] == "LMC"), "smc": c(lambda r: r["cloud"] == "SMC"),
           "rev": c(lambda r: r["reverses"]), "iv": c(lambda r: r["found_in"] == "OGLE-IV alone"),
           "both": c(lambda r: r["found_in"] == "OGLE-III + OGLE-IV together"), "t": len(tested),
           "tc": c(closer, tested), "g": len(grow), "gc": c(closer, grow), "v": len(vband),
           "vs": c(lambda r: float(r["v_band_change"]) * float(r["i_band_change_same_halves"]) > 0, vband),
           "m": c(lambda r: r["mark"]), "cl": c(lambda r: not r["mark"]), "e": len(early),
           "ek": sum("chosen-141/kepleris" in x for x in early), "es": sum("dexes-org/skydex" in x for x in early)}
    num["en"] = num["n"] - num["e"]
    if num["lmc"] + num["smc"] != num["n"] or num["iv"] + num["both"] != num["n"] or num["ek"] + num["es"] != num["e"] + 1:
        die("%s: the counts do not add up" % key)
    v = {k: str(x) for k, x in num.items()}
    # 0.585 in the table; the record prints 58 %
    v["med"] = str(int(100 * statistics.median(Decimal(r["relative_change"]) for r in rows)))

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: v[mm.group(1)], t)
    phrases = [fill(p) for p in spec["desc_phrases"]]
    readme = flat(files[spec["readme"]].replace("**", ""))
    for p in phrases:
        if flat(p) not in readme:
            die("%s: phrase not in the zip's README.md: %r" % (key, p))
    title = fill(spec["title"])
    check_description(rec, title, phrases)
    st = STATUS[key]
    return {
        "id": key, "kind": MCTILT_KIND, "mctilt": True, "name": title,
        "object": fill(spec["object"]), "gaia_dr4_source_id": "",
        "summary": fill(spec["summary"]), "what": fill(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "n_systems": num["n"], "n_clean": num["cl"],
        "systems_text": fill(spec["sample"]), "result": fill(spec["result"]), "test": fill(spec["test"]),
        "earlier_mentions": fill(spec["earlier"]), "main_caveat": fill(spec["caveat"]),
        "values": dict(sorted(v.items())),
        "sources": {
            "values": "counted from %s in %s, checked against the zip's %s" % (
                spec["table"], rec.src(spec["zip"]), spec["sums"]),
            "text": "the zip's README.md (phrases in gen_tables.py MCTILT, each found there) and the record's published "
                    "description (%s)" % ("checked against the Zenodo API in this run" if rec.description is not None else
                                          "checked only when run online")},
    }


def build_rvnoise(rec):
    """The one entry of the velocity-noise record: a population result; its stars are not entries."""
    spec = RVNOISE
    key = spec["key"]
    names = [spec[k] for k in ("states", "share", "counts", "noise")]
    files = zip_members(rec, spec, names)
    states, share, counts, noise = (list(csv.DictReader(io.StringIO(files[n]))) for n in names)
    v = {"nfile": "%.1f" % (sum(int(r["stars"]) for r in counts) / 1e6)}
    for tag, mag in (("12", "12-13"), ("13", "13-13.5")):
        flagged = {r["state"]: int(r["stars"]) for r in states if r["g_rvs"] == mag and r["share_of_dr4_flags"]}
        few = sum(x for s, x in flagged.items() if s.startswith("too few valid transits"))
        total = sum(flagged.values())
        if flagged["still flagged"] + flagged["not significant"] + few != total:
            die("%s: the states of the flag at %s do not add up" % (key, mag))
        for k, x in (("k", flagged["still flagged"]), ("i", flagged["not significant"]), ("w", few)):
            v[k + tag] = "%.0f" % (100.0 * x / total)
        row, = (r for r in share if r["g_rvs"] == mag and r["group"] == "flagged by DR4")
        v["s" + tag] = "{:,}".format(int(row["stars"]))
        v["r" + tag] = "%.0f" % (100 * float(row["real_share_at_most"]))

    def cell(mag, visits):
        row, = (r for r in noise if (r["g_rvs"], r["visits"], r["period_days"]) == (mag, visits, "1-10"))
        lo, hi = ("%.0f" % float(row["kms_3in10000_" + x]) for x in ("low", "high"))
        one_in = 1 / float(row["share_s5"])
        return "{:,.0f}".format(float("%.2g" % one_in)), lo if lo == hi else "%s-%s" % (lo, hi)
    many = [(mag, cell(mag, "30 or more")) for mag in ("9.0-9.5", "10.0-10.5", "12.0-12.5", "13.0-13.5")]
    (v["f9"], _), (_, v["a10"]), (v["f12"], v["a12"]), (v["f13"], v["a13"]) = (x for _, x in many)
    v["b12"] = cell("12.0-12.5", "10-19")[1]

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda mm: v[mm.group(1)], t)
    check_description(rec, spec["title"], [fill(p) for p in spec["desc_phrases"]])
    st = STATUS[key]
    return {
        "id": key, "kind": RVNOISE_KIND, "rvnoise": True, "name": spec["title"],
        "object": fill(spec["object"]), "gaia_dr4_source_id": "",
        "summary": fill(spec["summary"]), "what": fill(spec["what"]),
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "stars_in_file_million": v["nfile"],
        "systems_text": fill(spec["sample"]), "result": fill(spec["result"]), "real_share": fill(spec["real"]),
        "test": fill(spec["test"]), "new": spec["new"], "earlier_mentions": spec["not_new"],
        "main_caveat": spec["caveat"], "legend": fill(spec["legend"]),
        # only the values the description prints; the others are in the record's table
        "false_alarms": [["9-9.5", "1 of " + v["f9"], "–"], ["10-10.5", "–", v["a10"]],
                         ["12-12.5", "1 of " + v["f12"], v["a12"]], ["13-13.5", "1 of " + v["f13"], v["a13"]]],
        "flag_states": [[mag] + [v[k + tag] + " %" for k in "kiw"] for tag, mag in (("12", "12-13"), ("13", "13-13.5"))],
        "values": dict(sorted(v.items())),
        "sources": {
            "values": "computed from %s in %s, each checked against the zip's SHA256SUMS.txt" % (
                ", ".join(n.split("/", 1)[1] for n in names), rec.src(spec["zip"])),
            "text": "the record's published description (phrases in gen_tables.py RVNOISE; %s)" % (
                "checked against the Zenodo API in this run" if rec.description is not None else
                "checked only when run online")},
    }


def build_poos(rec):
    """The one entry of the further out-of-window tests: population tests; the stars are not entries."""
    spec = POOS
    key = spec["key"]
    with zipfile.ZipFile(rec.path(spec["zip"])) as z:
        data = z.read(spec["scores"])
        if "%s  %s" % (sha256(data), spec["scores"].split("/", 1)[1]) not in z.read(spec["sums"]).decode("utf-8"):
            die("%s: %s does not match the zip's checksum file" % (key, spec["scores"]))
    ids = [r["source_id"] for r in csv.DictReader(io.StringIO(gzip.decompress(data).decode("utf-8")))]
    if len(set(ids)) != len(ids):
        die("%s: a star twice in %s" % (key, spec["scores"]))
    n = "{:,}".format(len(ids))

    def fill(t):
        return t.replace("{n}", n)
    check_description(rec, spec["title"], [fill(p) for p in spec["desc_phrases"]])
    st = STATUS[key]
    return {
        "id": key, "kind": POOS_KIND, "poos": True, "name": spec["title"],
        "object": fill(spec["object"]), "gaia_dr4_source_id": "",
        "summary": fill(spec["summary"]), "what": spec["what"],
        "zenodo_doi": rec.doi, "published_utc": PUBLISHED_UTC[key],
        "status": st[0], "rnaas_doi": st[1], "ads_url": st[2], "rnaas_status": st[3],
        "aliases": [], "n_scored": len(ids), "test": spec["tests"], "contents": spec["contents"],
        "score": fill(spec["score"]), "main_caveat": spec["caveat"],
        "sources": {
            "values": "n_scored: rows of %s in %s, checked against the zip's SHA256SUMS.txt" % (
                spec["scores"].split("/", 1)[1], rec.src(spec["zip"])),
            "text": "the record's published description (phrases in gen_tables.py POOS; %s)" % (
                "checked against the Zenodo API in this run" if rec.description is not None else
                "checked only when run online")},
    }


# ---------------------------------------------------------------- render
def papers(e):
    parts = ["[Zenodo](https://doi.org/%s)" % e["zenodo_doi"]]
    if e.get("zenodo_version"):  # a record read in a later version: name the earlier ones
        parts[0] += " (version %s; %s)" % (e["zenodo_version"], ", ".join(
            "version %d: [%s](https://doi.org/%s)" % (i, d, d) for i, d in enumerate(e["earlier_versions"], 1)))
    if e["rnaas_doi"]:
        parts.append("[RNAAS](https://doi.org/%s)" % e["rnaas_doi"])
    else:
        parts.append("RNAAS: -")
    if e["ads_url"]:
        parts.append("[ADS](%s)" % e["ads_url"])
    return " · ".join(parts)


def status_cell(e):
    s = e["status"]
    if s == "refuted":
        s += ": " + REFUTED_REASON[e["id"]]
    return s


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


NL = "\n"


def slug(heading):
    """GitHub's anchor for a heading."""
    return re.sub(r"[^a-z0-9 _-]", "", heading.lower()).replace(" ", "-")


def heading(e):
    if e.get("etv") or e.get("e17") or e.get("rveph") or e.get("rvephadd") or e.get("rvephadd2") or e.get("elswr") \
            or e.get("bafe") or e.get("drop") or e.get("acc") or e.get("rvt") or e.get("eph") or e.get("pf") \
            or e.get("ephrv") or e.get("mcapse") or e.get("mctilt") or e.get("rvnoise") \
            or e.get("poos"):
        return e["name"]
    if e.get("dcn") and e["name"]:
        return "%s: Gaia DR4 %s" % (e["name"], e["gaia_dr4_source_id"])
    if e["kind"] == "candidate dark companion":
        return "Gaia DR4 %s" % e["gaia_dr4_source_id"]
    if e["kind"] == EB_KIND and e.get("name"):
        return "%s: Gaia DR4 %s" % (e["name"], e["gaia_dr4_source_id"])
    if e["kind"] == EB_KIND:
        return "TIC %s: Gaia DR4 %s" % (e["tic"], e["gaia_dr4_source_id"])
    if e["kind"] in (TC_KIND, EBCHAR_KIND):
        return "TIC %s: Gaia DR4 %s" % (e["tic"], e["gaia_dr4_source_id"])
    return "Event %s: lens Gaia DR4 %s" % (e["id"], e["gaia_dr4_source_id"])


def period_text(e):
    if e["period_yr"]:
        return "%s yr (%s ± %s d)" % (e["period_yr"], e["period_days"], e["period_days_err"])
    return "%s ± %s d" % (e["period_days"], e["period_days_err"])


def render_blocks(entries):
    dark = [e for e in entries if e["kind"] == "candidate dark companion" and not e.get("dcn")]
    dcn = [e for e in entries if e.get("dcn")]
    evs = [e for e in entries if e["kind"].startswith("predicted")]
    ebs = [e for e in entries if e["kind"] == EB_KIND]
    tcs = [e for e in entries if e["kind"] == TC_KIND]
    b = {}
    rows = []
    for i, e in enumerate(entries, 1):
        if e.get("etv") and e.get("n_not_kept"):
            what = e["what"]
            obj = "[%d systems (tier A %d, tier B %d, not kept %d)](#%s)" % (
                e["n_tier_a"] + e["n_tier_b"] + e["n_not_kept"], e["n_tier_a"], e["n_tier_b"], e["n_not_kept"],
                slug(heading(e)))
        elif e.get("etv"):
            what = e["what"]
            obj = "[%d systems (tier A %d, tier B %d)](#%s)" % (
                e["n_tier_a"] + e["n_tier_b"], e["n_tier_a"], e["n_tier_b"], slug(heading(e)))
        elif e.get("e17"):
            what = e["what"]
            obj = "[%d systems (%d pairs)](#%s)" % (e["n_systems"], e["n_pairs"], slug(heading(e)))
        elif e.get("rveph"):
            what = e["what"]
            obj = "[%d TOIs (tier 1: %d, tier 2: %d, tier 3: %d)](#%s)" % (e["n_tois"], *e["n_tiers"], slug(heading(e)))
        elif e.get("rvephadd"):
            what = e["what"]
            obj = "[%d TOIs (tier 2: %d, tier 3: %d)](#%s)" % (e["n_tois"], *e["n_tiers"], slug(heading(e)))
        elif e.get("rvephadd2"):
            what = e["what"]
            obj = "[%s](#%s)" % (e["gaia_dr4_source_id"], slug(heading(e)))
        elif e.get("elswr"):
            what = e["what"]
            obj = "[%d candidates (primary %d, secondary %d)](#%s)" % (
                e["n_candidates"], e["n_primary"], e["n_secondary"], slug(heading(e)))
        elif e.get("bafe"):
            what = e["what"]
            obj = "[population: %d systems, %d matched controls](#%s)" % (
                e["n_systems"], e["n_controls"], slug(heading(e)))
        elif e.get("drop"):
            what = e["what"]
            obj = "[population: %s dropped stars (Test 1), %d orbits (Test 2)](#%s)" % (
                e["n_test1"], e["n_test2"], slug(heading(e)))
        elif e.get("acc"):
            what = e["what"]
            obj = "[population: {:,} stars, held-out half {:,}](#{})".format(
                e["n_stars"], e["n_heldout"], slug(heading(e)))
        elif e.get("rvt"):
            what = e["what"]
            obj = "[population: {:,} stars, {:,} from APOGEE DR20](#{})".format(
                e["n_stars"], e["n_apogee"], slug(heading(e)))
        elif e.get("eph"):
            what = e["what"]
            obj = "[population: {:,} systems, {:,} timed by TESS](#{})".format(
                e["n_systems"], e["n_timed"], slug(heading(e)))
        elif e.get("pf"):
            what = e["what"]
            obj = "[prediction list: {:,} events, {:,} new pairs](#{})".format(
                e["n_pairs"], e["n_new"], slug(heading(e)))
        elif e.get("ephrv"):
            what = e["what"]
            obj = "[population: {:,} BLG, {:,} GD and {:,} ASAS-SN stars](#{})".format(
                e["n_blg"], e["n_gd"], e["n_asn"], slug(heading(e)))
        elif e.get("mcapse"):
            what = e["what"]
            obj = "[candidate list: {:,} systems, {:,} of grade A](#{})".format(
                e["n_systems"], e["n_grade_a"], slug(heading(e)))
        elif e.get("mctilt"):
            what = e["what"]
            obj = "[candidate list: %d systems, %d without a mark](#%s)" % (
                e["n_systems"], e["n_clean"], slug(heading(e)))
        elif e.get("rvnoise"):
            what = e["what"]
            obj = "[population: 1.34 million ordinary stars; test repeated for %s million](#%s)" % (
                e["stars_in_file_million"], slug(heading(e)))
        elif e.get("poos"):
            what = e["what"]
            obj = "[population: further tests; {:,} orbits scored](#{})".format(e["n_scored"], slug(heading(e)))
        elif e in dcn:
            what = "dark companion%s, %s Msun, %s d" % (
                " (secondary list)" if e["note_table"] == DCN_TABLE["new_lower"] else "",
                e["companion_mass_msun"], e["period_days"])
            obj = "[%s](#%s)" % (e["gaia_dr4_source_id"], slug(heading(e)))
        elif e in dark:
            what = "dark companion, %s Msun, %s" % (
                e["companion_mass_msun"], ("%s yr" % e["period_yr"]) if e["period_yr"] else "%s d" % e["period_days"])
            obj = "[%s](#%s)" % (e["gaia_dr4_source_id"], slug(heading(e)))
        elif e in ebs or e in tcs or e.get("ebchar"):
            what = e["what"]
            obj = "[%s](#%s)" % (e["gaia_dr4_source_id"], slug(heading(e)))
        else:
            what = "lens of event %s, %s" % (e["id"], e["closest_approach"])
            obj = "[%s](#%s)" % (e["gaia_dr4_source_id"], slug(heading(e)))
        rec = e["zenodo_doi"].rsplit(".", 1)[1]
        rows.append([str(i), obj, what, status_cell(e), "[%s](https://doi.org/%s)" % (rec, e["zenodo_doi"])])
    b["summary"] = table(["#", "Object (Gaia DR4 id)", "What", "Status", "Zenodo"], rows)

    out = []
    for e in dark:
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Position** (ICRS, J2017.5): RA %s, Dec %s (%s)" % (e["ra_deg"], e["dec_deg"], e["radec_sexagesimal"]),
            "- **Gaia G:** %s" % e["gaia_g"],
            "- **Other names:** %s" % "; ".join(e["aliases"]),
            "- **Companion mass:** M2 = %s Msun (68 %%: %s-%s), above %s at 2 sigma; %s" % (
                e["companion_mass_msun"], e["companion_mass_68_lo"], e["companion_mass_68_hi"],
                e["companion_mass_2sigma_lower"], e["companion_mass_note"]),
            "- **Period:** %s, %s" % (period_text(e), e["period_basis"]),
            "- **Host:** %s" % e["host"],
            "- **Caveat:** %s" % e["main_caveat"],
        ] + (["- **Earlier mentions:** %s" % e["earlier_mentions"]] if e.get("earlier_mentions") else []) + [
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            '<img src="%s" width="600" alt="Figure for Gaia DR4 %s">' % (e["figure"], e["gaia_dr4_source_id"]),
            "",
            "*%s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"],
        ]))
    b["dark-sections"] = (NL + NL).join(out)

    out = []
    for e in evs:
        pm = ("; a proper-motion fit over ±2 / ±5 yr leaves %s / %s mas of it" % (
            e["shift_left_pm_fit_2yr_mas"], e["shift_left_pm_fit_5yr_mas"]) if e["shift_left_pm_fit_2yr_mas"] else "")
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Lens:** Gaia DR4 %s%s, RA %s, Dec %s (ICRS, J2017.5), G = %s; class: %s" % (
                e["gaia_dr4_source_id"],
                "".join(", also " + a for a in e["aliases"] if not a.startswith("Gaia DR3 ")),
                e["ra_deg"], e["dec_deg"], e["gaia_g"], e["lens_class"]),
            "- **Source:** Gaia DR4 %s, RA %s, Dec %s (ICRS, J2017.5), G = %s" % (
                e["source_gaia_dr4_id"], e["source_ra_deg"], e["source_dec_deg"], e["source_gaia_g"]),
            "- **Closest approach:** %s (± %s d, 1 sigma), d_min = %s ± %s mas" % (
                e["closest_approach"], e["closest_approach_sigma_days"], e["d_min_mas"], e["d_min_sigma_mas"]),
            "- **Peak shift:** %s mas (%s-%s)%s%s" % (
                e["peak_shift_mas"], e["peak_shift_lo_mas"], e["peak_shift_hi_mas"],
                "; " + e["peak_shift_note"] if e["peak_shift_note"] else "", pm),
            "- **Observing window:** %s" % e["observing_window"],
            "- **Precision needed:** %s mas" % e["precision_needed_mas"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            "**How to observe.** " + e["how_to_observe"][0].upper() + e["how_to_observe"][1:],
        ]))
    b["event-sections"] = (NL + NL).join(out)

    out = []
    for e in ebs:
        if e.get("ltte_fit"):
            out.append(NL.join([
                "### " + heading(e), "",
                "- **Position** (approximate, J2000: the query centre in the record's code): RA %s, Dec %s (%s)" % (
                    e["ra_deg"], e["dec_deg"], e["radec_sexagesimal"]),
                "- **Gaia G:** %s (as the note prints it)" % e["gaia_g"],
                "- **Other names:** %s" % "; ".join(e["aliases"]),
                "- **Eclipsing pair:** %s" % e["pair"],
                "- **Eclipse timing:** %s" % e["timing"],
                "- **Third body:** %s" % e["third_body"],
                "- **New:** %s" % e["new"],
                "- **Earlier mentions:** %s" % e["earlier_mentions"],
                "- **Caveat:** %s" % e["main_caveat"],
                *([erratum_line(e)] if e.get("erratum") else []),
                "- **Status:** %s" % status_cell(e),
                "- **Papers:** %s" % papers(e),
                "",
                '<img src="%s" width="600" alt="Figure for %s (Gaia DR4 %s)">' % (
                    e["figure"], e["name"], e["gaia_dr4_source_id"]),
                "",
                "*%s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"],
            ]))
            continue
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Position** (ICRS, J2017.5): RA %s, Dec %s (%s)" % (e["ra_deg"], e["dec_deg"], e["radec_sexagesimal"]),
            "- **Gaia G:** %s" % e["gaia_g"],
            "- **Other names:** %s" % "; ".join(e["aliases"]),
            "- **Eclipsing pair:** %s" % e["pair"],
            "- **Eclipse timing:** %s" % e["timing"],
            "- **Third body:** %s" % e["third_body"],
            "- **Distance:** %s" % e["distance"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            '<img src="%s" width="600" alt="Figure for TIC %s (Gaia DR4 %s)">' % (
                e["figure"], e["tic"], e["gaia_dr4_source_id"]),
            "",
            "*%s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"],
        ]))
    b["eb-sections"] = (NL + NL).join(out)

    out = []
    for e in tcs:
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Position** (%s): RA %s, Dec %s (%s)" % (e["coord_epoch"], e["ra_deg"], e["dec_deg"],
                                                       e["radec_sexagesimal"]),
            "- **Magnitudes:** Gaia G %s; V %s" % (e["gaia_g"], e["v_mag"]),
            "- **Other names:** %s" % "; ".join(e["aliases"]),
            "- **Transit:** %s" % e["transit"],
            "- **Companion:** %s" % e["companion"],
            "- **Host:** %s" % e["host"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Ephemeris:** %s" % e["ephemeris"],
            erratum_line(e),
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            '<img src="%s" width="600" alt="Figure for TIC %s (Gaia DR4 %s)">' % (
                e["figure"], e["tic"], e["gaia_dr4_source_id"]),
            "",
            "*%s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"],
        ]))
    b["tc-sections"] = (NL + NL).join(out)

    out = []
    for e in dcn:
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Position** (ICRS, J2017.5): RA %s, Dec %s (%s)" % (e["ra_deg"], e["dec_deg"], e["radec_sexagesimal"]),
            "- **Gaia G:** %s" % e["gaia_g"],
            "- **Other names:** %s" % "; ".join(e["aliases"]),
            "- **In the note:** %s" % e["note_table"],
            "- **Companion mass:** M2 = %s Msun (68 %%: %s-%s), above %s at 2 sigma; %s; DPAC nss_masses: %s "
            "(%s-%s)" % (e["companion_mass_msun"], e["companion_mass_68_lo"], e["companion_mass_68_hi"],
                         e["companion_mass_2sigma_lower"], e["companion_mass_note"], e["dpac_m2_msun"],
                         e["dpac_m2_lower"], e["dpac_m2_upper"]),
            "- **Period:** %s, %s" % (period_text(e), e["period_basis"]),
            "- **Host:** %s" % e["host"],
            "- **Dark-companion test:** %s" % e["dark_test"],
            "- **Caveat:** %s" % e["main_caveat"],
        ] + (["- **Earlier mentions:** %s" % e["earlier_mentions"]] if e["earlier_mentions"] else []) + [
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
        ]))

    def cite(rep):
        return "%s ([%s](https://doi.org/%s), posted %s UTC)" % (rep["who"], rep["doi"], rep["doi"], rep["when"])

    def cites(reps):
        rest = [cite(x) for x in reps[1:]]
        return cite(reps[0]) + ("" if not rest else ", then " + (rest[0] if len(rest) == 1 else
                                                                 ", ".join(rest[:-1]) + " and " + rest[-1]))

    prior = [c for c in DCN_CHECKS if c["table"] == "prior_reported"]
    if prior:
        out.append(NL.join(
            ["**Reported earlier by others** (Table 2 of the note): this project's re-fit of these is an "
             "independent check, not a first report, and they are not entries of this list.", ""]
            + ["- Gaia DR4 %s (%s): independent re-fit; first reported by %s. Re-fit M2 = %s Msun (68 %%: %s-%s); "
               "DPAC nss_masses: %s (%s-%s)." % (
                   c["gaia_dr4_source_id"], c["description"], cites(c["reports"]), c["refit_m2"],
                   c["refit_m2_68_lo"], c["refit_m2_68_hi"], c["dpac_m2"], c["dpac_m2_lower"], c["dpac_m2_upper"])
               for c in prior]))
    for c in DCN_CHECKS:
        if c["table"] == "appendix_dpac":
            reps = [cite(x) for x in c["reports"]]
            out.append("**Appendix** (already flagged by Gaia DPAC, not our claim): Gaia DR4 %s (%s): DPAC "
                       "nss_masses gives %s (%s-%s) Msun; this project's re-fit gives %s (68 %%: %s-%s); a "
                       "hierarchical triple is not excluded. Also listed by %s." % (
                           c["gaia_dr4_source_id"], c["description"], c["dpac_m2"], c["dpac_m2_lower"],
                           c["dpac_m2_upper"], c["refit_m2"], c["refit_m2_68_lo"], c["refit_m2_68_hi"],
                           reps[0] if len(reps) == 1 else ", ".join(reps[:-1]) + " and " + reps[-1]))
    b["dcn-sections"] = (NL + NL).join(out)

    for spec in ETV_SPECS:
        out = []
        for e in (x for x in entries if x.get("etv") and x["id"] == spec["key"]):
            out.append(NL.join(
                ["### " + heading(e), ""]
                + ["- **%s:** %s" % (label, e[ekey]) for label, ekey, _t in spec["bullets"]]
                + ([erratum_line(e)] if e.get("erratum") else [])
                + ["- **%s:** %s" % (label, text) for label, text in e.get("regrade_bullets", [])]
                + ["- **Status:** %s" % status_cell(e), "- **Papers:** %s" % papers(e), "",
                   table([h for h, _k in spec["readme_cols"]],
                         [[s[k] if k in ("group", "name", "gaia_dr4_source_id") else s["printed"][k]
                           for _h, k in spec["readme_cols"]] for s in e["systems"]]),
                   "", spec["legend"], "",
                   '<img src="%s" width="800" alt="%s">' % (e["figure"], spec["alt"] % len(e["systems"])), "",
                   "*%s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"]]))
        b[spec["block"]] = (NL + NL).join(out)

    def member(gid, name):
        return gid if name.startswith("Gaia DR") else "%s (%s)" % (gid, name)
    out = []
    for e in (x for x in entries if x.get("e17")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Systems:** %s" % e["systems_text"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Controls:** %s" % e["controls"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Flags:** %s" % e["flags"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["#", "System", "Companion (Gaia DR4)", "Companion class", "Primary (Gaia DR4)", "Cl.",
                   "θ (arcsec)", "s (au)"],
                  [[p["rank"], p["system"], member(p["companion_gaia_dr4_id"], p["companion"]), p["companion_type"],
                    member(p["primary_gaia_dr4_id"], p["primary"]), p["printed"]["primary_class"],
                    p["printed"]["theta_arcsec"], p["printed"]["s_au"]] for p in e["pairs"]]),
            "",
            "Column #: the record's pair number (the rank in its frozen ranking of the gate-passing pairs), which its caveats "
            "use; one companion with two primaries is one system. Companion class: cool WD (Gaia photometry) = a cool "
            "white-dwarf candidate from Gaia BP-RP and M_G only; L0 = spectral type from the SDSS optical spectrum. "
            "Cl.: photometric class of the primary (WD: white dwarf; K, M, FG: main sequence; Gi: giant or subgiant). "
            "θ: separation at J2017.5; s: projected separation at the primary's parallax. Values as the note's Table 1 "
            "prints them; the record's `%s` gives the positions (ICRS, J2017.5), parallaxes, proper motions, colours, "
            "the false-pair calibration and notes of every pair. The record has no figure." % E17["csv"],
        ]))
    b["e17-sections"] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("rveph")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Systems:** %s" % e["systems_text"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Controls:** %s" % e["controls"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Flags:** %s" % e["flags"],
            erratum_line(e),
            note_line(e),
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["Tier", "TOI", "TIC", "Gaia DR4 source_id", "P (d)", "K (km/s)", "m2 sin i (MJ)", "Class", "Flags"],
                  [[t["tier"], t["toi"], t["tic_id"], t["gaia_dr4_source_id"], t["printed"]["p_d"],
                    " ".join([t["printed"]["k"]] + ([e["note_mark"][t["toi"]]] if t["toi"] in e["note_mark"] else [])),
                    t["printed"]["m2"], t["class"], t["printed"]["flags"]] for t in e["tois"]]),
            "",
            e["legend"],
        ]))
    b[RVEPH["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("rvephadd")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Systems:** %s" % e["systems_text"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Flags:** %s" % e["flags"],
            erratum_line(e),
            note_line(e),
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["Tier", "TOI", "TIC", "Gaia DR4 source_id", "P (d)", "K (km/s)", "m2 sin i (MJ)", "Class", "Flags"],
                  [[t["tier"], t["toi"], t["tic_id"], t["gaia_dr4_source_id"], t["printed"]["p_d"], t["printed"]["k"],
                    t["printed"]["m2"], t["class"], t["printed"]["flags"]] for t in e["tois"]]),
            "",
            e["legend"],
        ]))
    b[RVEPHADD["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("rvephadd2")):
        t = e["toi"]["printed"]
        out.append(NL.join([
            "### " + heading(e), "",
            "- **System:** %s" % e["systems_text"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["TOI", "TIC", "Gaia DR4 source_id", "P (d)", "Epochs", "K (km/s)", "m2 sin i (MJ), TIC M1",
                   "m2 sin i (MJ), FLAME M1"],
                  [[e["aliases"][0], e["tic_ids"], e["gaia_dr4_source_id"], t["p_d"], t["n_epochs"], t["k"],
                    t["m2_tic"], t["m2_flame"]]]),
            "",
            e["legend"],
        ]))
    b[RVEPHADD2["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("elswr")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Candidates:** %s" % e["systems_text"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Controls:** %s" % e["controls"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Side lists:** %s" % e["side_lists"],
            "- **Version 2 (16 December 2026):** %s" % e["version_2"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["List", "Gaia DR4 source_id", "RA", "Dec", "G", "Label", "P_WR (pWC/pWN)", "Flag", "IR", "X-ray",
                   "XP", "WC pattern", "Prio."],
                  [[c["list"], c["gaia_dr4_source_id"], c["printed"]["ra"], c["printed"]["dec"], c["printed"]["g"],
                    c["label"], c["printed"]["p_wr"], c["classlabel_flag"], c["ir_faherty"], c["printed"]["xray"],
                    c["dr3_xp"], c["xp_wc_pattern_posthoc"], c["printed"]["prio"]] for c in e["candidates"]]),
            "",
            e["legend"], "",
            '<img src="%s" width="800" alt="Gaia DR3 XP spectra of the wC candidates, known WC stars and removed '
            'sources">' % e["figure"], "",
            "*Figure 1 of the note: %s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"],
        ]))
    b[ELSWR["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("bafe")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Sample:** %s" % e["systems_text"],
            "- **Result:** %s" % e["result"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["Group", "Parents", "With orbit", "Subgiants", "Median M2 (Msun, 95% interval)",
                   "M2 in 0.45–1.0 Msun", "Max M2 (Msun)", "Median e", "Median M2, log g ≥ 4.0 (systems)"],
                  [[g["group"], g["parents"], g["with_orbit"], g["subgiants"], g["median_m2_msun"], g["in_window"],
                    g["max_m2_msun"], g["median_e"], g["median_m2_logg_ge_4_msun"]] for g in e["groups"]]),
            "",
            e["legend"], "",
            '<img src="%s" width="600" alt="Companion-mass distributions of the [Ba/Fe] >= +1 systems and the matched '
            'controls">' % e["figure"], "",
            "*Figure 1 of the note: %s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"],
        ]))
    b[BAFE["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("drop")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Sample:** %s" % e["systems_text"],
            "- **Result:** %s" % e["result"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["Test", "Dropped DR3 orbits", "Kept DR3 orbits", "Matched ordinary stars", "Dropped against kept"],
                  [[t["test"], t["dropped"], t["kept"], t["ordinary"], t["ratio"]] for t in e["tests"]]),
            "",
            e["legend"], "",
            '<img src="%s" width="700" alt="Share of APOGEE stars whose velocity changes, and share of DR3 orbits '
            'fitting the APOGEE visits, for dropped and kept DR3 orbits">' % e["figure"], "",
            "*Figure 1 of the note: %s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"],
        ]))
    b[DROP["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("acc")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Sample:** %s" % e["systems_text"],
            "- **Result:** %s" % e["result"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Caveat:** %s" % e["main_caveat"],
            *([erratum_line(e)] if e.get("erratum") else []),
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["Model", "ρ, observed over expected (95% interval)"], [[m["model"], m["rho"]] for m in e["models"]]),
            "",
            e["legend"], "",
            '<img src="%s" width="700" alt="rho, the observed along-d signal over each model\'s expectation, for the '
            'single-star null, the Kepler-law prior, seven free-amplitude priors and the exact DR4 polynomial">'
            % e["figure"], "",
            "*Figure 1 of the note: %s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"],
        ]))
    b[ACC["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("rvt")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Sample:** %s" % e["systems_text"],
            "- **Result:** %s" % e["result"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["Model", "ρ, observed over expected (95% interval)"], [[m["model"], m["rho"]] for m in e["models"]]),
            "",
            e["legend"], "",
            '<img src="%s" width="700" alt="rho, the observed signal over each model\'s expectation, for the control '
            'null, the Kepler-law yardstick, six free-amplitude priors and the extrapolated DR4 polynomial (a), and the '
            'Kepler-law ratio by survey and set (b)">' % e["figure"], "",
            "*Figure 1 of the note: %s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"],
        ]))
    b[RVT["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("eph")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Sample:** %s" % e["systems_text"],
            "- **Result:** %s" % e["result"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Caveat:** %s" % e["main_caveat"],
            *([erratum_line(e)] if e.get("erratum") else []),
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["DR4 period (primary half)", "Observed systems", "Within 0.01 cycle", "0.01-0.05 cycle",
                   "Timed, more than 0.05 cycle off", "No valid TESS timing"], e["outcomes"]),
            "",
            table(["Scale factor on the DR4-propagated error", "Value (95% interval)"],
                  [[s["scale"], s["value"]] for s in e["scales"]]),
            "",
            e["legend"], "",
            '<img src="%s" width="700" alt="Outcome of every observed system of the primary half by DR4 period (a), '
            'and the scale factors on the DR4-propagated frequency and eclipse-time errors (b)">' % e["figure"], "",
            "*Figure 1 of the note: %s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"],
        ]))
    b[EPH["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("pf")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Search:** %s" % e["systems_text"],
            "- **New:** %s" % e["new"],
            "- **Conditional:** %s" % e["conditional"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Robust tier:** %s" % e["robust"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Roman:** %s" % e["roman"],
            "- **Version 2 (16 December 2026):** %s" % e["version_2"],
            "- **Version 3 (%s):** %s" % (e["version_3_date"], e["version_3"]),
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["Group (the record's column group)", "Pairs", "Lens-contaminated", "Astrometrically clean",
                   "Verified", "Source fidelity ≥ 0.5: pass / fail / no value", "Lens-binarity caution"],
                  e["groups"]),
            "",
            e["legend"],
        ]))
    b[PF["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("ephrv")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Samples:** %s" % e["systems_text"],
            "- **Test:** %s" % e["test"],
            "- **Result:** %s" % e["result"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["Sample", "n", "N_eff", "f [interval]", "f / sd_boot", "Z_decoy", "R [interval]",
                   "f, P < 1 d (n)", "f, 1-10 d (n)", "f, P ≥ 10 d (n)"], e["samples"]),
            "",
            table(["ASAS-SN cell", "n", "f [interval]"], e["cells"]),
            "",
            e["legend"],
        ]))
    b[EPHRV["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("ebchar")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Position** (approximate, J2000: from the 2MASS designation): RA %s, Dec %s (%s)" % (
                e["ra_deg"], e["dec_deg"], e["radec_sexagesimal"]),
            "- **Gaia G:** %s (as the note prints it); distance %s pc" % (e["gaia_g"], e["distance_pc"]),
            "- **Other names:** %s" % "; ".join(e["aliases"]),
            "- **Already known:** %s" % e["earlier_mentions"],
            "- **Added by this record:** %s" % e["new"],
            "- **Ephemeris:** %s" % e["ephemeris"],
            "- **Geometry:** %s" % e["geometry"],
            "- **Masses and radii (model-dependent):** %s" % e["masses"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            '<img src="%s" width="700" alt="Figure for TIC %s (Gaia DR4 %s)">' % (
                e["figure"], e["tic"], e["gaia_dr4_source_id"]),
            "",
            "*%s Figure from the Zenodo record (CC BY 4.0).*" % e["caption"],
        ]))
    b[EBCHAR["block"]] = (NL + NL).join(out)

    out = []
    for e in (x for x in entries if x.get("mcapse")):
        out.append(NL.join([
            "### " + heading(e), "",
            "- **Sample:** %s" % e["systems_text"],
            "- **Result:** %s" % e["result"],
            "- **Tests and grades:** %s" % e["test"],
            "- **Listed or known before:** %s" % e["earlier_mentions"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Version 2 (1 January 2027):** %s" % e["version_2"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
        ]))
    b[MCAPSE["block"]] = (NL + NL).join(out)

    for e in (x for x in entries if x.get("mctilt")):
        b[MCTILT["block"]] = NL.join([
            "### " + heading(e), "",
            "- **Sample:** %s" % e["systems_text"],
            "- **Result:** %s" % e["result"],
            "- **Tests:** %s" % e["test"],
            "- **Listed or known before:** %s" % e["earlier_mentions"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
        ])
    earlier = [(i, e) for i, e in enumerate(entries, 1) if e.get("acc") or e.get("rvt") or e.get("eph")]
    for e in (x for x in entries if x.get("poos")):
        b[POOS["block"]] = NL.join([
            "### " + heading(e), "",
            "- **Continues:** %s" % "; ".join("entry %d, [%s](#%s)" % (i, x["name"], slug(heading(x))) for i, x in earlier),
            "- **Tests:** %s" % e["test"],
            "- **In the record:** %s" % e["contents"],
            "- **Catalogue of scores:** %s" % e["score"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
        ])
    for e in (x for x in entries if x.get("rvnoise")):
        b[RVNOISE["block"]] = NL.join([
            "### " + heading(e), "",
            "- **Sample:** %s" % e["systems_text"],
            "- **False alarms:** %s" % e["result"],
            "- **Flagged stars that really vary:** %s" % e["real_share"],
            "- **The flag with valid transits only:** %s" % e["test"],
            "- **New:** %s" % e["new"],
            "- **Not new:** %s" % e["earlier_mentions"],
            "- **Caveat:** %s" % e["main_caveat"],
            "- **Status:** %s" % status_cell(e),
            "- **Papers:** %s" % papers(e),
            "",
            table(["G_RVS", "Trials with a \"5 sigma\" sinusoid", "Amplitude reached in 3 of 10,000 trials (km/s)"],
                  e["false_alarms"]),
            "",
            table(["G_RVS", "Flags that survive", "No longer significant", "Fewer than 10 valid transits left"],
                  e["flag_states"]),
            "",
            e["legend"],
        ])
    return b


def note_line(e):
    """An entry's added note as one README line: '- **Note added <date>:** <text>'."""
    head, text = e["note_added"].split(": ", 1)
    return "- **%s:** %s" % (head, text)


def erratum_line(e):
    """An entry's erratum note as one README line: '- **Erratum <date>:** <text>'."""
    head, text = e["erratum"].split(": ", 1)
    return "- **%s:** %s" % (head, text)


CSV_COLUMNS = [
    "published_utc", "kind", "object", "gaia_dr4_source_id", "companion_or_event", "zenodo_doi", "rnaas_status",
    "status", "rnaas_doi", "ads_url",
    "ra_deg", "dec_deg", "coord_epoch", "gaia_g", "aliases",
    "ra_deg_j2000", "dec_deg_j2000",
    "source_gaia_dr4_id", "source_ra_deg", "source_dec_deg", "source_gaia_g",
    "companion_mass_msun", "companion_mass_68_lo", "companion_mass_68_hi", "companion_mass_2sigma_lower",
    "companion_mass_note", "period_days", "period_days_err", "period_yr", "period_basis", "host", "main_caveat",
    "lens_class", "closest_approach", "closest_approach_sigma_days", "d_min_mas", "d_min_sigma_mas",
    "peak_shift_mas", "peak_shift_lo_mas", "peak_shift_hi_mas", "peak_shift_note", "observing_window",
    "shift_left_pm_fit_2yr_mas", "shift_left_pm_fit_5yr_mas", "precision_needed_mas", "how_to_observe", "figure",
    # eclipsing binaries (added with TIC 398268505; appended so earlier columns keep their places)
    "eccentricity", "eccentricity_err", "eclipse_drift_min_per_yr", "eclipse_drift_err_min_per_yr",
    "de_dt_1e-3_per_yr", "de_dt_err_1e-3_per_yr", "ltte_semi_amplitude_min", "ltte_semi_amplitude_err_min",
    "ltte_without_s101_min", "ltte_without_s101_err_min", "outer_period_days", "outer_period_days_err",
    "distance_pc",
    # transiting-companion candidates (added with TIC 178484144; appended so earlier columns keep their places)
    "v_mag", "t_mid_bjd_tdb", "t_mid_err_d", "transit_depth_ppm", "transit_depth_err_ppm",
    "transit_depth_systematic_ppm", "transit_duration_h", "tess_sectors", "companion_radius_rjup",
    "companion_radius_err_rjup", "companion_radius_range_rjup", "companion_mass_if_star_msun", "host_teff_k",
    "host_radius_rsun", "host_radius_err_rsun", "host_mass_msun", "host_mass_err_msun", "distance_kpc",
    # dark-companion re-fit note (added with record 24905796; appended so earlier columns keep their places)
    "note_table", "dpac_m2_msun", "dpac_m2_lower", "dpac_m2_upper", "a0_over_a1", "a0_over_a1_2sigma_lo",
    "a0_over_a1_2sigma_hi", "companion_light_max_2sigma_pct", "single_star_margin_2sigma", "pair_margin_2sigma",
    "earlier_mentions",
    # eclipsing binary with a light-travel-time orbit (added with V2874 Cyg; appended so earlier columns keep
    # their places)
    "outer_period_yr", "outer_period_yr_err", "outer_eccentricity", "outer_eccentricity_err",
    "ltte_semi_amplitude_s", "ltte_semi_amplitude_err_s", "a12_sini_au", "a12_sini_err_au", "periastron_passages_yr",
    "outer_inclination_deg", "outer_inclination_err_deg", "photocentre_a0_mas", "timing_amplitude_ratio",
    "timing_amplitude_ratio_err", "eclipse_photocentre_ratio", "eclipse_photocentre_ratio_err", "mass_function_msun",
    "m3_msun_for_1p5_inner", "m3_err_msun", "m3_min_msun_for_1p5_inner", "n_oc_points", "new",
    # eclipse-timing confirmations, one entry of several systems (added with record 24946743; appended so earlier
    # columns keep their places). For this entry gaia_dr4_source_id and aliases list its tier-A then tier-B systems,
    # separated by "; ", in the same order; the per-system values are in values.json and the README.
    # For record 24961410, read in its version 2 (25244484), tier_a_source_ids and tier_b_source_ids list only the
    # systems that keep their confirmation in the version-2 re-grade; gaia_dr4_source_id and aliases still list all
    # 20 systems (tier A then tier B, as in version 1). The same holds for record 24946743, read in its version 2
    # (25307447): gaia_dr4_source_id and aliases still list all 15 tier-A and tier-B systems.
    "tier_a_source_ids", "tier_b_source_ids", "previously_reported_source_ids",
    # wide co-moving pairs, one entry of several pairs (added with record 24956918; appended so earlier columns keep
    # their places). For this entry gaia_dr4_source_id lists the companions, primary_source_ids the primaries and
    # pair_numbers the record's pair numbers, one per pair in the same order, separated by "; "; aliases lists the
    # members that have a name other than a Gaia identifier.
    "primary_source_ids", "pair_numbers",
    # RV companions of TOIs, one entry of several TOIs (added with record 24969301; appended so earlier columns keep
    # their places). For this entry gaia_dr4_source_id, aliases (the TOIs), tic_ids and tiers list the TOIs, one per
    # TOI in the record's order, separated by "; "; the per-TOI values are in values.json and the README.
    # The Wolf-Rayet candidates entry (record 25104359, read in its version 2, 25295652) uses gaia_dr4_source_id and
    # tiers too: its candidates and their list (primary or secondary), one per candidate in the record's order.
    # The [Ba/Fe] companion-mass entry (record 25115951) is a population result: one row with gaia_dr4_source_id
    # empty; its systems are in the record's BaFe_DR4_systems.csv and are not entries.
    # The dropped-orbits entry (record 25142658) is a population result too: one row with gaia_dr4_source_id empty;
    # its tested orbits are in the record's dropped_orbits_apogee.csv and are not entries.
    # The Roman out-of-sample entry (record 25178891) is a population result too: one row with gaia_dr4_source_id
    # empty; its stars are in the record's data/acc_oos_hosts_primary.csv and are not entries.
    # The RV-trend out-of-sample entry (record 25192410) is a population result too: one row with gaia_dr4_source_id
    # empty; its stars are in the record's data/rvt_oos_units_apogee_boss.csv and are not entries.
    # The eclipsing-binary ephemeris out-of-sample entry (record 25210453) is a population result too: one row with
    # gaia_dr4_source_id empty; its systems are in the record's data/eph_oos_systems.csv and are not entries.
    # The PF-DR4 prediction-list entry (record 25228243) is one row with gaia_dr4_source_id empty too; its lens-source
    # pairs are in the record's data/PF_DR4_LIST.csv and are not entries.
    # The eclipse-ephemeris RV entry (record 25551665) is a population result too: one row with gaia_dr4_source_id
    # empty; its three samples are not entries.
    # The velocity-noise entry (record 25892569) and the further out-of-window tests (25892825) are population results, and the Magellanic entries (records 25863947
    # and 25892460) are candidate lists: one row each with gaia_dr4_source_id empty; their stars are not entries.
    # The TIC 137580206 entry (record 25830632), a known eclipsing-binary candidate, uses t_mid_bjd_tdb and t_mid_err_d
    # for its primary mid-eclipse, and companion_mass_msun for its M-dwarf companion (model-dependent).
    "tic_ids", "tiers",
    # errata published in a record's description (added 9 December 2026 for the two RV-companion records; appended so
    # earlier columns keep their places). For record 24969301 it also carries the note added to its description on 23
    # December 2026 (TOI-860.01), after the erratum.
    "erratum",
]


def write_csv(entries, path):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLUMNS)
    for e in entries:
        row = dict(e)
        row["companion_or_event"] = e["summary"]
        row["aliases"] = "; ".join(e["aliases"])
        if e.get("note_in_csv"):  # a note added to the description, kept with the erratum (NOTES_ADDED "in_csv")
            row["erratum"] = "; ".join(x for x in (e.get("erratum"), e["note_added"]) if x)
        w.writerow([row.get(c, "") for c in CSV_COLUMNS])
    path.write_text(buf.getvalue(), encoding="utf-8", newline="\n")


def write_readme(blocks, path):
    text = path.read_text(encoding="utf-8")
    for name, body in blocks.items():
        pat = re.compile(r"(<!-- BEGIN %s -->\n)(?:.*?\n)?(<!-- END %s -->)" % (name, name), re.S)
        if len(pat.findall(text)) != 1:
            die("README.md needs exactly one block %s" % name)
        text = pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text)
    path.write_text(text, encoding="utf-8", newline="\n")


def keep_online_checks(keys, meta, entries):
    """--offline-add KEY ...: every record but those named must come out as values.json has it, apart from the fields that say how
    it was checked; those keep the last online run's text, as nothing was checked against Zenodo in this run."""
    old = json.loads((HERE / "values.json").read_text(encoding="utf-8"))
    how = ("checked_against_zenodo", "title", "live_utc")

    names = " ".join(keys)

    def same(a, b, skip):
        return {k: x for k, x in a.items() if k not in skip} == {k: x for k, x in b.items() if k not in skip}
    if set(old["packages"]) | set(keys) != set(meta):
        die("--offline-add %s: the other records are not those of values.json" % names)
    for k in meta:
        if k not in keys:
            if not same(meta[k], old["packages"][k], how + ("offline_note",)):
                die("--offline-add %s: record %s differs from values.json" % (names, k))
            meta[k] = old["packages"][k]
            meta[k] = old["packages"][k]
        elif k in old["packages"] and meta[k]["files_md5"] == old["packages"][k]["files_md5"]:
            # only its description changed: the last online check of files, title and time stands ("offline_note")
            meta[k].update({h: old["packages"][k][h] for h in how})
    dois = {meta[k]["doi"] for k in keys}
    before = [e for e in old["entries"] if e["zenodo_doi"] not in dois]
    others = [i for i, e in enumerate(entries) if e["zenodo_doi"] not in dois]
    if len(before) != len(others):
        die("--offline-add %s: the number of other entries changed" % names)
    for i, was in zip(others, before):
        now = json.loads(json.dumps(entries[i]))
        if not same(now, was, ("sources",)) or set(now["sources"]) != set(was["sources"]):
            die("--offline-add %s: entry %s differs from values.json" % (names, was["id"]))
        entries[i]["sources"] = was["sources"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--packages", type=Path, default=HERE / "_zenodo")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--offline-add", metavar="KEY", nargs="+", choices=sorted(FILE_RECORDS))
    ap.add_argument("--render-pdf-figures", action="store_true")
    a = ap.parse_args()
    a.offline = a.offline or bool(a.offline_add)
    pkgs, meta = get_packages(a.packages, a.offline)
    recs, rec_meta = get_file_records(a.packages, a.offline)
    meta.update(rec_meta)
    entries = build(pkgs, recs=recs, render=a.render_pdf_figures)
    if a.offline_add:
        keep_online_checks(a.offline_add, meta, entries)
    values = {"generated_by": "gen_tables.py", "packages": meta,
              "macros_used": {k: dict(sorted(p.used.items())) for k, p in pkgs.items()},
              "values_captured": {k: dict(sorted(r.captured.items())) for k, r in recs.items()},
              "entries": entries,
              "listed_not_entries": DCN_CHECKS}
    (HERE / "values.json").write_text(json.dumps(values, indent=1, ensure_ascii=False) + "\n",
                                      encoding="utf-8", newline="\n")
    write_csv(entries, HERE / "findings.csv")
    write_readme(render_blocks(entries), HERE / "README.md")
    print("ok: %d entries, %d macros used" % (len(entries), sum(len(p.used) for p in pkgs.values())))


if __name__ == "__main__":
    main()
