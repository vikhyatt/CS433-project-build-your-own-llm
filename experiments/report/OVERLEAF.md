# Collaborative report on Overleaf

The evidence repository remains the source for experiment records, numeric
tables and generated figures. Overleaf holds the small, editable report project.
Do not import the complete training repository: it includes thousands of evidence
files and exceeds what the report needs.

## Initial setup

1. Sign in through the [EPFL Overleaf portal](https://www.overleaf.com/edu/epfl)
   and verify your EPFL email to claim the institutional premium features.
2. Recommended: link the owner's GitHub account in Overleaf settings, then choose
   **New Project > GitHub repo** and import the prepared private repository
   [`vikhyatt/cs433-llm-report`](https://github.com/vikhyatt/cs433-llm-report).
   Its `main` branch contains the report compile inputs and source manifest.
3. Alternatively, run `python3 -m scripts.report_project` in the evidence
   repository and upload `output/overleaf/cs433-report.zip` through
   **New Project > Upload Project**. This is a snapshot import, without ongoing
   synchronization. Choose one route: an uploaded project cannot subsequently
   be linked to an already-existing GitHub repository with GitHub sync.
4. Set **Main document** to `main.tex`, **Compiler** to **pdfLaTeX**, and compile.
   The ZIP contains the course class, bibliography, results table and seven vector
   figures. Confirm four main pages; references and appendices follow.
5. In **Share**, invite the other two authors with edit permission using their
   actual account emails. Keep the project private. Label the initial version
   with the source revision in `report_manifest.json`.

## Ongoing synchronization: prepared GitHub repository

The private report repository already exists. Importing it into a new Overleaf
project establishes the link. A browser connection was unavailable during agent
preparation; the live project URL has not been supplied, so service-side state
and compilation have not been verified.

Use **Integrations > GitHub > Push Overleaf changes to GitHub** after browser
edits, and pull GitHub changes before editing when new commits exist. These are
manual operations, not automatic background synchronization. Only the project
owner can set up the initial link.

Before changing report source here, fetch/pull the private report repository and
merge coauthor changes into `experiments/report/`. The initial import manifest
defines the shared base. Review numeric changes against the evidence records;
rebuild figures and `full_results.tex` from their source script. Publish the merged
compile inputs back to the report repository and pull them into Overleaf. Commit
the merged source in the evidence repository too. Do not force-push or replace
coauthor work with an older snapshot. Label important Overleaf versions.

## Alternative ongoing synchronization: Overleaf Git bridge

The project owner needs Git integration enabled. In the project choose
**Integrations > Git** and copy its clone command. Clone into a separate working
directory; never add Overleaf as a remote for the entire training repository.

```sh
git clone https://git.overleaf.com/PROJECT_ID /tmp/cs433-overleaf
git -C /tmp/cs433-overleaf pull --ff-only
```

Authenticate using an Overleaf Git authentication token through the local
credential manager. If prompted, username is `git` and password is the token.
Never place the token in a URL, committed file, log or chat message. Use the
actual branch reported by the clone; new Overleaf clones currently use `main`.

Before any update, fetch/pull the Overleaf project and inspect coauthor changes.
Compare with the checksum-indexed snapshot that was previously imported.
Merge prose and bibliography edits into `experiments/report/` on the submission
branch before regenerating figures or exporting another ZIP. Review each numeric
change against records. Added figures or auxiliary TeX files need to be retained
explicitly and added to the exporter's input list.

For a local update, export the report, copy the compile inputs into the already
pulled Overleaf clone, inspect `git diff`, commit, then push. Do not overwrite a
file changed by a colleague without merging it. Do not use `--force`. Keep
`report_manifest.json` with the snapshot so later imports can distinguish shared
base content from edits on each side. Commit the merged source back to the main
evidence repository too. Label major Overleaf versions before the final review.

When colleagues are editing, coordinate one person to perform synchronization;
browser edits are collaborative, but Git updates still require deliberate merges.
This agent cannot verify the connection without a project URL and authenticated
access. A linked GitHub project can already exist in the owner’s account; preparing
a ZIP alone does not establish that link.

Without integration access, source ZIP download/upload remains possible but is
a manual exchange. Keep one active Overleaf project and merge its downloaded
source before replacing files.

## Final checks after collaborative editing

- Build locally and on Overleaf; inspect all pages after compiler differences.
- Preserve the four-page main-text limit and outside-limit ethics/AI sections.
- Recheck citations, author names, official emails in the portal, all numeric
  claims, figure labels, package identity and final selected checkpoint.
- Archive the final source ZIP, compiled PDF, evidence commit and tagged revision.

Official documentation checked 15 December 2026:
[Git integration](https://docs.overleaf.com/integrations-and-add-ons/git-integration-and-github-synchronization/git-integration),
[Git authentication](https://docs.overleaf.com/integrations-and-add-ons/git-integration-and-github-synchronization/git-integration/git-integration-authentication-tokens),
[GitHub synchronization](https://docs.overleaf.com/integrations-and-add-ons/git-integration-and-github-synchronization/github-synchronization).
