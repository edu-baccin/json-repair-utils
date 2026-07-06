"""URL-encode literal spaces in a URL field found anywhere in a JSON document.

Some upstream data contains raw file paths with spaces (e.g. a course name
embedded in an S3 key) that were never percent-encoded before being stored as
a URL. This script walks the JSON document recursively and replaces spaces
with ``%20`` in every value found under a configurable field name (default
``videoClipUrl``).
"""

import argparse
import json


def encode_url_spaces(obj, field_name="videoClipUrl"):
    """Recursively walk a JSON-like structure (dict, list, or scalar), replacing
    spaces with ``%20`` in any string value found under ``field_name``."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key == field_name and isinstance(value, str):
                obj[key] = value.replace(" ", "%20")
            else:
                encode_url_spaces(value, field_name)
    elif isinstance(obj, list):
        for item in obj:
            encode_url_spaces(item, field_name)

    return obj


def main():
    parser = argparse.ArgumentParser(
        description="URL-encode literal spaces in a named URL field throughout a JSON file."
    )
    parser.add_argument("input_json", help="Path to the source JSON file")
    parser.add_argument("output_json", help="Path to write the fixed JSON output to")
    parser.add_argument(
        "--field-name",
        default="videoClipUrl",
        help="Name of the URL field to fix (default: videoClipUrl)",
    )
    args = parser.parse_args()

    with open(args.input_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    fixed = encode_url_spaces(data, args.field_name)

    with open(args.output_json, "w", encoding="utf-8") as f:
        json.dump(fixed, f, indent=2, ensure_ascii=False)

    print(f"Wrote fixed JSON to {args.output_json}")


if __name__ == "__main__":
    main()
