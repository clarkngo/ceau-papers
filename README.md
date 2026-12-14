# CEAU papers

Build files and working materials for the sociomaterial CEAU papers by Jim O'Farrell and Clark Ngo.

- **Paper 1:** conceptual paper (ACBSP Baltimore abstract, 19 Jan 2027; Transnational Journal of Business manuscript, 31 Jan 2027).
- **Paper 2:** the empirical study that tests the propositions.

## What lives where

| Where | What |
|---|---|
| OneDrive `Sociomaterial CEAU Paper/` | **Master** for the charter, manuscript, response plans, changelogs, Decision Log, Search Log and anything Jim edits in Word. Never delete there; move old files to `99 Archive`. |
| This repo | Scripts that generate documents, the defense-guide source, figures, and Paper 2 design files (later: instruments and analysis code). |

Generated Word files are written to OneDrive, never committed here (see `.gitignore`).

## Folders

- `index.html`, `defense-guide.html`, `downloads/`: the GitHub Pages site
- `defense-guide/`: source for `ceau-paper-defense-guide.html` (published in stc-transformation, PR 244)
- `theories/`: learning theories briefing generator (Bruner, Fink and others)
- `paper2/`: Paper 2 study plans and, later, instruments and analysis
- `figures/`: CEAU framework figure

## Rules

- Public, with a GitHub Pages site (`index.html`). Draft charter and manuscript text, and review notes, are **not** published here; they stay in OneDrive and local copies. The finished product may move to the `cityuseattle` org.
- No participant data until IRB determination and partner agreements are in place; even then, raw or identifiable data stays out of git.
- Some scripts still read inputs from `stc-transformation/jim-paper-assets/` (local, git-excluded). Point them at this repo when you next edit them.
