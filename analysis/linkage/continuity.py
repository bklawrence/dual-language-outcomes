"""From repo root, run after nc_followup. Uses cached linkage, no downloads."""

import re
from collections import defaultdict
from pathlib import Path
import pandas as pd

O = Path("../results")
H = Path("data/curated/program_history")


def read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def groups(d, key):
    return {k: list(t.itertuples()) for k, t in d.groupby(key)}


def ratio(s):
    m = re.fullmatch(r"(\d{1,3})\s*[/:-]\s*(\d{1,3})", s.strip())
    return "/".join(m.groups()) if m and sum(map(int, m.groups())) == 100 else ""


def year(s):
    return int(s[:4]) if re.fullmatch(r"\d{4}-\d{2}", s) else 0


def resolve(v, t, block):
    exact = {a for a, y, _ in v if t and y == t}
    vals = {a for a, _, _ in v}
    if len(exact) == 1:
        return next(iter(exact)), "dated"
    if block or len(vals) > 1:
        return "", "change_or_conflict"
    if vals:
        return next(iter(vals)), "continuity" if t else "reported"
    return "", "unknown"


def run():
    p = read(O / "instructional_evidence.csv")
    e = p[p.school_level.eq("elementary")]
    d = read(O / "inventory.csv")
    cohort = set(d[d.achievement.eq("True")].school_id) & set(e.school_id)
    old = read(O / "descriptive_nc.csv")
    nc = read(O / "nc_decisions.csv")
    extra = groups(
        old[
            old.basis.isin(
                [
                    "undated_campus",
                    "K_policy_only",
                    "K_day",
                    "school_model",
                    "district_model",
                ]
            )
        ],
        "site_id",
    )
    s = read(H / "allocation_schedules.csv")
    ss = groups(s[s.site_id.ne("")], "site_id")
    campus = groups(s[s.site_id.eq("")], "school_id")
    conf = groups(read(H / "program_configurations.csv"), "site_id")
    status = groups(read(H / "program_status_history.csv"), "site_id")
    sites = p.groupby("school_id").size()
    rows = []
    evidence = []
    for a in e.itertuples():
        i = a.site_id
        h = a.school_id
        st = status.get(i, [])
        v = defaultdict(list)

        def add(k, val, y, src):
            if val and y <= 2026:
                v[k].append((val, y, src))
                evidence.append([h, i, k, val, y or "", src])

        for z in conf.get(i, []):
            if z.verification_status in ("published_plan_not_observed", "unverified"):
                continue
            y = year(z.school_year)
            if z.delivery_structure in ("strand", "whole_school", "mixed"):
                add("delivery", z.delivery_structure, y, z.configuration_id)
            if z.population_model in ("one_way", "two_way"):
                add("population", z.population_model, y, z.configuration_id)
        if not v["population"]:
            add("population", a.population_model, 0, "selected")
        if not v["delivery"]:
            add("delivery", a.delivery_structure, 0, "selected")
        pop = resolve(v["population"], 0, False)[0]
        for z in ss.get(i, []) + campus.get(h, []):
            if (
                z.grade_support_status
                in (
                    "UNRECOVERED",
                    "SOURCE_DOES_NOT_SUPPORT_PROGRAM_GRADE_PERIOD",
                    "COMPOSITE_TRACK_SCOPE_UNRESOLVED",
                    "EARLIER_GRADE_PROXY_NOT_TARGET_QUANTIFIED",
                    "CONFLICTING_SOURCE_CLAIMS",
                )
                or z.evidence_review_status == "HISTORICAL_OR_ALTERNATIVE_SOURCE_CLAIM"
            ):
                continue
            if not z.site_id:
                m = re.search(r":(one_way|two_way)\|K_policy", z.source_locator)
                if m and pop != m[1]:
                    continue
                if (
                    not m
                    and sites[h] > 1
                    and z.evidence_review_status
                    != "USER_AUTHORIZED_STATEWIDE_ELEMENTARY_MODEL"
                    and "Both programs follow" not in z.source_locator
                ):
                    continue
            if re.match(r"^(?:[1-9]|PK$|PreK$)", z.grade_scope):
                continue
            y = year(z.school_year)
            m = re.search(r":(20\d\d-\d\d):", z.source_locator)
            if m and not y:
                y = year(m[1])
            add("allocation", ratio(z.reported_model_label), y, z.schedule_id)
        if not v["allocation"] and not a.k_model:
            for z in conf.get(i, []):
                if z.verification_status not in (
                    "published_plan_not_observed",
                    "unverified",
                ) and not re.match("^[1-9]", z.grade_scope):
                    add(
                        "allocation",
                        ratio(z.reported_model_label),
                        year(z.school_year),
                        z.configuration_id,
                    )
        if a.k_model:
            add("allocation", ratio(a.k_model), 0, "selected_K")
        if a.model_evidence == "reported":
            add(
                "allocation", ratio(a.elementary_model_labels_normalized), 0, "selected"
            )
        for z in extra.get(i, []):
            add("allocation", z.reported_model_label, 0, z.url or z.source_id)
        events = [(z.operating_status, year(z.school_year)) for z in st]
        start = [
            y
            for f, y in events
            if y
            and f
            in (
                "reported_programme_component_launch",
                "reported_programme_launch",
                "programme_opened",
                "programme_launched",
                "reported_kindergarten_launch",
                "implemented_pk_kindergarten_launch",
                "reported_first_year_implementation",
            )
        ]
        end = [
            y
            for f, y in events
            if y
            and f
            in (
                "ended",
                "moved",
                "closed",
                "relocated",
                "closed_or_consolidated",
                "host_relocated",
                "school_closed_programme_relocated",
            )
        ]
        uncertain = any(
            re.search(
                "relocat|closure|closed|phaseout|consolidat|interrupted|transfer|future|planned|ended|moved|discontinued|not_offered|launch|opened|started_after",
                f,
            )
            and f
            not in ("closure_proposal_reversed", "proposed_phaseout_rejected_by_board")
            and not (y and y in start + end)
            for f, y in events
        )
        for t in (0, 2021, 2022, 2023, 2024):
            row = dict(
                school_id=h,
                site_id=i,
                state=a.state_code,
                school=a.school_name,
                district=a.district_names,
                year=t or "inventory",
                events=";".join(
                    f + "@" + str(y)
                    for f, y in events
                    if f
                    not in (
                        "operating",
                        "confirmed_2025_26",
                        "unconfirmed_reference_year",
                    )
                ),
            )
            blocked = bool(
                t
                and (uncertain or (start and t < min(start)) or (end and t >= min(end)))
            )
            row["event_hold"] = blocked
            for k in ["allocation", "delivery", "population"]:
                change = (
                    k == "allocation"
                    and (
                        a.model_evidence == "conflict"
                        or any("allocation" in f for f, y in events)
                    )
                ) or (
                    k == "delivery"
                    and (
                        a.delivery_structure_status == "conflicting"
                        or any("whole_school" in f for f, y in events)
                    )
                )
                val, method = resolve(v[k], t, change)
                row[k], row[k + "_method"] = (
                    ("", "event_hold") if blocked else (val, method)
                )
            rows.append(row)
    q = pd.DataFrame(rows)
    q["A"] = q.allocation.ne("")
    q["D"] = q.delivery.isin(["strand", "whole_school"])
    q["both"] = q.A & q.D
    q["all_three"] = q.both & q.population.isin(["one_way", "two_way"])
    assert (
        not q.duplicated(["site_id", "year"]).any() and not q[q.event_hold].both.any()
    )
    pd.DataFrame(
        evidence,
        columns=[
            "school_id",
            "site_id",
            "field",
            "value",
            "source_year_start",
            "record",
        ],
    ).to_csv(O / "continuity_sources.csv", index=False)
    q.to_csv(O / "continuity_sites.csv", index=False)
    summary = []
    panel = q[q.year.ne("inventory") & q.school_id.isin(cohort)]
    annual = panel.groupby(["school_id", "site_id"]).agg(
        four_years=("both", "all"),
        three_fields=("all_three", "all"),
        allocations=("allocation", "nunique"),
        delivery_types=("delivery", "nunique"),
    )
    annual["stable"] = (
        annual.four_years & annual.allocations.eq(1) & annual.delivery_types.eq(1)
    )
    annual.to_csv(O / "continuity_panel.csv")
    print(annual.groupby(level=0).any()[["four_years", "three_fields", "stable"]].sum())
    for t, g in q.groupby("year", sort=False):
        for scope, j in [("registry", g), ("linked", g[g.school_id.isin(cohort)])]:
            a = j.groupby("school_id")[["A", "D", "both", "all_three"]].any()
            summary.append(
                dict(
                    scope=scope,
                    year=t,
                    schools=len(a),
                    neither=(~a.A & ~a.D).sum(),
                    **a.sum().to_dict()
                )
            )
            if t == "inventory" and scope == "linked":
                a["previous"] = a.index.isin(old.school_id)
                a["prior_neither"] = ~a.index.isin(
                    e[
                        e.model_evidence.eq("reported")
                        | e.delivery_structure.isin(["strand", "whole_school"])
                    ].school_id
                )
                a["state"] = a.index.map(
                    e.drop_duplicates("school_id").set_index("school_id").state_code
                )
                a.to_csv(O / "continuity_comparison.csv")
                print(
                    pd.crosstab(a.previous, a.both),
                    a[a.prior_neither].sum(numeric_only=True),
                )
    print(pd.DataFrame(summary))
    pd.DataFrame(summary).to_csv(O / "continuity_summary.csv", index=False)


if __name__ == "__main__":
    run()
