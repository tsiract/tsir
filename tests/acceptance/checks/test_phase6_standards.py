#!/usr/bin/env python3
"""Deterministic Phase 6 standards and audit checks.

These checks validate documentation, ADRs, skill coverage, index consistency,
and task/checkpoint presence. They do not prove live agent behavior and they do
not claim hardware, game, desktop, or network runtime validation.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
SKILLS = ROOT / "skills" / "tsir"

REQUIRED_SKILLS = {
    "rust-systems": ["rust", "tokio", "cargo"],
    "go-networking": ["go", "rust", "context"],
    "rust-networking": ["rust", "go", "tokio"],
    "tauri-desktop": ["tauri 2", "svelte 5", "capabilities", "ipc"],
    "game-engine-selection": ["godot", "must ask", "benchmark", "bevy", "unity", "unreal", "defold"],
    "godot-game-development": ["godot", "export templates", "gDScript".lower(), "runtime ram"],
    "bevy-game-development": ["bevy", "ecs", "rust", "cargo"],
    "unity-game-development": ["unity", "c#", "test framework", "editor"],
    "unreal-game-development": ["unreal", "c++", "blueprint", "packag"],
    "defold-game-development": ["defold", "lua", "2d"],
    "embedded-c-development": ["c", "volatile", "watchdog", "hardware", "flash"],
    "embedded-platform-selection": ["board", "mcu", "sdk", "toolchain", "esp32", "stm32", "rp2040"],
}

SKILL_SECTIONS = [
    "## When to use",
    "## Common mistakes",
    "## Official references",
]

REQUIRED_DOCS = [
    "docs/architecture.md",
    "docs/technology-selection.md",
    "docs/platform-compatibility.md",
    "docs/game-engine-comparison.md",
    "docs/embedded-development.md",
    "docs/development-standards.md",
    "docs/project-creation.md",
    "docs/agent-skills.md",
    "docs/adr/README.md",
    "docs/adr/0001-rust-first-systems.md",
    "docs/adr/0002-go-vs-rust-networking.md",
    "docs/adr/0003-tauri-2-desktop.md",
    "docs/adr/0004-godot-default-game-engine.md",
    "docs/adr/0005-c-first-embedded.md",
]

failures = []
checks = 0


def check(condition: bool, name: str, detail: str = "") -> None:
    global checks
    checks += 1
    if condition:
        print(f"PASS  {name}")
    else:
        print(f"FAIL  {name}: {detail}")
        failures.append(name)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def main() -> int:
    for rel in REQUIRED_DOCS:
        path = ROOT / rel
        check(path.is_file(), f"document exists: {rel}")

    architecture = read(ROOT / "docs/architecture.md")
    for phrase in [
        "Systems development: Rust first",
        "Networking development: Go or Rust",
        "Desktop applications: Tauri 2 default",
        "Multi-platform game development: Godot default",
        "Microcontrollers and embedded systems: C first",
        "Project technology declaration",
        "Makefile",
    ]:
        check(phrase.lower() in architecture.lower(), f"architecture covers: {phrase}")

    selection = read(ROOT / "docs/technology-selection.md")
    for phrase in ["Default: Rust", "Default: Go", "Tauri 2", "Godot", "Default: C", "Ask the user"]:
        check(phrase.lower() in selection.lower(), f"selection guide covers: {phrase}")

    comparison = read(ROOT / "docs/game-engine-comparison.md")
    for phrase in ["Runtime RAM consumption", "Editor RAM consumption", "not a benchmark report", "Godot", "Bevy", "Unity", "Unreal Engine", "Defold", "must still ask the user"]:
        check(phrase.lower() in comparison.lower(), f"game comparison covers: {phrase}")

    embedded = read(ROOT / "docs/embedded-development.md")
    for phrase in ["C is the default language", "ESP32", "STM32", "RP2040", "AVR", "Cortex-M", "RISC-V", "real hardware", "Makefile targets"]:
        check(phrase.lower() in embedded.lower(), f"embedded guide covers: {phrase}")

    skill_doc = read(ROOT / "docs/agent-skills.md")
    for name in REQUIRED_SKILLS:
        check(name in skill_doc, f"agent-skills documents: {name}")

    main = read(SKILLS / "SKILL.md")
    indexed = set(re.findall(r"^\|\s*`([a-z0-9-]+)`\s*\|", main, re.M))
    for phrase in ["desktop", "systems", "networking", "game", "embedded"]:
        check(phrase in main.lower(), f"orchestrator scope covers: {phrase}")
    check("TSIR does not cover desktop applications" not in main, "orchestrator no longer excludes desktop")
    for phrase in [
        "Rust is the default and preferred language for systems",
        "Go is the preferred default",
        "Rust is a fully supported alternative",
        "Tauri 2 is the official default desktop framework",
        "Godot is the official default recommendation for new games",
        "must research currently relevant engines and ask the user",
        "C is the default and preferred language for microcontroller",
        "Do not ask again once the user has selected an engine",
    ]:
        check(phrase.lower() in main.lower(), f"orchestrator states Phase 6 rule: {phrase}")

    readme = read(ROOT / "README.md")
    for phrase in ["Systems development", "Networking", "Desktop applications", "Game development", "Microcontrollers and embedded", "Godot", "Tauri 2", "C first"]:
        check(phrase.lower() in readme.lower(), f"README covers: {phrase}")
    check("Does not cover desktop applications" not in readme, "README no longer excludes desktop")

    for name, terms in REQUIRED_SKILLS.items():
        check(name in indexed, f"skill is indexed: {name}")
        path = SKILLS / name / "SKILL.md"
        check(path.is_file(), f"skill exists: {name}")
        if not path.is_file():
            continue
        text = read(path)
        check(len(text.strip()) >= 800, f"skill is substantive: {name}", f"{len(text)} chars")
        for section in SKILL_SECTIONS:
            check(section in text, f"skill has {section}: {name}")
        for heading in ["project structure", "resource", "testing", "platform", "build", "deployment"]:
            check(heading in text.lower(), f"skill covers {heading}: {name}")
        for term in terms:
            check(term.lower() in text.lower(), f"skill covers {term}: {name}")

    for adr in REQUIRED_DOCS[9:]:
        text = read(ROOT / adr)
        for term in ["## Context", "## Decision", "alternative", "trade-off", "resource", "platform", "maintenance", "https://"]:
            check(term.lower() in text.lower(), f"{Path(adr).name} covers {term}")

    tasks = read(ROOT / "TASKS.md")
    for phrase in ["Phase 6", "Existing implementation audit", "blueprints/README.md", "test-blueprints", "migration-kits", "eval"]:
        check(phrase.lower() in tasks.lower(), f"TASKS records: {phrase}")

    checkpoint = read(ROOT / ".checkpoint.md")
    for phrase in ["Phase 6", "Completed", "Active", "Decisions", "Known", "Next"]:
        check(phrase.lower() in checkpoint.lower(), f"checkpoint records: {phrase}")

    print(f"\n{checks - len(failures)}/{checks} Phase 6 standards checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
