"""Generate professional AWS cost scan Excel report."""

from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

OUTPUT = r"C:\Users\ForzaPC2\Documents\Projects\Job-Prep-Projects\PHI-Compliant-Project\Docs\AWS-Cost-Scan-Summary.xlsx"

# Color palette — dark blue + gray contrast
NAVY = "0D2137"
DARK_BLUE = "1B3A5C"
MED_BLUE = "185FA5"
ACCENT_BLUE = "2E6DA4"
DARK_GRAY = "374151"
MID_GRAY = "6B7280"
LIGHT_GRAY = "E5E7EB"
ROW_ALT = "F3F4F6"
WHITE = "FFFFFF"
GREEN = "0F6E56"
AMBER = "854F0B"

THIN = Side(style="thin", color="CBD5E1")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def fill(hex_color):
    return PatternFill("solid", fgColor=hex_color)


def font(bold=False, color=WHITE, size=11, name="Calibri"):
    return Font(name=name, bold=bold, color=color, size=size)


def style_header_row(ws, row, cols, bg=NAVY, fg=WHITE, size=11):
    for col in range(1, cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = fill(bg)
        cell.font = font(bold=True, color=fg, size=size)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER


def style_data_rows(ws, start_row, end_row, cols, alt=True):
    for r in range(start_row, end_row + 1):
        bg = ROW_ALT if alt and (r - start_row) % 2 == 1 else WHITE
        for c in range(1, cols + 1):
            cell = ws.cell(row=r, column=c)
            cell.fill = fill(bg)
            cell.font = font(bold=False, color=DARK_GRAY, size=10)
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            cell.border = BORDER


def set_col_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def title_banner(ws, row, text, merge_cols):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=merge_cols)
    cell = ws.cell(row=row, column=1, value=text)
    cell.fill = fill(NAVY)
    cell.font = font(bold=True, color=WHITE, size=16)
    cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[row].height = 36


def subtitle(ws, row, text, merge_cols):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=merge_cols)
    cell = ws.cell(row=row, column=1, value=text)
    cell.fill = fill(DARK_BLUE)
    cell.font = font(bold=False, color=LIGHT_GRAY, size=10)
    cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[row].height = 22


