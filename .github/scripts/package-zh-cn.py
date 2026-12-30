"""Repackage the exact upstream release with freshly compiled zh-CN binaries.

The official release provides unmodified tools and redistributables. Do not
fetch game data, or copy files from a local installation. Fail closed if the
upstream package layout or signature format changes.
"""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import struct
import tempfile
import zipfile


def require(test, message):
    if not test:
        raise RuntimeError(message)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def assert_x64(path):
    require(path.is_file() and path.stat().st_size > 0, f"Missing binary: {path}")
    with path.open("rb") as f:
        require(f.read(2) == b"MZ", f"Not a PE file: {path}")
        f.seek(0x3C)
        offset = struct.unpack("<I", f.read(4))[0]
        f.seek(offset)
        require(f.read(4) == b"PE\0\0", f"Invalid PE header: {path}")
        require(struct.unpack("<H", f.read(2))[0] == 0x8664, f"Not x64: {path}")


def safe_unpack(archive, target):
    with zipfile.ZipFile(archive) as z:
        seen = set()
        total = 0
        for entry in z.infolist():
            name = entry.filename
            rel = PurePosixPath(name)
            require(not rel.is_absolute() and ".." not in rel.parts
                    and "\\" not in name and ":" not in name
                    and not any(part.endswith((" ", ".")) for part in rel.parts),
                    f"Unsafe archive path: {name}")
            require(not stat.S_ISLNK(entry.external_attr >> 16), f"Symlink: {name}")
            key = str(rel).casefold()
            require(key not in seen, f"Duplicate ZIP entry: {name}")
            seen.add(key)
            total += entry.file_size
            require(total < 8 * 1024**3, "Unexpectedly large upstream ZIP")
            if not entry.is_dir():
                require(rel.suffix.lower() not in {".rpf", ".ttpf", ".xvc", ".xex"}
                        and rel.name.lower() not in
                        {"scarlett.exe", "game_scarlett_master.exe", "microsoftgame.config"},
                        f"Unexpected title file: {name}")
        require(z.testzip() is None, "Corrupt upstream ZIP")
        z.extractall(target)
    launchers = list(target.rglob("larp-launcher.exe"))
    require(len(launchers) == 1, "Expected exactly one package launcher")
    root = launchers[0].parent
    require(all(p.is_relative_to(root) for p in target.rglob("*") if p.is_file()),
            "Unexpected data outside the official package root")
    return root


