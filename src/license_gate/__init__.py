"""Sort dataset sources into allowed, blocked and needs-review by licence."""

from .normalize import normalize
from .policy import DEFAULT_POLICY, Policy, Decision, decide, load_policy

__all__ = ["normalize", "DEFAULT_POLICY", "Policy", "Decision", "decide", "load_policy"]
__version__ = "0.1.0"
