"""Run from repository root. Data stay outside git."""

import re, zipfile, hashlib, subprocess, datetime
from pathlib import Path
from collections import defaultdict
import pandas as pd
from rapidfuzz import process, fuzz

C = Path("../cache")
O = Path("../results")
C.mkdir(exist_ok=True)
O.mkdir(exist_ok=True)


def read(f, **kw):
    return pd.read_csv(f, dtype=str, keep_default_na=False, **kw)


def norm(s):
    return " ".join(re.findall("[a-z0-9]+", s.lower()))


def pad(s, n):
    return s.zfill(n) if s.isdigit() and len(s) in (n, n - 1) else ""


def save(d, n):
    d.to_csv(O / (n + ".csv"), index=False)


def zipped(s):
    z = zipfile.ZipFile(next(C.glob(s + "*.zip")))
    return read(
        z.open(next(x for x in z.namelist() if x.lower().endswith(".csv"))),
        encoding="latin1",
    )


def acquire(signed=False):
    rows = []
    for u in Path(__file__).with_name("sources.txt").read_text().splitlines():
        if "stanford.edu" in u and not signed:
            continue
        f = C / u.split("/")[-1]
        if not f.exists():
            t = f.with_suffix(".part")
            subprocess.run(["curl", "-fsSL", "--retry", "2", u, "-o", t], check=True)
            t.replace(f)
        with f.open("rb") as h:
            sha = hashlib.file_digest(h, "sha256").hexdigest()
        rows.append(
            dict(
                url=u,
                bytes=f.stat().st_size,
                sha256=sha,
                mtime_utc=datetime.datetime.fromtimestamp(
                    f.stat().st_mtime, datetime.timezone.utc
                ),
            )
        )
    save(pd.DataFrame(rows), "sources")


