#!/usr/bin/env python3
"""Find duplicates across rules, skills, commands, and capsule."""
import json
import re
from pathlib import Path
from collections import defaultdict


def extract_first_normative_sentence(content: str) -> str:
    """Extract the first normative sentence (imperative, must, should, etc.)."""
    lines = content.split('\n')
    for line in lines:
        line = line.strip()
        if not line or line.startswith('#') or line.startswith('---'):
            continue
        # Look for normative patterns
        if re.search(r'\b(must|should|shall|never|always|prohibited|required|forbidden)\b', line, re.I):
            return line[:200]
        # Also capture first substantial sentence
        if len(line) > 30 and not line.startswith('-') and not line.startswith('*'):
            return line[:200]
    return ""


def extract_title(content: str) -> str:
    """Extract title from markdown frontmatter or first heading."""
    # Try frontmatter
    match = re.search(r'^name:\s*(.+)$', content, re.MULTILINE)
    if match:
        return match.group(1).strip()
    # Try first heading
    match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return ""


def normalize(text: str) -> str:
    """Normalize text for comparison."""
    return re.sub(r'\s+', ' ', text.lower().strip())


def main():
    base = Path("/home/marlonsc/agents")
    inventory_path = base / "docs" / "audit" / "inventory.json"
    
    with open(inventory_path) as f:
        inventory = json.load(f)

    all_items = []
    
    # Collect all items with their content
    for category, items in inventory["categories"].items():
        if category in ["rules", "skills", "commands", "docs", "adrs", "claude_skills", "agents_skills"]:
            for item in items:
                path = item.get("absolute_path") or item.get("path")
                if path and Path(path).exists():
                    try:
                        content = Path(path).read_text(encoding="utf-8", errors="ignore")
                        title = extract_title(content)
                        first_sentence = extract_first_normative_sentence(content)
                        all_items.append({
                            "category": category,
                            "path": item.get("path", path),
                            "title": title,
                            "first_sentence": first_sentence,
                            "size": item.get("size_bytes", 0),
                            "lines": item.get("lines", 0),
                        })
                    except Exception:
                        pass

    print(f"Total items to analyze: {len(all_items)}")

    # Group by normalized title
    by_title = defaultdict(list)
    for item in all_items:
        key = normalize(item["title"])
        if key:
            by_title[key].append(item)

    # Group by normalized first sentence
    by_sentence = defaultdict(list)
    for item in all_items:
        key = normalize(item["first_sentence"])
        if key and len(key) > 20:
            by_sentence[key].append(item)

    # Find duplicate titles
    print("\n=== DUPLICATE TITLES ===")
    for title, items in by_title.items():
        if len(items) > 1:
            print(f"\nTitle: {title}")
            for item in items:
                print(f"  [{item['category']}] {item['path']} ({item['lines']} lines)")

    # Find duplicate first sentences (high similarity)
    print("\n=== DUPLICATE FIRST SENTENCES (potential content overlap) ===")
    for sentence, items in by_sentence.items():
        if len(items) > 1:
            print(f"\nSentence: {sentence[:100]}...")
            for item in items:
                print(f"  [{item['category']}] {item['path']} ({item['lines']} lines)")

    # Also check capsule content from AGENTS.md
    print("\n=== CAPSULE CONTENT (from AGENTS.md) ===")
    agents_md = base / "AGENTS.md"
    if agents_md.exists():
        content = agents_md.read_text(encoding="utf-8", errors="ignore")
        # Find the governance capsule section
        if "AIHUB-GOVERNANCE-CAPSULE" in content:
            start = content.find("AIHUB-GOVERNANCE-CAPSULE")
            end = content.find("<!-- AI-HUB GOVERNANCE END -->")
            if end > start:
                capsule = content[start:end]
                print(capsule[:2000])
                print("...")


if __name__ == "__main__":
    main()