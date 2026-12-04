#!/usr/bin/env python3
"""Point a repo.json entry at a published GitHub release.

  python tools/release.py <payload-id> <tag>

Downloads the payload's release asset, hashes it, and writes the entry's url,
version, last_update and checksum into repo.json. The entry is added if it is not
there yet. Payload Manager checks the SHA-256 after every download, so run this
again whenever a release asset is replaced.

The version is the release tag. Payload Manager compares versions token by token
(numbers numerically, letters case-insensitively), so tags like 26.12.3b-beta
order correctly.
"""
import hashlib
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "repo.json")

# Fixed metadata per payload. The release fields are filled from GitHub.
PAYLOADS = {
    "wh-bridge": {
        "name": "Welcome Hub Bridge",
        "repo": "geodox/ps5-wh-widgets",
        "asset": "wh_bridge.elf",
        "description": "Custom native-backed widgets in the PS5 Welcome Hub (drop unzipped widgets into /data/wh-widgets/).",
        "category": "Customization",
    },
    "ps5-discord-ng": {
        "name": "ps5-discord-ng",
        "repo": "geodox/ps5-discord-ng",
        "asset": "ps5-discord-ng.elf",
        "description": "Discord Game Base voice chat without PSN, plus native 1080p60 Go Live streaming with DAVE E2EE.",
        "category": "Social",
    },
}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "payload-catalog-tool",
                                               "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in PAYLOADS:
        sys.exit(f"usage: release.py <{'|'.join(PAYLOADS)}> <tag>")
    pid, tag = sys.argv[1], sys.argv[2]
    meta = PAYLOADS[pid]

    rel = json.loads(fetch(f"https://api.github.com/repos/{meta['repo']}/releases/tags/{tag}"))
    asset = next((a for a in rel.get("assets", []) if a["name"] == meta["asset"]), None)
    if not asset:
        sys.exit(f"release {tag} of {meta['repo']} has no asset {meta['asset']}")
    data = fetch(asset["browser_download_url"])
    checksum = hashlib.sha256(data).hexdigest()
    digest = asset.get("digest") or ""
    if digest.startswith("sha256:") and digest[7:] != checksum:
        sys.exit(f"downloaded {meta['asset']} does not match GitHub's digest {digest}")

    entry = {
        "id": pid,
        "name": meta["name"],
        "filename": meta["asset"],
        "url": asset["browser_download_url"],
        "description": meta["description"],
        "version": tag,
        "last_update": (rel.get("published_at") or rel["created_at"])[:10],
        "category": meta["category"],
        "checksum": checksum,
        "author": "geodox",
        "source": f"https://github.com/{meta['repo']}",
        "details_url": f"https://raw.githubusercontent.com/{meta['repo']}/main/README.md",
    }

    with open(CATALOG, encoding="utf-8") as f:
        catalog = json.load(f)
    payloads = [p for p in catalog["payloads"] if p.get("id") != pid]
    payloads.append(entry)
    order = list(PAYLOADS)
    payloads.sort(key=lambda p: order.index(p["id"]) if p.get("id") in order else len(order))
    catalog["payloads"] = payloads
    with open(CATALOG, "w", encoding="utf-8", newline="\n") as f:
        json.dump(catalog, f, indent=2)
        f.write("\n")
    print(f"{pid} -> {tag}  {checksum}  ({len(data)} bytes)")


if __name__ == "__main__":
    main()
