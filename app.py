from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote
import os
import re
import shutil
import zipfile
import tempfile
import requests
import streamlit as st
from bs4 import BeautifulSoup

APP_DIR = Path("extractor_workspace")
DOWNLOAD_DIR = APP_DIR / "downloads"
EXTRACT_DIR = APP_DIR / "extracted"
MAX_DOWNLOAD_MB = 200
MAX_EXTRACTED_MB = 500
TIMEOUT = 25
ALLOWED_EXTENSIONS = {
    ".zip", ".7z", ".tar", ".gz", ".tgz", ".rar",
    ".shp", ".shx", ".dbf", ".prj", ".gpkg", ".geojson",
    ".kml", ".kmz", ".tif", ".tiff", ".img", ".asc",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".csv",
    ".json", ".xml", ".txt", ".jpg", ".jpeg", ".png"
}

st.set_page_config(page_title="Universal File Downloader & Extractor", page_icon="📂", layout="wide")
APP_DIR.mkdir(exist_ok=True)
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

def safe_filename(name):
    name = unquote(name or "downloaded_file")
    name = name.split("?")[0].split("#")[0]
    name = re.sub(r'[<>:"/\\\\|?*\\x00-\\x1f]', "_", name).strip(" .")
    return (name or "downloaded_file")[:180]

