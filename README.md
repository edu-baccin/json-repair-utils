# json-repair-utils

A small collection of standalone JSON repair/transformation utilities: ID
remapping, structural merging, nested-array flattening, and URL encoding
fixes. Each utility is an independent script that reads one or more JSON/CSV
files and writes a corrected or transformed JSON file -- there is no shared
runtime or framework tying them together beyond a common CLI convention.

## How it works

Each module in `src/` implements one narrow transformation and can be run on
its own from the command line:

- **`merge_question_banks.py`** -- Combines a multiple-choice question bank
  and a true/false question bank into a single list of lesson objects with a
  unified schema, matching on `lesson_id`. It then joins in a mastery score
  for each lesson from a CSV lookup table, leaving the score blank for any
  lesson not present in the CSV.

- **`remap_ids.py`** -- Walks an entire JSON document recursively (through
  every dict and list, at any depth) and replaces any string value that
  matches an old ID in a CSV lookup table with its corresponding new ID.
  Useful when an ID scheme changes upstream and existing JSON exports need to
  be updated in place.

- **`flatten_nested_array.py`** -- Fixes a doubly-nested array bug where a
  field ends up wrapped in an extra object with the same key (e.g.
  `"alignments": {"alignments": [...]}`) instead of being a plain array. The
  container list key and the field name are both configurable.

- **`encode_url_spaces.py`** -- Walks a JSON document recursively and
  URL-encodes literal spaces (replacing them with `%20`) in every value found
  under a given field name (default `videoClipUrl`), for cases where raw
  paths containing spaces were stored without being percent-encoded.

Every script is pure standard library (`json`, `csv`, `argparse`), reads its
input file(s), and writes a new output file -- none of them mutate the input
in place.

## Setup

No third-party dependencies are required.

```
pip install -r requirements.txt
```

(This installs nothing; the file documents that the project is standard-library
only.)

## Usage

Tiny synthetic sample files that match the shape each script expects are
provided under `examples/`. For instance, to merge the sample question banks:

```
python src/merge_question_banks.py \
    examples/merge_question_banks/mcqs.json \
    examples/merge_question_banks/tfs.json \
    examples/merge_question_banks/mastery_scores.csv \
    merged_output.json
```

Other scripts follow the same `input(s)... output` convention, e.g.:

```
python src/remap_ids.py examples/remap_ids/source.json examples/remap_ids/ids.csv remapped_output.json

python src/flatten_nested_array.py examples/flatten_nested_array/lessons.json flattened_output.json

python src/encode_url_spaces.py examples/encode_url_spaces/lessons.json encoded_output.json
```

Run any script with `--help` to see its full argument list, including the
optional `--field-name` / `--list-key` overrides on
`flatten_nested_array.py` and `encode_url_spaces.py`.
