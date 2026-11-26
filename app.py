from pathlib import Path
from urllib.parse import urljoin, urlparse
import re, zipfile, requests, streamlit as st
from bs4 import BeautifulSoup

ROOT = Path("extractor_workspace")
DOWNLOADS = ROOT / "downloads"
EXTRACTED = ROOT / "extracted"
DOWNLOADS.mkdir(parents=True, exist_ok=True)
EXTRACTED.mkdir(parents=True, exist_ok=True)
MAX_BYTES = 200 * 1024 * 1024

st.set_page_config(page_title="Universal File Extractor", page_icon="📂", layout="wide")
st.title("📂 Universal File Downloader & Extractor")
st.caption("WAYANAD LEWS data collection prototype")

def clean_name(value):
    value = Path(value.split("?")[0].split("#")[0]).name
    value = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", value).strip(" .")
    return value or "downloaded_file"

def get_filename(url, response):
    # Simple Content-Disposition parsing avoids the previous syntax error.
    header = response.headers.get("content-disposition", "")
    match = re.search(r'filename\s*=\s*"?([^";]+)', header, re.I)
    if match:
        return clean_name(match.group(1).strip().strip('"'))
    return clean_name(urlparse(url).path) or "downloaded_file"

def fetch(url):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Enter a complete public HTTP/HTTPS URL.")
    with requests.get(url, stream=True, timeout=25, headers={"User-Agent": "Mozilla/5.0"}) as response:
        response.raise_for_status()
        if int(response.headers.get("content-length", 0) or 0) > MAX_BYTES:
            raise ValueError("File exceeds the 200 MB download limit.")
        name = get_filename(url, response)
        target = DOWNLOADS / name
        stem, suffix, i = target.stem, target.suffix, 1
        while target.exists():
            target = DOWNLOADS / f"{stem}_{i}{suffix}"
            i += 1
        size = 0
        with target.open("wb") as output:
            for chunk in response.iter_content(128 * 1024):
                if chunk:
                    size += len(chunk)
                    if size > MAX_BYTES:
                        target.unlink(missing_ok=True)
                        raise ValueError("Download exceeded 200 MB.")
                    output.write(chunk)
    return target

def scan(url):
    response = requests.get(url, timeout=25, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    extensions = (".zip", ".7z", ".shp", ".gpkg", ".geojson", ".kml", ".kmz",
                  ".tif", ".tiff", ".pdf", ".csv", ".xlsx", ".json", ".xml")
    found = []
    for a in soup.find_all("a", href=True):
        link = urljoin(url, a["href"])
        if urlparse(link).path.lower().endswith(extensions):
            found.append(link)
    return list(dict.fromkeys(found))

def extract_zip(path):
    destination = (EXTRACTED / Path(path).stem).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as archive:
        total = sum(item.file_size for item in archive.infolist())
        if total > 500 * 1024 * 1024:
            raise ValueError("Archive expands beyond the 500 MB safety limit.")
        for item in archive.infolist():
            target = (destination / item.filename).resolve()
            if destination != target and destination not in target.parents:
                raise ValueError("Unsafe archive path blocked.")
        archive.extractall(destination)
    return destination

tab1, tab2, tab3 = st.tabs(["Find website files", "Direct download", "Upload & extract ZIP"])

with tab1:
    page = st.text_input("Public webpage URL", placeholder="https://example.gov.in/data")
    if st.button("Scan webpage"):
        try:
            st.session_state["links"] = scan(page)
        except Exception as error:
            st.error(str(error))
    links = st.session_state.get("links", [])
    if links:
        selected = st.multiselect("Select downloadable links", links)
        if st.button("Download selected"):
            for link in selected:
                try:
                    file = fetch(link)
                    st.success(f"Downloaded {file.name}")
                except Exception as error:
                    st.error(f"{link}: {error}")

with tab2:
    url = st.text_input("Direct file URL", placeholder="https://example.gov.in/data.zip")
    if st.button("Download file"):
        try:
            file = fetch(url)
            st.success(f"Downloaded: {file.name}")
        except Exception as error:
            st.error(str(error))

with tab3:
    uploaded = st.file_uploader("Choose a ZIP archive", type=["zip"])
    if uploaded and st.button("Extract ZIP"):
        try:
            target = DOWNLOADS / clean_name(uploaded.name)
            target.write_bytes(uploaded.getvalue())
            destination = extract_zip(target)
            st.success(f"Extracted into {destination}")
        except Exception as error:
            st.error(str(error))

st.divider()
st.subheader("Downloaded files")
for file in DOWNLOADS.iterdir():
    if file.is_file():
        st.download_button(f"Download {file.name}", file.read_bytes(), file_name=file.name)

st.subheader("Extracted files")
files = [p for p in EXTRACTED.rglob("*") if p.is_file()]
for file in files[:200]:
    st.download_button(f"Download {file.relative_to(EXTRACTED)}", file.read_bytes(),
                       file_name=file.name, key=str(file))
shapefiles = [p for p in files if p.suffix.lower() == ".shp"]
if shapefiles:
    st.success(f"Found {len(shapefiles)} shapefile(s). Check for matching .shx, .dbf and .prj files.")

st.info("Limitations: scans ordinary HTML links only; cannot bypass logins, CAPTCHA, paywalls or JavaScript-only portals. ZIP extraction is supported. Other downloaded files remain in their original format.")
