"""Run after recount from repository root. Write a separate descriptive view."""

from .run import read, save, O
import pandas as pd

# Undated campus publications checked 2026-12-28. Never assign to a cohort.
pages = {
    "site-3cbad50c400b546cbf80f04c7ef8d840": (
        "90/10",
        "https://www.wes.cabarrus.k12.nc.us/3026_2",
        "Spanish K-1",
    ),
    "site-30696b3f31e351ed83b51a9901fa8b11": (
        "90/10",
        "https://www.cafes.cabarrus.k12.nc.us/2808_2",
        "Spanish K-1",
    ),
    "site_candidate-e01d3201064c5a21a22a2775de16c96c": (
        "80/20",
        "https://cook.austinschools.org/programs/dual-language",
        "Spanish one-way K only",
    ),
}
p = read(O / "instructional_evidence.csv")
d = read(O / "inventory.csv")
e = p[p.school_level.eq("elementary")]
e = e[e.school_id.isin(d[d.achievement.eq("True")].school_id)]
baseline = set(e[e.reported_delivery.eq("True")].school_id)
x = e[
    e.delivery_structure.isin(["strand", "whole_school"]) & ~e.school_id.isin(baseline)
].copy()
s = read("data/curated/program_history/allocation_schedules.csv")
keys = ["school_id", "site_id"]
cols = keys + [
    "state_code",
    "school_name",
    "district_names",
    "population_model",
    "delivery_structure",
    "model_evidence",
    "k_model",
]
t = x[cols].merge(s, on=keys)
future = t[t.school_year.eq("2026-27") & t.grade_scope.eq("K")].copy()
future["policy_status"] = "alternative_or_unresolved"
explicit = future.evidence_review_status.isin(
    [
        "HAND_CODED_KINDERGARTEN_PERCENTAGE",
        "NAMED_LANGUAGE_POLICY_NOT_OBSERVED_EXPOSURE",
    ]
)
future.loc[
    explicit & future.reported_model_label.isin(["50/50", "80/20"]), "policy_status"
] = "dated_policy"
save(future, "allocation_2026_27")
sel = x[cols + ["elementary_model_selected_schedule_ids"]].copy()
sel["schedule_id"] = sel.elementary_model_selected_schedule_ids.str.split(
    " | ", regex=False
)
a = sel.explode("schedule_id").merge(s, on=keys + ["schedule_id"], validate="m:1")
k = a[
    a.grade_scope.str.fullmatch("K(-[1-9])?")
    & a.model_evidence.isin(["multiple", "missing_label"])
    & a.grade_support_status.isin(["EXPLICIT_GRADE", "CAMPUS_GRADE_BAND_MODEL"])
].copy()
assert k.groupby("site_id").reported_model_label.nunique().max() == 1


def scope(r):
    if r.k_model:
        return "existing_K"
    if (
        r.district_names == "New Haven Public Schools"
        and r.reported_model_label == "80/20"
        and r.grade_scope == "K"
    ):
        return "K_policy_only"
    if "French" in r.reported_model_label:
        return "French_share_remainder_unspecified"
    if "classroom" in r.reported_model_label:
        return "classroom_only"
    if "approximately" in r.reported_model_label:
        return "approximate_core"
    return "inferred_core_only"


k["basis"] = k.apply(scope, axis=1)
save(k, "K_scope_audit")
k = k.drop_duplicates("site_id")
view = (
    x[cols]
    .merge(
        k[keys + ["reported_model_label", "basis", "source_id", "percentage_basis"]],
        on=keys,
        how="left",
        validate="1:1",
    )
    .fillna("")
)
view["url"] = ""
view["detail"] = ""
for site, (value, url, detail) in pages.items():
    mask = view.site_id.eq(site)
    assert mask.sum() == 1 and view.loc[mask, "basis"].iloc[0] == ""
    view.loc[mask, ["reported_model_label", "basis", "url", "detail"]] = [
        value,
        "undated_campus",
        url,
        detail,
    ]
save(view, "allocation_pass")
# Only add K-specific observations to the separate descriptive screen.
eligible = view[view.basis.isin(["existing_K", "K_policy_only", "undated_campus"])]
assert eligible.groupby("school_id").reported_model_label.nunique().max() == 1
v = e[e.reported_delivery.eq("True")][
    cols + ["elementary_model_labels_normalized"]
].rename(columns={"elementary_model_labels_normalized": "reported_model_label"})
v["basis"] = "original_reported_model"
v = pd.concat([v, eligible], ignore_index=True)
assert v.site_id.is_unique and not baseline.intersection(eligible.school_id)
save(v, "descriptive_with_K_supplement")
print(len(baseline), x.school_id.nunique(), v.school_id.nunique())
print(view.groupby("basis").school_id.nunique())
print(future.groupby("policy_status").school_id.nunique())
