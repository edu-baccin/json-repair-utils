"""Merge a multiple-choice question bank and a true/false question bank into a
single, unified list of lesson objects, then join in a mastery score looked up
from a CSV file.

Input shapes expected:

    mcqs.json:
        {
          "MCQ": [
            {
              "subject": "...",
              "lessons": [
                {
                  "lesson_id": "...",
                  "lesson": "...",
                  "assessments": [
                    {
                      "question": "...",
                      "options": ["A. ...", "B. ...", ...],
                      "answer": "B",
                      "explanation": "..."
                    },
                    ...
                  ]
                },
                ...
              ]
            },
            ...
          ]
        }

    tfs.json:
        {
          "TF": [
            {
              "subject": "...",
              "lessons": [
                {
                  "lesson_id": "...",
                  "lesson": "...",
                  "completions": [
                    {
                      "statement": "...",
                      "answer": "True" | "False",
                      "explanation": "..."
                    },
                    ...
                  ]
                },
                ...
              ]
            },
            ...
          ]
        }

    mastery_scores.csv:
        lesson_id,mastery_score
        <lesson_id>,<score>

Output shape (one merged JSON array):

    [
      {
        "lesson_id": "...",
        "lesson_mastery_score": "...",
        "assessment": [
          {"type": "mcq", "content": {...}},
          {"type": "true_false", "content": {...}},
          ...
        ]
      },
      ...
    ]
"""

import argparse
import csv
import json


def convert_mcqs_to_lessons(mcqs_path):
    """Load an MCQ question bank and convert it to the unified lesson format."""
    with open(mcqs_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    lessons = []
    for subject_block in data["MCQ"]:
        for lesson_block in subject_block["lessons"]:
            lesson_id = lesson_block["lesson_id"]
            new_lesson = {
                "lesson_id": lesson_id,
                "lesson_mastery_score": "",
                "assessment": [],
            }

            for assessment in lesson_block["assessments"]:
                question_text = assessment["question"]
                explanation_text = assessment["explanation"]
                correct_letter = assessment["answer"]

                options = []
                for idx, opt_string in enumerate(assessment["options"]):
                    # "A. Glass" -> ("A", "Glass")
                    parts = opt_string.split(". ", 1)
                    if len(parts) == 2:
                        option_letter, option_text = parts
                    else:
                        option_letter = chr(ord("A") + idx)
                        option_text = opt_string

                    is_correct = option_letter.strip() == correct_letter.strip()
                    options.append({"text": option_text, "correct": is_correct})

                new_lesson["assessment"].append(
                    {
                        "type": "mcq",
                        "content": {
                            "question": question_text,
                            "options": options,
                            "difficulty": "",
                            "explanation": explanation_text,
                            "background_image": "",
                        },
                    }
                )

            lessons.append(new_lesson)

    return lessons


def convert_tfs_to_lessons(tfs_path):
    """Load a true/false question bank and convert it to the unified lesson format."""
    with open(tfs_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    lessons = []
    for subject_block in data["TF"]:
        for lesson_block in subject_block["lessons"]:
            lesson_id = lesson_block["lesson_id"]
            new_lesson = {
                "lesson_id": lesson_id,
                "lesson_mastery_score": "",
                "assessment": [],
            }

            for item in lesson_block["completions"]:
                statement_text = item["statement"]
                explanation_text = item["explanation"]
                is_true_correct = item["answer"].strip().lower() == "true"

                new_lesson["assessment"].append(
                    {
                        "type": "true_false",
                        "content": {
                            "question": statement_text,
                            "options": [
                                {"text": "True", "correct": is_true_correct},
                                {"text": "False", "correct": not is_true_correct},
                            ],
                            "difficulty": "",
                            "explanation": explanation_text,
                            "background_image": "",
                        },
                    }
                )

            lessons.append(new_lesson)

    return lessons


def merge_lessons(lessons_a, lessons_b):
    """Merge two lists of unified lesson objects, combining the ``assessment``
    arrays of any lessons that share the same ``lesson_id``."""
    lessons_by_id = {}

    for lesson in lessons_a:
        lesson_id = lesson["lesson_id"]
        lessons_by_id[lesson_id] = {
            "lesson_id": lesson_id,
            "lesson_mastery_score": lesson.get("lesson_mastery_score", ""),
            "assessment": list(lesson.get("assessment", [])),
        }

    for lesson in lessons_b:
        lesson_id = lesson["lesson_id"]
        if lesson_id not in lessons_by_id:
            lessons_by_id[lesson_id] = {
                "lesson_id": lesson_id,
                "lesson_mastery_score": lesson.get("lesson_mastery_score", ""),
                "assessment": list(lesson.get("assessment", [])),
            }
        else:
            lessons_by_id[lesson_id]["assessment"].extend(lesson.get("assessment", []))

    return list(lessons_by_id.values())


def read_mastery_scores(csv_path):
    """Read a CSV with columns ``lesson_id, mastery_score`` into a dict."""
    mastery_by_id = {}
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            mastery_by_id[row["lesson_id"]] = row["mastery_score"]
    return mastery_by_id


def apply_mastery_scores(lessons, mastery_by_id):
    """Fill in ``lesson_mastery_score`` for any lesson found in ``mastery_by_id``.
    Lessons with no matching score are left as ``""``."""
    for lesson in lessons:
        lesson_id = lesson["lesson_id"]
        if lesson_id in mastery_by_id:
            lesson["lesson_mastery_score"] = mastery_by_id[lesson_id]
    return lessons


def merge_question_banks(mcqs_path, tfs_path, mastery_csv_path):
    """Run the full pipeline and return the merged list of lesson objects."""
    mcq_lessons = convert_mcqs_to_lessons(mcqs_path)
    tf_lessons = convert_tfs_to_lessons(tfs_path)
    merged = merge_lessons(mcq_lessons, tf_lessons)
    mastery_scores = read_mastery_scores(mastery_csv_path)
    return apply_mastery_scores(merged, mastery_scores)


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Merge an MCQ bank and a true/false bank into one per-lesson schema, "
            "joining in a mastery score from a CSV lookup."
        )
    )
    parser.add_argument("mcqs_json", help="Path to the MCQ question bank JSON file")
    parser.add_argument("tfs_json", help="Path to the true/false question bank JSON file")
    parser.add_argument("mastery_csv", help="Path to the lesson_id,mastery_score CSV file")
    parser.add_argument("output_json", help="Path to write the merged JSON output to")
    args = parser.parse_args()

    final_lessons = merge_question_banks(args.mcqs_json, args.tfs_json, args.mastery_csv)

    with open(args.output_json, "w", encoding="utf-8") as out:
        json.dump(final_lessons, out, indent=2, ensure_ascii=False)

    print(f"Wrote {len(final_lessons)} merged lesson(s) to {args.output_json}")


if __name__ == "__main__":
    main()
