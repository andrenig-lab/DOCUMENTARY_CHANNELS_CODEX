"""Public-source asset discovery, safe intake and PDF/media inspection."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import mimetypes
import re
import shutil
import subprocess
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VERSION = "1.0.0"
UA = "DOCUMENTARY_CHANNELS-AssetIntelligence/1.0"
MAX_DOWNLOAD = 500 * 1024 * 1024


@dataclass
class Candidate:
    candidate_id: str
    provider: str
    source_id: str
    title: str
    source_url: str
    media_type: str
    download_url: str | None = None
    creator: str | None = None
    description: str | None = None
    license_name: str | None = None
    license_url: str | None = None
    rights_status: str = "UNKNOWN"
    attribution: str | None = None
    query: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


def _get_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as response:
        raw = response.read(20 * 1024 * 1024 + 1)
    if len(raw) > 20 * 1024 * 1024:
        raise ValueError("Provider response exceeds 20 MiB")
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Invalid provider response")
    return data


def _text(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, dict):
        value = value.get("value")
    if value is None:
        return None
    value = re.sub(r"<[^>]+>", " ", str(value))
    return re.sub(r"\s+", " ", html.unescape(value)).strip() or None


def _id(provider: str, source_id: str) -> str:
    return "CAND_" + hashlib.sha256(f"{provider}:{source_id}".encode()).hexdigest()[:16]


def search_wikimedia(query: str, limit: int = 10) -> list[Candidate]:
    params = {"action": "query", "generator": "search", "gsrsearch": query,
              "gsrnamespace": "6", "gsrlimit": str(min(max(limit, 1), 50)),
              "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime",
              "format": "json", "formatversion": "2"}
    data = _get_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
    found = []
    for page in data.get("query", {}).get("pages", []):
        info = (page.get("imageinfo") or [{}])[0]
        ext = info.get("extmetadata") or {}
        sid = page.get("title", "")
        if not sid:
            continue
        license_name, license_url = _text(ext.get("LicenseShortName")), _text(ext.get("LicenseUrl"))
        mime = info.get("mime", "")
        found.append(Candidate(
            _id("wikimedia", sid), "wikimedia_commons", sid, sid.removeprefix("File:"),
            "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(sid.replace(" ", "_"), safe=":/()_"),
            "video" if mime.startswith("video/") else "image", info.get("url"),
            _text(ext.get("Artist")), _text(ext.get("ImageDescription")), license_name,
            license_url, "PENDING" if license_name or license_url else "UNKNOWN",
            _text(ext.get("Credit")), query,
            {"mime": mime, "width": info.get("width"), "height": info.get("height"),
             "usage_terms": _text(ext.get("UsageTerms"))}))
    return found


def search_loc(query: str, collection: str = "photos", limit: int = 10) -> list[Candidate]:
    allowed = {"photos", "film-and-videos", "maps", "audio", "books", "manuscripts"}
    if collection not in allowed:
        raise ValueError("Unsupported Library of Congress collection")
    params = urllib.parse.urlencode({"q": query, "fo": "json", "c": min(max(limit, 1), 100), "at": "results"})
    data = _get_json(f"https://www.loc.gov/{collection}/?{params}")
    found = []
    for item in data.get("results", []):
        sid = item.get("id") or item.get("url")
        if not sid:
            continue
        rights = _text(item.get("rights") or item.get("rights_advisory"))
        image = item.get("image_url")
        if isinstance(image, list):
            image = image[0] if image else None
        found.append(Candidate(
            _id("loc", sid), "library_of_congress", sid, _text(item.get("title")) or sid,
            sid, {"film-and-videos": "video", "maps": "map", "books": "document",
                  "manuscripts": "document"}.get(collection, "image"),
            None if collection == "film-and-videos" else image,
            _text(item.get("contributor") or item.get("creator")),
            _text(item.get("description")), rights, None,
            "PENDING" if rights else "UNKNOWN", None, query,
            {"collection": collection, "date": item.get("date"),
             "original_format": item.get("original_format"), "location": item.get("location")}))
    return found


def search_internet_archive(query: str, media_type: str = "movies", limit: int = 10) -> list[Candidate]:
    if media_type not in {"movies", "image", "texts", "audio"}:
        raise ValueError("Unsupported Internet Archive media type")
    params = [("q", f"({query}) AND mediatype:{media_type}"),
              ("fl[]", "identifier"), ("fl[]", "title"), ("fl[]", "creator"),
              ("fl[]", "licenseurl"), ("fl[]", "date"), ("rows", str(min(max(limit, 1), 100))),
              ("output", "json")]
    data = _get_json("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(params))
    found = []
    for item in data.get("response", {}).get("docs", []):
        sid = item.get("identifier")
        if not sid:
            continue
        license_url = item.get("licenseurl")
        found.append(Candidate(
            _id("internet_archive", sid), "internet_archive", sid,
            _text(item.get("title")) or sid, f"https://archive.org/details/{sid}",
            {"movies": "video", "texts": "document"}.get(media_type, media_type), None,
            _text(item.get("creator")), _text(item.get("description")), None, license_url,
            "PENDING" if license_url else "UNKNOWN", None, query,
            {"date": item.get("date"), "media_type": media_type}))
    return found


def search(query: str, limit: int = 10, media_type: str = "mixed") -> dict[str, Any]:
    """Search three public catalogs; one provider failure does not cancel the others."""
    if media_type not in {"mixed", "image", "video", "map", "document"}:
        raise ValueError("media_type must be mixed, image, video, map or document")
    providers = []
    warnings = []
    catalog = (
        ("Wikimedia Commons", "image", lambda: search_wikimedia(query, limit)),
        ("Library of Congress photos", "image", lambda: search_loc(query, "photos", limit)),
        ("Library of Congress film", "video", lambda: search_loc(query, "film-and-videos", limit)),
        ("Library of Congress maps", "map", lambda: search_loc(query, "maps", limit)),
        ("Library of Congress books", "document", lambda: search_loc(query, "books", limit)),
        ("Library of Congress manuscripts", "document", lambda: search_loc(query, "manuscripts", limit)),
        ("Internet Archive movies", "video", lambda: search_internet_archive(query, "movies", limit)),
        ("Internet Archive images", "image", lambda: search_internet_archive(query, "image", limit)),
        ("Internet Archive texts", "document", lambda: search_internet_archive(query, "texts", limit)),
    )
    for name, category, operation in catalog:
        if media_type != "mixed" and media_type != category:
            continue
        try:
            providers.extend(operation())
        except Exception as exc:
            warnings.append(f"{name}: {type(exc).__name__}: {exc}")
    unique = {(x.provider, x.source_id): x for x in providers}
    return {"version": VERSION, "query": query, "results": [asdict(x) for x in unique.values()],
            "warnings": warnings,
            "rights_notice": "Metadata is a research lead, not legal clearance. All assets remain PENDING_REVIEW."}


def _allowed(url: str) -> None:
    parsed = urllib.parse.urlparse(url)
    hosts = ("wikimedia.org", "loc.gov", "archive.org")
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Only credential-free HTTPS downloads are allowed")
    if parsed.port not in (None, 443):
        raise ValueError("Only standard HTTPS port is allowed")
    if not any(parsed.hostname == h or parsed.hostname.endswith("." + h) for h in hosts):
        raise ValueError("Download host is not allowlisted")


class _RedirectGuard(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _allowed(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(url: str, output_dir: str | Path, max_bytes: int = MAX_DOWNLOAD) -> dict[str, Any]:
    _allowed(url)
    out = Path(output_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    opener = urllib.request.build_opener(_RedirectGuard())
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with opener.open(req, timeout=60) as response:
        final_url = response.geturl()
        _allowed(final_url)
        mime = response.headers.get_content_type()
        if not (mime.startswith(("image/", "video/", "audio/")) or mime == "application/pdf" or mime == "application/octet-stream"):
            raise ValueError(f"Refusing non-media content type: {mime}")
        length = response.headers.get("Content-Length")
        if length and int(length) > max_bytes:
            raise ValueError("File exceeds configured download limit")
        name = Path(urllib.parse.urlparse(final_url).path).name or ("asset" + (mimetypes.guess_extension(mime) or ".bin"))
        name = re.sub(r"[^A-Za-z0-9._-]", "_", name).strip("._") or "asset"
        if name in {".", ".."}:
            name = "asset"
        target = out / name
        if target.exists():
            target = out / (target.stem + "_" + hashlib.sha256(final_url.encode()).hexdigest()[:8] + target.suffix)
        digest, total = hashlib.sha256(), 0
        with target.open("xb") as stream:
            while chunk := response.read(1024 * 1024):
                total += len(chunk)
                if total > max_bytes:
                    stream.close()
                    target.unlink(missing_ok=True)
                    raise ValueError("File exceeded configured download limit")
                digest.update(chunk)
                stream.write(chunk)
    return {"path": str(target), "sha256": digest.hexdigest(), "size_bytes": total,
            "content_type": mime, "source_url": url, "final_url": final_url,
            "approval_status": "PENDING_REVIEW"}


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_media(path: str | Path, sample_frames: int = 0) -> dict[str, Any]:
    file = Path(path).resolve()
    if not file.is_file():
        raise FileNotFoundError(file)
    result = {"path": str(file), "size_bytes": file.stat().st_size, "sha256": sha256_file(file)}
    if file.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}:
        try:
            from PIL import Image
            with Image.open(file) as im:
                result.update({"media_type": "image", "format": im.format, "width": im.width,
                               "height": im.height, "mode": im.mode})
        except ImportError:
            result["warning"] = "Install Pillow to inspect image dimensions"
    elif file.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm", ".avi"}:
        ffprobe = shutil.which("ffprobe")
        if not ffprobe:
            result["warning"] = "ffprobe unavailable"
        else:
            proc = subprocess.run([ffprobe, "-v", "error", "-show_streams", "-show_format",
                                   "-of", "json", str(file)], capture_output=True, text=True, check=True)
            result.update({"media_type": "video", "probe": json.loads(proc.stdout)})
            if sample_frames:
                result["sample_frames"] = sample_video_frames(file, sample_frames)
    elif file.suffix.lower() == ".pdf":
        try:
            import pymupdf
            with pymupdf.open(file) as doc:
                result.update({"media_type": "pdf", "page_count": len(doc),
                               "pages": [{"page": i + 1, "text_chars": len(p.get_text("text"))}
                                         for i, p in enumerate(doc)]})
        except ImportError:
            result["warning"] = "Install PyMuPDF to inspect PDF pages"
    return result


def sample_video_frames(path: str | Path, count: int = 5) -> list[str]:
    if not 1 <= count <= 30:
        raise ValueError("Frame count must be between 1 and 30")
    ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise RuntimeError("ffmpeg and ffprobe are required")
    file = Path(path).resolve()
    probe = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration",
                             "-of", "json", str(file)], capture_output=True, text=True, check=True)
    duration = float(json.loads(probe.stdout)["format"]["duration"])
    if duration <= 0:
        raise ValueError("Video duration must be positive")
    out = file.parent / (file.stem + "_frames")
    out.mkdir(exist_ok=True)
    frames = []
    for i in range(count):
        t = duration * (i + 1) / (count + 1)
        frame = out / f"frame_{i + 1:03d}.jpg"
        subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-ss", str(t),
                        "-i", str(file), "-frames:v", "1", "-q:v", "2", str(frame)],
                       capture_output=True, text=True, check=True)
        frames.append(str(frame))
    return frames


def extract_pdf_images(pdf_path: str | Path, output_dir: str | Path, render_pages: bool = True,
                       dpi: int = 150) -> dict[str, Any]:
    try:
        import pymupdf
    except ImportError as exc:
        raise RuntimeError("Install PyMuPDF for PDF extraction") from exc
    source, out = Path(pdf_path).resolve(), Path(output_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    images, pages, seen = [], [], {}
    with pymupdf.open(source) as doc:
        for page_no, page in enumerate(doc, 1):
            for entry in page.get_images(full=True):
                xref = int(entry[0])
                if xref in seen:
                    seen[xref]["pages"].append(page_no)
                    continue
                item = doc.extract_image(xref)
                if len(item.get("image", b"")) < 2048:
                    continue
                mask = int(item.get("smask", 0) or 0)
                if mask:
                    base_pix = pymupdf.Pixmap(doc, xref)
                    if base_pix.n > 4:
                        base_pix = pymupdf.Pixmap(pymupdf.csRGB, base_pix)
                    pix = pymupdf.Pixmap(base_pix, pymupdf.Pixmap(doc, mask))
                    target = out / f"page{page_no:04d}_xref{xref}.png"
                    pix.save(target)
                else:
                    ext = re.sub(r"[^a-z0-9]", "", item.get("ext", "bin").lower()) or "bin"
                    target = out / f"page{page_no:04d}_xref{xref}.{ext}"
                    target.write_bytes(item["image"])
                record = {"xref": xref, "pages": [page_no], "path": str(target),
                          "sha256": sha256_file(target), "source_pdf": str(source),
                          "approval_status": "PENDING_REVIEW"}
                seen[xref] = record
                images.append(record)
            if render_pages:
                pix = page.get_pixmap(dpi=dpi, alpha=False)
                target = out / f"page{page_no:04d}_full.png"
                pix.save(target)
                pages.append({"page": page_no, "path": str(target), "sha256": sha256_file(target),
                              "kind": "full_page_render", "approval_status": "PENDING_REVIEW"})
    return {"extracted_images": images, "rendered_pages": pages}


def append_inventory(assets_dir: str | Path, candidate: Candidate,
                     download_record: dict[str, Any] | None = None,
                     inspection: dict[str, Any] | None = None) -> Path:
    root = Path(assets_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    record = {**asdict(candidate), "download": download_record, "inspection": inspection,
              "rights_review_status": candidate.rights_status, "approval_status": "PENDING_REVIEW"}
    target = root / "asset_inventory.jsonl"
    with target.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    return target


SCORE_WEIGHTS = {
    "relevance": 0.25,
    "authenticity": 0.20,
    "context_match": 0.20,
    "source_quality": 0.15,
    "visual_value": 0.10,
    "license_clarity": 0.10,
}


def evaluate_candidate(scores: dict[str, float], rights_status: str = "UNKNOWN") -> dict[str, Any]:
    """Apply the documented triage rubric; never grants publication approval."""
    if set(scores) != set(SCORE_WEIGHTS):
        missing = sorted(set(SCORE_WEIGHTS) - set(scores))
        extra = sorted(set(scores) - set(SCORE_WEIGHTS))
        raise ValueError(f"Scores must contain exactly the six rubric fields; missing={missing}, extra={extra}")
    normalized = {}
    for name, value in scores.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 5:
            raise ValueError(f"{name} must be a number from 0 to 5")
        normalized[name] = float(value)
    total = sum(normalized[name] * weight for name, weight in SCORE_WEIGHTS.items())
    if total >= 4:
        recommendation = "STRONG_CANDIDATE"
    elif total >= 3:
        recommendation = "COMPARABLE_CANDIDATE"
    else:
        recommendation = "WEAK_CANDIDATE"
    blockers = []
    if normalized["license_clarity"] < 3 or rights_status != "CLEARED":
        blockers.append("RIGHTS_REVIEW_REQUIRED")
    if normalized["authenticity"] < 3:
        blockers.append("AUTHENTICITY_REVIEW_REQUIRED")
    if normalized["context_match"] < 3:
        blockers.append("CONTEXT_REVIEW_REQUIRED")
    return {
        "scores": normalized,
        "weights": SCORE_WEIGHTS,
        "weighted_score": round(total, 2),
        "recommendation": recommendation,
        "blockers": blockers,
        "publication_eligible": False,
        "note": "Score is triage only. Human editorial and rights approval, bound to the exact file hash, remain mandatory.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="DOCUMENTARY_CHANNELS Asset Intelligence")
    subs = parser.add_subparsers(dest="cmd", required=True)
    s = subs.add_parser("search"); s.add_argument("--query", required=True); s.add_argument("--limit", type=int, default=10); s.add_argument("--media-type", choices=["mixed", "image", "video", "map", "document"], default="mixed")
    d = subs.add_parser("download"); d.add_argument("--url", required=True); d.add_argument("--output", required=True)
    i = subs.add_parser("inspect"); i.add_argument("--file", required=True); i.add_argument("--sample-frames", type=int, default=0)
    p = subs.add_parser("extract-pdf"); p.add_argument("--file", required=True); p.add_argument("--output", required=True); p.add_argument("--no-render-pages", action="store_true")
    sc = subs.add_parser("score")
    for field_name in SCORE_WEIGHTS:
        sc.add_argument("--" + field_name.replace("_", "-"), type=float, required=True)
    sc.add_argument("--rights-status", choices=["UNKNOWN", "PENDING", "CLEARED", "RESTRICTED", "PROHIBITED"], default="UNKNOWN")
    a = parser.parse_args()
    if a.cmd == "search": result = search(a.query, a.limit, a.media_type)
    elif a.cmd == "download": result = download(a.url, a.output)
    elif a.cmd == "inspect": result = inspect_media(a.file, a.sample_frames)
    elif a.cmd == "score":
        scores = {field_name: getattr(a, field_name) for field_name in SCORE_WEIGHTS}
        result = evaluate_candidate(scores, a.rights_status)
    else: result = extract_pdf_images(a.file, a.output, not a.no_render_pages)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
