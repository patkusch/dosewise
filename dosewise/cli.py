import argparse
import dataclasses
import json
import sys

from . import __version__, engine, report


def main(argv=None):
    try:
        return _main(argv)
    except OSError as e:
        sys.stderr.write(f"dosewise: could not write {e.filename or 'a file'}: {e.strerror or e}\n")
        return 2


def _main(argv=None):
    p = argparse.ArgumentParser(prog="dosewise", description=__doc__)
    p.add_argument("--version", action="version", version=f"dosewise {__version__}")
    p.add_argument("--catalog", required=True, help="catalog JSON: assets and lineage edges")
    p.add_argument("--baseline", required=False, help="saved schema baseline JSON")
    p.add_argument("--config", help="optional JSON overriding the scoring settings")
    p.add_argument("--only", help="show only these bands, e.g. Act,Monitor (the exit code still looks at everything)")
    p.add_argument("--stability", action="store_true", help="also check how often each verdict survives nudging the weights")
    p.add_argument("--explain", metavar="ASSET", help="print the full breakdown for one asset and stop")
    p.add_argument("--max-hops", type=int, help="how many steps of lineage to follow (default 4)")
    p.add_argument("--write-baseline", metavar="FILE", help="save the catalog's current schemas as a new baseline and stop")
    p.add_argument("--html", help="also write a single-page HTML report here")
    p.add_argument("--format", choices=["markdown", "github"], default="markdown", help="github prints Actions annotations")
    p.add_argument("--min-risk", type=float, help="hide findings below this risk score")
    p.add_argument("--quiet", action="store_true", help="print one summary line instead of the report")
    p.add_argument("--top", type=int, help="show only the N highest-risk findings")
    p.add_argument("--since", metavar="JSON", help="compare with an earlier --json result and list what changed")
    p.add_argument("--csv", help="also write a spreadsheet-friendly CSV here")
    p.add_argument("--json", help="also write results here")
    p.add_argument("--fail-on", choices=["Act", "Monitor"], help="exit 1 if any finding reaches this band (for CI)")
    a = p.parse_args(argv)
    if a.min_risk is not None and a.min_risk != a.min_risk or a.min_risk in (float("inf"), float("-inf")):
        p.exit(2, "dosewise: --min-risk must be an ordinary number, such as 0.5\n")
    if a.top is not None and a.top < 1:
        p.exit(2, "dosewise: --top must be 1 or more\n")
    if a.write_baseline:
        try:
            cat = engine.load(a.catalog)
            schemas = {x["id"]: x["schema"] for x in cat["assets"]}
        except FileNotFoundError as e:
            p.exit(2, f"dosewise: can't find {e.filename}\n")
        except json.JSONDecodeError as e:
            p.exit(2, f"dosewise: {a.catalog} is not valid JSON ({e})\n")
        except KeyError as e:
            p.exit(2, f"dosewise: the catalog is missing the field {e}\n")
        with open(a.write_baseline, "w", encoding="utf-8") as f:
            json.dump(schemas, f, indent=1, sort_keys=True)
        return 0
    if not a.baseline:
        p.exit(2, "dosewise: --baseline is required unless you pass --write-baseline\n")
    try:
        cfg = engine.load(a.config) if a.config else None
        if a.max_hops is not None:
            cfg = {**(cfg or {}), "max_hops": a.max_hops}
        catalog = engine.load(a.catalog)
        baseline = engine.load(a.baseline)
        findings, ref = engine.score(catalog, baseline, cfg)
    except FileNotFoundError as e:
        p.exit(2, f"dosewise: can't find {e.filename}\n")
    except ValueError as e:
        if isinstance(e, json.JSONDecodeError):
            p.exit(2, f"dosewise: that file is not valid JSON ({e})\n")
        p.exit(2, f"dosewise: {e}\n")
    except json.JSONDecodeError as e:
        p.exit(2, f"dosewise: that file is not valid JSON ({e})\n")
    except KeyError as e:
        p.exit(2, f"dosewise: the catalog is missing the field {e}\n")
    if a.explain:
        hits = [f for f in findings if f.asset == a.explain]
        if not hits:
            p.exit(2, f"dosewise: no finding for {a.explain}\n")
        for f in hits:
            sys.stdout.write(f"{f.asset} ({f.change}): risk {f.risk}, {f.band}\n")
            for r in f.reasons:
                sys.stdout.write(f"  - {r}\n")
            for n, h, q in f.consumers:
                sys.stdout.write(f"  downstream: {n}, {h} step(s) away, " + (f"{q} queries a month" if q is not None else "no usage data") + "\n")
            sys.stdout.write(f"  hazard {f.hazard} x dose {f.dose} x exposure {f.exposure} x receptor {f.receptor} x uncertainty {f.uncertainty}\n")
        return 0
    shown = findings
    if a.only:
        bands = {b.lower(): b for b in ("Act", "Monitor", "No Action")}
        asked = [x.strip() for x in a.only.split(",") if x.strip()]
        if not asked:
            p.exit(2, "dosewise: --only needs at least one band: Act, Monitor or No Action\n")
        unknown = [x for x in asked if x.lower() not in bands]
        if unknown:
            p.exit(2, f"dosewise: --only takes Act, Monitor or No Action, not {', '.join(unknown)}\n")
        shown = [f for f in findings if f.band.lower() in {x.lower() for x in asked}]
    if a.min_risk is not None:
        shown = [f for f in shown if f.risk >= a.min_risk]
    if a.top:
        shown = shown[: a.top]
    cat_ids = {x["id"] for x in catalog["assets"]}
    for e in catalog.get("edges", []):
        for end in (e["from"], e["to"]):
            if end not in cat_ids:
                sys.stderr.write(f"dosewise: warning: lineage mentions {end}, which is not in the catalog\n")
    if a.quiet:
        sys.stdout.write("dosewise: " + ", ".join(f"{b} {sum(f.band == b for f in findings)}" for b in ("Act", "Monitor", "No Action")) + "\n")
    else:
        sys.stdout.write((report.github if a.format == "github" else report.markdown)(shown, ref))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump([dataclasses.asdict(x) for x in findings], f, indent=2, sort_keys=True)
    if a.since:
        try:
            sys.stdout.write(report.since(findings, engine.load(a.since)))
        except FileNotFoundError as e:
            p.exit(2, f"dosewise: can't find {e.filename}\n")
        except json.JSONDecodeError as e:
            p.exit(2, f"dosewise: {a.since} is not valid JSON ({e})\n")
        except (KeyError, TypeError, AttributeError):
            p.exit(2, f"dosewise: {a.since} is not an earlier --json result from dosewise\n")
    if a.stability:
        st = engine.stability(catalog, baseline, cfg)
        sys.stdout.write("\n## Do the verdicts hold up?\n\nShare of weight changes (each weight made 1.5x bigger or smaller) that keep the same band:\n\n")
        for f in shown:
            if f.risk > 0:
                sys.stdout.write(f"- {f.asset} ({f.change}): {st[(f.asset, f.change)]:.0%}\n")
    if a.html:
        with open(a.html, "w", encoding="utf-8") as f:
            f.write(report.html(findings, ref))
    if a.csv:
        report.write_csv(findings, a.csv)
    if a.fail_on:
        hit = {"Act": ("Act",), "Monitor": ("Act", "Monitor")}[a.fail_on]
        if any(f.band in hit for f in findings):
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
