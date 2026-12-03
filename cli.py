import argparse
import csv
import glob
import json
import os
import sys
from analyzer import parse_ouaf_logs


def main():
    parser = argparse.ArgumentParser(description="CC&B / C2M OUAF Error Log Analyzer")
    parser.add_argument(
        "files",
        nargs="+",
        help="Log file paths or wildcards (e.g., $SPLOUTPUT/spl_service*.log)",
    )
    parser.add_argument("--csv", help="Export summary to a CSV file")
    parser.add_argument("--json", help="Export full details to a JSON file")
    args = parser.parse_args()

    files = []
    for pattern in args.files:
        files.extend(glob.glob(pattern))

    if not files:
        print(f"No files matched: {args.files}")
        sys.exit(1)

    combined_text = ""
    for filepath in sorted(set(files)):
        if os.path.isfile(filepath):
            print(f"Reading: {filepath}")
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                combined_text += f.read() + "\n"

    results = parse_ouaf_logs(combined_text)
    sorted_results = sorted(results.items(), key=lambda x: x[1]["count"], reverse=True)

    print("\n" + "=" * 80)
    print(
        f"SUMMARY: {sum(v['count'] for v in results.values())} Total Errors | {len(results)} Unique Groups"
    )
    print("=" * 80)

    for idx, (sig, data) in enumerate(sorted_results, 1):
        print(f"\n[{idx}] Count: {data['count']}x | Category: {data['category']}")
        print(f"    Window : {data['first_seen']} -> {data['last_seen']}")
        print(f"    Culprit: {data['culprit_class']}")
        print(f"    Error  : {sig[:140]}")
        print(f"    Fix    : {data['suggestion']}")

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "Count",
                    "Category",
                    "Culprit Class",
                    "First Seen",
                    "Last Seen",
                    "Signature",
                    "Troubleshooting Suggestion",
                ]
            )
            for sig, data in sorted_results:
                writer.writerow(
                    [
                        data["count"],
                        data["category"],
                        data["culprit_class"],
                        data["first_seen"],
                        data["last_seen"],
                        sig,
                        data["suggestion"],
                    ]
                )
        print(f"\nCSV report saved to: {args.csv}")

    if args.json:
        output = [{"signature": sig, **data} for sig, data in sorted_results]
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2)
        print(f"JSON report saved to: {args.json}")


if __name__ == "__main__":
    main()
