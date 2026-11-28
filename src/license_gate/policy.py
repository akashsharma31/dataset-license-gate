"""Policies and decisions.

The default policy allows permissive licences and blocks share-alike,
non-commercial, no-derivatives and copyleft ones. Anything else, including a
missing licence, goes to review.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import FrozenSet, Optional, Union

from .normalize import normalize

ALLOWED, BLOCKED, REVIEW = "allowed", "blocked", "review"


@dataclass(frozen=True)
class Policy:
    allow: FrozenSet[str]
    block: FrozenSet[str] = field(default_factory=frozenset)
    block_prefixes: FrozenSet[str] = field(default_factory=frozenset)  # e.g. "CC-BY-NC"


DEFAULT_POLICY = Policy(
    allow=frozenset({"CC-BY-4.0", "CC-BY-3.0", "CC0-1.0", "MIT", "Apache-2.0",
                     "BSD-2-Clause", "BSD-3-Clause", "PDDL-1.0", "ODC-By-1.0"}),
    block=frozenset({"proprietary", "GPL-3.0", "ODbL-1.0"}),
    block_prefixes=frozenset({"CC-BY-SA", "CC-BY-NC", "CC-BY-ND"}),
)


@dataclass(frozen=True)
class Decision:
    status: str
    spdx: Optional[str]
    reason: str


def decide(raw_license: Optional[str], policy: Policy = DEFAULT_POLICY) -> Decision:
    spdx = normalize(raw_license)
    if spdx is None:
        reason = "no licence given" if not (raw_license or "").strip() else f"unrecognised licence '{raw_license.strip()}'"
        return Decision(REVIEW, None, reason)
    if spdx in policy.block or any(spdx.startswith(p) for p in policy.block_prefixes):
        return Decision(BLOCKED, spdx, f"{spdx} is blocked by policy")
    if spdx in policy.allow:
        return Decision(ALLOWED, spdx, f"{spdx} is allowed")
    return Decision(REVIEW, spdx, f"{spdx} is not in the policy")


def load_policy(path: Union[str, Path]) -> Policy:
    """Load ``{"allow": [...], "block": [...], "block_prefixes": [...]}`` from JSON."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("allow"), list):
        raise ValueError(f"{path}: policy needs an 'allow' list")
    def ids(key):
        values = data.get(key, [])
        if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
            raise ValueError(f"{path}: '{key}' must be a list of strings")
        return frozenset(values)
    policy = Policy(ids("allow"), ids("block"), ids("block_prefixes"))
    clash = policy.allow & policy.block
    if clash:
        raise ValueError(f"{path}: both allowed and blocked: {', '.join(sorted(clash))}")
    return policy
