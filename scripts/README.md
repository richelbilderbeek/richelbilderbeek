# How the super-website works

[![Create Zensical website](https://github.com/richelbilderbeek/richelbilderbeek/actions/workflows/create_zensical_website.yaml/badge.svg)](https://github.com/richelbilderbeek/richelbilderbeek/actions/workflows/create_zensical_website.yaml)

A super-website that combines these Zensical websites into one,
with one navigation and one search:

Website                 | Repository
------------------------|------------------------------------------------------------------------------------------------
[Games](https://richelbilderbeek.github.io/games/)                                   | [games](https://github.com/richelbilderbeek/games)
[Teaching](https://richelbilderbeek.github.io/teaching/)                             | [teaching](https://github.com/richelbilderbeek/teaching)
[Research](https://richelbilderbeek.github.io/research/)                             | [research](https://github.com/richelbilderbeek/research)
[Tools](https://richelbilderbeek.github.io/tools/)                                   | [tools](https://github.com/richelbilderbeek/tools)
[Libraries and packages](https://richelbilderbeek.github.io/libraries_and_packages/) | [libraries_and_packages](https://github.com/richelbilderbeek/libraries_and_packages)
[Machines](https://richelbilderbeek.github.io/machines/)                               | [machines](https://github.com/richelbilderbeek/machines)
[Music](https://richelbilderbeek.github.io/music/)                                     | [music](https://github.com/richelbilderbeek/music)
[RichelCult](https://richelbilderbeek.github.io/richelcult/)                           | [richelcult](https://github.com/richelbilderbeek/richelcult)
[Levend Cluedo](https://richelbilderbeek.github.io/levend_cluedo/)                     | [levend_cluedo](https://github.com/richelbilderbeek/levend_cluedo)
[Talks and other writing](https://richelbilderbeek.github.io/talks_and_papers/)               | [talks_and_papers](https://github.com/richelbilderbeek/talks_and_papers)

The combined website is at <https://richelbilderbeek.github.io/richelbilderbeek/>.

## How it works

This repository holds no content of those websites. Instead,
[scripts/stitch.py](stitch.py):

1. clones each repository,
2. copies its `docs` folder to `build/docs/[name]`,
3. makes the title of its start page link to the original website,
4. takes the `nav` from its `zensical.toml` (or `mkdocs.yml`), prefixes it with `[name]/`
   and adds it as one section (a tab) to the combined nav,
5. takes the stylesheets (`extra_css`) from its `zensical.toml`,
   so the section looks like the original website.
   Such a stylesheet must only style pages with `<body data-section="[name]">`,
   which [section_class.js](../docs/javascripts/section_class.js) sets,
6. writes `build/zensical.toml`, based on [zensical.toml](../zensical.toml).

The landing page is [docs/index.md](../docs/index.md).

[A GitHub Actions workflow](../.github/workflows/create_zensical_website.yaml)
does this, builds the website and publishes it on GitHub Pages.
It runs on every push, daily around midnight and on demand.

## Build locally

```bash
pip install zensical
python3 scripts/stitch.py
cd build
zensical serve
```

## Add a website

Add a line to `SITES` in [scripts/stitch.py](stitch.py)
and a link in [docs/index.md](../docs/index.md).

## Setup

In the repository settings, under 'Pages', set 'Source' to 'GitHub Actions'.
