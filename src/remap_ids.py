"""Remap old identifiers to new identifiers throughout a JSON document, using
an old-id -> new-id lookup table supplied as a CSV file.

Every string value found anywhere in the JSON document (at any nesting depth,
inside dicts or lists) is checked against the mapping. If it matches an
``old_id``, it is replaced with the corresponding ``new_id``. Strings that do
not appear in the mapping are left untouched, as are non-string values
(numbers, booleans, null).

CSV lookup shape:

    old_id,new_id
    <old_id>,<new_id>
"""

import argparse
import csv
import json


def load_id_mapping(csv_path):
    """Read a CSV with columns ``old_id, new_id`` into a dict."""
    mapping = {}
    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            old_id = row["old_id"].strip()
            new_id = row["new_id"].strip()
            mapping[old_id] = new_id
    return mapping


def remap_ids(obj, mapping):
    """Recursively walk a JSON-like structure, replacing any string value that
    appears as a key in ``mapping``."""
    if isinstance(obj, dict):
        return {key: remap_ids(value, mapping) for key, value in obj.items()}
    if isinstance(obj, list):
        return [remap_ids(item, mapping) for item in obj]
    if isinstance(obj, str):
        return mapping.get(obj, obj)
    return obj


def main():
    parser = argparse.ArgumentParser(
        description="Remap old IDs to new IDs throughout a JSON file using a CSV lookup table."
    )
    parser.add_argument("input_json", help="Path to the source JSON file")
    parser.add_argument("mapping_csv", help="Path to the old_id,new_id CSV lookup table")
    parser.add_argument("output_json", help="Path to write the remapped JSON output to")
    args = parser.parse_args()

    mapping = load_id_mapping(args.mapping_csv)

    with open(args.input_json, mode="r", encoding="utf-8") as f:
        data = json.load(f)

    updated_data = remap_ids(data, mapping)

    with open(args.output_json, mode="w", encoding="utf-8") as f:
        json.dump(updated_data, f, indent=2, ensure_ascii=False)

    print(f"Remapped {len(mapping)} id(s); wrote result to {args.output_json}")


if __name__ == "__main__":
    main()
