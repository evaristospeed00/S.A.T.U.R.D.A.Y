import subprocess
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
REQUIREMENTS_PATH = BASE_DIR / "requirements.txt"
OPTIONAL_PACKAGES = {"pyaudio"}


def _read_requirements() -> list[str]:
    packages: list[str] = []
    for raw_line in REQUIREMENTS_PATH.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        packages.append(line)
    return packages


def _install_package(package: str) -> tuple[bool, str]:
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", package],
            check=True,
        )
        return True, ""
    except subprocess.CalledProcessError as exc:
        return False, str(exc)


def _install_playwright() -> tuple[bool, str]:
    try:
        subprocess.run(
            [sys.executable, "-m", "playwright", "install"],
            check=True,
            timeout=180,
        )
        return True, ""
    except subprocess.TimeoutExpired:
        return False, "timed out while downloading Playwright browsers"
    except subprocess.CalledProcessError as exc:
        return False, str(exc)


def main() -> int:
    print("Installing Python requirements...")

    failures: list[str] = []
    optional_failures: list[str] = []

    for package in _read_requirements():
        print(f" - {package}")
        ok, error = _install_package(package)
        if ok:
            continue
        if package.lower() in OPTIONAL_PACKAGES:
            optional_failures.append(package)
            print(f"   Optional package skipped: {package}")
            continue
        failures.append(f"{package}: {error}")

    print("Installing Playwright browsers...")
    playwright_ok, playwright_error = _install_playwright()
    if not playwright_ok:
        optional_failures.append(f"playwright browsers ({playwright_error})")

    if failures:
        print("\nSetup finished with blocking errors:")
        for failure in failures:
            print(f" - {failure}")
        return 1

    print("\nSetup complete.")
    if optional_failures:
        print("Optional packages not installed:")
        for package in optional_failures:
            print(f" - {package}")
    print("Run 'python main.py' to start Saturday.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
