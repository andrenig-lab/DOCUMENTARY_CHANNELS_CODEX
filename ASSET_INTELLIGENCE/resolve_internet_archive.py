"""Resolve public Internet Archive item metadata to a selected media download."""
from __future__ import annotations
import json
import urllib.parse
import urllib.request

UA = "DOCUMENTARY_CHANNELS-AssetIntelligence/1.0"
PREFERENCES = {
    "video": ("mp4", "mov", "m4v", "webm"),
    "image": ("jpg", "jpeg", "png", "tif", "tiff"),
    "pdf": ("pdf",),
}

def resolve(identifier: str, media_type: str = "video") -> dict:
    if media_type not in PREFERENCES:
        raise ValueError("media_type must be video, image or pdf")
    if not identifier or "/" in identifier or ".." in identifier:
        raise ValueError("Invalid Internet Archive identifier")
    url = "https://archive.org/metadata/" + urllib.parse.quote(identifier, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        data = json.loads(response.read(20 * 1024 * 1024 + 1).decode("utf-8"))
    if data.get("error"):
        raise LookupError(data["error"])
    metadata = data.get("metadata") or {}
    allowed = PREFERENCES[media_type]
    candidates = []
    for item in data.get("files", []):
        name = str(item.get("name", ""))
        ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
        if ext not in allowed or str(item.get("private", "false")).lower() in {"true", "1", "yes"}:
            continue
        try:
            size = int(item.get("size", 0) or 0)
        except (TypeError, ValueError):
            size = 0
        candidates.append((allowed.index(ext), -size, name, item))
    if not candidates:
        raise LookupError(f"No public {media_type} file found for Internet Archive item {identifier}")
    candidates.sort()
    selected = candidates[0][3]
    filename = urllib.parse.quote(str(selected["name"]), safe="/")
    return {
        "provider": "internet_archive",
        "identifier": identifier,
        "title": metadata.get("title", identifier),
        "item_url": f"https://archive.org/details/{urllib.parse.quote(identifier)}",
        "download_url": f"https://archive.org/download/{urllib.parse.quote(identifier)}/{filename}",
        "filename": selected["name"],
        "size_bytes": int(selected.get("size", 0) or 0),
        "license_url": metadata.get("licenseurl"),
        "rights_status": "PENDING" if metadata.get("licenseurl") else "UNKNOWN",
        "approval_status": "PENDING_REVIEW",
    }

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--identifier", required=True)
    parser.add_argument("--media-type", choices=sorted(PREFERENCES), default="video")
    args = parser.parse_args()
    print(json.dumps(resolve(args.identifier, args.media_type), ensure_ascii=False, indent=2))
