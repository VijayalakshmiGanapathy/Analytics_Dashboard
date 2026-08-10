"""
comparison.py

Core comparison engine for
Kwalify vs Pinnacle21 Benchmarking.
"""

from collections import defaultdict

import pandas as pd

from config import (
    BATCH_SHEET_NAME,
    RULE_MASTER_SHEET_NAME,
    DOMAIN_MAPPING,
    SEVERITY_MAPPING,
    METADATA_DOMAIN,
    STATUS_PASS,
    STATUS_FAIL,
    REASON_NO_MISMATCH,
    REASON_RULE_MISSING_P21,
    REASON_RULE_MISSING_K,
    REASON_VARIABLE_K,
    REASON_VARIABLE_P21,
    REASON_VARIABLE_BOTH,
    REASON_MESSAGE_K,
    REASON_MESSAGE_P21,
    REASON_MESSAGE_BOTH,
    REASON_SEVERITY_K,
    REASON_SEVERITY_P21,
    REASON_SEVERITY_BOTH,
    REASON_RECORDS,
)


def read_rule_master(batch_excel):

    df = pd.read_excel(
        batch_excel,
        sheet_name=RULE_MASTER_SHEET_NAME,
    )

    df.columns = df.columns.str.strip()

    return df

# ==========================================================
# Reading Source Files
# ==========================================================

def read_batch_sheet(
    batch_excel,
    batch_name,
):
    """
    Read only the current batch from
    Error_Injector_Batches.xlsx.
    """

    df = pd.read_excel(
        batch_excel,
        sheet_name=BATCH_SHEET_NAME,
    )

    df.columns = df.columns.str.strip()

    df = df[
        df["Batch"]
        .astype(str)
        .str.strip()
        == batch_name
    ].copy()

    return df


def read_kwalify_report(
    kwalify_file,
):
    """
    Read required Kwalify sheets.
    """

    issue_summary = pd.read_excel(
        kwalify_file,
        sheet_name="Issue Summary",
    )

    issue_details = pd.read_excel(
        kwalify_file,
        sheet_name="Issue Detail",
    )

    issue_summary.columns = (
        issue_summary.columns.str.strip()
    )

    issue_details.columns = (
        issue_details.columns.str.strip()
    )

    return (
        issue_summary,
        issue_details,
    )


def read_p21_report(
    p21_file,
):
    """
    Read required P21 sheets.
    """

    issue_summary = pd.read_excel(
        p21_file,
        sheet_name="Issue Summary",
        skiprows=3,
    )

    details = pd.read_excel(
        p21_file,
        sheet_name="Details",
    )

    issue_summary.columns = (
        issue_summary.columns.str.strip()
    )

    details.columns = (
        details.columns.str.strip()
    )

    issue_summary["Source"] = (
        issue_summary["Source"]
        .ffill()
    )

    details["Domain"] = (
        details["Domain"]
        .ffill()
    )

    return (
        issue_summary,
        details,
    )


# ==========================================================
# Normalization
# ==========================================================

def normalize_text(value):

    if pd.isna(value):
        return ""

    return (
        str(value)
        .strip()
        .upper()
    )


def normalize_domain(domain):

    domain = normalize_text(domain)

    return DOMAIN_MAPPING.get(
        domain,
        domain,
    )


def normalize_severity(value):

    value = normalize_text(value)

    return SEVERITY_MAPPING.get(
        value,
        value,
    )


def normalize_records(value):

    if pd.isna(value):
        return 0

    try:

        return int(float(value))

    except Exception:

        return 0


def normalize_variable_list(value):

    if pd.isna(value):

        return ""

    variables = [

        variable.strip().upper()

        for variable in str(value).split(",")

        if variable.strip()

    ]

    variables = sorted(set(variables))

    return ", ".join(variables)


# ==========================================================
# Helper Functions
# ==========================================================

def first_value(series):

    series = series.dropna()

    if len(series):

        return str(series.iloc[0]).strip()

    return ""


def unique_join(series):

    values = []

    for value in series.dropna():

        text = str(value).strip()

        if text:

            values.extend(

                [

                    item.strip()

                    for item in text.split(",")

                    if item.strip()

                ]

            )

    values = sorted(

        {

            value.upper()

            for value in values

        }

    )

    return ", ".join(values)


