#!/usr/bin/env python3
"""Check the exported KiCad netlist against tools/pinmap.json.

Usage: check_design.py <netlist.net> [pinmap.json]

Fails (exit 1) when:
  * an nRF52840 (U6) ball listed in the pin map is not on a net with exactly
    the listed device pins (catches wrong-pin labels, swapped or missing nets);
  * a GPIO ball not listed in the pin map is connected to anything (catches
    stray connections; spares must be listed with "spare": true);
  * a port of the I2C GPIO expander ("expander_ref", ports in "expander") is
    not on a net with exactly the listed device pins, or a spare port connects;
  * two peripherals in "peripherals" share one nRF52840 peripheral ID
    (e.g. SPIM0 and TWIM0 are the same hardware block).
Export the netlist with:
  kicad-cli sch export netlist --format kicadsexpr -o net.net gemini-airio.kicad_sch
"""
import json, os, re, sys

# nRF52840 PS v1.11, "Instantiation" table: instances sharing an ID are one block.
SHARED_IDS = {
    3: {"SPIM0", "SPIS0", "TWIM0", "TWIS0", "SPI0", "TWI0"},
    4: {"SPIM1", "SPIS1", "TWIM1", "TWIS1", "SPI1", "TWI1"},
    35: {"SPIM2", "SPIS2", "SPI2"},
    2: {"UARTE0", "UART0"},
}


def parse(text):
    tok = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', text)
    stack = [[]]
    for t in tok:
        if t == "(":
            stack.append([])
        elif t == ")":
            x = stack.pop()
            stack[-1].append(x)
        else:
            stack[-1].append(t[1:-1] if t.startswith('"') else t)
    return stack[0][0]


def kids(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def load_nets(path):
    root = parse(open(path, encoding="utf-8").read())
    nets = {}
    for net in kids(kids(root, "nets")[0], "net"):
        name = kids(net, "name")[0][1]
        nodes = {f'{kids(n, "ref")[0][1]}.{kids(n, "pin")[0][1]}' for n in kids(net, "node")}
        nets[name] = nodes
    return nets


def main():
    netfile = sys.argv[1]
    mapfile = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "pinmap.json")
    pm = json.load(open(mapfile, encoding="utf-8"))
    mcu = pm["mcu_ref"]
    nets = load_nets(netfile)
    by_node = {}
    for name, nodes in nets.items():
        for n in nodes:
            by_node[n] = (name, nodes)
    errors = []

    for ball, want in pm["pins"].items():
        node = f"{mcu}.{ball}"
        name, nodes = by_node.get(node, (None, {node}))
        others = nodes - {node}
        if want.get("spare"):
            if others:
                errors.append(f"{want['gpio']} ({ball}) should be spare but connects to {sorted(others)} on {name}")
            continue
        exp = set(want["nodes"])
        if others != exp:
            missing, extra = sorted(exp - others), sorted(others - exp)
            errors.append(
                f"{want['gpio']} ({ball}) {want['net']}: net '{name}'"
                + (f" missing {missing}" if missing else "")
                + (f" unexpected {extra}" if extra else "")
            )
        elif not name.split("/")[-1] == want["net"]:
            errors.append(f"{want['gpio']} ({ball}) expected net name {want['net']}, found '{name}'")

    # every connected GPIO ball of the MCU must be in the map
    for name, nodes in nets.items():
        for n in nodes:
            ref, _, ball = n.partition(".")
            if ref == mcu and ball not in pm["pins"] and ball not in pm.get("fixed_balls", []) and len(nodes) > 1:
                errors.append(f"{n} is connected (net '{name}') but not listed in pinmap.json")

    exp_ref = pm.get("expander_ref")
    for port, want in pm.get("expander", {}).items():
        node = f"{exp_ref}.{want['pin']}"
        name, nodes = by_node.get(node, (None, {node}))
        others = nodes - {node}
        if want.get("spare"):
            if others:
                errors.append(f"{exp_ref} {port} should be spare but connects to {sorted(others)} on {name}")
            continue
        exp = set(want["nodes"])
        if others != exp or name.split("/")[-1] != want["net"]:
            errors.append(f"{exp_ref} {port} {want['net']}: net '{name}' has {sorted(others)}, expected {sorted(exp)}")

    used = pm.get("peripherals", {})
    for pid, group in SHARED_IDS.items():
        clash = sorted(set(used) & group)
        if len(clash) > 1:
            errors.append(f"peripheral ID {pid} is one hardware block but is used as {clash}: "
                          + "; ".join(f"{p} = {used[p]}" for p in clash))

    for e in errors:
        print("FAIL:", e)
    n_ok = len(pm["pins"])
    n_exp = len(pm.get("expander", {}))
    print(f"{n_ok} MCU pins checked, {n_exp} expander ports checked, {len(used)} peripherals checked, {len(errors)} problem(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
