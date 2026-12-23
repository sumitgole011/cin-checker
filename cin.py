"""CIN validation/decoding per FileSure spec.

21 chars: L/U | 5-digit industry | 2-letter state | 4-digit year |
3-letter ownership | 6-digit registration. No checksum.
Disclaimer: not affiliated with MCA; format/code check only. Cannot confirm
a company exists or is active, and cannot show company name or other MCA data.
"""
from __future__ import annotations
import re
from datetime import date

# Exactly the state/UT codes supplied in the FileSure spec.
STATES = {
 "AN":"Andaman and Nicobar Islands","AP":"Andhra Pradesh","AR":"Arunachal Pradesh",
 "AS":"Assam","BR":"Bihar","CH":"Chandigarh","CT":"Chhattisgarh",
 "DN":"Dadra and Nagar Haveli","DD":"Daman and Diu","DL":"Delhi","GA":"Goa",
 "GJ":"Gujarat","HR":"Haryana","HP":"Himachal Pradesh","JK":"Jammu and Kashmir",
 "JH":"Jharkhand","KA":"Karnataka","KL":"Kerala","LA":"Ladakh","LD":"Lakshadweep",
 "MP":"Madhya Pradesh","MH":"Maharashtra","MN":"Manipur","ML":"Meghalaya",
 "MZ":"Mizoram","NL":"Nagaland","OR":"Odisha","PY":"Puducherry","PB":"Punjab",
 "RJ":"Rajasthan","SK":"Sikkim","TN":"Tamil Nadu","TS":"Telangana","TR":"Tripura",
 "UP":"Uttar Pradesh","UR":"Uttarakhand","WB":"West Bengal",
}
# Ownership codes with meanings supplied in spec.
OWNERSHIP = {
 "PLC":"Public limited company","PTC":"Private limited company",
 "OPC":"One person company","NPL":"Not-for-profit company",
 "ULL":"Unlimited liability public company","ULT":"Unlimited liability private company",
 "GOC":"Government company","SGC":"State government company",
 "FLT":"Foreign company (limited)",
}
# Recognised codes only — no meaning shown, per spec.
OWNERSHIP_CODE_ONLY = {"FLC","FTC","GAP","GAT","GOI"}
COMPANY_TYPES = {**OWNERSHIP, **{c: None for c in OWNERSHIP_CODE_ONLY}}
NIC_DIVISIONS = {
 "01":"Agriculture","10":"Food products","13":"Textiles","20":"Chemicals",
 "21":"Pharmaceuticals","26":"Electronics / computers","28":"Machinery",
 "41":"Construction of buildings","45":"Motor vehicle trade","46":"Wholesale trade",
 "47":"Retail trade","49":"Land transport","55":"Accommodation","56":"Food & beverage service",
 "58":"Publishing","59":"Film / media production","61":"Telecommunications",
 "62":"Computer programming / IT services","63":"Information services","64":"Financial services",
 "65":"Insurance","66":"Activities auxiliary to finance","68":"Real estate",
 "69":"Legal & accounting","70":"Management consultancy","71":"Architecture & engineering",
 "72":"Scientific research & development","73":"Advertising & market research",
 "74":"Other professional / scientific","75":"Veterinary","77":"Rental & leasing",
 "78":"Employment activities","79":"Travel agency","80":"Security","81":"Services to buildings",
 "82":"Office / business support","85":"Education","86":"Human health","87":"Residential care",
 "90":"Creative / arts / entertainment","93":"Sports & recreation","94":"Membership organisations",
 "95":"Repair of computers / goods","96":"Other personal services",
}
MIN_YEAR = 1850
DISCLAIMER = ("This tool is not affiliated with the MCA (Ministry of Corporate Affairs). "
  "It only checks the format and codes inside a CIN. It cannot confirm that a company "
  "exists or is active, and it cannot show the company name, directors, address, "
  "filings or any other MCA record.")

def normalize(raw: str) -> str:
    """Trim surrounding whitespace and uppercase only. Internal spaces or
    punctuation are NOT removed — they make the CIN invalid."""
    return (raw or "").strip().upper()

