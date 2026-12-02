"""Link published printer files from the existing catalogue and part READMEs."""
import os
from pathlib import Path
import re

import yaml


def update_print_links(repo_root, indexes):
    root = Path(repo_root)
    start = "<!-- oobb-print-projects:start -->"
    end = "<!-- oobb-print-projects:end -->"
    block_pattern = re.compile(rf"{start}.*?{end}\n*", re.DOTALL)
    for index in indexes:
        data = yaml.safe_load(index.read_bytes())
        if data["scope"] == "catalogue":
            readme = root / "README.md"
        else:
            identity = data["files"][0]["plates"][0]["part_id"]
            readme = root / "parts" / identity / "README.md"
        if not readme.is_file():
            continue
        text = readme.read_text(encoding="utf-8")
        text = block_pattern.sub("", text)
        profiles = [index.parent / entry["file"] for entry in data["files"]]
        links = []
        for path in [*profiles, index]:
            if not path.is_file():
                raise FileNotFoundError(path)
            relative = Path(os.path.relpath(path, readme.parent)).as_posix()
            name = "Plate descriptions" if path == index else path.name
            links.append(f"[{name}]({relative})")
        block = start + "\nEditable Bambu Studio projects · " + " · ".join(links) + "\n" + end
        section = re.search(r"^## Assembly\s*$", text, re.MULTILINE)
        if section:
            text = text[:section.start()].rstrip() + "\n\n" + block + "\n\n" + text[section.start():]
        else:
            text = text.rstrip() + "\n\n" + block + "\n"
        readme.write_text(text, encoding="utf-8")
