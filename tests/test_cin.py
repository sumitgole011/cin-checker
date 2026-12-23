import sys, os
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from cin import STATES, OWNERSHIP, OWNERSHIP_CODE_ONLY, check_batch, check_cin

SPEC_STATES = "AN AP AR AS BR CH CT DN DD DL GA GJ HR HP JK JH KA KL LA LD MP MH MN ML MZ NL OR PY PB RJ SK TN TS TR UP UR WB".split()

def test_state_list_exactly_as_spec():
    assert list(STATES) == SPEC_STATES
    assert STATES["CT"] == "Chhattisgarh" and STATES["OR"] == "Odisha"
    assert STATES["TS"] == "Telangana" and STATES["UR"] == "Uttarakhand"
    for removed in ("CG", "OD", "TG", "UK", "UA"):
        assert removed not in STATES

def test_ownership_codes_exactly_as_spec():
    assert set(OWNERSHIP) == {"PLC","PTC","OPC","NPL","ULL","ULT","GOC","SGC","FLT"}
    assert OWNERSHIP_CODE_ONLY == {"FLC","FTC","GAP","GAT","GOI"}
    assert all(OWNERSHIP.values())
    # code-only: valid, but no meaning shown
    r = check_cin("U62013MH2023FLC411571")
    assert r["valid"] and r["decoded"]["company_type"] is None
    assert "Ownership code FLC" in r["segments"][4]["meaning"]

def test_valid_example_and_age():
    r = check_cin("U62013MH2023PTC411571", today=date(2026, 12, 23))
    assert r["valid"] and r["decoded"]["state"] == "Maharashtra"
    assert r["age_years"] == 3 and "3 years old" in r["summary"]
    assert "Private limited" in r["decoded"]["company_type"]

def test_listed_plc_example():
    assert check_cin("L17110MH1973PLC019786")["valid"]

def test_trim_and_case_only():
    assert check_cin("  u72900ka2020ptc123456  ")["valid"]
    # internal spaces / punctuation are invalid, not stripped
    assert not check_cin("U72900 KA2020PTC12345")["valid"]
    r = check_cin("U72900-KA2020PTC12345")
    assert not r["valid"] and any("punctuation" in e for e in r["errors"])

def test_invalid_example_shows_all_errors_at_once():
    r = check_cin("X12345ZZ2099ABC000000")
    assert not r["valid"] and len(r["errors"]) >= 4  # listing, state, future year, ownership
    joined = " ".join(r["errors"])
    for word in ("first character", "state code", "future", "ownership code"):
        assert word in joined

def test_wrong_length_and_non_digits():
    r = check_cin("U62013MH2023PTC41157")
    assert not r["valid"] and any("21 characters" in e for e in r["errors"])
    assert not check_cin("UABCDEMH2023PTC41157A")["valid"]

def test_disclaimer():
    d = check_cin("U62013MH2023PTC411571")["disclaimer"]
    assert "not affiliated with the MCA" in d
    assert "cannot confirm that a company exists or is active" in d
    assert "company name" in d

def test_batch_counts():
    r = check_batch("U62013MH2023PTC411571\nnot-a-cin\nL17110MH1973PLC019786")
    assert (r["total"], r["valid_count"], r["invalid_count"]) == (3, 2, 1)

def test_static_pages_version_matches_spec():
    html = open(os.path.join(os.path.dirname(__file__), "..", "index.html")).read()
    for code in SPEC_STATES:
        assert f'"{code}"' in html
    for code in list(OWNERSHIP) + list(OWNERSHIP_CODE_ONLY):
        assert code in html
    assert "not affiliated with the MCA" in html
    assert "U62013MH2023PTC411571" in html and "X12345ZZ2099ABC000000" in html

def test_api():
    from app import app
    c = app.test_client()
    assert c.get("/").status_code == 200
    assert c.post("/api/check", json={"cin": "U62013MH2023PTC411571"}).json["valid"]
    assert c.post("/api/check", json={"cin": ""}).status_code == 400
    assert c.post("/api/batch", json={"text": "U62013MH2023PTC411571"}).json["valid_count"] == 1
