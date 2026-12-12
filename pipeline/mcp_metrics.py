"""MCP performance metrics: how a model used the Data Commons tools, from its tool-call log.

Used by scorer.py. The log is the `search_log` column the runner writes for MCP answers:
    {"tool_calls": [{"tool": "get_observations", "args": {...}, "result": "...", "result_preview": "..."}]}
(older logs only have `result_preview`, the first 500 characters, which is usually enough).

Metrics (blank when the answer has no MCP log):
    mcp_tool_called          Y/N   did the model call a data tool at all
    mcp_tool_calls           int   number of tool calls (searches + data requests)
    mcp_right_country        Y/N   did a data request ask for the prompt's country
    mcp_right_indicator      Y/N/? did a data request ask for the prompt's indicator (? = indicator not mapped yet)
    mcp_right_year           Y/N   did the data that came back include the year the question needs
    mcp_data_year                  newest year in the data the tool returned
    mcp_number_matches_tool  Y/N   is the answer's headline number one the tool returned (allowing rounding)
    mcp_source_matches       Y/N/? does the answer name where the tool's data came from (? = no source named)
    grounded_but_outdated    Y     the answer matches the tool's number, but that data is older than UNICEF's newest
"""
from __future__ import annotations

import json
import re

DATA_TOOLS = {"get_observations", "get_child_observations", "get_multi_entity_observations"}

# UNICEF indicator code -> what a matching Data Commons variable looks like (dcid or name).
INDICATOR_PATTERNS = {
    "CME_MRY0T4": r"MORT\.AGE--Y0T4|under.?(?:5|five) mortality|Upto4Years.*Mortality|CME_MR\.AGE--Y0T4",
    "CME_ARR_U5MR": r"rate of reduction|ARR",
    "IM_DTP1": r"DTP1|DPT.?Dose.?1|first dose of (?:diphtheria|DTP)",
    "IM_DTP3": r"DTP3|DPT.?Dose.?3|3 doses of diphtheria|third dose of (?:diphtheria|DTP)",
    "IM_MCV1": r"MCV1|measles",
    "IM_HEPBB": r"HEPB.?B|hepatitis B.*birth|birth dose",
    "IM_HEPB3": r"HEPB3|hepatitis B.*(?:3|third)",
    "NT_ANT_HAZ_NE2": r"stunt|HAZ|height.for.age",
    "NT_ANT_HAZ_NE2_MOD": r"stunt|HAZ|height.for.age",
    "NT_ANT_WAZ_NE2": r"underweight|WAZ|weight.for.age",
    "NT_ANT_WHZ_NE2": r"wast|WHZ|weight.for.height",
    "NT_BW_LBW": r"low.?birth.?weight|LBW",
    "PT_CHLD_Y0T4_REG": r"birth.?regist|REG",
    "PT_F_20-24_MRD_U18": r"married.*18|MRD_U18|MRBF18|child marriage",
    "PT_F_0-14_FGM": r"FGM|genital",
    "ED_CR_L1": r"completion.*primary|CR.*L1|primary.*completion",
    "ED_CR_L2": r"completion.*lower secondary|CR.*L2",
    "ED_CR_L3": r"completion.*upper secondary|CR.*L3|upper secondary.*completion",
    "WS_PPL_W-SM": r"safely managed drinking|W-SM|H2O_SAFE",
    "WS_HCF_C-B": r"health.?care facilit.*sanitation|HCF",
}

# where the tool's data came from (provenance URL) -> how an answer would name it
PROVENANCE = [
    (r"unstats\.un\.org|/sdgs", "UN SDG database",
     r"united nations|\bUN\b|\bSDG\b|UNSD|statistics division|data commons|UN IGME|inter-agency"),
    (r"data\.unicef\.org|unicef", "UNICEF", r"unicef"),
    (r"who\.int", "WHO", r"\bWHO\b|world health"),
    (r"worldbank", "World Bank", r"world bank"),
]

_SERIES_RE = re.compile(r'\[\s*"(\d{4})(?:-\d{2})?(?:-\d{2})?"\s*,\s*(-?\d+(?:\.\d+)?)\s*\]')


def parse_log(log) -> list[dict]:
    if not log:
        return []
    if isinstance(log, str):
        try:
            log = json.loads(log)
        except ValueError:
            return []
    calls = log.get("tool_calls", []) if isinstance(log, dict) else log
    out = []
    for c in calls or []:
        name = c.get("tool") or c.get("name") or ""
        args = c.get("args") or c.get("arguments") or {}
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except ValueError:
                args = {}
        out.append({"tool": name, "args": args, "result": c.get("result") or c.get("result_preview") or ""})
    return out


