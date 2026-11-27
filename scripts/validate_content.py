#!/usr/bin/env python3
"""Validate the published topic library and reader examples without dependencies."""

from pathlib import Path
import re
import sys
import unicodedata


ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalized(text):
    return "".join(
        c.casefold()
        for c in unicodedata.normalize("NFKC", text)
        if c.isalnum()
    )


def validate(root=ROOT):
    reference_dir = root / "references"
    index = (reference_dir / "industry-index.md").read_text(encoding="utf-8")
    rows = []
    for line in index.splitlines():
        if re.match(r"^\| \d{3} \|", line):
            fields = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
            require(len(fields) == 4, f"Malformed index row: {line}")
            rows.append(fields)
    require(len(rows) == 99, f"Expected 99 indexed industries, got {len(rows)}")
    require([row[0] for row in rows] == [f"{n:03}" for n in range(1, 100)],
            "Industry IDs must appear once each, in order from 001 to 099")
    names = [normalized(row[1]) for row in rows]
    require(len(set(names)) == 99, "Duplicate industry names")

    entries = {}
    topics_seen = {}
    category_paths = set()
    for industry_id, name, aliases, relative_path in rows:
        require(aliases, f"{industry_id}: missing search aliases")
        path = (root / relative_path).resolve()
        require(path.is_relative_to(reference_dir.resolve()),
                f"Reference escapes the library: {relative_path}")
        require(path.is_file(), f"Missing reference: {relative_path}")
        category_paths.add(path)
        entries[industry_id] = (name, path)

    topic_count = 0
    found_ids = set()
    for path in sorted(category_paths):
        text = path.read_text(encoding="utf-8")
        sections = list(re.finditer(r"^## (\d{3}) (.+)$", text, re.M))
        require(sections, f"No industries in {path.name}")
        for position, heading in enumerate(sections):
            industry_id, name = heading.groups()
            require(industry_id not in found_ids, f"Repeated industry {industry_id}")
            require(entries.get(industry_id) == (name, path),
                    f"Index mismatch for {industry_id} {name}")
            found_ids.add(industry_id)
            end = sections[position + 1].start() if position + 1 < len(sections) else len(text)
            body = text[heading.end():end]
            topics = re.findall(r"^([1-5])\. (.+)$", body, re.M)
            require([number for number, _ in topics] == list("12345"),
                    f"{industry_id}: expected five topics numbered 1–5")
            for _, topic in topics:
                key = normalized(topic)
                require(len(key) >= 12, f"{industry_id}: topic too short to be useful")
                require(key not in topics_seen,
                        f"Duplicate topic in {industry_id} and {topics_seen.get(key)}: {topic}")
                topics_seen[key] = industry_id
                topic_count += 1
    require(found_ids == set(entries), "Missing or unindexed industry sections")
    require(topic_count == 495, f"Expected 495 topics, got {topic_count}")
    expected_references = category_paths | {
        (reference_dir / "industry-index.md").resolve(),
        (reference_dir / "examples.md").resolve(),
    }
    require({p.resolve() for p in reference_dir.glob("*.md")} == expected_references,
            "Unexpected or unrouted reference file")

    examples = (reference_dir / "examples.md").read_text(encoding="utf-8")
    sections = re.split(r"^## 示例 \d+：.+$", examples, flags=re.M)[1:]
    require(len(sections) == 5, f"Expected five complete examples, got {len(sections)}")
    for number, body in enumerate(sections, 1):
        for stage in ("輸入", "10 條題目", "揀題", "草稿", "待確認"):
            require(f"### {stage}\n" in body, f"Example {number} missing {stage}")
        topics = re.findall(r"^(\d+)\. 題目：(.+)$", body, re.M)
        require([n for n, _ in topics] == [str(n) for n in range(1, 11)],
                f"Example {number}: expected ten numbered topics")
        for field in ("開場：", "內容重點：", "準備素材："):
            require(len(re.findall(r"^\s+" + field, body, re.M)) == 10,
                    f"Example {number}: missing topic field {field}")
        selected = re.search(r"### 揀題\n(.*?)### 草稿", body, re.S).group(1)
        selection = re.search(r"第\s*(\d+)\s*題", selected)
        require(selection and 1 <= int(selection.group(1)) <= 10,
                f"Example {number}: selection is not a valid topic")

    skill = (root / "SKILL.md").read_text(encoding="utf-8")
    require(skill.startswith("---\nname: industry-topic-kit\n"), "Skill name mismatch")
    for relative_path in re.findall(r"`(references/[^`]+\.md)`", skill):
        require((root / relative_path).is_file(), f"Broken skill reference: {relative_path}")
    metadata = (root / "agents" / "openai.yaml").read_text(encoding="utf-8")
    require("$industry-topic-kit" in metadata, "Default prompt must invoke the skill")

    copy = (root / "COPY-PASTE.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```text\n(.*?)\n```", copy, re.S)
    require(len(blocks) == 1, "Copy version must contain one standalone prompt")
    require("references/" not in blocks[0] and "$industry-topic-kit" not in blocks[0],
            "Copy prompt must work without installed skill files")
    for field in ("行業／服務：", "主要產品：", "目標客人：", "發佈平台：", "內容目的："):
        require(field in blocks[0], f"Copy prompt missing input field: {field}")

    for path in root.rglob("*"):
        if ".git" in path.parts or not path.is_file() or path.suffix not in (".md", ".yaml"):
            continue
        text = path.read_text(encoding="utf-8")
        require("[TODO:" not in text, f"Unfinished scaffold in {path.relative_to(root)}")
        require(not re.search(r"(?:https?|ftp):/{2}|\[[^\]]+\]\([^)]+\)|href\s*=", text),
                f"Unexpected hyperlink in {path.relative_to(root)}")
        require("/Users/" not in text, f"Private machine path in {path.relative_to(root)}")
        require(not re.search(r"(?:gh[pousr]_[A-Za-z0-9]{20,}|sk-proj-[A-Za-z0-9_-]{20,}|-----BEGIN .+PRIVATE KEY)", text),
                f"Possible credential in {path.relative_to(root)}")

    return {
        "industries": len(found_ids),
        "topics": topic_count,
        "category_files": len(category_paths),
        "complete_examples": len(sections),
        "example_topics": len(sections) * 10,
    }


if __name__ == "__main__":
    try:
        counts = validate()
    except (ValueError, OSError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        sys.exit(1)
    print("PASS: " + ", ".join(f"{key}={value}" for key, value in counts.items()))
    print("PASS: routing, unique topics, examples, metadata and standalone prompt")
