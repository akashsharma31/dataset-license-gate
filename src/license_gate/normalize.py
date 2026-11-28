"""Turn the many ways people write a licence into one SPDX identifier.

Dataset cards and web pages say "CC BY 4.0", "cc-by-4.0", "Creative Commons
Attribution 4.0 International", "Apache License, Version 2.0" or "public domain
(CC0)". A policy can only be applied reliably once they are the same string.
Anything not recognised returns ``None`` and goes to human review: guessing a
licence is how non-compliant data ends up in a training set.
"""

from __future__ import annotations

import re
from typing import Optional

_ALIASES = {
    "mit": "MIT",
    "mit license": "MIT",
    "apache 2": "Apache-2.0",
    "apache 2.0": "Apache-2.0",
    "apache license 2.0": "Apache-2.0",
    "apache license version 2.0": "Apache-2.0",
    "apache software license 2.0": "Apache-2.0",
    "bsd 2 clause": "BSD-2-Clause",
    "bsd 3 clause": "BSD-3-Clause",
    "cc0": "CC0-1.0",
    "cc0 1.0": "CC0-1.0",
    "cc0 1.0 universal": "CC0-1.0",
    "public domain cc0": "CC0-1.0",
    "creative commons zero": "CC0-1.0",
    "odc by": "ODC-By-1.0",
    "odc by 1.0": "ODC-By-1.0",
    "odbl": "ODbL-1.0",
    "odbl 1.0": "ODbL-1.0",
    "pddl": "PDDL-1.0",
    "gpl 3.0": "GPL-3.0",
    "gplv3": "GPL-3.0",
    "proprietary": "proprietary",
    "all rights reserved": "proprietary",
}

_CC_PARTS = {"by": "BY", "sa": "SA", "nc": "NC", "nd": "ND"}
_CC_WORDS = {"attribution": "by", "sharealike": "sa", "share alike": "sa", "noncommercial": "nc",
             "non commercial": "nc", "noderivatives": "nd", "no derivatives": "nd", "noderivs": "nd"}


def _clean(raw: str) -> str:
    text = raw.lower().strip()
    text = text.replace("_", " ").replace("-", " ").replace(",", " ").replace("(", " ").replace(")", " ")
    text = re.sub(r"\bv(?:ersion)?\s*(\d)", r"\1", text)
    text = re.sub(r"\binternational\b|\blicen[cs]e\b(?= \d)|\bgeneric\b|\bunported\b", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _creative_commons(text: str) -> Optional[str]:
    if not (text.startswith("cc ") or text.startswith("creative commons")):
        return None
    if re.search(r"\bcc0\b|\bzero\b", text):
        return "CC0-1.0"
    body = text.replace("creative commons", "cc")
    for words, code in _CC_WORDS.items():
        body = body.replace(words, code)
    parts = [p for p in body.split() if p in _CC_PARTS]
    version = re.search(r"\b([1-4]\.0)\b", body)
    if "by" not in parts or not version:
        return None  # no version means we cannot tell which licence text applies
    order = [p for p in ("by", "nc", "nd", "sa") if p in parts]
    return "CC-" + "-".join(_CC_PARTS[p] for p in order) + "-" + version.group(1)


def normalize(raw: Optional[str]) -> Optional[str]:
    """Return the SPDX id for ``raw``, or ``None`` when it is missing or not recognised."""
    if raw is None or not raw.strip():
        return None
    text = _clean(raw)
    cc = _creative_commons(text)
    if cc:
        return cc
    if text in _ALIASES:
        return _ALIASES[text]
    stripped = re.sub(r"\b(license|licence)\b", " ", text)
    stripped = re.sub(r"\s+", " ", stripped).strip()
    return _ALIASES.get(stripped)
