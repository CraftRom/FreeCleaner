"""Start Qt without creating a window before the main interface is ready."""

from __future__ import annotations

import ctypes
import os
import sys

from .runtime_logging import log_startup


def main() -> int:
    os.environ.setdefault("QT_SCALE_FACTOR_ROUNDING_POLICY", "PassThrough")
    if os.name == "nt":
        # Set taskbar identity before Qt creates any platform windows.
        try:
            set_app_id = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID
            set_app_id.argtypes = (ctypes.c_wchar_p,)
            set_app_id("FreeCleaner.Qt")
        except (OSError, AttributeError) as exc:
            log_startup(f"Could not set Windows taskbar identity: {exc}", level="WARNING")

    from PySide6.QtWidgets import QApplication
    from .qt_app import launch_existing_app

    log_startup("Creating QApplication")
    app = QApplication(sys.argv)
    return launch_existing_app(app)


if __name__ == "__main__":
    raise SystemExit(main())