def check_cin(raw: str, today: date | None = None) -> dict:
    today = today or date.today()
    cin = normalize(raw)
    errors, warnings, segments = [], [], []
    def seg(name, value, meaning, ok, message=""):
        segments.append({"name":name,"value":value,"meaning":meaning,"ok":ok,"message":message})
        if not ok and message: errors.append(message)
    if not cin:
        errors.append("Enter a CIN.")
    if len(cin) != 21:
        errors.append(f"A CIN must be exactly 21 characters. This one has {len(cin)}.")
    if re.search(r"\s", cin):
        errors.append("A CIN cannot contain spaces inside it. Remove the spaces and try again.")
    if re.search(r"[^A-Z0-9\s]", cin):
        errors.append("A CIN can only contain letters and numbers — no punctuation or symbols.")
    listing, industry, state, year_s, ctype, reg = (
        cin[0:1], cin[1:6], cin[6:8], cin[8:12], cin[12:15], cin[15:21])
    seg("Listing status", listing,
        {"L":"Listed company","U":"Unlisted company"}.get(listing,"Unknown"),
        listing in ("L","U"),
        "" if listing in ("L","U") else "The first character must be L (listed) or U (unlisted).")
    nic = NIC_DIVISIONS.get(industry[:2], "Industry code")
    ind_ok = industry.isdigit() and len(industry)==5
    seg("Industry code", industry, nic if ind_ok else "Unknown", ind_ok,
        "" if ind_ok else "Characters 2 to 6 must be a 5-digit industry code.")
    if industry == "00000": warnings.append("Industry code 00000 looks unusual — please double-check the CIN.")
    state_ok = state in STATES
    seg("State of registration", state, STATES.get(state,"Unknown state code"), state_ok,
        "" if state_ok else f"'{state}' is not a valid state code in characters 7 to 8.")
    year_ok = year_s.isdigit() and len(year_s)==4 and MIN_YEAR <= int(year_s or 0) <= today.year
    age = today.year - int(year_s) if year_ok else None
    if not (year_s.isdigit() and len(year_s)==4):
        year_msg = "Characters 9 to 12 must be the 4-digit year of incorporation."
    elif int(year_s) > today.year:
        year_msg = f"The year {year_s} is in the future, so it cannot be the incorporation year."
    elif int(year_s) < MIN_YEAR:
        year_msg = f"The year {year_s} is too early to be an incorporation year."
    else: year_msg = ""
    seg("Year of incorporation", year_s,
        f"Incorporated in {year_s} — about {age} year{'s' if age!=1 else ''} old" if year_ok else "Unknown",
        year_ok, year_msg)
    type_ok = ctype in COMPANY_TYPES
    meaning = OWNERSHIP.get(ctype)
    seg("Ownership type", ctype,
        meaning if meaning else (f"Ownership code {ctype}" if type_ok else "Unknown ownership code"),
        type_ok,
        "" if type_ok else f"'{ctype}' is not a valid ownership code in characters 13 to 15.")
    reg_ok = reg.isdigit() and len(reg)==6
    seg("Registration number", reg, f"Registration number {reg}" if reg_ok else "Unknown", reg_ok,
        "" if reg_ok else "The last 6 characters must be a 6-digit registration number.")
    if reg == "000000": warnings.append("Registration number 000000 looks unusual — please double-check the CIN.")
    valid = not errors
    summary = ""
    if valid:
        own = meaning.lower() if meaning else f"ownership code {ctype}"
        summary = (f"{'Listed' if listing=='L' else 'Unlisted'} {own}, registered in "
                   f"{STATES[state]} in {year_s} (about {age} years old), industry code {industry}.")
    return {"input":raw,"cin":cin,"valid":valid,"errors":errors,"warnings":warnings,
            "segments":segments,"summary":summary,"age_years":age,"disclaimer":DISCLAIMER,
            "decoded":{"listing":listing,"industry_code":industry,"industry":nic,
                       "state_code":state,"state":STATES.get(state),"year":year_s,
                       "age_years":age,"company_type_code":ctype,
                       "company_type":meaning,"registration_number":reg}}

def check_batch(text: str) -> dict:
    lines = [l.strip() for l in re.split(r"[\n,;]+", text or "") if l.strip()]
    results = [check_cin(l) for l in lines[:200]]
    return {"total":len(results),"valid_count":sum(r["valid"] for r in results),
            "invalid_count":sum(not r["valid"] for r in results),
            "results":results,"truncated":len(lines)>200,"disclaimer":DISCLAIMER}
