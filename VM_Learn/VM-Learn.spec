# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_all

cv_datas, cv_binaries, cv_hiddenimports = collect_all("cv2")

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=cv_binaries,
    datas=cv_datas + [("assets", "assets"), ("examples", "examples")],
    hiddenimports=cv_hiddenimports + [
        "PyQt5.QtCore",
        "PyQt5.QtGui",
        "PyQt5.QtWidgets",
        "numpy",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="VM-Learn",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    name="VM-Learn",
)
