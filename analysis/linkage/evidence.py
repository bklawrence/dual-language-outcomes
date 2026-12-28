"""Separate descriptive policy evidence from schedule and cohort verification."""
import json
import re
import pandas as pd

FLAGS = ["label_delivery", "reported_delivery", "legacy_delivery",
         "expanded_delivery", "k_delivery", "k_documented_delivery",
         "legacy_specified", "reported_specified", "specified"]


def classify(p, schedules, reviews):
    p = p.copy()
    by_id = schedules.set_index("schedule_id").to_dict("index")
    logs = reviews.set_index("review_id").to_dict("index")
    records = []
    for r in p.itertuples():
        ids = list(filter(None, r.elementary_model_selected_schedule_ids.split(" | ")))
        rows = [by_id[i] for i in ids]
        if any(a["school_id"] != r.school_id for a in rows):
            raise ValueError("Schedule belongs to another school")
        status = r.elementary_model_status
        label = r.elementary_model_labels_normalized
        conflict = status == "conflicting" or any(
            "CONFLICT" in a["grade_support_status"] for a in rows)
        eligible = status in {"documented", "inferred", "mixed_documented_and_inferred",
                              "reported_model_requires_review"}
        model = ("conflict" if conflict else status if not eligible else
                 "missing_label" if not label else "multiple" if "|" in label else "reported")
        choices = {}
        pending = False
        for a in rows:
            if a["site_id"] != r.site_id or not re.fullmatch(r"K(?:-[1-9])?", a["grade_scope"]):
                continue
            value = a["reported_model_label"]
            if a["evidence_review_status"] == "HAND_CODED_KINDERGARTEN_PERCENTAGE":
                rid = a["source_locator"].split(":")[0]
                review = logs.get(rid)
                if review and review["school_id"] == r.school_id and review["evidence_url"].strip():
                    change = json.loads(review["changes_json"]).get("elementary_allocation_model", {})
                    pct = change.get("kindergarten_partner_language_pct")
                    if (r.site_id in change.get("site_ids", []) and change.get("value") == value
                        and isinstance(pct, int) and 0 <= pct <= 100
                        and value == f"{pct}/{100-pct}" and a["grade_scope"] == "K"):
                        choices[value] = "reviewed_K"
                        continue
            if (a["schedule_status"] in {"documented_plan","observed_schedule"}
                and a["grade_support_status"] == "EXPLICIT_GRADE"
                and re.fullmatch(r"[0-9]+/[0-9]+", value)
                and sum(map(int,value.split("/"))) == 100):
                choices.setdefault(value, "documented_K_scope")
            else:
                pending = True
        k = ""
        ks = "needs_review" if pending else "not_established"
        if conflict or len(choices)>1:
            ks = "conflict"
        elif choices and eligible:
            val = next(iter(choices))
            if val in label.split(" | ") and not pending:
                k, ks = val, choices[val]
            else:
                ks = "needs_review"
        records.append((model,k,ks," | ".join(sorted({a["tested_cohort_exposure"]
                         for a in rows})) or "no_schedule"))
    p[["model_evidence","k_model","k_evidence","exposure_evidence"]] = records
    binary = p.delivery_structure.isin(["strand","whole_school"])
    pop = p.population_model.isin(["one_way","two_way"])
    p["label_delivery"] = binary & p.elementary_model_labels_normalized.ne("")
    p["reported_delivery"] = binary & p.model_evidence.eq("reported")
    p["legacy_delivery"] = binary & p.elementary_model_status.isin(["documented","inferred"])
    p["k_delivery"] = binary & p.k_model.ne("")
    p["k_documented_delivery"] = p.k_delivery & p.delivery_structure_status.eq("documented")
    p["expanded_delivery"] = p.legacy_delivery | (p.k_delivery & p.k_evidence.eq("reviewed_K"))
    p["legacy_specified"] = p.legacy_delivery & pop
    p["reported_specified"] = p.reported_delivery & pop
    p["specified"] = p.k_delivery & pop
    return p


def derive(p, read, save):
    x = classify(p,read("data/curated/program_history/allocation_schedules.csv"),
                 read("data/reports/hand_coding/current/reviews.csv"))
    save(x,"instructional_evidence")
    return x
