"""python -m calcs <module>.<function> key=value ... : call one calculator and print its result as JSON.

Values are read as JSON where they parse (numbers, true/false, lists), otherwise as strings.
Example: python -m calcs thermal_fluids.pipe_pressure_drop D_m=0.05 L_m=30 rho=998 mu=1.0e-3 Q_m3_s=0.004
         roughness_m=commercial-steel K_minor=2.5
"""

from __future__ import annotations

import importlib
import json
import math
import sys

MODULES = ("machine_elements", "thermal_fluids", "stackup", "materials")


def _value(text: str):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def _clean(x):
    if isinstance(x, float) and not math.isfinite(x):
        return str(x)
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    return x


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help") or "." not in argv[0]:
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    mod_name, fn_name = argv[0].split(".", 1)
    if mod_name not in MODULES:
        print(f"unknown module {mod_name!r}; one of {MODULES}", file=sys.stderr)
        return 2
    fn = getattr(importlib.import_module(f"calcs.{mod_name}"), fn_name)
    kwargs = {}
    for arg in argv[1:]:
        key, _, text = arg.partition("=")
        kwargs[key] = _value(text)
    print(json.dumps(_clean(fn(**kwargs)), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