def build_workbook():
    wb = Workbook()
    scan_date = date.today().strftime("%B %d, %Y")

    # ── Sheet 1: Executive Summary ──────────────────────────────────────
    ws = wb.active
    ws.title = "Executive Summary"
    ws.sheet_view.showGridLines = False

    title_banner(ws, 1, "AWS Multi-Account Cost Scan — Executive Summary", 6)
    subtitle(ws, 2, f"CloudTechLive ZeroTrust PHI HealthCloud  |  Scan date: {scan_date}  |  Region: us-east-1", 6)

    ws.cell(row=4, column=1, value="KEY FINDINGS").font = font(bold=True, color=NAVY, size=12)
    findings = [
        "No EC2, NAT gateways, VPC endpoints, RDS, or load balancers running in any account.",
        "Combined MTD spend across all 3 accounts: ~$1.98 (May 2026, Cost Explorer estimated).",
        "Estimated ongoing monthly burn if unchanged: ~$2–5/month — well within lab budget.",
        "Highest cost driver: KMS (Management API usage + Staging customer CMK at ~$1/mo).",
        "Production account is essentially free; econ-pipeline schedules are disabled.",
    ]
    for i, f in enumerate(findings, 5):
        ws.merge_cells(start_row=i, start_column=1, end_row=i, end_column=6)
        c = ws.cell(row=i, column=1, value=f"•  {f}")
        c.font = font(bold=False, color=DARK_GRAY, size=10)
        c.alignment = Alignment(wrap_text=True)
        ws.row_dimensions[i].height = 28

    ws.cell(row=11, column=1, value="ACCOUNT OVERVIEW").font = font(bold=True, color=NAVY, size=12)
    headers = ["Account", "AWS Account ID", "Profile", "MTD Spend", "Est. Monthly", "Status"]
    for c, h in enumerate(headers, 1):
        ws.cell(row=12, column=c, value=h)
    style_header_row(ws, 12, 6, bg=DARK_BLUE)

    accounts = [
        ("Management", "789508382379", "Account-1", "$1.04", "$1–2", "Low — KMS + S3"),
        ("Staging", "110514725983", "Account-2", "$0.94", "$1–2", "Low — KMS CMK"),
        ("Production", "967140533377", "Account-3", "$0.00", "$0–1", "Essentially free"),
        ("ALL ACCOUNTS", "—", "—", "$1.98", "$2–5", "Within lab budget"),
    ]
    for r, row_data in enumerate(accounts, 13):
        for c, val in enumerate(row_data, 1):
            ws.cell(row=r, column=c, value=val)
    style_data_rows(ws, 13, 16, 6)
    for c in range(1, 7):
        ws.cell(row=16, column=c).font = font(bold=True, color=NAVY, size=10)
        ws.cell(row=16, column=c).fill = fill(LIGHT_GRAY)

    set_col_widths(ws, [16, 18, 12, 14, 14, 28])

    # ── Sheet 2: MTD Costs ──────────────────────────────────────────────
    ws2 = wb.create_sheet("MTD Costs")
    ws2.sheet_view.showGridLines = False
    title_banner(ws2, 1, "Month-to-Date Spend by Service (May 2026)", 5)
    subtitle(ws2, 2, "Source: AWS Cost Explorer  |  Estimated charges  |  UnblendedCost metric", 5)

    h2 = ["Account", "Service", "MTD Amount (USD)", "Unit", "Notes"]
    for c, h in enumerate(h2, 1):
        ws2.cell(row=4, column=c, value=h)
    style_header_row(ws2, 4, 5)

    mtd_rows = [
        ("Management", "AWS Key Management Service", 0.9368, "USD", "AWS-managed key API/encrypt usage"),
        ("Management", "Amazon S3", 0.0991, "USD", "CloudTrail log storage (~42 MB)"),
        ("Management", "All other services", 0.0000, "USD", "Within free tier"),
        ("Management", "ACCOUNT TOTAL", 1.04, "USD", ""),
        ("Staging", "AWS Key Management Service", 0.9368, "USD", "1 customer CMK — Security Hub metrics"),
        ("Staging", "Amazon S3", 0.0002, "USD", "Security Hub metrics buckets"),
        ("Staging", "All other services", 0.0000, "USD", "Within free tier"),
        ("Staging", "ACCOUNT TOTAL", 0.94, "USD", ""),
        ("Production", "Amazon S3", 0.0001, "USD", "Empty econ-pipeline buckets"),
        ("Production", "All other services", 0.0000, "USD", "Within free tier"),
        ("Production", "ACCOUNT TOTAL", 0.00, "USD", ""),
        ("ALL ACCOUNTS", "GRAND TOTAL", 1.98, "USD", "Combined MTD estimated"),
    ]
    for r, row in enumerate(mtd_rows, 5):
        for c, val in enumerate(row, 1):
            cell = ws2.cell(row=r, column=c, value=val)
            if c == 3 and isinstance(val, float):
                cell.number_format = "$#,##0.00"
        if "TOTAL" in str(row[1]) or row[0] == "ALL ACCOUNTS":
            for c in range(1, 6):
                ws2.cell(row=r, column=c).font = font(bold=True, color=NAVY, size=10)
                ws2.cell(row=r, column=c).fill = fill(LIGHT_GRAY)
    style_data_rows(ws2, 5, 5 + len(mtd_rows) - 1, 5, alt=True)
    set_col_widths(ws2, [16, 32, 18, 8, 40])

    # ── Sheet 3: Billable Resources ─────────────────────────────────────
    ws3 = wb.create_sheet("Billable Resources")
    ws3.sheet_view.showGridLines = False
    title_banner(ws3, 1, "Active Billable Resources — All Accounts", 7)
    subtitle(ws3, 2, "Resources currently deployed that may incur charges", 7)

    h3 = ["Account", "Service", "Resource", "Active?", "Est. Monthly", "MTD Actual", "Notes"]
    for c, h in enumerate(h3, 1):
        ws3.cell(row=4, column=c, value=h)
    style_header_row(ws3, 4, 7)

    resources = [
        ("Management", "KMS", "9 AWS-managed keys", "Yes", "~$0.94", "$0.94", "API/encrypt usage, not $1/CMK"),
        ("Management", "S3", "cloudtrail-logs-789508382379", "Yes", "~$0.10", "$0.10", "42 MB CloudTrail logs"),
        ("Management", "S3", "vita-controltower-lambda-deployments-...", "Yes", "~$0.00", "$0.00", "0.01 MB Control Tower artifact"),
        ("Management", "Lambda", "EnhancedSCPMonitor", "Yes", "~$0.00", "$0.00", "EventBridge SCP rule trigger"),
        ("Management", "DynamoDB", "SCPChangeEvents", "Yes", "~$0.00", "$0.00", "On-demand, 35 items / 190 KB"),
        ("Management", "CloudTrail", "ManagementEventsTrail", "Yes", "$0.00", "$0.00", "First trail free"),
        ("Management", "EventBridge", "4 rules (SCP, AMI deprecate)", "Yes", "~$0.00", "$0.00", "Free tier"),
        ("Management", "CloudWatch Logs", "16 legacy log groups", "Yes", "~$0.00", "$0.00", "~500 KB stored"),
        ("Staging", "KMS CMK", "50c08e0a-... (Security Hub metrics)", "Yes", "~$1.00", "$0.94", "Only customer CMK across all accounts"),
        ("Staging", "S3", "personal-securityhub-metrics-110514725983", "Yes", "~$0.00", "$0.00", "0.07 MB"),
        ("Staging", "S3", "personal-securityhub-athena-results-...", "Yes", "~$0.00", "$0.00", "0.19 MB"),
        ("Staging", "S3", "poc-s3-tls-20260330101212", "Yes", "~$0.00", "$0.00", "Empty bucket"),
        ("Staging", "Lambda", "personal-securityhub-daily-metrics", "Yes", "~$0.00", "$0.00", "7 invocations last 7 days"),
        ("Staging", "Security Hub", "Hub subscribed (no standards)", "Yes", "~$0–2", "$0.00", "Trial ended ~Apr 25, 2026"),
        ("Staging", "EventBridge", "5 fleetman.k8s rules (orphaned)", "Yes", "~$0.00", "$0.00", "No targets found"),
        ("Staging", "CloudWatch Logs", "6 log groups", "Yes", "~$0.01", "$0.00", "Largest: Stop-Inactive-EC2s (2 MB)"),
        ("Production", "S3", "5× econ-pipeline-*-dev buckets", "Yes", "~$0.00", "$0.00", "All empty (created May 30)"),
        ("Production", "Lambda", "4× econ-pipeline-dev-*-collector", "Yes", "~$0.00", "$0.00", "Not scheduled"),
        ("Production", "DynamoDB", "econ-pipeline-tfstate-lock", "Yes", "~$0.00", "$0.00", "1 item / 351 bytes"),
        ("Production", "Glue", "econ-pipeline-silver-transform", "Idle", "~$0.00", "$0.00", "Charges only when job runs"),
        ("Production", "EventBridge", "daily-ingest + monthly-macro", "Disabled", "$0.00", "$0.00", "Cron rules off"),
    ]
    start = 5
    for i, row in enumerate(resources):
        r = start + i
        for c, val in enumerate(row, 1):
            ws3.cell(row=r, column=c, value=val)
        if row[3] == "Disabled":
            ws3.cell(row=r, column=4).font = font(bold=True, color=MID_GRAY, size=10)
        elif row[3] == "Idle":
            ws3.cell(row=r, column=4).font = font(bold=True, color=AMBER, size=10)
        elif row[3] == "Yes":
            ws3.cell(row=r, column=4).font = font(bold=True, color=GREEN, size=10)
    style_data_rows(ws3, start, start + len(resources) - 1, 7)
    set_col_widths(ws3, [14, 14, 38, 10, 14, 12, 42])

    # ── Sheet 4: Clean Bill ─────────────────────────────────────────────
    ws4 = wb.create_sheet("Zero-Cost Verified")
    ws4.sheet_view.showGridLines = False
    title_banner(ws4, 1, "Services Verified — Not Running (No Hourly Charges)", 4)
    subtitle(ws4, 2, "Scanned us-east-1 + common regions  |  All accounts clear", 4)

    h4 = ["Service", "Management", "Staging", "Production"]
    for c, h in enumerate(h4, 1):
        ws4.cell(row=4, column=c, value=h)
    style_header_row(ws4, 4, 4)

    zero_services = [
        "EC2 instances", "NAT gateways", "VPC endpoints (PrivateLink)",
        "Elastic IPs", "Unattached EBS volumes", "RDS databases",
        "Load balancers (ALB/NLB/CLB)", "GuardDuty detectors",
        "App Runner services", "CodeBuild projects", "EKS clusters",
        "ECS clusters", "OpenSearch domains", "ElastiCache clusters",
    ]
    for i, svc in enumerate(zero_services, 5):
        ws4.cell(row=i, column=1, value=svc)
        for c in range(2, 5):
            cell = ws4.cell(row=i, column=c, value="✓  None")
            cell.font = font(bold=True, color=GREEN, size=10)
            cell.alignment = Alignment(horizontal="center")
    style_data_rows(ws4, 5, 5 + len(zero_services) - 1, 4)
    set_col_widths(ws4, [32, 16, 16, 16])

    # ── Sheet 5: Monthly Forecast ───────────────────────────────────────
    ws5 = wb.create_sheet("Monthly Forecast")
    ws5.sheet_view.showGridLines = False
    title_banner(ws5, 1, "Estimated Ongoing Monthly Burn", 5)
    subtitle(ws5, 2, "Projection if current resources remain unchanged", 5)

    h5 = ["Account", "Primary Cost Drivers", "Low Est.", "High Est.", "Risk if Left Running"]
    for c, h in enumerate(h5, 1):
        ws5.cell(row=4, column=c, value=h)
    style_header_row(ws5, 4, 5)

    forecast = [
        ("Management", "KMS API usage + CloudTrail S3 storage", "$1", "$2", "Low — stable"),
        ("Staging", "1 KMS CMK ($1) + Security Hub hub", "$1", "$2", "Low — disable SH to save"),
        ("Production", "Empty S3/Lambda (econ-pipeline idle)", "$0", "$1", "Medium if cron rules enabled"),
        ("ALL ACCOUNTS", "Combined lab environment", "$2", "$5", "Well within $10–15 lab budget"),
    ]
    for r, row in enumerate(forecast, 5):
        for c, val in enumerate(row, 1):
            ws5.cell(row=r, column=c, value=val)
    style_data_rows(ws5, 5, 8, 5)
    for c in range(1, 6):
        ws5.cell(row=8, column=c).font = font(bold=True, color=NAVY, size=10)
        ws5.cell(row=8, column=c).fill = fill(LIGHT_GRAY)
    set_col_widths(ws5, [16, 36, 10, 10, 28])

    # ── Sheet 6: Optimization ─────────────────────────────────────────────
    ws6 = wb.create_sheet("Cost Optimization")
    ws6.sheet_view.showGridLines = False
    title_banner(ws6, 1, "Recommended Cost Optimization Actions", 5)
    subtitle(ws6, 2, "Prioritized by savings impact and effort", 5)

    h6 = ["Priority", "Account", "Action", "Est. Savings", "Effort"]
    for c, h in enumerate(h6, 1):
        ws6.cell(row=4, column=c, value=h)
    style_header_row(ws6, 4, 5)

    actions = [
        ("HIGH", "Staging", "Delete Security Hub metrics KMS CMK if POC complete", "~$1/mo", "Low"),
        ("HIGH", "Staging", "Disable Security Hub hub if not actively used", "~$0–2/mo", "Low"),
        ("MEDIUM", "Management", "Delete legacy CloudWatch log groups (16 groups, ~500 KB)", "Pennies", "Low"),
        ("MEDIUM", "Staging", "Remove orphaned fleetman.k8s EventBridge rules", "$0", "Low"),
        ("LOW", "Production", "Keep EventBridge cron rules DISABLED until ready", "Prevents future cost", "None"),
        ("LOW", "Production", "Run make tf-destroy after lab sessions when deployed", "Prevents VPC endpoint cost", "Medium"),
    ]
    for r, row in enumerate(actions, 5):
        for c, val in enumerate(row, 1):
            cell = ws6.cell(row=r, column=c, value=val)
            if c == 1:
                pri_color = {"HIGH": "993C1D", "MEDIUM": AMBER, "LOW": MED_BLUE}.get(val, DARK_GRAY)
                cell.font = font(bold=True, color=pri_color, size=10)
    style_data_rows(ws6, 5, 5 + len(actions) - 1, 5)
    set_col_widths(ws6, [10, 14, 52, 14, 10])

    wb.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    path = build_workbook()
    print(f"Created: {path}")