def identities():
    r = "data/curated/registry/"
    p = read("data/reports/hand_coding/current/programs.csv")
    assert p.site_id.is_unique and set(p.site_id) <= set(
        read(r + "program_sites.csv").site_id
    )
    assert not set(p.school_id) & set(
        read("data/reports/hand_coding/current/study_scope_exclusions.csv").school_id
    )
    e = read("data/assessments/edc_v3_1_2022_2025/school_matches.csv")
    e = e[e.school_id.isin(p.school_id) & e.match_status.eq("matched")].copy()
    e["id"] = e.NCESSchoolID.map(lambda x: pad(x, 12))
    assert not e.duplicated(["school_id", "school_year"]).any()
    ids = read(r + "identifier_crosswalk.csv")
    ids = ids[ids.entity_type.eq("school") & ids.entity_id.isin(p.school_id)]
    save(ids.groupby("namespace").entity_id.nunique().reset_index(), "namespaces")
    seen = defaultdict(set)
    state = defaultdict(set)
    for a in ids.itertuples():
        if a.namespace == "NCES_school_id":
            seen[a.entity_id].add(pad(a.native_id, 12))
        if a.namespace in (
            "TX_TEA_campus_id",
            "CA_CDS",
            "WA_OSPI_school_code",
            "IL_state_school_id",
        ):
            state[a.entity_id].add(a.native_id)
    ed = set(e.school_id)
    for a in e.itertuples():
        seen[a.school_id].add(a.id)
    c = pd.concat([zipped("ccd_sch_029_" + v) for v in ("2324", "2425")])
    assert not c.duplicated(["SCHOOL_YEAR", "NCESSCH"]).any()
    c.to_parquet(O / "national_ccd.parquet", index=False)
    st = defaultdict(set)
    names = defaultdict(set)
    block = defaultdict(dict)
    labels = {}
    for a in c.itertuples():
        i = a.NCESSCH
        labels[i] = a
        val = (
            a.ST_SCHID.split("-")[-1]
            if a.ST in ("TX", "WA")
            else "".join(re.findall("[0-9]", a.ST_SCHID))
        )
        st[a.ST, val].add(i)
        k = (a.ST, norm(a.LEA_NAME))
        names[k, norm(a.SCH_NAME)].add(i)
        block[k][i] = norm(a.SCH_NAME)
    priv = defaultdict(set)
    for a in zipped("pss").itertuples():
        priv[a.PSTABB, norm(a.PINST)].add(a.PPIN)
    rows = []
    for a in p.drop_duplicates("school_id").itertuples():
        i = a.school_id
        s = a.state_code
        k = s, norm(a.district_names)
        n = norm(a.school_name)
        v = seen[i]
        b = set().union(*(st[s, j] for j in state[i]))
        m = names[k, n]
        q = priv[s, n]
        u = v | b | m
        candidate = next(iter(u)) if len(u) == 1 else ""
        rec = labels.get(candidate)
        reason = "conflict" if len(u) > 1 else "no_identity"
        method = "edc_or_registry" if v else "state" if b else "name_district"
        if rec and rec.ST == s and not q:
            reason = ""
        elif q:
            reason = "private_candidate"
        elif candidate:
            reason = "outside_directory"
        near = (
            process.extract(n, block[k], scorer=fuzz.ratio, limit=3, score_cutoff=78)
            if reason and n
            else []
        )
        rows.append(
            dict(
                school_id=i,
                state=s,
                school=a.school_name,
                district=a.district_names,
                edc=i in ed,
                state_id=bool(state[i]),
                method=method,
                reason=reason,
                nces=candidate,
                alternatives="|".join(sorted(u)),
                pss="|".join(sorted(q)),
                fuzzy=str(near),
            )
        )
    d = pd.DataFrame(rows)
    d.loc[d.nces.ne("") & d.nces.duplicated(False), "reason"] = "shared_id"
    d.loc[d.reason.ne(""), "nces"] = ""
    d.loc[d.reason.ne(""), "method"] = "review"
    d["sector"] = d.nces.map(
        {
            i: {
                "Yes": "public_charter",
                "No": "public_noncharter",
                "Not applicable": "unknown",
            }.get(a.CHARTER_TEXT, "unknown")
            for i, a in labels.items()
        }
    ).fillna("unknown")
    d = d.merge(
        c.drop_duplicates("NCESSCH", keep="last")[
            ["NCESSCH", "LEAID", "SCHOOL_YEAR", "UPDATED_STATUS_TEXT", "CHARTER_TEXT"]
        ],
        left_on="nces",
        right_on="NCESSCH",
        how="left",
        validate="m:1",
    ).fillna("")
    private = p[
        p.public_funding_statuses.str.match("source_sector_private|private_school;")
    ].school_id
    ok = (
        d.school_id.isin(private)
        & d.reason.eq("private_candidate")
        & ~d.pss.str.contains("[|]")
        & ~d.pss.duplicated(False)
        & d.alternatives.eq("")
    )
    d.loc[ok, ["sector", "method", "reason"]] = ["private", "pss_and_sector", ""]
    save(d, "identity")
    save(d[d.reason.ne("")], "exceptions")
    print(d.method.value_counts(), d.reason.value_counts(), d.sector.value_counts())
    return p, d, e, c


def unique_link(x):
    x = x[x.seda_id.ne("")]
    return x[
        x.seda_id.ne("")
        & x.groupby("school_id").seda_id.transform("nunique").eq(1)
        & x.groupby("seda_id").school_id.transform("nunique").eq(1)
    ]