def build_key(
    domain,
    rule_id,
):

    return (

        normalize_domain(domain),

        normalize_text(rule_id),

    )


# ==========================================================
# Containers
# ==========================================================

def create_comparison_model():

    return defaultdict(dict)

# ==========================================================
# Build Comparison Model
# ==========================================================

def build_comparison_model(
    batch_df,
    rule_master_df,
    kwalify_summary,
    kwalify_details,
    p21_summary,
    p21_details,
):

    comparison = create_comparison_model()

    # ------------------------------------------------------
    # Expected Rule Lookup
    # ------------------------------------------------------

    target_rules = set(
        batch_df["Rule ID"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    rule_master_lookup = {}

    for _, row in rule_master_df.iterrows():

        rule_id = normalize_text(
            row["Rule ID"]
        )

        if not rule_id:
            continue

        rule_master_lookup[rule_id] = {

            "expected_variable": first_value(
                pd.Series([row["Target Variables"]])
            ),

            "expected_message": first_value(
                pd.Series([row["Rule Message"]])
            ),

        }

    # ------------------------------------------------------
    # Pinnacle21 Issue Summary
    # ------------------------------------------------------

    for _, row in p21_summary.iterrows():

        domain = normalize_domain(
            row["Source"]
        )

        rule_id = normalize_text(
            row["Pinnacle 21 ID"]
        )

        if not rule_id:
            continue

        key = build_key(
            domain,
            rule_id,
        )

        comparison[key]["domain"] = domain

        comparison[key]["rule_id"] = rule_id

        comparison[key]["id_p21"] = "Y"

        comparison[key]["p21_message"] = first_value(
            pd.Series([row["Message"]])
        )

        comparison[key]["p21_severity"] = normalize_severity(
            row["Severity"]
        )

        comparison[key]["p21_records"] = normalize_records(
            row["Found"]
        )

    # ------------------------------------------------------
    # Pinnacle21 Details
    # ------------------------------------------------------

    grouped = p21_details.groupby(
        [
            "Domain",
            "Pinnacle 21 ID",
        ]
    )

    for (
        domain,
        rule_id,
    ), df in grouped:

        key = build_key(
            domain,
            rule_id,
        )

        comparison[key]["p21_variable"] = unique_join(
            df["Variables"]
        )

    # ------------------------------------------------------
    # Kwalify Issue Summary
    # ------------------------------------------------------

    for _, row in kwalify_summary.iterrows():

        domains = [

            normalize_domain(domain)

            for domain in str(
                row["Domain(s) Affected"]
            ).split(",")

        ]

        rule_id = normalize_text(
            row["Rule ID"]
        )

        if not rule_id:
            continue

        for domain in domains:

            key = build_key(
                domain,
                rule_id,
            )

            comparison[key]["domain"] = domain

            comparison[key]["rule_id"] = rule_id

            comparison[key]["id_k"] = "Y"

            comparison[key]["kwalify_message"] = first_value(
                pd.Series([row["Error Message"]])
            )

            comparison[key]["kwalify_severity"] = normalize_severity(
                row["Severity"]
            )

            comparison[key]["kwalify_records"] = normalize_records(
                row["Affected Records"]
            )

            comparison[key]["rule_name"] = first_value(
                pd.Series([row["Rule Name"]])
            )

    # ------------------------------------------------------
    # Kwalify Issue Details
    # ------------------------------------------------------

    grouped = kwalify_details.groupby(
        [
            "Domain",
            "Rule ID",
        ]
    )

    for (
        domain,
        rule_id,
    ), df in grouped:

        key = build_key(
            domain,
            rule_id,
        )

        comparison[key]["kwalify_variable"] = unique_join(
            df["Variable"]
        )

    # ------------------------------------------------------
    # Populate Expected Values
    # ------------------------------------------------------

    for key, item in comparison.items():

        rule_id = item["rule_id"]

        domain = item["domain"]

        expected = rule_master_lookup.get(rule_id)

        if not expected:
            continue

        item["target"] = rule_id in target_rules

        item["expected_variable"] = expected["expected_variable"]

        item["expected_message"] = expected["expected_message"]


    return comparison


# ==========================================================
# Detailed Report
# ==========================================================

def generate_detailed_report(
    comparison,
):

    rows = []

    for key in sorted(comparison):

        item = comparison[key]

        id_k = item.get("id_k", "N")
        id_p21 = item.get("id_p21", "N")

        expected_variable = normalize_variable_list(
            item.get("expected_variable", "")
        )

        p21_variable = normalize_variable_list(
            item.get("p21_variable", "")
        )

        kwalify_variable = normalize_variable_list(
            item.get("kwalify_variable", "")
        )

        expected_message = normalize_text(
            item.get("expected_message", "")
        )

        p21_message = normalize_text(
            item.get("p21_message", "")
        )

        kwalify_message = normalize_text(
            item.get("kwalify_message", "")
        )

        p21_severity = normalize_severity(
            item.get("p21_severity", "")
        )

        kwalify_severity = normalize_severity(
            item.get("kwalify_severity", "")
        )

        p21_records = normalize_records(
            item.get("p21_records", 0)
        )

        kwalify_records = normalize_records(
            item.get("kwalify_records", 0)
        )

        # --------------------------------------------------
        # Mismatch Flags
        # --------------------------------------------------

        missing_p21 = id_p21 == "N"

        missing_k = id_k == "N"

        variable_p21 = (
            not missing_p21
            and expected_variable != p21_variable
        )

        variable_k = (
            not missing_k
            and expected_variable != kwalify_variable
        )

        message_p21 = (
            not missing_p21
            and expected_message != p21_message
        )

        message_k = (
            not missing_k
            and expected_message != kwalify_message
        )

        severity_p21 = (
            not missing_p21
            and p21_severity != ""
            and kwalify_severity != ""
            and p21_severity != kwalify_severity
        )

        severity_k = severity_p21

        affected_records = (
            not missing_p21
            and not missing_k
            and p21_records != kwalify_records
        )

        warning = any([
            variable_p21,
            variable_k,
            message_p21,
            message_k,
            severity_p21,
            severity_k,
        ])

        # --------------------------------------------------
        # Status
        # --------------------------------------------------

        if (
            missing_p21
            or missing_k
            or affected_records
        ):

            status = STATUS_FAIL

        elif warning:

            status = "Pass (Warning)"

        else:

            status = STATUS_PASS

        rows.append(

            {

                "Domain": item["domain"],

                "Rule ID": item["rule_id"],

                "ID in K": id_k,

                "ID in P21": id_p21,

                "Expected Variable": item.get(
                    "expected_variable",
                    "",
                ),

                "P21 Variable": item.get(
                    "p21_variable",
                    "",
                ),

                "Kwalify Variable": item.get(
                    "kwalify_variable",
                    "",
                ),

                "Expected Message": item.get(
                    "expected_message",
                    "",
                ),

                "P21 Message": item.get(
                    "p21_message",
                    "",
                ),

                "Kwalify Message": item.get(
                    "kwalify_message",
                    "",
                ),

                "P21 Severity": p21_severity,

                "Kwalify Severity": kwalify_severity,

                "P21 Affected Records": p21_records,

                "Kwalify Affected Records": kwalify_records,

                "Missing in P21":
                    "Yes" if missing_p21 else "No",

                "Missing in Kwalify":
                    "Yes" if missing_k else "No",

                "P21 Variable Mismatch":
                    "Yes" if variable_p21 else "No",

                "Kwalify Variable Mismatch":
                    "Yes" if variable_k else "No",

                "P21 Message Mismatch":
                    "Yes" if message_p21 else "No",

                "Kwalify Message Mismatch":
                    "Yes" if message_k else "No",

                "P21 Severity Mismatch":
                    "Yes" if severity_p21 else "No",

                "Kwalify Severity Mismatch":
                    "Yes" if severity_k else "No",

                "Affected Records Mismatch":
                    "Yes" if affected_records else "No",

                "Status": status,

            }

        )

    return pd.DataFrame(rows)

# ==========================================================
# Rule Summary
# ==========================================================

def generate_rule_summary(
    detailed_report,
):

    columns = [

        "Domain",

        "Rule ID",

        "Status",

        "Missing in P21",

        "Missing in Kwalify",

        "P21 Variable Mismatch",

        "Kwalify Variable Mismatch",

        "P21 Message Mismatch",

        "Kwalify Message Mismatch",

        "P21 Severity Mismatch",

        "Kwalify Severity Mismatch",

        "Affected Records Mismatch",

    ]

    return detailed_report[columns].copy()


# ==========================================================
# Batch Summary
# ==========================================================

def generate_batch_summary(
    batch_df,
    detailed_report,
):

    target_rules = set(

        batch_df["Rule ID"]

        .astype(str)

        .str.strip()

        .str.upper()

    )

    grouped = {}

    for _, row in detailed_report.iterrows():

        rule = str(row["Rule ID"]).strip().upper()

        status = row["Status"]

        if rule not in grouped:

            grouped[rule] = {

                "status": status,

                "missing_p21": row["Missing in P21"] == "Yes",

                "missing_k": row["Missing in Kwalify"] == "Yes",

            }

        else:

            if status == STATUS_FAIL:

                grouped[rule]["status"] = STATUS_FAIL

            elif (

                status == "Pass (Warning)"

                and grouped[rule]["status"] == STATUS_PASS

            ):

                grouped[rule]["status"] = "Pass (Warning)"

            grouped[rule]["missing_p21"] |= (

                row["Missing in P21"] == "Yes"

            )

            grouped[rule]["missing_k"] |= (

                row["Missing in Kwalify"] == "Yes"

            )

    triggered_rules = set(grouped.keys())

    missed_target = target_rules - triggered_rules

    additional_rules = triggered_rules - target_rules

    triggered_target = target_rules & triggered_rules

    total_rules = (

        len(triggered_target)

        + len(additional_rules)

    )

    rule_pass = sum(

        1

        for value in grouped.values()

        if value["status"] != STATUS_FAIL

    )

    rule_fail = sum(

        1

        for value in grouped.values()

        if value["status"] == STATUS_FAIL

    )

    missing_p21 = sum(

        1

        for value in grouped.values()

        if value["missing_p21"]

    )

    missing_k = sum(

        1

        for value in grouped.values()

        if value["missing_k"]

    )

    summary = pd.DataFrame(

        {

            "Metric": [

                "Target Rules",

                "Missed Target Rules",

                "Additional Rules",

                "Total Rules",

                "Rule Pass",

                "Rule Fail",

                "Rule ID Missing in P21",

                "Rule ID Missing in Kwalify",

            ],

            "Value": [

                len(target_rules),

                len(missed_target),

                len(additional_rules),

                total_rules,

                rule_pass,

                rule_fail,

                missing_p21,

                missing_k,

            ],

        }

    )

    return summary


# ==========================================================
# Metadata Report
# ==========================================================

def generate_metadata_report(
    kwalify_summary,
    p21_summary,
):

    metadata = kwalify_summary[

        kwalify_summary[
            "Domain(s) Affected"
        ]
        .astype(str)
        .str.upper()
        .str.contains(METADATA_DOMAIN)

    ].copy()

    if metadata.empty:

        return pd.DataFrame()

    rows = []

    for _, row in metadata.iterrows():

        rule_id = normalize_text(
            row["Rule ID"]
        )

        rule_name = str(
            row["Rule Name"]
        ).strip()

        domain = ""

        if rule_name:

            domain = rule_name.split()[0].upper()

        matched = p21_summary[

            p21_summary[
                "Pinnacle 21 ID"
            ]
            .astype(str)
            .str.strip()
            .str.upper()
            == rule_id

        ]

        if matched.empty:

            present = "No"

            p21_domain = ""

        else:

            present = "Yes"

            p21_domain = ", ".join(

                sorted(

                    {

                        normalize_domain(value)

                        for value in matched[
                            "Source"
                        ]

                    }

                )

            )

        rows.append(

            {

                "Rule ID": rule_id,

                "Domain": domain,

                "Present in P21": present,

                "P21 Domain": p21_domain,

            }

        )

    return pd.DataFrame(rows)


# ==========================================================
# Interpretation Sheet
# ==========================================================

def generate_interpretation_sheet():

    rows = [

        ["Sheet", "Description"],

        [
            "Batch Summary",
            "High level summary of the comparison results for the selected batch."
        ],

        [
            "Rule Summary",
            "One row per unique Rule ID showing the overall comparison result."
        ],

        [
            "Detailed Report",
            "One row per Domain + Rule ID showing detailed comparison between Pinnacle21 and Kwalify."
        ],

        [
            "Metadata",
            "Generated only when Kwalify contains Metadata findings. Shows the corresponding P21 domain for each metadata rule."
        ],

        [],

        ["Batch Summary Metric", "Meaning"],

        [
            "Target Rules",
            "Number of Rule IDs allocated to the selected batch."
        ],

        [
            "Missed Target Rules",
            "Target Rule IDs not triggered in either Pinnacle21 or Kwalify."
        ],

        [
            "Additional Rules",
            "Rule IDs triggered but not allocated to the selected batch."
        ],

        [
            "Total Rules",
            "Triggered Target Rules + Additional Rules."
        ],

        [
            "Rule Pass",
            "Unique Rule IDs with Pass or Pass (Warning)."
        ],

        [
            "Rule Fail",
            "Unique Rule IDs with at least one Fail."
        ],

        [
            "Rule ID Missing in P21",
            "Unique Rule IDs present in Kwalify but missing in Pinnacle21."
        ],

        [
            "Rule ID Missing in Kwalify",
            "Unique Rule IDs present in Pinnacle21 but missing in Kwalify."
        ],

        [],

        ["Status", "Meaning"],

        [
            "Pass",
            "No comparison mismatches."
        ],

        [
            "Pass (Warning)",
            "Rule exists in both reports but one or more Variable, Message or Severity comparisons differ."
        ],

        [
            "Fail",
            "Rule missing in either report or affected record counts differ."
        ],

        [],

        ["Mismatch Columns", "Meaning"],

        [
            "Missing in P21",
            "Rule ID exists in Kwalify but not in Pinnacle21."
        ],

        [
            "Missing in Kwalify",
            "Rule ID exists in Pinnacle21 but not in Kwalify."
        ],

        [
            "Variable Mismatch",
            "Expected variable differs from the validator output."
        ],

        [
            "Message Mismatch",
            "Expected rule message differs from the validator output."
        ],

        [
            "Severity Mismatch",
            "Severity differs between Pinnacle21 and Kwalify."
        ],

        [
            "Affected Records Mismatch",
            "Affected record count differs between Pinnacle21 and Kwalify."
        ],

        [],

        ["Metadata Sheet", "Meaning"],

        [
            "Present in P21",
            "Indicates whether the Metadata rule was triggered somewhere in Pinnacle21."
        ],

        [
            "P21 Domain",
            "Domain(s) where the Metadata Rule ID was detected."
        ],

    ]

    return pd.DataFrame(rows)


# ==========================================================
# Public API
# ==========================================================

def compare_reports(
    batch_excel,
    batch_name,
    kwalify_file,
    p21_file,
):

    batch_df = read_batch_sheet(
        batch_excel,
        batch_name,
    )

    (
        kwalify_summary,
        kwalify_details,
    ) = read_kwalify_report(
        kwalify_file,
    )

    (
        p21_summary,
        p21_details,
    ) = read_p21_report(
        p21_file,
    )

    rule_master_df = read_rule_master(
        batch_excel
    )

    comparison = build_comparison_model(

        batch_df,

        rule_master_df,

        kwalify_summary,

        kwalify_details,

        p21_summary,

        p21_details,

    )

    detailed_report = generate_detailed_report(
        comparison,
    )

    rule_summary = generate_rule_summary(
        detailed_report,
    )

    batch_summary = generate_batch_summary(
        batch_df,
        detailed_report,
    )

    metadata_report = generate_metadata_report(

        kwalify_summary,

        p21_summary,

    )

    interpretation = generate_interpretation_sheet()

    return {

        "interpretation": interpretation,

        "batch_summary": batch_summary,

        "rule_summary": rule_summary,

        "detailed_report": detailed_report,

        "metadata_report": metadata_report,

    }