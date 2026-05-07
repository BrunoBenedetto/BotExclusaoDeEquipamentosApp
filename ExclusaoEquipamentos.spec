# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('easyLogoPng.png', '.')]
binaries = []
hiddenimports = ['selenium.webdriver.chrome.webdriver', 'selenium.webdriver.chromium.webdriver', 'selenium.webdriver.remote.webdriver', 'selenium.webdriver.common.service', 'selenium.webdriver.common.driver_finder', 'selenium.webdriver.chrome.service', 'selenium.webdriver.support.expected_conditions', 'selenium.webdriver.support.wait', 'pandas', 'openpyxl', 'PIL', 'PIL.Image', 'PIL.ImageTk']
tmp_ret = collect_all('selenium')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['BotEasyInventory.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='ExclusaoEquipamentos',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icone_logo-easy.ico'],
)
