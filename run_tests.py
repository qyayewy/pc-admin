"""Run the project's unittest suite with the local virtualenv packages."""

import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
VENV_SITE_PACKAGES = PROJECT_ROOT / "venv" / "Lib" / "site-packages"

# The repository is also runnable with a fallback Python installation when the
# Python executable that created venv is no longer installed.
sys.path.insert(0, str(PROJECT_ROOT))
if VENV_SITE_PACKAGES.exists():
    sys.path.insert(0, str(VENV_SITE_PACKAGES))


def main():
    suite = unittest.defaultTestLoader.discover(
        str(PROJECT_ROOT / "tests")
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