def main():
    repo = Path.cwd()
    version = os.environ["VERSION"]
    upstream_tag = os.environ["UPSTREAM_TAG"]
    require(re.fullmatch(r"\d+\.\d+\.\d+", version) and upstream_tag == "v" + version,
            "Unexpected release version")
    for key in ("SOURCE_SHA", "UPSTREAM_SHA"):
        require(re.fullmatch(r"[0-9a-f]{40}", os.environ[key]), f"Invalid {key}")
    archive = Path(os.environ["UPSTREAM_ZIP"])
    require("sha256:" + sha(archive) == os.environ["UPSTREAM_DIGEST"].lower(),
            "Official archive checksum mismatch")

    generic = repo / "target/x86_64-pc-windows-msvc/release"
    zen = repo / "target/x86_64-pc-windows-msvc/release-znver5"
    launcher = repo / "launcher/target/x86_64-pc-windows-msvc/release/larp-launcher.exe"
    output = repo / "dist-release"
    output.mkdir(exist_ok=True)
    prefix = f"LarpMoreBetter-{version}-zh-CN"
    result = output / (prefix + ".zip")
    checksum = output / (result.name + ".sha256")

    with tempfile.TemporaryDirectory(prefix="lmb-pack-") as temp:
        root = safe_unpack(archive, Path(temp))
        # Never replace someone's converted native game executable.
        require(not (root / "larp.exe").exists(), "Unexpected installed game executable")
        manifest = root / "release-manifest.json"
        require(manifest.is_file(), "Native package release manifest is missing")
        data = json.loads(manifest.read_text(encoding="utf-8-sig"))
        require(str(data.get("version", "")).lstrip("v") == version, "Manifest version mismatch")
        # A signed package cannot be re-signed by this workflow. Do not silently
        # invalidate or remove signatures.
        require(not any((root / name).exists() for name in
                        ("launcher-manifest.json.sig", "release-manifest.json.sig",
                         "release-manifest.sig")),
                "Upstream package has a signed manifest; review required")

        for name in ("larp-convert.exe", "larp-baker.exe", "larp-shader-baker.exe",
                     "scarlett-gut.exe", "larp_hal.dll"):
            assert_x64(root / "tools" / name)
        require((root / "tools/sga_157_detours.json").is_file(),
                "Native setup detour manifest missing")
        binaries = {
            "larp-launcher.exe": launcher,
            "tools/larp_runtime.dll": generic / "larp_runtime.dll",
            "tools/larp_runtime_znver5.dll": zen / "larp_runtime.dll",
        }
        # A release may also carry the classic runtime; localize it as well.
        for rel, built in (
            ("bin/larp.exe", generic / "larp.exe"),
            ("bin/larp-znver5.exe", zen / "larp.exe"),
        ):
            if (root / rel).is_file():
                binaries[rel] = built
        require(not (root / "bin/larp-alderlake.exe").exists(),
                "Additional Alder Lake binary requires a reviewed build recipe")

        hashes = {}
        for rel, built in binaries.items():
            dest = root / rel
            assert_x64(dest)
            assert_x64(built)
            old = sha(dest)
            shutil.copyfile(built, dest)
            new = sha(dest)
            previous = hashes.setdefault(old, new)
            require(previous == new, f"Ambiguous upstream binary digest: {rel}")
            require(sha(built) == new, f"Copy verification failed: {rel}")

        # Preserve native ABI/cache metadata, refresh any references to replaced
        # binary digests in existing release manifests and checksum files.
        metadata = [manifest, root / "bin/version.json", root / "launcher-manifest.json"]
        metadata += list(root.glob("*.sha256")) + list(root.glob("*SHA256*.txt"))
        seen = set()
        for path in metadata:
            if path in seen or not path.is_file():
                continue
            seen.add(path)
            body = path.read_text(encoding="utf-8-sig")
            for old, new in hashes.items():
                body = re.sub(re.escape(old), new, body, flags=re.IGNORECASE)
            if path.suffix == ".json":
                json.loads(body)
            path.write_text(body, encoding="utf-8", newline="\n")

        # Keep upstream component version and shader epoch intact. Record the
        # fork version and provenance independently, without claiming upstream
        # authors built the localized binaries.
        (root / "BUILD-zh-CN.txt").write_text(
            f"Release: {upstream_tag}-zh-CN\n"
            f"Source: {os.environ['SOURCE_SHA']}\n"
            f"Upstream source: {os.environ['UPSTREAM_SHA']}\n"
            f"Upstream ZIP: {archive.name}\n"
            f"Upstream SHA-256: {sha(archive)}\n"
            "Launcher and runtime compiled from the merged fork. "
            "Other tools and redistributables from the exact upstream release.\n"
            "Game files are not included. No game execution has been tested.\n",
            encoding="utf-8",
        )
        # The repository license includes the Chinese modifications.
        shutil.copyfile(repo / "LICENSE", root / "LICENSE")
        if (repo / "CREDITS.md").is_file():
            shutil.copyfile(repo / "CREDITS.md", root / "CREDITS.md")
        sums = root / "SHA256SUMS.txt"
        files = sorted(p for p in root.rglob("*") if p.is_file() and p != sums)
        sums.write_text(
            "".join(f"{sha(p)}  {p.relative_to(root).as_posix()}\n" for p in files),
            encoding="utf-8", newline="\n",
        )
        files.append(sums)
        with zipfile.ZipFile(result, "x", zipfile.ZIP_DEFLATED, compresslevel=6,
                             allowZip64=True) as z:
            for path in files:
                z.write(path, path.relative_to(root).as_posix())
        with zipfile.ZipFile(result) as z:
            require(len(z.infolist()) == len(files), "File count mismatch")
            require(z.testzip() is None, "ZIP integrity failure")
            for path in files:
                with z.open(path.relative_to(root).as_posix()) as f:
                    require(hashlib.file_digest(f, "sha256").hexdigest() == sha(path),
                            f"Packaged hash mismatch: {path}")
    checksum.write_text(f"{sha(result)}  {result.name}\n", encoding="utf-8", newline="\n")
    print(f"Verified {result.name} ({result.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
