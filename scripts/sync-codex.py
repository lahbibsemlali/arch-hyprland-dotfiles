#!/usr/bin/env python3
"""Refresh a portable inventory of local Codex customizations."""

import json
import os
import re
import shutil
import tempfile
import tomllib
from pathlib import Path


def names(values, pattern=r"[A-Za-z0-9_.-]+"):
    return sorted(value for value in values if re.fullmatch(pattern, value))


def main():
    home = Path.home()
    repo = Path(__file__).resolve().parent.parent
    codex = Path(os.environ.get("CODEX_HOME") or home / ".codex")
    config_file = codex / "config.toml"
    if not config_file.is_file():
        raise SystemExit(f"Codex config unavailable: {config_file}")
    with config_file.open("rb") as source:
        config = tomllib.load(source)

    tools = (repo / "packages/codex-tools.txt").read_text().splitlines()
    tools = names(line.partition("#")[0].strip() for line in tools)
    search_paths = os.get_exec_path()
    search_paths.extend(str(home / path) for path in (
        ".local/bin", ".proto/shims", ".cargo/bin", "Android/sdk/platform-tools",
        "/opt/homebrew/bin",
    ))
    search_paths.extend(str(path) for path in (home / ".nvm/versions/node").glob("*/bin"))
    inventory = {
        "model_settings": {
            key: config[key]
            for key in ("model", "model_provider", "model_reasoning_effort")
            if isinstance(config.get(key), str) and names([config[key]])
        },
        "marketplace_names": names(config.get("marketplaces", {})),
        "plugins": {
            name: config["plugins"][name].get("enabled", True) is not False
            for name in names(config.get("plugins", {}), r"[A-Za-z0-9_.-]+@[A-Za-z0-9_.-]+")
        },
        "mcp_server_names": names(config.get("mcp_servers", {})),
        "skills": {
            label: names(
                item.name for item in directory.iterdir()
                if not item.name.startswith(".") and (item / "SKILL.md").is_file()
            ) if directory.is_dir() else []
            for label, directory in (
                ("agents", home / ".agents/skills"),
                ("codex", codex / "skills"),
            )
        },
        "tools_found": [tool for tool in tools if shutil.which(tool, path=os.pathsep.join(search_paths))],
    }

    target = repo / "codex/inventory.json"
    content = json.dumps(inventory, indent=2, sort_keys=True) + "\n"
    if target.is_file() and target.read_text() == content:
        return
    target.parent.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=target.parent, delete=False) as output:
        output.write(content)
    Path(output.name).replace(target)


if __name__ == "__main__":
    main()
