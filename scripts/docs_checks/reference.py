import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

COMMAND = re.compile(r"""(?:setName\(\s*|name:\s*|\$defaultName\s*=\s*)['"](mage-obsidian:[a-z0-9:-]+)['"]""")
ENV = re.compile(r"process\.env\.([A-Z][A-Z0-9_]+)")
IGNORED_ENV = {"NODE_ENV", "PATH", "HOME", "CI"}
TWIG_HELPER = re.compile(r"""new\s+Twig(?:Function|Filter)\(\s*['"]([A-Za-z0-9_]+)['"]""")
CODE_SPAN = re.compile(r"`([^`\n]+)`")


def commands(packages_dirs):
    found = set()
    for package in packages_dirs:
        for php in Path(package).rglob("Console/Command/*.php"):
            found.update(COMMAND.findall(php.read_text(encoding="utf-8", errors="ignore")))
    return sorted(found)


def _group_fields(group, prefix):
    for field in group.findall("field"):
        yield field.findtext("config_path") or f'{prefix}/{group.get("id")}/{field.get("id")}'
    for child in group.findall("group"):
        yield from _group_fields(child, f'{prefix}/{group.get("id")}')


def config_paths(packages_dirs):
    found = set()
    for package in packages_dirs:
        for xml in Path(package).rglob("etc/adminhtml/system.xml"):
            root = ET.parse(xml).getroot()
            for section in root.iter("section"):
                for group in section.findall("group"):
                    found.update(_group_fields(group, section.get("id")))
    return sorted(found)


def env_vars(engine_src, env_sample):
    found = set()
    for source in Path(engine_src).rglob("*.ts"):
        found.update(ENV.findall(source.read_text(encoding="utf-8", errors="ignore")))
    for line in Path(env_sample).read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            found.add(line.split("=", 1)[0].strip())
    return sorted(found - IGNORED_ENV)


def twig_helpers(packages_dirs):
    found = set()
    for package in packages_dirs:
        for php in Path(package).rglob("Template/Extension/*.php"):
            if "Test" in php.parts:
                continue
            found.update(TWIG_HELPER.findall(php.read_text(encoding="utf-8", errors="ignore")))
    return sorted(found)


def undocumented_twig(names, page):
    spans = CODE_SPAN.findall(Path(page).read_text(encoding="utf-8"))
    return [
        name for name in names
        if not any(re.search(rf"(?<![A-Za-z0-9_]){re.escape(name)}(?![A-Za-z0-9_])", span) for span in spans)
    ]


def release_mismatches(framework, releases_file):
    declared = yaml.safe_load(Path(releases_file).read_text(encoding="utf-8"))["releases"]["framework"]
    manifest = Path(framework, "packages/js-package-utils/package.json")
    actual = json.loads(manifest.read_text(encoding="utf-8"))["version"]
    if str(declared) == actual:
        return []
    return [f"releases.yml: framework is {declared} but packages/js-package-utils is {actual}"]


def undocumented(items, page):
    text = Path(page).read_text(encoding="utf-8")
    return [item for item in items if f"`{item}`" not in text]


def run(args):
    framework, storefront, docs = (Path(a) for a in args)
    packages = [*Path(framework, "packages").iterdir(), *Path(storefront, "packages").iterdir()]
    reference = Path(docs, "reference")
    engine = Path(framework, "packages/js-package-utils/src")
    sample = Path(framework, "packages/component-modern-frontend/vite/.env.sample")
    findings = [f"cli.md: {c}" for c in undocumented(commands(packages), reference / "cli.md")]
    findings += [f"config-paths.md: {p}" for p in undocumented(config_paths(packages), reference / "config-paths.md")]
    findings += [f"env.md: {v}" for v in undocumented(env_vars(engine, sample), reference / "env.md")]
    releases_file = Path(docs, "data/releases.yml")
    if releases_file.exists():
        findings += release_mismatches(framework, releases_file)
    twig = twig_helpers(packages)
    for page in ("twig.md", "twig.es.md"):
        findings += [f"{page}: {name}" for name in undocumented_twig(twig, reference / page)]
    return findings
