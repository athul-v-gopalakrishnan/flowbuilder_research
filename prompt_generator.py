import csv
import json
from collections import defaultdict
from pathlib import Path

DATA_FILE = Path("flowdata.csv")
TEXT_REPORT = Path("node_details.txt")
JSON_OUTPUT = Path("largest_nodes.json")

def load_flow_rows(csv_path: Path):
    with csv_path.open("r", encoding="utf-8") as handle:
        yield from csv.DictReader(handle)


def parse_structure(cell: str):
    if not cell:
        return None
    try:
        return json.loads(cell)
    except json.JSONDecodeError:
        return None


def discover_questions(payload):
    if isinstance(payload, dict):
        for key, value in payload.items():
            print(f"Key: {key}, Type: {type(value)}")
            if key == "questions" and isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        yield item
            else:
                yield from discover_questions(value)
    elif isinstance(payload, list):
        for item in payload:
            yield from discover_questions(item)


def detect_node_type(node: dict) -> str:
    for key in ("type"):
        if key in node and isinstance(node[key], str):
            return node[key]
    return "unknown"


def flatten_fields(obj, prefix="", collector=None):
    if collector is None:
        collector = set()

    if isinstance(obj, dict):
        for key, value in obj.items():
            path = f"{prefix}.{key}" if prefix else key
            collector.add(path)
            flatten_fields(value, path, collector)
    elif isinstance(obj, list):
        path = f"{prefix}[]" if prefix else "[]"
        collector.add(path)
        for item in obj:
            flatten_fields(item, path, collector)
    return collector


def format_structure(obj, indent=0):
    lines = []
    pad = "  " * indent

    if isinstance(obj, dict):
        for key, value in obj.items():
            lines.append(f"{pad}{key}")
            lines.extend(format_structure(value, indent + 1))
    elif isinstance(obj, list):
        lines.append(f"{pad}[]")
        for value in obj:
            lines.extend(format_structure(value, indent + 1))
    return lines


def main():
    node_summary = defaultdict(int)
    largest_nodes = {}

    for row in load_flow_rows(DATA_FILE):
        structure = parse_structure(row.get("default_flow_json_structure"))
        if not structure:
            continue

        for node in discover_questions(structure):
            node_type = detect_node_type(node)
            node_summary[node_type] += 1

            fields = flatten_fields(node)
            field_count = len(fields)

            stored = largest_nodes.get(node_type)
            if not stored or field_count > stored["field_count"]:
                largest_nodes[node_type] = {
                    "field_count": field_count,
                    "fields": sorted(fields),
                    "node": node,
                }

    report_lines = ["Node Type Summary"]
    for node_type in sorted(node_summary):
        report_lines.append(f"- {node_type}: {node_summary[node_type]}")

    report_lines.append("")
    report_lines.append("Largest Node Structures")
    for node_type in sorted(largest_nodes):
        report_lines.append(f"{node_type}:")
        report_lines.extend(format_structure(largest_nodes[node_type]["node"], 1))
        report_lines.append("")

    TEXT_REPORT.write_text("\n".join(report_lines).strip() + "\n", encoding="utf-8")

    largest_serializable = {
        node_type: data["node"] for node_type, data in largest_nodes.items()
    }
    JSON_OUTPUT.write_text(
        json.dumps(largest_serializable, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()