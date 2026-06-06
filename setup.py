"""
setup.py — Configurazione py2app per il bundle .app standalone (mai alias).
"""

from setuptools import setup

APP = ["app.py"]
OPTIONS = {
    "argv_emulation": False,
    "iconfile": "assets/icon.icns",
    "includes": ["objc", "Cocoa", "Foundation", "giustifica"],
    "plist": {
        "CFBundleName": "Lettera72",
        "CFBundleDisplayName": "Lettera72",
        "CFBundleIdentifier": "io.github.braucci.lettera72",
        "CFBundleShortVersionString": "1.1.0",
        "CFBundleVersion": "1.1.0",
        "LSMinimumSystemVersion": "11.0",
        "NSHighResolutionCapable": True,
        "NSRequiresAquaSystemAppearance": False,  # Dark Mode nativo
        "NSHumanReadableCopyright": "Copyright \u00a9 2026 B. Raucci. Licenza MIT.",
    },
}

setup(
    app=APP,
    name="Lettera72",
    options={"py2app": OPTIONS},
    setup_requires=["py2app"],
)
