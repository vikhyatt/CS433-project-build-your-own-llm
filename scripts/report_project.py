"""Export the report's compile inputs as a small, checksum-indexed Overleaf ZIP."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "experiments/report"
INPUTS = (
    "main.tex", "references.bib", "IEEEtran.cls", "IEEEtran.bst", "full_results.tex",
    "confirmation_intervals.tex",
    "figures/coverage.pdf", "figures/allocation_ablation.pdf",
    "figures/capabilities.pdf", "figures/failure_modes.pdf", "figures/source_eda.pdf",
    "figures/learning_signals.pdf", "figures/confirmation_ablation.pdf",
)


def export(destination):
    files = {name: (REPORT / name).read_bytes() for name in INPUTS}
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(
        ["git", "status", "--porcelain", "--", "experiments/report"],
        cwd=ROOT, text=True).splitlines()
    manifest = {
        "format": 1, "source_commit": revision, "report_tree_changes": dirty,
        "source_directory": "experiments/report", "main_document": "main.tex",
        "compiler": "pdfLaTeX", "files": {
            name: {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
            for name, data in files.items()},
    }
    files["report_manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    files["README.txt"] = (
        "CS433 collaborative report\n\n"
        "Main document: main.tex. Compiler: pdfLaTeX.\n"
        "The supplied course IEEE class and all figure PDFs are included.\n"
        "Share this project privately with the other two authors.\n"
        "report_manifest.json records the imported source revision and hashes.\n"
        "Save the import as a labelled Overleaf history version.\n"
        "Before updating from Git, pull and preserve coauthor edits; never force-push.\n"
        "Figures and full_results.tex are generated from experimental evidence.\n"
        "Reconcile changes to numeric claims with the evidence repository.\n"
        "Workflow: experiments/report/OVERLEAF.md in the source repository.\n"
    ).encode()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(destination, "w", compression=ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            info = ZipInfo(name, date_time=(2000, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    # Reopen and check the actual output, not just the in-memory inputs.
    with ZipFile(destination) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == set(files)
        for name, data in files.items():
            assert archive.read(name) == data, name
    return {"output": str(destination), "bytes": destination.stat().st_size,
            "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
            "source_commit": revision, "compile_inputs": len(INPUTS)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=ROOT / "output/overleaf/cs433-report.zip")
    print(json.dumps(export(parser.parse_args().output), indent=2))


if __name__ == "__main__":
    main()
