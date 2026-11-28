import json
from pathlib import Path

import pytest

from license_gate import DEFAULT_POLICY, decide, load_policy, normalize
from license_gate.cli import main

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


@pytest.mark.parametrize("raw, spdx", [
    ("CC BY 4.0", "CC-BY-4.0"),
    ("cc-by-4.0", "CC-BY-4.0"),
    ("Creative Commons Attribution 4.0 International", "CC-BY-4.0"),
    ("CC BY-SA 4.0", "CC-BY-SA-4.0"),
    ("Creative Commons Attribution-NonCommercial-ShareAlike 4.0", "CC-BY-NC-SA-4.0"),
    ("cc by nc nd 3.0", "CC-BY-NC-ND-3.0"),
    ("CC0", "CC0-1.0"),
    ("public domain (CC0)", "CC0-1.0"),
    ("Creative Commons Zero v1.0 Universal", "CC0-1.0"),
    ("MIT License", "MIT"),
    ("Apache License, Version 2.0", "Apache-2.0"),
    ("apache-2.0", "Apache-2.0"),
    ("BSD 3-Clause", "BSD-3-Clause"),
    ("ODbL", "ODbL-1.0"),
])
def test_normalize(raw, spdx):
    assert normalize(raw) == spdx


@pytest.mark.parametrize("raw", [None, "", "   ", "CC BY", "Creative Commons", "free to use", "see website"])
def test_unknown_or_versionless_is_none(raw):
    assert normalize(raw) is None


@pytest.mark.parametrize("raw, status", [
    ("CC BY 4.0", "allowed"),
    ("MIT", "allowed"),
    ("CC0", "allowed"),
    ("CC BY-SA 4.0", "blocked"),
    ("CC BY-NC 4.0", "blocked"),
    ("CC BY-ND 4.0", "blocked"),
    ("All rights reserved", "blocked"),
    ("", "review"),
    ("CC BY", "review"),
    ("CC BY 2.0", "review"),  # recognised but not in the default policy
])
def test_default_policy(raw, status):
    assert decide(raw).status == status


def test_review_reason_names_the_problem():
    assert decide("").reason == "no licence given"
    assert "unrecognised" in decide("see website").reason
    assert decide("CC BY 2.0").spdx == "CC-BY-2.0"


def test_custom_policy(tmp_path):
    path = tmp_path / "p.json"
    path.write_text(json.dumps({"allow": ["MIT"], "block_prefixes": ["CC-BY"]}))
    policy = load_policy(path)
    assert decide("MIT", policy).status == "allowed"
    assert decide("CC BY 4.0", policy).status == "blocked"
    assert decide("Apache 2.0", policy).status == "review"


@pytest.mark.parametrize("data, message", [
    ([], "allow"),
    ({"allow": "MIT"}, "allow"),
    ({"allow": ["MIT"], "block": [1]}, "list of strings"),
    ({"allow": ["MIT"], "block": ["MIT"]}, "both allowed and blocked"),
])
def test_bad_policy(tmp_path, data, message):
    path = tmp_path / "p.json"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match=message):
        load_policy(path)


def test_cli_example(capsys, tmp_path):
    out = tmp_path / "report.csv"
    assert main([str(EXAMPLES / "sources.csv"), "--out", str(out)]) == 1  # blocked rows present
    text = capsys.readouterr().out
    assert "4 allowed, 2 blocked, 2 need review" in text
    report = out.read_text()
    assert "crop-yields" in report and "Apache-2.0" in report


def test_cli_strict_and_clean(tmp_path):
    clean = tmp_path / "s.csv"
    clean.write_text("name,license\na,MIT\nb,unknown thing\n")
    assert main([str(clean)]) == 0
    assert main([str(clean), "--strict"]) == 1
    bad = tmp_path / "bad.csv"
    bad.write_text("title,lic\na,MIT\n")
    assert main([str(bad)]) == 2