def link(p, d, e, c):
    w = read(C / "seda_crosswalk_2025.2.csv")
    w = w[w.imputed.eq("0")].copy()
    # Evidence for exactly the spring year on each row
    z = d[d.nces.ne("")][["school_id", "nces"]]
    a = z.merge(
        c[["NCESSCH", "SCHOOL_YEAR", "LEAID"]],
        left_on="nces",
        right_on="NCESSCH",
        validate="1:m",
    )
    a["year"] = a.SCHOOL_YEAR.str[:4].astype(int).add(1).astype(str)
    b = z.merge(e, left_on=["school_id", "nces"], right_on=["school_id", "id"])
    b["year"] = b.school_year.str[:4].astype(int).add(1).astype(str)
    b["LEAID"] = b.NCESDistrictID.map(lambda x: pad(x, 7))
    keys = ["school_id", "nces", "year", "LEAID"]
    a = pd.concat([a[keys], b[keys]]).drop_duplicates()
    assert not a.duplicated(["school_id", "year"]).any()
    for geo, col, width in [("sedasch", "nces", 12), ("sedaadmin", "LEAID", 7)]:
        t = w[w.geo.eq(geo)].copy()
        t[col] = t.id.str.zfill(width)
        t[geo] = t.seda_id.str.zfill(width)
        a = a.merge(
            t[["year", col, geo] + (["latcod", "loncod"] if width == 12 else [])],
            on=[col, "year"],
            how="left",
            validate="m:1",
        ).fillna("")
    save(a, "year_links")
    l = a.rename(columns={"sedasch": "seda_id"})
    h = (
        unique_link(l)[["school_id", "seda_id"]]
        .drop_duplicates()
        .rename(columns={"seda_id": "sedasch"})
    )
    save(l[l.seda_id.ne("") & ~l.school_id.isin(h.school_id)], "seda_conflicts")
    d = d.merge(h, how="left", validate="1:1").fillna("")

    def school(name):
        x = read(C / f"seda_{name}_2025.2.csv")
        x.sedasch = x.sedasch.str.zfill(12)
        assert not x.duplicated(["sedasch", "pooled_years"]).any()
        y = h.merge(x, on="sedasch", validate="1:m")
        y.to_parquet(O / (name + ".parquet"), index=False)
        return y[y.pooled_years.eq("2022-2025")].set_index("school_id")

    y = school("school_pool_cs")
    school("school_poolsub_cs")
    v = school("cov_school_pool")
    for k, f in [("achievement", "cs_mn_avg_ol"), ("growth", "cs_mn_lrn_ol")]:
        d[k] = d.school_id.isin(y.index[pd.to_numeric(y[f], errors="coerce").notna()])
    for f in [
        "totenrl",
        "perfrl",
        "perecd",
        "lep",
        "disab_tot",
        "perhsp",
        "magnet",
        "urbanicity",
    ]:
        d[f] = d.school_id.isin(v.index[~v[f].isin(["", ".", "-1", "-2", "-3"])])
    d["cov_complete"] = d[["totenrl", "perfrl", "lep", "perhsp"]].all(axis=1)
    d["ccd"] = d.nces.ne("")
    d["seda"] = d.sedasch.ne("")
    d["coords"] = d.school_id.isin(a[a.latcod.ne("") & a.loncod.ne("")].school_id)
    d["district_link"] = d.school_id.isin(a[a.sedaadmin.ne("")].school_id)
    p = p.copy()
    p["allocation_missing"] = p.elementary_model_status.eq("not_reported")
    p["inapplicable"] = p.elementary_model_status.str.startswith("not_applicable")
    p["allocation_review"] = ~p.elementary_model_status.isin(
        [
            "documented",
            "inferred",
            "not_reported",
            "not_applicable_secondary_entry",
            "not_applicable_preschool_only",
        ]
    )
    p["delivery_missing"] = ~p.delivery_structure.isin(["strand", "whole_school"])
    p["population_missing"] = ~p.population_model.isin(["one_way", "two_way"])
    p["specified"] = ~p[
        [
            "allocation_missing",
            "inapplicable",
            "allocation_review",
            "delivery_missing",
            "population_missing",
        ]
    ].any(axis=1)
    for name, j in [
        ("inventory", p),
        ("working", p[p.in_working_cohort.eq("1")]),
        ("confirmed", p[p.in_confirmed_qualifying_cohort.eq("1")]),
    ]:
        g = j.groupby("school_id")
        r = d.merge(
            g[
                [
                    "allocation_missing",
                    "allocation_review",
                    "inapplicable",
                    "delivery_missing",
                    "population_missing",
                    "specified",
                ]
            ]
            .any()
            .reset_index(),
            validate="1:1",
        )
        r["sites"] = r.school_id.map(g.size())
        r["schools"] = 1
        r["candidate"] = r.specified & r.achievement & r.cov_complete
        r["without_lep"] = r.specified & r.achievement & r.totenrl & r.perfrl & r.perhsp
        r["no_seda_id"] = r.ccd & ~r.seda
        r["no_estimate"] = r.seda & ~r.achievement
        r["review"] = r.reason.ne("")
        save(r, name)
        for col in ["sector", "state", "method", "achievement"]:
            out = r.groupby(col).sum(numeric_only=True).reset_index()
            save(out, name + "_" + col)
        print(name, r.sum(numeric_only=True).to_dict())


