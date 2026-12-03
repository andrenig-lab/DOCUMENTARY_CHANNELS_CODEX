"""Public-source asset discovery, safe intake and PDF/media inspection."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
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
MAX_PDF_BYTES = 300 * 1024 * 1024
MAX_PDF_PAGES = 2000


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
            image if collection == "photos" else None,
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


def search_openverse(query: str, limit: int = 10) -> list[Candidate]:
    """Search Openverse image metadata. Results are leads; original rights stay pending."""
    params = urllib.parse.urlencode({"q": query, "page_size": min(max(limit, 1), 20)})
    data = _get_json("https://api.openverse.org/v1/images/?" + params)
    found = []
    for item in data.get("results", []):
        sid = _text(item.get("id"))
        source_url = _text(item.get("foreign_landing_url"))
        if not sid or not source_url:
            continue
        found.append(Candidate(
            _id("openverse", sid), "openverse", sid, _text(item.get("title")) or sid,
            source_url, "image", _text(item.get("url")), _text(item.get("creator")),
            None, _text(item.get("license")), _text(item.get("license_url")), "PENDING",
            _text(item.get("attribution")), query,
            {"provider": item.get("provider"), "source": item.get("source"),
             "thumbnail": item.get("thumbnail"), "mimetype": item.get("mimetype"),
             "width": item.get("width"), "height": item.get("height"),
             "license_version": item.get("license_version"),
             "rights_note": "Verify the license at the original source page; Openverse metadata is not clearance."}))
    return found


def search(query: str, limit: int = 10, media_type: str = "mixed") -> dict[str, Any]:
    """Search three public catalogs; one provider failure does not cancel the others."""
    if media_type not in {"mixed", "image", "video", "map", "document"}:
        raise ValueError("media_type must be mixed, image, video, map or document")
    providers = []
    warnings = []
    catalog = (
        ("Openverse images", "image", lambda: search_openverse(query, limit)),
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
    if not source.is_file():
        raise FileNotFoundError(source)
    if source.stat().st_size > MAX_PDF_BYTES:
        raise ValueError("PDF exceeds configured input-size limit")
    if not 72 <= dpi <= 300:
        raise ValueError("PDF render DPI must be between 72 and 300")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise FileExistsError("PDF extraction output directory must be empty")
    images, pages, seen = [], [], {}
    with pymupdf.open(source) as doc:
        if getattr(doc, "needs_pass", False):
            raise ValueError("Encrypted PDF is not supported without an authorized password workflow")
        if len(doc) > MAX_PDF_PAGES:
            raise ValueError("PDF exceeds configured page-count limit")
        for page_no, page in enumerate(doc, 1):
            for entry in page.get_images(full=True):
                xref = int(entry[0])
                if xref in seen:
                    seen[xref]["pages"].append(page_no)
                    continue
                item = doc.extract_image(xref)
                if not item.get("image"):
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


def _date_mentions(text: str) -> list[str]:
    patterns = (r"\b(?:18|19|20)\d{2}(?:-\d{2}(?:-\d{2})?)?\b",
                r"\b\d{1,2}[./-]\d{1,2}[./-](?:18|19|20)\d{2}\b")
    return sorted({m.group(0) for pattern in patterns for m in re.finditer(pattern, text)})


def _entity_mentions(text: str) -> list[str]:
    # Candidate extraction only; this is not named-entity recognition or fact-checking.
    pattern = r"\b[A-Z][\w’'-]*(?:\s+[A-Z][\w’'-]*){1,3}\b"
    return sorted({m.group(0) for m in re.finditer(pattern, text)})


def extract_pdf_document(pdf_path: str | Path, output_dir: str | Path, *,
                         ocr: bool = False, ocr_language: str = "eng", dpi: int = 150,
                         max_bytes: int = 300 * 1024 * 1024,
                         max_pages: int = 2000) -> dict[str, Any]:
    """Extract page-grounded text/tables and preserve image/page-render derivatives."""
    try:
        import pymupdf
    except ImportError as exc:
        raise RuntimeError("Install the optional PyMuPDF runtime to extract PDF content") from exc
    source = Path(pdf_path).resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    if source.stat().st_size > max_bytes:
        raise ValueError("PDF exceeds configured input-size limit")
    if not 72 <= dpi <= 300:
        raise ValueError("PDF render DPI must be between 72 and 300")
    out = Path(output_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise FileExistsError("Document extraction output directory must be empty")
    page_records = []
    document_hash = sha256_file(source)
    with pymupdf.open(source) as doc:
        if getattr(doc, "needs_pass", False):
            raise ValueError("Encrypted PDF is not supported without an authorized password workflow")
        if len(doc) > max_pages:
            raise ValueError("PDF exceeds configured page-count limit")
        for page_no, page in enumerate(doc, 1):
            text = page.get_text("text", sort=True)
            ocr_status, ocr_error = "NOT_REQUESTED", None
            ocr_text_page = None
            if ocr and len(text.strip()) < 30:
                try:
                    ocr_text_page = page.get_textpage_ocr(language=ocr_language, dpi=dpi, full=True)
                    text = page.get_text("text", textpage=ocr_text_page, sort=True)
                    ocr_status = "APPLIED" if text.strip() else "APPLIED_NO_TEXT"
                except Exception as exc:
                    ocr_status = "FAILED"
                    ocr_error = f"{type(exc).__name__}: {exc}"
            blocks = []
            raw_blocks = (page.get_text("blocks", textpage=ocr_text_page, sort=True)
                          if ocr_text_page is not None else page.get_text("blocks", sort=True))
            for block in raw_blocks:
                if len(block) >= 5 and str(block[4]).strip():
                    blocks.append({"bbox": [round(float(v), 2) for v in block[:4]],
                                   "text": str(block[4]).strip()})
            tables = []
            if hasattr(page, "find_tables"):
                try:
                    for table_index, table in enumerate(page.find_tables().tables, 1):
                        tables.append({"table_index": table_index,
                                       "bbox": [round(float(v), 2) for v in table.bbox],
                                       "rows": table.extract()})
                except Exception as exc:
                    tables.append({"extraction_status": "FAILED",
                                   "error": f"{type(exc).__name__}: {exc}"})
            text_path = out / f"page{page_no:04d}.txt"
            text_path.write_text(text, encoding="utf-8")
            page_records.append({"page": page_no, "text_file": text_path.name,
                                 "text_chars": len(text), "text": text, "text_blocks": blocks,
                                 "tables": tables, "date_mentions": _date_mentions(text),
                                 "candidate_entities": _entity_mentions(text),
                                 "ocr_status": ocr_status, "ocr_error": ocr_error,
                                 "source_page": page_no,
                                 "page_size_points": [round(page.rect.width, 2), round(page.rect.height, 2)]})
    media = extract_pdf_images(source, out / "media", render_pages=True, dpi=dpi)
    index = {"schema_version": "1.0.0", "source_document": str(source),
             "source_sha256": document_hash, "page_count": len(page_records),
             "extraction_engine": "PyMuPDF (optional runtime)", "pages": page_records,
             "extracted_images": media["extracted_images"],
             "rendered_pages": media["rendered_pages"], "editorial_status": "REVIEW_REQUIRED",
             "note": "Dates and candidate entities are machine-extracted leads, not verified claims."}
    index_path = out / "document_index.json"
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"index_path": str(index_path), "source_sha256": document_hash,
            "page_count": len(page_records),
            "ocr_pages_applied": sum(p["ocr_status"] == "APPLIED" for p in page_records),
            "tables_found": sum(sum("rows" in t for t in p["tables"]) for p in page_records),
            "extracted_images": len(media["extracted_images"]),
            "rendered_pages": len(media["rendered_pages"]), "approval_status": "PENDING_REVIEW"}


def cut_video_clip(video_path: str | Path, output_path: str | Path, start_s: float, end_s: float,
                   rights_review_path: str | Path, *, max_clip_seconds: float = 300.0) -> dict[str, Any]:
    """Create a derivative only from a hash-bound rights review authorizing modification."""
    source, output, review_path = (Path(video_path).resolve(), Path(output_path).resolve(),
                                  Path(rights_review_path).resolve())
    if not source.is_file() or not review_path.is_file():
        raise FileNotFoundError("Source video and rights review JSON must both exist")
    source_hash = sha256_file(source)
    review = json.loads(review_path.read_text(encoding="utf-8"))
    if review.get("source_sha256") != source_hash:
        raise ValueError("Rights review hash does not match this exact source file")
    allowed_operations = review.get("allowed_operations")
    if (review.get("rights_status") != "CLEARED" or
            review.get("workflow_status") != "RIGHTS_VERIFIED" or
            not isinstance(allowed_operations, list) or "derive_clip" not in allowed_operations):
        raise PermissionError("A verified, hash-bound rights review authorizing derive_clip is required")
    if not review.get("source_url") or not review.get("license_name") or not review.get("reviewed_at") or not review.get("reviewer"):
        raise ValueError("Rights review must record source URL, license, reviewer and review timestamp")
    duration = end_s - start_s
    if not math.isfinite(start_s) or not math.isfinite(end_s) or start_s < 0 or duration <= 0 or duration > max_clip_seconds:
        raise ValueError("Clip interval is invalid or exceeds the configured maximum")
    if source.stat().st_size > MAX_DOWNLOAD:
        raise ValueError("Source video exceeds the configured processing-size limit")
    if output.suffix.lower() != ".mp4":
        raise ValueError("Clip output must use the .mp4 extension")
    ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise RuntimeError("ffmpeg and ffprobe are required for clip creation")
    probe = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration",
                            "-of", "json", str(source)], capture_output=True, text=True, check=True)
    source_duration = float(json.loads(probe.stdout)["format"]["duration"])
    if end_s > source_duration:
        raise ValueError("Clip end timestamp exceeds source duration")
    sidecar = output.with_suffix(output.suffix + ".provenance.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists() or sidecar.exists():
        raise FileExistsError(output if output.exists() else sidecar)
    try:
        subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-ss", str(start_s),
                        "-i", str(source), "-t", str(duration), "-map", "0:v:0", "-map", "0:a?",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                        "-c:a", "aac", "-movflags", "+faststart", str(output)],
                       capture_output=True, text=True, check=True)
        clip_probe = subprocess.run([ffprobe, "-v", "error", "-show_streams", "-show_format",
                                     "-of", "json", str(output)], capture_output=True, text=True, check=True)
        record = {"source_url": review["source_url"], "source_sha256": source_hash,
                  "source_asset_id": review.get("source_asset_id"),
                  "source_rights_review": str(review_path), "source_license": review["license_name"],
                  "start_seconds": start_s, "end_seconds": end_s, "requested_duration_seconds": duration,
                  "output_path": str(output), "output_sha256": sha256_file(output),
                  "probe": json.loads(clip_probe.stdout), "approval_status": "PENDING_REVIEW",
                  "publication_eligible": False}
        with sidecar.open("x", encoding="utf-8") as stream:
            json.dump(record, stream, ensure_ascii=False, indent=2)
        return record
    except Exception:
        output.unlink(missing_ok=True)
        raise


def append_inventory(assets_dir: str | Path, candidate: Candidate,
                     download_record: dict[str, Any] | None = None,
                     inspection: dict[str, Any] | None = None) -> Path:
    root = Path(assets_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    physical_hash = (download_record or {}).get("sha256")
    asset_key = f"{candidate.provider}:{candidate.source_id}:{physical_hash or candidate.candidate_id}"
    asset_id = "ASSET_" + hashlib.sha256(asset_key.encode()).hexdigest()[:20]
    acquired = datetime.now(timezone.utc).isoformat() if download_record else None
    lifecycle = "ANALYZED" if inspection else "DOWNLOADED" if download_record else "DISCOVERED"
    media = inspection or {}
    record = {**asdict(candidate), "asset_id": asset_id, "type": candidate.media_type,
              "origin_class": candidate.metadata.get("origin_class", "UNKNOWN"),
              "description": candidate.description, "entity_related": [], "theme": None,
              "chapter_id": None, "scene_id": None,
              "source": {"provider": candidate.provider, "source_id": candidate.source_id,
                         "original_url": candidate.source_url, "creator": candidate.creator,
                         "published_at": candidate.metadata.get("date")},
              "acquired_at": acquired,
              "rights": {"status": candidate.rights_status,
                         "license_name": candidate.license_name, "license_url": candidate.license_url,
                         "terms": candidate.metadata.get("usage_terms"),
                         "attribution_required": candidate.attribution,
                         "commercial_use": "UNKNOWN", "restrictions": None,
                         "license_source": candidate.source_url},
              "local_file": (download_record or {}).get("path"),
              "format": media.get("format") or (download_record or {}).get("content_type"),
              "resolution": {"width": media.get("width"), "height": media.get("height")}
                            if media.get("width") or media.get("height") else None,
              "duration_seconds": media.get("probe", {}).get("format", {}).get("duration"),
              "sha256": physical_hash or media.get("sha256"),
              "document_reference": candidate.metadata.get("document_reference"),
              "workflow_status": lifecycle,
              "selection_justification": None,
              "download": download_record, "inspection": inspection,
              "rights_review_status": candidate.rights_status,
              "rights_workflow_status": ("RIGHTS_PENDING" if candidate.rights_status in {"UNKNOWN", "PENDING"}
                                         else "RIGHTS_VERIFIED" if candidate.rights_status == "CLEARED"
                                         else "REJECTED"),
              "approval_status": "PENDING_REVIEW"}
    target = root / "asset_inventory.jsonl"
    with target.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    return target


def append_generated_image(assets_dir: str | Path, image_path: str | Path, *,
                           episode_id: str | None, scene_id: str | None, asset_id: str,
                           prompt: str, provider: str, tool: str, job_id: str,
                           model: str | None, provider_generated_at: str | None = None,
                           credits_reported: int | None = None,
                           generation_parameters: dict[str, Any] | None = None) -> dict[str, Any]:
    """Add a generated still to the existing sidecar inventory, idempotently by hash."""
    path = Path(image_path).resolve()
    inspection = inspect_media(path)
    if inspection.get("media_type") != "image":
        raise ValueError("Generated asset must be a readable image")
    if not re.fullmatch(r"ASSET_[a-f0-9]{20}", asset_id) or not job_id or not prompt.strip():
        raise ValueError("asset_id, job_id and prompt are required for generated provenance")
    root = Path(assets_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    target = root / "asset_inventory.jsonl"
    existing = []
    if target.exists():
        for line in target.read_text(encoding="utf-8").splitlines():
            if line.strip():
                existing.append(json.loads(line))
    digest = inspection["sha256"]
    for record in existing:
        if record.get("asset_id") == asset_id or record.get("sha256") == digest:
            if record.get("asset_id") == asset_id and record.get("sha256") == digest:
                return record
            raise FileExistsError("Generated asset ID or content hash already exists with different identity")
    now = datetime.now(timezone.utc).isoformat()
    record = {
        "asset_id": asset_id, "type": "ai_generated", "title": path.stem,
        "description": None, "origin_class": "AI_GENERATED", "entity_related": [],
        "theme": None, "chapter_id": None, "scene_id": scene_id,
        "episode_id": episode_id,
        "source": {"provider": provider, "source_id": job_id,
                   "original_url": "https://flow.google.com/", "creator": None,
                   "published_at": None, "acquired_at": now},
        "acquired_at": now, "ingested_at": now,
        "rights": {"status": "PENDING", "license_name": None, "license_url": None,
                   "terms": None, "attribution_required": None, "commercial_use": "PENDING",
                   "restrictions": "Verify provider terms for intended commercial use.",
                   "license_source": "https://flow.google.com/"},
        "local_file": str(path), "format": inspection.get("format"),
        "resolution": {"width": inspection.get("width"), "height": inspection.get("height")},
        "duration_seconds": None, "sha256": digest,
        "workflow_status": "ANALYZED", "rights_workflow_status": "RIGHTS_PENDING",
        "approval_status": "PENDING_REVIEW",
        "generation": {"prompt": prompt, "provider": provider, "tool": tool, "job_id": job_id,
                       "model": model, "generated_at": provider_generated_at,
                       "generated_at_status": "RETURNED" if provider_generated_at else "NOT_RETURNED_BY_JOB",
                       "ingested_at": now, "credits_reported": credits_reported,
                       "parameters": generation_parameters or {}},
        "inspection": inspection,
    }
    with target.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    return record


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
    d = subs.add_parser("extract-document"); d.add_argument("--file", required=True); d.add_argument("--output", required=True); d.add_argument("--ocr", action="store_true"); d.add_argument("--ocr-language", default="eng")
    c = subs.add_parser("cut-video"); c.add_argument("--file", required=True); c.add_argument("--output", required=True); c.add_argument("--start", required=True, type=float); c.add_argument("--end", required=True, type=float); c.add_argument("--rights-review", required=True)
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
    elif a.cmd == "extract-document": result = extract_pdf_document(a.file, a.output, ocr=a.ocr, ocr_language=a.ocr_language)
    elif a.cmd == "cut-video": result = cut_video_clip(a.file, a.output, a.start, a.end, a.rights_review)
    else: result = extract_pdf_images(a.file, a.output, not a.no_render_pages)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
