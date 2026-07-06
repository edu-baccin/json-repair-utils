"""Fix a doubly-nested array field produced by an upstream export bug.

Some exports wrap what should be a plain array field in an extra object with
the same key, e.g.:

    {
      "lessonPieces": [
        {
          "alignments": {
            "alignments": [ {...}, {...} ]
          }
        }
      ]
    }

This script un-nests that structure back down to a plain array:

    {
      "lessonPieces": [
        {
          "alignments": [ {...}, {...} ]
        }
      ]
    }

The container list key (default ``lessonPieces``) and the doubly-nested field
name (default ``alignments``) are both configurable via CLI flags so the
script can be reused for similarly-shaped bugs.
"""

import argparse
import json


def flatten_nested_array(data, list_key="lessonPieces", field_name="alignments"):
    """Un-nest ``field_name`` for every item in ``data[list_key]`` if it is
    wrapped in an extra object with the same key, i.e.
    ``{field_name: {field_name: [...]}}`` becomes ``{field_name: [...]}``.
    """
    items = data.get(list_key)
    if not isinstance(items, list):
        return data

    for item in items:
        field_value = item.get(field_name)
        if isinstance(field_value, dict) and isinstance(field_value.get(field_name), list):
            item[field_name] = field_value[field_name]

    return data


def main():
    parser = argparse.ArgumentParser(
        description="Un-nest a doubly-nested array field inside a list of JSON objects."
    )
    parser.add_argument("input_json", help="Path to the source JSON file")
    parser.add_argument("output_json", help="Path to write the fixed JSON output to")
    parser.add_argument(
        "--list-key",
        default="lessonPieces",
        help="Key of the top-level list of objects to fix (default: lessonPieces)",
    )
    parser.add_argument(
        "--field-name",
        default="alignments",
        help="Name of the doubly-nested field to flatten (default: alignments)",
    )
    args = parser.parse_args()

    with open(args.input_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    fixed = flatten_nested_array(data, args.list_key, args.field_name)

    with open(args.output_json, "w", encoding="utf-8") as f:
        json.dump(fixed, f, ensure_ascii=False, indent=2)

    print(f"Wrote flattened JSON to {args.output_json}")


if __name__ == "__main__":
    main()