def filename_from_response(url, response):
    cd = response.headers.get("content-disposition", "")
    match = re.search(r'filename\\*?=(?:UTF-8\\'\\')?["\\']?([^"\\';]+)', cd, re.I)
    if match:
        return safe_filename(match.group(1))
    tail = Path(urlparse(url).path).name
    return safe_filename(tail or "downloaded_file")

def scan_page(page_url):
    parsed = urlparse(page_url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Enter a complete http:// or https:// website address.")
    response = requests.get(page_url, timeout=TIMEOUT, headers={"User-Agent": "Mozilla/5.0 UniversalFileExtractor/1.0"})
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    found = []
    for a in soup.find_all("a", href=True):
        link = urljoin(page_url, a["href"].strip())
        ext = Path(urlparse(link).path).suffix.lower()
        label = " ".join(a.get_text(" ", strip=True).split()) or Path(urlparse(link).path).name or link
        if ext in ALLOWED_EXTENSIONS:
            found.append({"name": label[:120], "url": link})
    # Keep unique URLs in page order
    unique = {}
    for item in found:
        unique[item["url"]] = item
    return list(unique.values())

def download_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Only complete HTTP/HTTPS download links are supported.")
    with requests.get(url, stream=True, timeout=TIMEOUT, headers={"User-Agent": "Mozilla/5.0 UniversalFileExtractor/1.0"}) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", "0") or 0)
        if total and total > MAX_DOWNLOAD_MB * 1024 * 1024:
            raise ValueError(f"File is larger than the {MAX_DOWNLOAD_MB} MB safety limit.")
        name = filename_from_response(url, r)
        destination = DOWNLOAD_DIR / name
        stem, suffix = destination.stem, destination.suffix
        counter = 1
        while destination.exists():
            destination = DOWNLOAD_DIR / f"{stem}_{counter}{suffix}"
            counter += 1
        written = 0
        with open(destination, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 128):
                if chunk:
                    written += len(chunk)
                    if written > MAX_DOWNLOAD_MB * 1024 * 1024:
                        destination.unlink(missing_ok=True)
                        raise ValueError(f"Download exceeded the {MAX_DOWNLOAD_MB} MB safety limit.")
                    f.write(chunk)
    return destination

def safe_extract_zip(zip_path, destination):
    destination = Path(destination).resolve()
    total_size = 0
    with zipfile.ZipFile(zip_path) as zf:
        members = zf.infolist()
        for info in members:
            target = (destination / info.filename).resolve()
            if destination != target and destination not in target.parents:
                raise ValueError("Archive rejected: it contains an unsafe file path.")
            total_size += info.file_size
            if total_size > MAX_EXTRACTED_MB * 1024 * 1024:
                raise ValueError(f"Archive exceeds the {MAX_EXTRACTED_MB} MB extraction limit.")
        zf.extractall(destination)
    return len(members)

def extract_archive(path):
    path = Path(path)
    out = EXTRACT_DIR / path.stem
    out.mkdir(parents=True, exist_ok=True)
    suffix = path.suffix.lower()
    if suffix == ".zip":
        count = safe_extract_zip(path, out)
        return out, f"Extracted {count} archive entries."
    if suffix in (".7z", ".rar"):
        try:
            import py7zr
        except ImportError:
            raise ValueError("7Z/RAR support needs extra software. ZIP extraction is ready. Install py7zr for 7Z files; RAR may need an external tool.")
        if suffix == ".rar":
            raise ValueError("RAR extraction is not enabled in this starter version. Use ZIP or 7Z.")
        with py7zr.SevenZipFile(path, mode="r") as archive:
            names = archive.getnames()
            if len(names) > 10000:
                raise ValueError("Archive contains too many entries.")
            archive.extractall(path=out)
        return out, f"Extracted {len(names)} 7Z entries. Only extract archives from trusted sources."
    if suffix in (".tar", ".tgz", ".gz"):
        raise ValueError("TAR/GZ extraction is not enabled in this starter version. ZIP is supported; 7Z can be enabled with py7zr.")
    raise ValueError("This is not a supported archive. The file is saved in Downloads and can be used in its original format.")

def all_files(folder):
    return [p for p in Path(folder).rglob("*") if p.is_file()]

st.title("📂 Universal File Downloader & Extractor")
st.caption("A local prototype for collecting public files, including GIS datasets, for WAYANAD LEWS.")
st.warning("Use only public links you are authorised to access. This prototype cannot bypass logins, CAPTCHA, paywalls, or JavaScript-only download portals. ZIP extraction has path-safety checks; never open unknown downloaded files.")

tab1, tab2, tab3 = st.tabs(["🌐 Find files on a website", "⬇️ Direct download", "🗜️ Upload & extract"])

with tab1:
    st.subheader("Scan a public webpage for downloadable links")
    page_url = st.text_input("Website page URL", placeholder="https://example.gov.in/data")
    if st.button("Scan webpage", type="primary"):
        try:
            with st.spinner("Checking webpage links..."):
                st.session_state["found_links"] = scan_page(page_url)
            if not st.session_state["found_links"]:
                st.info("No supported direct file links were found on this page. Try a direct download URL or a different public page.")
        except Exception as e:
            st.error(f"Could not scan this page: {e}")
    links = st.session_state.get("found_links", [])
    if links:
        st.success(f"Found {len(links)} candidate file link(s).")
        labels = [f'{x["name"]} — {x["url"]}' for x in links]
        selected = st.multiselect("Select files to download", labels)
        if st.button("Download selected files"):
            for label in selected:
                item = links[labels.index(label)]
                try:
                    saved = download_url(item["url"])
                    st.success(f"Saved: {saved.name}")
                except Exception as e:
                    st.error(f"{item['url']} — {e}")

with tab2:
    st.subheader("Download using a direct file URL")
    direct_url = st.text_input("Direct file URL", placeholder="https://example.gov.in/dataset.zip", key="direct")
    if st.button("Download file", type="primary"):
        try:
            with st.spinner("Downloading..."):
                saved = download_url(direct_url)
            st.success(f"Downloaded: {saved.name}")
            st.write(f"Saved locally in: `{saved}`")
        except Exception as e:
            st.error(f"Download failed: {e}")

with tab3:
    st.subheader("Upload a ZIP or 7Z archive from your computer")
    uploaded = st.file_uploader("Choose an archive", type=["zip", "7z"])
    if uploaded is not None:
        if st.button("Save and extract uploaded archive", type="primary"):
            try:
                saved = DOWNLOAD_DIR / safe_filename(uploaded.name)
                saved.write_bytes(uploaded.getvalue())
                with st.spinner("Extracting archive..."):
                    folder, message = extract_archive(saved)
                st.success(message)
                st.write(f"Extracted folder: `{folder}`")
            except Exception as e:
                st.error(f"Extraction failed: {e}")

st.divider()
st.subheader("📁 Downloaded files")
downloads = all_files(DOWNLOAD_DIR)
if downloads:
    for file in downloads:
        with st.expander(file.name):
            st.write(f"Size: {file.stat().st_size / (1024*1024):.2f} MB")
            st.download_button("Download to this computer", data=file.read_bytes(), file_name=file.name, key=f"dl_{file.name}_{file.stat().st_mtime_ns}")
else:
    st.info("No files downloaded yet.")

st.subheader("🗂️ Extracted files")
extracted = all_files(EXTRACT_DIR)
if extracted:
    st.write(f"{len(extracted)} file(s) extracted.")
    for file in extracted[:200]:
        relative = file.relative_to(EXTRACT_DIR)
        st.write(f"`{relative}`")
        st.download_button("Download file", data=file.read_bytes(), file_name=file.name, key=f"ex_{relative}")
    if len(extracted) > 200:
        st.caption("Showing the first 200 files.")
    # Detect shapefile components by folder
    shp_files = [p for p in extracted if p.suffix.lower() == ".shp"]
    if shp_files:
        st.success(f"GIS check: found {len(shp_files)} .shp file(s). A shapefile usually also needs matching .shx, .dbf and preferably .prj files.")
        for shp in shp_files:
            siblings = {p.suffix.lower() for p in shp.parent.glob(shp.stem + ".*")}
            missing = {".shx", ".dbf"} - siblings
            st.write(f"**{shp.name}** — " + ("Missing: " + ", ".join(sorted(missing)) if missing else "Core shapefile components found."))
else:
    st.info("Extracted files will appear here.")

st.caption("Prototype version 1.0 • Runs on your own computer • Website scanning checks ordinary HTML links only.")
