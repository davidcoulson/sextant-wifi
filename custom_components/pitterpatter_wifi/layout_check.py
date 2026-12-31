"""The one check heat.py takes from the core's layout_check.py."""
import math


def _finite(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
