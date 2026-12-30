"""Deterministic IRS Form 8881, SECURE 2.0 Roth Catch-Up & 15-State Auto-IRA calculations."""

from __future__ import annotations

from .rules_tables import (
    FORM_8881_CONTRIBUTION_YEAR_PCT,
    RULES_VERSION,
    STATE_AUTO_IRA_RULES,
    TAX_YEAR_LIMITS,
    get_tax_year_limits,
)

__version__ = "1.0.0"
__all__ = [
    "RULES_VERSION",
    "STATE_AUTO_IRA_RULES",
    "TAX_YEAR_LIMITS",
    "calculate_form_8881_credits",
    "audit_roth_catchup_2026",
    "evaluate_state_auto_ira",
    "get_tax_year_limits",
]


def _round2(val: float) -> float:
    return round(float(val), 2)


def calculate_form_8881_credits(
    total_employees_5k_plus: int,
    nhce_count: int,
    eligible_startup_admin_costs: float,
    employer_contributions_per_eligible: float = 0.0,
    plan_start_year: int = 2026,
    audit_tax_year: int = 2026,
    has_auto_enrollment: bool = True,
) -> dict:
    if total_employees_5k_plus <= 0 or total_employees_5k_plus > 100 or nhce_count <= 0:
        return {
            "eligible": False,
            "reason": "Employer must have 1-100 employees earning >= $5,000 and >= 1 covered NHCE (IRC Sec. 45E).",
            "total_multi_year_value": 0.0,
            "annual_schedule": [],
            "citation": "IRC Sec. 45E, 45T; SECURE 2.0 Sec. 102; IRS Form 8881",
        }
    startup_rate = 1.0 if total_employees_5k_plus <= 50 else 0.50
    nhce_cap = max(500.0, min(float(nhce_count) * 250.0, 5000.0))
    phaseout = max(0.0, 1.0 - 0.02 * max(0, total_employees_5k_plus - 50))
    capped_contrib_sum = float(nhce_count) * min(max(0.0, float(employer_contributions_per_eligible)), 1000.0)
    schedule = []
    total = 0.0
    for offset in range(5):
        yr = plan_start_year + offset
        py = offset + 1
        startup = min(float(eligible_startup_admin_costs) * startup_rate, nhce_cap) if py <= 3 else 0.0
        contrib = (capped_contrib_sum * FORM_8881_CONTRIBUTION_YEAR_PCT.get(py, 0.0) * phaseout) if (yr >= 2023 and py <= 5) else 0.0
        auto_e = 500.0 if (has_auto_enrollment and py <= 3) else 0.0
        yr_tot = _round2(startup + contrib + auto_e)
        total += yr_tot
        schedule.append(
            {
                "tax_year": yr,
                "plan_year": py,
                "startup_admin_credit": _round2(startup),
                "employer_contribution_credit": _round2(contrib),
                "auto_enrollment_credit": _round2(auto_e),
                "total_credit": yr_tot,
            }
        )
    return {
        "eligible": True,
        "rules_version": RULES_VERSION,
        "audit_tax_year": audit_tax_year,
        "startup_rate_pct": int(startup_rate * 100),
        "phaseout_multiplier_pct": _round2(phaseout * 100.0),
        "total_multi_year_value": _round2(total),
        "annual_schedule": schedule,
        "citation": "IRC Sec. 45E, 45T; SECURE 2.0 Sec. 102; IRS Form 8881",
    }


def audit_roth_catchup_2026(age: int, prior_year_fica_wages: float, pretax_catchup: float, tax_year: int = 2026) -> dict:
    limits = get_tax_year_limits(tax_year)
    threshold = limits.get("roth_catchup_fica_threshold")
    if not threshold:
        return {"applicable": False, "tax_year": tax_year, "violation": False, "citation": "SECURE 2.0 Sec. 603"}
    violation = int(age) >= 50 and float(prior_year_fica_wages) > float(threshold) and float(pretax_catchup) > 0
    return {
        "applicable": True,
        "tax_year": tax_year,
        "fica_threshold": float(threshold),
        "violation": violation,
        "recharacterization_amount": _round2(pretax_catchup) if violation else 0.0,
        "remediation": (
            "Recharacterize pre-tax catch-up to Designated Roth under IRS Notice 2023-62 / EPCRS."
            if violation
            else "Compliant."
        ),
        "citation": "IRC Sec. 414(v)(7); SECURE 2.0 Sec. 603; IRS Notice 2023-62",
    }


def evaluate_state_auto_ira(state_code: str, employee_count: int, has_qualified_plan: bool = False) -> dict:
    code = (state_code or "").strip().upper()
    if code not in STATE_AUTO_IRA_RULES:
        return {"covered": False, "state_code": code, "year1_penalty_exposure": 0.0, "year2_penalty_exposure": 0.0, "note": "No active mandatory state Auto-IRA rule in table."}
    rule = STATE_AUTO_IRA_RULES[code]
    if has_qualified_plan or int(employee_count) < int(rule["min_employees"]):
        return {"covered": False, "state_code": code, "program_name": rule["program_name"], "year1_penalty_exposure": 0.0, "year2_penalty_exposure": 0.0, "citation": rule["citation"]}
    if rule.get("flat_firm_penalty"):
        if code == "CT":
            yr1 = 500.0 if employee_count < 25 else (1000.0 if employee_count < 100 else 1500.0)
            yr2 = yr1
        else:
            yr1 = float(rule["annual_cap"])
            yr2 = float(rule["annual_cap"])
    else:
        yr1 = float(rule.get("flat_firm_yr1", employee_count * float(rule["penalty_year1_per_emp"])))
        yr2 = float(rule.get("flat_firm_yr2", employee_count * float(rule["penalty_year2_per_emp"])))
        cap = float(rule.get("annual_cap") or 0.0)
        if cap > 0:
            yr1 = min(yr1, cap)
            yr2 = min(yr2, cap)
    return {
        "covered": True,
        "state_code": code,
        "state_name": rule["state_name"],
        "program_name": rule["program_name"],
        "deadline_status": rule["deadline_status"],
        "year1_penalty_exposure": _round2(yr1),
        "year2_penalty_exposure": _round2(yr2),
        "citation": rule["citation"],
        "notes": rule["notes"],
    }
