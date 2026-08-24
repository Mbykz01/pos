# -*- mode: python ; coding: utf-8 -*-
#
# Builds StorePOS into a single desktop executable.
#
# IMPORTANT: PyInstaller packages for the operating system it runs ON.
# Run this on Ubuntu to get a Linux program, and on Windows to get a .exe —
# you can't build a Windows .exe from Linux (or vice versa).
#
#   pyinstaller storepos.spec
#
# The result lands in dist/StorePOS (Linux) or dist/StorePOS.exe (Windows).

from PyInstaller.utils.hooks import collect_submodules

hidden_imports = (
    collect_submodules('django.contrib.admin')
    + collect_submodules('django.contrib.auth')
    + collect_submodules('django.contrib.humanize')
    + collect_submodules('django.contrib.staticfiles')
    + collect_submodules('django.contrib.sessions')
    + collect_submodules('django.contrib.messages')
    + collect_submodules('accounts')
    + collect_submodules('inventory')
    + collect_submodules('sales')
    + collect_submodules('dashboard')
    + collect_submodules('storepos')
)

a = Analysis(
    ['run_desktop.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('templates', 'templates'),
        ('static', 'static'),
    ],
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='StorePOS',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,   # set True temporarily if you need to see error output while testing
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
