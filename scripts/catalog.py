import argparse
import datetime
import hashlib
import json
import plistlib
import re
import struct
import zipfile
from pathlib import Path

REPO = "https://github.com/Torvinek/NovaSign-Source"
PAGES = "https://torvinek.github.io/NovaSign-Source"


def catalog(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "name": "NovaSign",
        "identifier": "pl.torvin.novasign.source",
        "subtitle": "IPA library and signing",
        "description": "Releases of NovaSign for iPhone and iPad.",
        "website": PAGES + "/",
        "sourceURL": PAGES + "/apps.json",
        "iconURL": PAGES + "/icon.png?v=2",
        "tintColor": "#6366F1",
        "apps": [],
        "news": [],
    }


def publish(args: argparse.Namespace) -> None:
    with zipfile.ZipFile(args.ipa) as archive:
        root = "Payload/NovaSign.app/"
        info = plistlib.loads(archive.read(root + "Info.plist"))
        if info["CFBundleIdentifier"] != "pl.torvin.novasign" or info["MinimumOSVersion"] != "16.0":
            raise ValueError("Unexpected bundle identifier or minimum iOS version")
        version = info["CFBundleShortVersionString"]
        build = info["CFBundleVersion"]
        if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version) or not re.fullmatch(r"[0-9]+", build):
            raise ValueError("Unexpected version")
        if args.ipa.name != f"NovaSign-{version}-unsigned.ipa":
            raise ValueError("IPA filename and version differ")
        forbidden = {root + "embedded.mobileprovision", root + "_CodeSignature/CodeResources"}
        if forbidden.intersection(archive.namelist()):
            raise ValueError("Expected an unsigned IPA")
        with archive.open(root + info["CFBundleExecutable"]) as executable:
            if struct.unpack("<II", executable.read(8)) != (0xFEEDFACF, 0x0100000C):
                raise ValueError("Expected a device ARM64 Mach-O executable")
        if archive.testzip() is not None:
            raise ValueError("Damaged IPA")

    with args.ipa.open("rb") as file:
        checksum = hashlib.file_digest(file, "sha256").hexdigest()
    data = catalog(args.output)
    previous = next((app.get("versions", []) for app in data["apps"]
                     if app["bundleIdentifier"] == info["CFBundleIdentifier"]), [])
    date = args.date or datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    latest = {
        "version": version,
        "buildVersion": build,
        "date": date.replace("+00:00", "Z"),
        "localizedDescription": args.notes,
        "downloadURL": f"{REPO}/releases/download/v{version}/{args.ipa.name}",
        "size": args.ipa.stat().st_size,
        "minOSVersion": info["MinimumOSVersion"],
        "sha256": checksum,
    }
    versions = [item for item in previous
                if (item["version"], item.get("buildVersion")) != (version, build)] + [latest]
    versions.sort(key=lambda item: (tuple(map(int, item["version"].split("."))), int(item.get("buildVersion") or 0)), reverse=True)
    default = versions[0]
    privacy = {k: v for k, v in info.items() if k.startswith("NS") and k.endswith("UsageDescription")}
    data["apps"] = [{
        "name": "NovaSign",
        "bundleIdentifier": info["CFBundleIdentifier"],
        "developerName": "Torvinek",
        "subtitle": "Manage IPA files and sign authorized apps",
        "localizedDescription": "Browse repositories, download IPA packages and sign apps with your own Apple certificate.",
        "iconURL": PAGES + "/icon.png?v=2",
        "tintColor": "#6366F1",
        "versions": versions,
        "appPermissions": {"entitlements": [], "privacy": privacy},
        "version": default["version"],
        "versionDate": default["date"],
        "versionDescription": default["localizedDescription"],
        "downloadURL": default["downloadURL"],
        "size": default["size"],
    }]
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate an AltStore Classic and Feather source from a verified unsigned IPA")
    parser.add_argument("ipa", type=Path)
    parser.add_argument("--output", type=Path, default=Path("apps.json"))
    parser.add_argument("--notes", required=True)
    parser.add_argument("--date", help="ISO 8601 date for reproducible publication")
    publish(parser.parse_args())
