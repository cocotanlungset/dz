# dx3ngine distribution

Public distribution repo for the dx3ngine custom patch launcher.
This repo contains no source code and no game files.

## Layout

```text
manifest.json        single control file: maintenance, update on/off,
                     delete_patch, managed files (path/size/sha256), delete list
manifest.json.sig    Ed25519 signature of manifest.json
index.html           landing page (GitHub Pages)
tools/publish.py     author tool: edit + sign the manifest
```

Binaries (`dxlauncher.exe`, `patch_core.dll`, `DATA*.dx` packs) are
published as versioned GitHub Release assets, never committed to the repo.

The launcher reads:

```text
https://raw.githubusercontent.com/cocotanlungset/dz/main/manifest.json
https://raw.githubusercontent.com/cocotanlungset/dz/main/manifest.json.sig
```

## Client layout

```text
<game folder>\
  dxlauncher.exe
  dx_patch\
    patch_core.dll
    dxconfig.ini
    DXDATA\DATA001.dx
    GAMEDATA\...
    ABM\...
    dump_log.txt        only when Log=1 in dxconfig.ini
```

Managed files may be updated or permanently deleted by the manifest.
User files (`dxconfig.ini`, `GAMEDATA`, `ABM`, `DXCAM`, `SCREENSHOT`)
and official game files are never touched.

## Publishing (author)

```bash
python3 tools/publish.py init-key        # once; keep the private key offline
python3 tools/publish.py version 1.20.63
python3 tools/publish.py add-file dxlauncher-1.20.63.exe dxlauncher.exe v1.20.63 --self
python3 tools/publish.py add-file patch_core-1.20.63.dll dx_patch/patch_core.dll v1.20.63
python3 tools/publish.py update on
python3 tools/publish.py maintenance on "Server maintenance until 20:00"
python3 tools/publish.py maintenance off
python3 tools/publish.py delete-patch on
```

Every command bumps the manifest sequence number and re-signs it.
Upload the release assets first, then commit `manifest.json` +
`manifest.json.sig`.

dx3ngine is an independent custom patch. It is not affiliated with,
operated by, or endorsed by the official Audition Online service.
