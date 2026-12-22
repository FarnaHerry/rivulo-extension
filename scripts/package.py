"""Build the offline downloads or the store submission ZIPs, without a desktop checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extensions(folder, store=False):
    folder.mkdir(parents=True, exist_ok=True)
    archives = []
    source = ROOT / "extension"
    for kind, manifest in [("browser", "manifest.json"), ("firefox", "manifest.firefox.json")]:
        data = (source / manifest).read_bytes()
        doc = json.loads(data)
        version = doc["version"]
        if (kind == "firefox") != ("gecko" in doc.get("browser_specific_settings", {})):
            raise ValueError(f"Unexpected browser manifest: {manifest}")
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){2,3}", version):
            raise ValueError(f"Invalid extension version in {manifest}")
        if store and kind == "browser":
            # The store signs the item. Its ID can differ from the unpacked build.
            doc.pop("key", None)
            data = (json.dumps(doc, indent=2) + "\n").encode()
        archive = folder / f"Rivulo-{version}-{kind}-extension.zip"
        archives.append(archive)
        with zipfile.ZipFile(archive, "w") as z:
            # Stable timestamps and modes make the same sources byte-identical.
            def write(name, content):
                entry = zipfile.ZipInfo(name)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                z.writestr(entry, content, compress_type=zipfile.ZIP_DEFLATED)

            write("manifest.json", data)
            for file in sorted(source.rglob("*")):
                if file.is_file() and not file.name.startswith("manifest.") and file.suffix in {
                        ".js", ".css", ".html", ".png", ".json"}:
                    write(file.relative_to(source).as_posix(), file.read_bytes())
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None
            assert z.read("manifest.json") == data
            assert {"popup.html", "popup.js", "popup.css", "background.js", "download-url.js", "links.js"} <= set(z.namelist())
    if not store:
        sums = "".join(f"{digest(p)}  {p.name}\n" for p in archives)
        (folder / "SHA256SUMS").write_text(sums, encoding="ascii", newline="\n")
    return archives


def check_tag(tag):
    versions = [json.loads(p.read_bytes())["version"] for p in (ROOT / "extension").glob("manifest*.json")]
    latest = max(versions, key=lambda s: tuple(map(int, s.split("."))))
    if tag != "v" + latest:
        raise ValueError(f"Expected release tag v{latest}, got {tag}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", action="store_true", help="Build ZIPs for manual store submission")
    parser.add_argument("--tag", help="Require this tag to match the latest manifest version")
    args = parser.parse_args()
    if args.tag:
        check_tag(args.tag)
    for archive in extensions(ROOT / "target" / ("store" if args.store else "extensions"), args.store):
        print(digest(archive), archive)