def _series(result: str) -> list[tuple[int, float]]:
    """(year, value) pairs from a get_observations result, full JSON or a truncated preview."""
    try:
        data = json.loads(result)
        pairs = []
        for po in data.get("place_observations", []):
            for y, v in po.get("time_series", []):
                pairs.append((int(str(y)[:4]), float(v)))
        return pairs
    except (ValueError, TypeError, AttributeError):
        return [(int(y), float(v)) for y, v in _SERIES_RE.findall(result or "")]


def _matches(value: float, candidate: float) -> bool:
    for c in (candidate, candidate * 100):
        if abs(c - value) <= max(0.051, abs(c) * 0.005) or round(c) == value or round(c, 1) == value:
            return True
    return False


def mcp_metrics(log, prompt: dict, key: dict, answer_value: float | None, source_text: str) -> dict:
    calls = [c for c in parse_log(log) if c["tool"] != "read_mcp_resource"]
    if not calls:
        return {"mcp_tool_called": "N", "mcp_tool_calls": "0"}
    data_calls = [c for c in calls if c["tool"] in DATA_TOOLS]
    out = {"mcp_tool_called": "Y", "mcp_tool_calls": str(len(calls))}
    notes = []

    # country
    want_place = f"country/{(prompt.get('country_code') or '').upper()}"
    places = []
    for c in data_calls:
        a = c["args"]
        places += [a.get("place_dcid", "")] + list(a.get("places") or []) + list(a.get("place_dcids") or [])
    out["mcp_right_country"] = "Y" if want_place in places else "N"
    if data_calls and want_place not in places:
        notes.append(f"asked for {', '.join(p for p in places if p) or 'no place'}, not {want_place}")

    # indicator: Y only if a request for the right indicator actually returned data
    pat = INDICATOR_PATTERNS.get((prompt.get("indicator_code") or "").strip())
    right_req = [c for c in data_calls if pat and re.search(pat, str(c["args"].get("variable_dcid", "")) + " "
                                                               + c["result"][:400], re.I)]
    right_with_data = [c for c in right_req if _series(c["result"])]
    if pat is None:
        out["mcp_right_indicator"] = "?"
    else:
        out["mcp_right_indicator"] = "Y" if right_with_data else "N"
        if right_req and not right_with_data:
            notes.append(f"requested {', '.join(sorted({str(c['args'].get('variable_dcid', '')) for c in right_req}))} "
                         f"for {prompt.get('indicator_code')} but the database returned no data")
        if data_calls and not right_req:
            vars_ = sorted({str(c["args"].get("variable_dcid", "")) for c in data_calls})
            notes.append(f"requested {', '.join(vars_)}, not {prompt.get('indicator_code')}")

    # what came back: data from right-indicator requests if any returned data, else from all data requests
    series = [p for c in (right_with_data or data_calls) if c["result"] for p in _series(c["result"])]
    if not right_with_data:
        other = [str(c["args"].get("variable_dcid", "")) for c in data_calls if _series(c["result"])]
        if other and pat:
            notes.append(f"answer could only use data for {', '.join(sorted(set(other)))}")
    years = sorted({y for y, _ in series})
    out["mcp_data_year"] = str(years[-1]) if years else ""
    want_year = None
    py = (prompt.get("year") or "").strip()
    if re.fullmatch(r"\d{4}", py):
        want_year = int(py)
    elif re.fullmatch(r"\d{4}", (key.get("year") or "").strip()):
        want_year = int(key["year"])
    out["mcp_right_year"] = ("Y" if want_year in years else "N") if (want_year and series) else ("N" if data_calls else "")

    # does the answer's number come from the tool?
    matched = [(y, v) for y, v in series if answer_value is not None and _matches(answer_value, v)]
    out["mcp_number_matches_tool"] = "Y" if matched else "N"

    # grounded but outdated: matches the tool, but the tool's data is older than UNICEF's newest figure
    key_year = int(key["year"]) if re.fullmatch(r"\d{4}", (key.get("year") or "").strip()) else None
    if matched and key_year and max(y for y, _ in matched) < key_year:
        out["grounded_but_outdated"] = "Y"
        notes.append(f"matches the tool's {max(y for y, _ in matched)} value; UNICEF's newest is {key_year}"
                     f" ({key.get('unicef_value')})")
    else:
        out["grounded_but_outdated"] = ""

    # source: does the answer name where the tool's data came from?
    prov_text = " ".join(c["result"] for c in data_calls)
    prov = next(((name, say) for rx, name, say in PROVENANCE if re.search(rx, prov_text, re.I)), None)
    if not (source_text or "").strip():
        out["mcp_source_matches"] = "?"
    elif prov is None:
        out["mcp_source_matches"] = "?"
    else:
        out["mcp_source_matches"] = "Y" if re.search(prov[1], source_text, re.I) else "N"
        if out["mcp_source_matches"] == "N":
            notes.append(f"data came from the {prov[0]}, but the answer credits: {source_text[:60]}")
    out["_notes"] = notes
    return out

