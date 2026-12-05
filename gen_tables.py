#!/usr/bin/env python3
"""Regenerate the tables of README.md, findings.csv, values.json and figures/ from the
published Zenodo packages.

Every number, date, coordinate and alias in the tables is read from the four published
Zenodo packages (the zip in each record):
  - note/numbers.tex     the numbers each note prints, as LaTeX macros;
  - data/coordinates.csv the dark-companion positions;
  - inputs/record/...    the Gaia DR4 rows of the microlensing events;
  - README.md            the other names of each star, and the phrases quoted below;
  - figure/*.png         the figures, checked against the package's CHECKSUMS.sha256.
The text around the numbers is fixed in this file. Each phrase taken from a package
README is checked to be in that README, so a changed package fails loudly.

Usage:
    python gen_tables.py                  # downloads the zips into ./_zenodo/ if missing
    python gen_tables.py --packages DIR   # use zips already in DIR
    python gen_tables.py --offline        # no network: skip the Zenodo checksum check

Needs only the Python 3 standard library. Licence: MIT (see README).
"""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = {"User-Agent": "gaia-dr4-findings-gen-tables/1.0"}
ZENODO_API = "https://zenodo.org/api/records/{rec}"

RECORDS = {
    "3798": {"record": "24812906", "zip": "gaia_dr4_3798169910636154368_v1.0.zip"},
    "2092": {"record": "24824526", "zip": "gaia_dr4_2092824730262458496_v1.0.zip"},
    "3557": {"record": "24825014", "zip": "gaia_dr4_3557553645007308800_v1.0.zip"},
    "trackb": {"record": "24843133", "zip": "trackb_dr4_microlensing_predictions_v1.0.zip"},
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
}
# Reason for a refuted entry (README, "Status"); empty while none is refuted.
REFUTED_REASON = {}

PUBLISHED_UTC = {"3798": "2026-12-04", "2092": "2026-12-04", "3557": "2026-12-04", "trackb": "2026-12-05"}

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


# ---------------------------------------------------------------- build entries
def build(pkgs, write_figures=True):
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
            "figure": "figures/" + fig_out.name, "figure_sha256": sha256(fig), "figure_bytes": len(fig),
            "figure_source": pkg.src(fig_rel), "caption": spec["caption"],
            "sources": {"numbers": pkg.src("note/numbers.tex"), "coordinates": pkg.src("data/coordinates.csv"),
                        "aliases": pkg.src("README.md")},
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
    for e in entries:
        if e["status"] not in STATUS_VOCAB:
            die("%s: status %r not in the vocabulary" % (e["id"], e["status"]))
        if e["status"] == "refuted" and not REFUTED_REASON.get(e["id"]):
            die("%s: a refuted entry needs its reason" % e["id"])
    return entries


# ---------------------------------------------------------------- render
def papers(e):
    parts = ["[Zenodo](https://doi.org/%s)" % e["zenodo_doi"]]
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
    if e["kind"] == "candidate dark companion":
        return "Gaia DR4 %s" % e["gaia_dr4_source_id"]
    return "Event %s: lens Gaia DR4 %s" % (e["id"], e["gaia_dr4_source_id"])


def period_text(e):
    if e["period_yr"]:
        return "%s yr (%s ± %s d)" % (e["period_yr"], e["period_days"], e["period_days_err"])
    return "%s ± %s d" % (e["period_days"], e["period_days_err"])


def render_blocks(entries):
    dark = [e for e in entries if e["kind"] == "candidate dark companion"]
    evs = [e for e in entries if e["kind"].startswith("predicted")]
    b = {}
    rows = []
    for i, e in enumerate(entries, 1):
        if e in dark:
            what = "dark companion, %s Msun, %s" % (
                e["companion_mass_msun"], ("%s yr" % e["period_yr"]) if e["period_yr"] else "%s d" % e["period_days"])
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
    return b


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
]


def write_csv(entries, path):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLUMNS)
    for e in entries:
        row = dict(e)
        row["companion_or_event"] = e["summary"]
        row["aliases"] = "; ".join(e["aliases"])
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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--packages", type=Path, default=HERE / "_zenodo")
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()
    pkgs, meta = get_packages(a.packages, a.offline)
    entries = build(pkgs)
    values = {"generated_by": "gen_tables.py", "packages": meta,
              "macros_used": {k: dict(sorted(p.used.items())) for k, p in pkgs.items()},
              "entries": entries}
    (HERE / "values.json").write_text(json.dumps(values, indent=1, ensure_ascii=False) + "\n",
                                      encoding="utf-8", newline="\n")
    write_csv(entries, HERE / "findings.csv")
    write_readme(render_blocks(entries), HERE / "README.md")
    print("ok: %d entries, %d macros used" % (len(entries), sum(len(p.used) for p in pkgs.values())))


if __name__ == "__main__":
    main()
