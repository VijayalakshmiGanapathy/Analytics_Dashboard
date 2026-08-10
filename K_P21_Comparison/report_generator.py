"""
report_generator.py

Generates the formatted comparison workbook.
"""

import os

import pandas as pd

from openpyxl.styles import (
    PatternFill,
    Font,
    Alignment,
)


# ==========================================================
# Colours
# ==========================================================

HEADER_FILL = PatternFill(
    fill_type="solid",
    fgColor="D9EAF7",
)

ALT_FILL = PatternFill(
    fill_type="solid",
    fgColor="F2F2F2",
)

PASS_FILL = PatternFill(
    fill_type="solid",
    fgColor="E2F0D9",
)

WARNING_FILL = PatternFill(
    fill_type="solid",
    fgColor="FFF2CC",
)

FAIL_FILL = PatternFill(
    fill_type="solid",
    fgColor="F8D7DA",
)


# ==========================================================
# Formatting
# ==========================================================

def format_sheet(ws):

    # Header

    for cell in ws[1]:

        cell.fill = HEADER_FILL

        cell.font = Font(bold=True)

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
        )

    # Alternate rows

    for row in range(2, ws.max_row + 1):

        if row % 2 == 0:

            for cell in ws[row]:

                cell.fill = ALT_FILL

    # Status colouring

    status_column = None

    for cell in ws[1]:

        if cell.value == "Status":

            status_column = cell.column

            break

    if status_column:

        for row in range(2, ws.max_row + 1):

            cell = ws.cell(
                row=row,
                column=status_column,
            )

            value = str(cell.value)

            if value == "Pass":

                cell.fill = PASS_FILL

            elif value == "Pass (Warning)":

                cell.fill = WARNING_FILL

            elif value == "Fail":

                cell.fill = FAIL_FILL

    # Auto width

    for column in ws.columns:

        width = 0

        letter = column[0].column_letter

        for cell in column:

            try:

                width = max(
                    width,
                    len(str(cell.value)),
                )

            except Exception:

                pass

        ws.column_dimensions[
            letter
        ].width = min(
            width + 3,
            60,
        )


# ==========================================================
# Export Workbook
# ==========================================================

def export_reports(

    interpretation,

    batch_summary,

    rule_summary,

    detailed_report,

    metadata_report,

    output_path,

):

    os.makedirs(

        os.path.dirname(output_path),

        exist_ok=True,

    )

    with pd.ExcelWriter(

        output_path,

        engine="openpyxl",

    ) as writer:

        interpretation.to_excel(

            writer,

            sheet_name="Interpretation",

            index=False,

            header=False,

        )

        batch_summary.to_excel(

            writer,

            sheet_name="Batch Summary",

            index=False,

        )

        rule_summary.to_excel(

            writer,

            sheet_name="Rule Summary",

            index=False,

        )

        detailed_report.to_excel(

            writer,

            sheet_name="Detailed Report",

            index=False,

        )

        if (

            metadata_report is not None

            and not metadata_report.empty

        ):

            metadata_report.to_excel(

                writer,

                sheet_name="Metadata",

                index=False,

            )

        workbook = writer.book

        for sheet in workbook.worksheets:

            if sheet.title != "Interpretation":

                format_sheet(sheet)

            else:

                # Highlight Interpretation section headers

                section_headers = {

                    "Sheet",

                    "Batch Summary Metric",

                    "Status",

                    "Mismatch Columns",

                    "Metadata Sheet",

                }

                for row in sheet.iter_rows():

                    first_cell = row[0]

                    if first_cell.value in section_headers:

                        for cell in row:

                            cell.fill = HEADER_FILL

                            cell.font = Font(bold=True)

                            cell.alignment = Alignment(
                                horizontal="center",
                                vertical="center",
                            )

                # Auto width

                for column in sheet.columns:

                    width = 0

                    letter = column[0].column_letter

                    for cell in column:

                        try:

                            width = max(
                                width,
                                len(str(cell.value)),
                            )

                        except Exception:

                            pass

                    sheet.column_dimensions[
                        letter
                    ].width = min(
                        width + 4,
                        80,
                    )