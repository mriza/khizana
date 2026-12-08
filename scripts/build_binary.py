import argparse
import platform
import subprocess
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Khizana single binary via Nuitka")
    parser.add_argument("--output-name", required=True, help="Output executable filename")
    parser.add_argument(
        "--rclone-dir",
        default="vendor/rclone",
        help="Directory containing bundled rclone binary",
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=2,
        help="Jumlah job kompilasi paralel (default 2, agar CPU/RAM laptop tidak jenuh)",
    )
    parser.add_argument(
        "--mode",
        choices=["onefile", "standalone"],
        default="onefile",
        help="Mode Nuitka: onefile (CI) atau standalone (smoke lokal, lebih ringan)",
    )
    args = parser.parse_args()

    root_dir = Path(__file__).resolve().parent.parent
    entry_point = root_dir / "src" / "khizana" / "main.py"
    dist_dir = root_dir / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)

    system = platform.system().lower()
    rclone_name = "rclone.exe" if system == "windows" else "rclone"
    rclone_bin = Path(args.rclone_dir) / rclone_name

    # Catatan: paket berat (sklearn, polars, pyarrow, nltk, tantivy, duckdb, ...)
    # TIDAK dipaksa dengan --include-package. Nuitka mengikuti impor dari modul
    # khizana yang terkompilasi, sehingga hanya submodule yang benar-benar dipakai
    # yang ikut terbundel. Memaksa seluruh paket terbukti membekukan laptop lokal.
    cmd = [
        sys.executable,
        "-m",
        "nuitka",
        "--assume-yes-for-downloads",
        "--enable-plugin=pyside6",
        "--include-package=khizana",
        f"--jobs={args.jobs}",
        f"--output-dir={dist_dir}",
        f"--output-filename={args.output_name}",
    ]
    if args.mode == "onefile":
        cmd.insert(3, "--onefile")

    if rclone_bin.exists():
        cmd.append(f"--include-data-files={rclone_bin}=bin/{rclone_bin.name}")

    # Bundled CSL styles/locales untuk citeproc (fallback tetap tersedia)
    try:
        import citeproc

        styles_dir = Path(citeproc.STYLES_PATH)
        for csl_file in sorted(styles_dir.glob("*.csl")):
            cmd.append(f"--include-data-files={csl_file}=share/citeproc/styles/{csl_file.name}")
    except Exception as exc:  # noqa: BLE001 - citeproc opsional saat build
        print(f"Lewati data citeproc: {exc}", flush=True)

    if system == "windows":
        cmd.append("--windows-console-mode=disable")
    elif system == "darwin":
        cmd.append("--macos-disable-console")

    cmd.append(str(entry_point))

    print("Running Nuitka build command:\n", " ".join(cmd), flush=True)
    print(f"Mode: {args.mode}, jobs: {args.jobs}", flush=True)
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
