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
    args = parser.parse_args()

    root_dir = Path(__file__).resolve().parent.parent
    entry_point = root_dir / "src" / "khizana" / "main.py"
    dist_dir = root_dir / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)

    system = platform.system().lower()
    rclone_name = "rclone.exe" if system == "windows" else "rclone"
    rclone_bin = Path(args.rclone_dir) / rclone_name

    cmd = [
        sys.executable,
        "-m",
        "nuitka",
        "--onefile",
        "--assume-yes-for-downloads",
        "--enable-plugin=pyside6",
        "--include-package=khizana",
        "--include-package=tantivy",
        "--include-package=duckdb",
        "--include-package=pyarrow",
        "--include-package=polars",
        "--include-package=pymupdf",
        "--include-package=fitz",
        "--include-package=citeproc",
        "--include-package=nltk",
        "--include-package=sklearn",
        "--include-package=fastapi",
        "--include-package=uvicorn",
        "--include-package=rclone_python",
        "--include-package=zstandard",
        "--include-package=keyring",
        f"--output-dir={dist_dir}",
        f"--output-filename={args.output_name}",
    ]

    if rclone_bin.exists():
        cmd.append(f"--include-data-files={rclone_bin}=bin/{rclone_bin.name}")

    # Bundled CSL styles/locales untuk citeproc (fallback tetap tersedia)
    try:
        import citeproc

        styles_dir = Path(citeproc.STYLES_PATH)
        for csl_file in sorted(styles_dir.glob("*.csl")):
            cmd.append(f"--include-data-files={csl_file}=share/citeproc/styles/{csl_file.name}")
    except Exception:
        pass

    if system == "windows":
        cmd.append("--windows-console-mode=disable")
    elif system == "darwin":
        cmd.append("--macos-disable-console")

    cmd.append(str(entry_point))

    print("Running Nuitka build command:\n", " ".join(cmd))
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
