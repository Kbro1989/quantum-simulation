#!/usr/bin/env python3
"""CPD-V1 acceptance-predicate audit (read-only, no production code touched).

Reproduces the reporting defect and searches for an ADVERSE FALSE POSITIVE:
a measurement tuple for which the production acceptance logic returns PASS
while at least one scientific dimension is actually violated.

The three acceptance dimensions are evaluated INDEPENDENTLY:
  detection     : chg[0] == s                (production predicate, verbatim)
  multiplicity  : abs(s_q) <= abs(s)         (production predicate, verbatim)
  conservation  : abs(bc - s_q) <= 0.05      (production predicate, verbatim)
and the gate is their conjunction, exactly as written in cpd_v1_closure_gate.py.

Independent scientific truth (not used by the gate):
  true_det   : exactly one detection AND its charge == s
  true_mult  : number of detections == number of physical vortices
  true_cons  : boundary winding == signed sum of physical vortex charges

Run:  python cpd_v1_acceptance_predicate_audit.py
"""
import sys
from pathlib import Path

QS = Path(r"C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main")
sys.path.insert(0, str(QS))

TOL = 0.05


def gate(charges, s, s_q, bc):
    """Verbatim production acceptance logic (three independent verdicts + conjunction)."""
    det = int(charges[0]) if len(charges) else 0
    detected = (det == s)
    mult = abs(s_q) <= abs(s)
    cons = abs(bc - s_q) <= TOL
    return {"detected": detected, "multiplicity": mult, "conservation": cons,
            "gate_pass": bool(detected and mult and cons)}


def truth(n_vortices, charges, s, bc):
    """Independent scientific expectation."""
    n = len(charges)
    return {"detected": (n == 1 and charges[0] == s),
            "multiplicity": (n == n_vortices),
            "conservation": abs(bc - s) <= TOL}


#        label                                    charges      s   s_q  bc   n_vort
CASES = [
    ("clean single +1",                          [+1],        +1, +1, +1.0, 1),
    ("clean single -1",                          [-1],        -1, -1, -1.0, 1),
    ("node-centred +1  (charge lost)",           [0],         +1,  0, +1.0, 1),
    ("node-centred -1  (charge doubled)",        [-1, -1],    -1, -2, -1.0, 1),
    ("ADVERSE A: first matches, 2nd contradicts", [+1, -1],   +1, +1, +1.0, 1),
    ("ADVERSE B: extra detection absorbed",      [+1, +1],    +1, +1, +1.0, 1),
    ("off-node +1 (clean)",                      [+1],        +1, +1, +1.0, 1),
]


def main():
    print("=" * 96)
    print("PART 1 — reporting defect: `flag` referenced but never assigned")
    print("=" * 96)
    src = Path("cpd_v1_closure_gate.py").read_text(encoding="utf-8").splitlines()
    uses = [(i + 1, l.strip()) for i, l in enumerate(src) if "flag" in l]
    assigns = [(i, l) for i, l in enumerate(uses, 1) if "=" in l[1].split("flag")[0]]
    print(f"  references to `flag`: {len(uses)}")
    for ln, txt in uses:
        print(f"    line {ln}: {txt}")
    print(f"  assignments to `flag`: "
          f"{[l for l, _ in assigns] if assigns else 'NONE'}")
    # reproduce the exception
    ns = {"len": len, "pos": [0], "s_q": 1, "bc": 1.0}
    try:
        eval('f"{len(pos):>12d} {s_q:>+6d} {bc:>+6.2f}{flag}"', ns)
    except NameError as e:
        print(f"  reproduced: NameError: {e}")
    else:
        print("  reproduced: NO EXCEPTION (unexpected)")

    print("\n" + "=" * 96)
    print("PART 2 — gate vs independent truth (adverse false-positive search)")
    print("=" * 96)
    print(f"{'case':<42s} {'det':>5s} {'mult':>5s} {'cons':>5s} {'GATE':>6s} "
          f"{'t_det':>6s} {'t_mul':>6s} {'t_con':>6s}  classification")
    print("-" * 96)
    fp = fn = 0
    for label, charges, s, s_q, bc, nv in CASES:
        g = gate(charges, s, s_q, bc)
        t = truth(nv, charges, s, bc)
        t_all = t["detected"] and t["multiplicity"] and t["conservation"]
        if g["gate_pass"] and not t_all:
            cls = "** FALSE POSITIVE **"
            fp += 1
        elif not g["gate_pass"] and t_all:
            cls = "** FALSE NEGATIVE **"
            fn += 1
        elif g["gate_pass"] and t_all:
            cls = "agree (pass)"
        else:
            cls = "agree (fail)"
        print(f"{label:<42s} {str(g['detected'])[0]:>5s} {str(g['multiplicity'])[0]:>5s} "
              f"{str(g['conservation'])[0]:>5s} {str(g['gate_pass'])[0]:>6s} "
              f"{str(t['detected'])[0]:>6s} {str(t['multiplicity'])[0]:>6s} "
              f"{str(t['conservation'])[0]:>6s}  {cls}")

    print("-" * 96)
    print(f"  false positives (gate PASS, science FAIL): {fp}")
    print(f"  false negatives (gate FAIL, science PASS): {fn}")

    print("\n" + "=" * 96)
    print("PART 3 — the decisive tuple, expanded")
    print("=" * 96)
    charges, s, s_q, bc, nv = CASES[4][1:]
    g = gate(charges, s, s_q, bc)
    t = truth(nv, charges, s, bc)
    print(f"  input: charges={charges}  expected s={s:+d}  plaquette sum s_q={s_q:+d}  "
          f"boundary bc={bc:+.2f}  physical vortices={nv}")
    print(f"  detection predicate  : chg[0]={charges[0]:+d} == {s:+d} -> {g['detected']} "
          f"(looks only at the FIRST detection)")
    print(f"  multiplicity predicate: |{s_q}| <= |{s}| -> {g['multiplicity']} "
          f"(compares a plaquette SUM, not the detection COUNT = {len(charges)})")
    print(f"  conservation predicate: |{bc} - {s_q}| <= {TOL} -> {g['conservation']}")
    print(f"  GATE = {g['gate_pass']}   but detections={len(charges)} for {nv} vortex "
          f"-> scientific truth = {t['detected'] and t['multiplicity'] and t['conservation']}")
    print("  => the extra detection is invisible to all three predicates.")
    return 0 if fp == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
