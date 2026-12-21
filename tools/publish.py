#!/usr/bin/env python3
"""dx3ngine distribution manifest tool.

The manifest is the single control file the launcher trusts. Every change
bumps `seq` and re-signs manifest.json with an Ed25519 private key that
must stay OFFLINE (never commit it; .gitignore blocks *.pem/*.key).

Usage:
  publish.py init-key                 create signing key (once, keep offline)
  publish.py sign                     re-sign manifest.json as-is
  publish.py maintenance on "msg"     maintenance on  (+ optional message)
  publish.py maintenance off          maintenance off
  publish.py delete-patch on|off      permanently delete patch_core.dll on clients
  publish.py update on|off            enable/disable client updates
  publish.py add-file <local> <target-path> <release-tag> [--self]
      hash a local asset and point the manifest at its GitHub Release URL
  publish.py remove-file <target-path>
  publish.py delete <target-path>     add a path to the permanent-delete list
  publish.py show                     print the manifest

Requires: python3 + openssl in PATH.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "manifest.json"
SIG = ROOT / "manifest.json.sig"
KEY = ROOT / "manifest-signing-key.pem"
REPO = "cocotanlungset/dz"

# Paths the launcher is allowed to manage, relative to the game folder.
ALLOWED_PREFIXES = ("dx_patch/",)
ALLOWED_FILES = {"dxlauncher.exe", "patch_core.dll", "dx3ngine.exe"}


def load():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def save(m):
    m["seq"] = int(m.get("seq", 0)) + 1
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
    sign()
    print(f"manifest seq={m['seq']} signed")


def sign():
    if not KEY.exists():
        sys.exit("signing key not found; run: publish.py init-key")
    subprocess.run(
        ["openssl", "pkeyutl", "-sign", "-inkey", str(KEY),
         "-rawin", "-in", str(MANIFEST), "-out", str(SIG)],
        check=True,
    )


def check_path(p):
    if p.startswith("/") or ".." in p or "\\" in p or ":" in p:
        sys.exit(f"unsafe path: {p}")
    if p not in ALLOWED_FILES and not p.startswith(ALLOWED_PREFIXES):
        sys.exit(f"path not in allowlist: {p}")


def main(argv):
    if not argv:
        print(__doc__)
        return
    cmd, args = argv[0], argv[1:]

    if cmd == "init-key":
        if KEY.exists():
            sys.exit("key already exists; refusing to overwrite")
        subprocess.run(
            ["openssl", "genpkey", "-algorithm", "ED25519", "-out", str(KEY)],
            check=True,
        )
        pub = subprocess.run(
            ["openssl", "pkey", "-in", str(KEY), "-pubout", "-outform", "DER"],
            check=True, capture_output=True,
        ).stdout
        # Last 32 bytes of the DER SubjectPublicKeyInfo are the raw key.
        print("public key (embed this in the launcher):")
        print(pub[-32:].hex())
        print(f"private key: {KEY}  -- move it offline, never commit it")
        sign()
        print("manifest signed")
        return

    if cmd == "sign":
        sign()
        print("manifest signed")
        return

    if cmd == "show":
        print(MANIFEST.read_text(encoding="utf-8"))
        return

    m = load()

    if cmd == "maintenance":
        on = args[0] == "on"
        m["maintenance"] = on
        m["maintenance_message"] = args[1] if on and len(args) > 1 else ""
    elif cmd == "delete-patch":
        m["delete_patch"] = args[0] == "on"
    elif cmd == "update":
        m["update_enabled"] = args[0] == "on"
    elif cmd == "add-file":
        local, target, tag = Path(args[0]), args[1], args[2]
        check_path(target)
        data = local.read_bytes()
        entry = {
            "path": target,
            "url": f"https://github.com/{REPO}/releases/download/{tag}/{local.name}",
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        if "--self" in args:
            entry["self"] = True
        m["files"] = [f for f in m["files"] if f["path"] != target] + [entry]
        print(f"{target}: {len(data)} bytes sha256={entry['sha256']}")
    elif cmd == "remove-file":
        m["files"] = [f for f in m["files"] if f["path"] != args[0]]
    elif cmd == "delete":
        check_path(args[0])
        if args[0] not in m["delete"]:
            m["delete"].append(args[0])
    elif cmd == "version":
        m["version"] = args[0]
    else:
        sys.exit(f"unknown command: {cmd}")

    save(m)


if __name__ == "__main__":
    main(sys.argv[1:])
