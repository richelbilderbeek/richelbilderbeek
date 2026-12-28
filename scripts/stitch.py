#!/usr/bin/env python3
"""Stitch several Zensical websites into one super-website.

For each source repository listed in SITES this script:

1. shallow-clones the repository into build/sources/<name>,
2. copies its docs/ folder to build/docs/<name>/,
3. makes the title of its start page (docs/README.md)
   link to the original website,
4. reads the 'nav' from its zensical.toml (or mkdocs.yml)
   and prefixes every page with '<name>/',
   so it becomes one section of the combined nav,
5. reads the stylesheets ('extra_css') from its zensical.toml,
   so the section looks the same as the original website.
   Such a stylesheet must only style pages with <body data-section="<name>">,
   which docs/javascripts/section_class.js sets on the combined website.

It then writes build/zensical.toml, based on zensical.toml in this
repository, with the combined nav and stylesheets filled in.
The landing page (docs/index.md in this repository) is copied as well.

Build the result with:

    cd build && zensical build --clean

Usage:

    python3 scripts/stitch.py
"""

import re
import shutil
import subprocess
import tomllib
from pathlib import Path

import yaml

# (folder name in the super-website, GitHub repository, branch)
SITES = [
    ("games", "richelbilderbeek/games", "main"),
    ("teaching", "richelbilderbeek/teaching", "main"),
    ("research", "richelbilderbeek/research", "main"),
    ("tools", "richelbilderbeek/tools", "master"),
    ("libraries_and_packages", "richelbilderbeek/libraries_and_packages", "main"),
    ("machines", "richelbilderbeek/machines", "main"),
    ("music", "richelbilderbeek/music", "main"),
    ("richelcult", "richelbilderbeek/richelcult", "main"),
    ("levend_cluedo", "richelbilderbeek/levend_cluedo", "main"),
    ("talks_and_papers", "richelbilderbeek/talks_and_papers", "main"),
]

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
SOURCES = BUILD / "sources"
DOCS = BUILD / "docs"


def clone(repo: str, branch: str, target: Path) -> None:
    """Shallow-clone a GitHub repository."""
    subprocess.run(
        [
            "git", "clone", "--quiet", "--depth", "1",
            "--branch", branch,
            f"https://github.com/{repo}", str(target),
        ],
        check=True,
    )


def prefix_nav(nav, prefix: str):
    """Prefix all page paths in a (part of a) Zensical nav."""
    if isinstance(nav, str):
        if nav.startswith(("http://", "https://")):
            return nav
        return f"{prefix}/{nav}"
    if isinstance(nav, list):
        return [prefix_nav(item, prefix) for item in nav]
    if isinstance(nav, dict):
        return {key: prefix_nav(value, prefix) for key, value in nav.items()}
    raise TypeError(f"Unexpected nav element: {nav!r}")


def to_toml(value) -> str:
    """Serialize a nav (strings, lists, single-key dicts) to inline TOML."""
    if isinstance(value, str):
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    if isinstance(value, list):
        return "[\n" + ",\n".join("  " + to_toml(v) for v in value) + "\n]"
    if isinstance(value, dict):
        items = ", ".join(f"{to_toml(k)} = {to_toml(v)}" for k, v in value.items())
        return "{ " + items + " }"
    raise TypeError(f"Cannot serialize {value!r}")


class _IgnoreTagsLoader(yaml.SafeLoader):
    """YAML loader that ignores tags such as '!!python/name:...'."""


_IgnoreTagsLoader.add_multi_constructor("", lambda loader, suffix, node: None)


def read_config(source: Path) -> dict:
    """Read the configuration of a website.

    Returns a dict with (at most) the keys 'site_name' and 'nav',
    from zensical.toml or, if absent, from mkdocs.yml.
    """
    zensical_toml = source / "zensical.toml"
    if zensical_toml.exists():
        with open(zensical_toml, "rb") as f:
            return tomllib.load(f).get("project", {})
    mkdocs_yml = source / "mkdocs.yml"
    if mkdocs_yml.exists():
        with open(mkdocs_yml, encoding="utf-8") as f:
            return yaml.load(f, Loader=_IgnoreTagsLoader) or {}
    return {}


def site_url(config: dict, repo: str) -> str:
    """URL of the original website, as in its config or else the GitHub Pages default."""
    owner, name = repo.split("/")
    return config.get("site_url") or f"https://{owner}.github.io/{name}/"


def link_title(start_page: Path, url: str) -> None:
    """Make the first '# Title' of a start page link to the original website."""
    text = start_page.read_text(encoding="utf-8")
    text = re.sub(
        r"^# (?!\[)(.+?)\s*$", lambda m: f"# [{m.group(1)}]({url})",
        text, count=1, flags=re.MULTILINE,
    )
    start_page.write_text(text, encoding="utf-8")


def section_title(config: dict, name: str) -> str:
    """Title of a section, taken from the site name of that website."""
    title = config.get("site_name", name)
    title = title.replace("Richèl Bilderbeek's ", "")
    # Uppercase the first letter only, to keep e.g. 'RichelCult'
    return title[:1].upper() + title[1:]


def main() -> None:
    if BUILD.exists():
        shutil.rmtree(BUILD)
    SOURCES.mkdir(parents=True)
    DOCS.mkdir(parents=True)

    # The landing page and its assets
    shutil.copytree(ROOT / "docs", DOCS, dirs_exist_ok=True)

    nav = [{"Start": "index.md"}]
    extra_css = []
    for name, repo, branch in SITES:
        print(f"Adding {repo} ({branch}) as '{name}/'")
        source = SOURCES / name
        clone(repo, branch, source)
        shutil.copytree(source / "docs", DOCS / name)
        config = read_config(source)
        start_page = DOCS / name / "README.md"
        if start_page.exists():
            link_title(start_page, site_url(config, repo))
        site_nav = config.get("nav", ["README.md"])
        nav.append({section_title(config, name): prefix_nav(site_nav, name)})
        extra_css += [f"{name}/{css}" for css in config.get("extra_css", [])]
    nav.append({"About": "about.md"})

    template = (ROOT / "zensical.toml").read_text(encoding="utf-8")
    marker = "nav = []  # filled in by scripts/stitch.py"
    if marker not in template:
        raise RuntimeError(f"Line '{marker}' not found in zensical.toml")
    config_text = template.replace(marker, "nav = " + to_toml(nav))
    css_marker = "  # Stylesheets of the websites: filled in by scripts/stitch.py\n"
    if css_marker not in config_text:
        raise RuntimeError(f"Line '{css_marker.strip()}' not found in zensical.toml")
    css_lines = "".join(f"  {to_toml(css)},\n" for css in extra_css)
    config_text = config_text.replace(css_marker, css_lines)
    (BUILD / "zensical.toml").write_text(config_text, encoding="utf-8")
    print(f"Done. Now run: cd {BUILD.relative_to(ROOT)} && zensical build --clean")


if __name__ == "__main__":
    main()
