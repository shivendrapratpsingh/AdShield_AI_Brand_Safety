#!/usr/bin/env python3
"""
AdShield from the terminal.

Examples:
    python cli.py poster.jpg                    # analyse one ad image
    python cli.py ads/*.png                     # analyse many images
    python cli.py ads                           # every image in a folder
    python cli.py --text "Guaranteed weight loss in 7 days!"
    python cli.py poster.jpg --json             # machine-readable output
    python cli.py --text "..." --rules-only     # skip the AI model (instant)

Exit code: 0 = all Safe, 1 = something Needs Review, 2 = something Unsafe,
3 = an input could not be read.
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pipeline import REVIEW, SAFE, UNSAFE, analyze_ad_text, analyze_image  # noqa: E402

_COLOURS = {SAFE: "32", REVIEW: "33", UNSAFE: "31"}
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")


def expand_inputs(paths):
    """
    Expand folders and wildcards. Windows Command Prompt passes "ads\\*.png"
    through unexpanded, so the tool does it itself.
    """
    out = []
    for path in paths:
        if os.path.isdir(path):
            out.extend(sorted(
                os.path.join(path, f) for f in os.listdir(path)
                if f.lower().endswith(IMAGE_EXTENSIONS)
            ))
        elif not os.path.exists(path) and any(ch in path for ch in "*?["):
            matches = sorted(glob.glob(path))
            out.extend(matches if matches else [path])
        else:
            out.append(path)
    return out


def _enable_windows_colour():
    """Turn on ANSI colour codes in the classic Windows console."""
    if os.name != "nt":
        return True
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # standard output
        mode = ctypes.c_uint32()
        if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            return False
        return bool(kernel32.SetConsoleMode(handle, mode.value | 0x0004))
    except Exception:
        return False


def _c(text, code, enabled):
    return f"\033[{code}m{text}\033[0m" if enabled else text


def print_report(name, r, colour):
    bold = lambda t: _c(t, "1", colour)
    print(bold(f"=== {name} ==="))
    if r.get("error"):
        print(_c(f"  ERROR: {r['error']}", "31", colour))
        print()
        return

    print(f"  Text:     {r['text']}")
    status = r["status"]
    print(f"  Verdict:  {_c(bold(status.upper()), _COLOURS[status], colour)}")
    for reason in r["reasons"]:
        print(f"    - {reason}")

    if r["toxicity"]:
        t = r["toxicity"]
        print(f"  AI harm score:     {t['score']}  ({(t['label'] or '-').replace('_', ' ')})")
    if r["bias"] and r["bias"]["biased"]:
        print(f"  Bias:              identity attack {r['bias']['identity_attack']} "
              f"targeting {', '.join(r['bias']['groups']) or 'unspecified group'}")
    if r["similarity"] is not None:
        print(f"  Jigsaw similarity: {r['similarity']}")

    if r["violations"]:
        print(bold("  ASCI checks:"))
        for v in r["violations"]:
            sev = {"high": "31", "medium": "33", "low": "36"}[v["severity"]]
            print(f"    [{_c(v['severity'].upper(), sev, colour)}] {v['title']}: "
                  f"{', '.join(repr(m) for m in v['matches'])}")
            print(f"        Rule: {v['asci_reference']}")
            print(f"        Fix:  {v['suggestion']}")
    if r["brand_issues"]:
        print(bold("  Brand fit:"))
        for i in r["brand_issues"]:
            print(f"    - {i}")

    if r["rewrite"] is not None:
        print(bold("  Suggested rewrite:"))
        if r["rewrite"]:
            print(f"    {_c(r['rewrite'], '32', colour)}")
            if r["rewrite_violations"]:
                left = ", ".join(v["title"] for v in r["rewrite_violations"])
                print(f"    Still needs a human edit for: {left}")
            else:
                print("    Rewrite passes the ASCI rule check.")
        else:
            print("    Nothing usable remains after removing harmful content; "
                  "this ad needs a full human rewrite.")
    print()


def main(argv=None):
    p = argparse.ArgumentParser(
        description="AdShield: check advertisement images or text for harmful "
                    "language, bias and misleading (ASCI) claims.")
    p.add_argument("images", nargs="*", help="ad image files (JPG/PNG), folders or wildcards")
    p.add_argument("--text", action="append", default=[],
                   help="analyse ad text directly (can repeat)")
    p.add_argument("--persona", help="brand persona JSON (default: brand_persona/sample_persona.json)")
    p.add_argument("--rules-only", action="store_true",
                   help="skip the AI model and dataset check; ASCI rules and brand fit only")
    p.add_argument("--json", action="store_true", help="print results as JSON")
    p.add_argument("--no-color", action="store_true", help="disable coloured output")
    args = p.parse_args(argv)

    if not args.images and not args.text:
        p.error("give at least one image file or --text")

    use_model = not args.rules_only
    colour = (sys.stdout.isatty() and not args.no_color and not args.json
              and _enable_windows_colour())
    results = []

    for path in expand_inputs(args.images):
        try:
            r = analyze_image(path, persona_path=args.persona, use_model=use_model)
        except Exception as e:  # unreadable file, missing Tesseract, ...
            r = {"status": None, "error": str(e)}
        results.append((path, r))

    for i, t in enumerate(args.text, 1):
        results.append((f"text #{i}", analyze_ad_text(t, persona_path=args.persona,
                                                      use_model=use_model)))

    if args.json:
        print(json.dumps([{"input": n, **r} for n, r in results], indent=2, ensure_ascii=False))
    else:
        for name, r in results:
            print_report(name, r, colour)
        counts = {}
        for _, r in results:
            key = r.get("status") or "Error"
            counts[key] = counts.get(key, 0) + 1
        print("Summary: " + ", ".join(f"{k}: {v}" for k, v in counts.items()))

    statuses = [r.get("status") for _, r in results]
    if None in statuses:
        return 3
    if UNSAFE in statuses:
        return 2
    if REVIEW in statuses:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
