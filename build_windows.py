import os
import shutil
import subprocess
import sys
import tempfile

from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


ROOT = Path(__file__).resolve().parent


def copy_ocr(source, dest):
    # create ocr folder
    dest.mkdir(parents=True)

    # copy tesseract
    shutil.copy2(source / "tesseract.exe", dest)

    # copy required dll files
    for file in source.glob("*.dll"):
        shutil.copy2(file, dest)

    # copy english language data
    (dest / "tessdata").mkdir()

    shutil.copy2(
        source / "tessdata/eng.traineddata",
        dest / "tessdata"
    )

    # copy licence files
    for file in source.iterdir():
        if file.is_file() and file.name.lower().startswith(
            ("license", "copying", "notice", "copyright")
        ):
            shutil.copy2(file, dest)


def pack(app):
    # get all build files
    files = [
        p for p in app.rglob("*")
        if p.is_file()
    ]

    # prevent .env from being included
    for p in files:
        if p.name.lower().startswith(".env") and p.name != ".env.example":
            raise RuntimeError(
                "Found an unexpected env file. Stopping."
            )

    archive = app.parent / "K-A-I-windows.zip"

    # create distribution zip
    with ZipFile(archive, "x", ZIP_DEFLATED) as bundle:
        for p in files:
            bundle.write(p, p.relative_to(app.parent))

    return archive


def main():
    # check operating system
    if sys.platform != "win32":
        sys.exit("Run this on Windows using the project venv.")

    os.chdir(ROOT)

    print("Starting K-A-I build...")

    # check required files
    required_files = [
        "src/overlay.py",
        "src/ai_client.py",
        "kai_launcher.py",
        "assets/K-A-I.ico",
        "KAI-SETUP.txt"
    ]

    for file in required_files:
        if not Path(file).is_file():
            sys.exit(f"Missing {file}")

        if Path(file).stat().st_size == 0:
            sys.exit(f"{file} is empty")

    # find tesseract installation
    engine = shutil.which("tesseract.exe") or (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

    source = Path(engine).resolve().parent

    if not all(
        (source / name).is_file()
        for name in (
            "tesseract.exe",
            "tessdata/eng.traineddata"
        )
    ):
        sys.exit(f"Check Tesseract installation in {source}")

    # create new build folder
    output = ROOT / "dist" / datetime.now().strftime(
        "%Y%m%d-%H%M%S"
    )

    output.mkdir(parents=True, exist_ok=False)

    app = output / "K-A-I"

    print("Building executable...")

    # build exe using pyinstaller
    with tempfile.TemporaryDirectory(prefix="kai-build-") as temp:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "PyInstaller",
                "--onedir",
                "--windowed",
                "--name",
                "K-A-I",
                "--noupx",
                "--icon",
                str(ROOT / "assets" / "K-A-I.ico"),
                "--add-data",
                str(ROOT / "assets" / "K-A-I.ico") + ":assets",
                "--distpath",
                str(output),
                "--workpath",
                temp,
                "--specpath",
                temp,
                "--paths",
                str(ROOT),
                "kai_launcher.py"
            ],
            check=True
        )

    print("Copying OCR files...")

    # bundle tesseract
    copy_ocr(source, app / "_internal/ocr")

    # create empty api key template
    (app / ".env.example").write_text(
        "OPENAI_API_KEY=\n",
        encoding="utf-8"
    )

    # copy setup instructions
    shutil.copy2(ROOT / "KAI-SETUP.txt", app)

    if (ROOT / "LICENSE").is_file():
        shutil.copy2(ROOT / "LICENSE", app)

    print("Testing executable...")

    # test without personal api key
    env = os.environ.copy()
    env.pop("OPENAI_API_KEY", None)

    # get windows directory
    system_root = env.get("SYSTEMROOT", r"C:\Windows")

    # limit path for smoke test
    env["PATH"] = os.pathsep.join([
    system_root,
    str(Path(system_root) / "System32")
])

    result = subprocess.run(
        [str(app / "K-A-I.exe"), "--smoke-test"],
        cwd=app,
        env=env,
        timeout=90
    )

    if result.returncode:
        sys.exit(
            f"Smoke test failed ({result.returncode}). "
            "Check icon (2), English data (3), or runtime (4)."
        )

    print("Smoke test passed.")

    # create final zip
    archive = pack(app)

    print("\nBuild successful!")
    print("ZIP:", archive)
    print("App:", app / "K-A-I.exe")


if __name__ == "__main__":
    main()