def districts():
    a = read(O / "year_links.csv")
    a = a[a.sedaadmin.ne("")]
    keys = ["sedaadmin", "year"]
    u = a[keys].drop_duplicates()
    for name in ["cov_admindist_annual", "admindist_annual_cs"]:
        out = []
        for x in read(C / f"seda_{name}_2025.2.csv", chunksize=50000):
            x.sedaadmin = x.sedaadmin.str.zfill(7)
            out.append(x.merge(u, on=keys, validate="m:1"))
        x = pd.concat(out, ignore_index=True)
        x.to_parquet(O / (name + ".parquet"), index=False)
        if "subgroup" in x:
            av = x[x.subgroup.eq("all") & x.subcat.eq("all") & x.cs_mn_avg_ol.ne("")]
            assert not av.duplicated(keys).any()
            a = a.merge(av[keys].assign(available=1), how="left", validate="m:1")
            save(
                a.groupby("year")
                .agg(
                    schools=("school_id", "size"),
                    admins=("sedaadmin", "nunique"),
                    with_admin_score=("available", "sum"),
                )
                .reset_index(),
                "district_year",
            )
            print(
                "admin estimates",
                av.sedaadmin.nunique(),
                u.sedaadmin.nunique(),
                a[a.available.eq(1)].school_id.nunique(),
            )


def audit():
    p = read("data/reports/hand_coding/current/programs.csv")
    d = read(O / "inventory.csv")
    r = p.merge(d[["school_id", "sector", "achievement", "method"]], validate="m:1")
    save(
        r.groupby(
            [
                "sector",
                "school_level",
                "achievement",
                "elementary_model_status",
                "delivery_structure",
                "population_model",
            ]
        )
        .size()
        .reset_index(name="sites"),
        "site_missingness",
    )
    save(
        r.groupby(["state_code", "method"]).school_id.nunique().reset_index(),
        "methods_state",
    )
    for name in ["school_pool_cs", "cov_school_pool"]:
        y = pd.read_parquet(O / (name + ".parquet"))
        cols = [
            k
            for k in [
                "cs_mn_avg_ol",
                "cs_mn_lrn_ol",
                "lep",
                "perecd",
                "perfrl",
                "totenrl",
                "magnet",
                "disab_tot",
            ]
            if k in y
        ]
        save(
            y.replace("", None)
            .groupby("pooled_years")[["school_id"] + cols]
            .count()
            .reset_index(),
            name + "_coverage",
        )
    for f in ["inventory", "working", "confirmed"]:
        y = read(O / (f + ".csv"))
        assert y.school_id.is_unique and y[y.nces.ne("")].nces.is_unique
        assert y[y.nces.ne("")].nces.str.fullmatch("[0-9]{12}").all()
        assert not (y.candidate.eq("True") & y.achievement.eq("False")).any()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--signed-seda-agreement",
        action="store_true",
        help="Only after signing the Stanford 2025.2 agreement",
    )
    args = parser.parse_args()
    acquire(args.signed_seda_agreement)
    tables = identities()
    if not args.signed_seda_agreement:
        raise SystemExit(0)
    link(*tables)
    audit()
    districts()
