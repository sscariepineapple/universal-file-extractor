
import streamlit as st
import requests
import re
import io
import zipfile
from urllib.parse import urlparse, unquote
from bs4 import BeautifulSoup

st.set_page_config(
    page_title="WAYANAD LEWS - Data Finder",
    page_icon="🌧️",
    layout="wide"
)

HEADERS = {"User-Agent": "Mozilla/5.0"}
MAX_SIZE = 200 * 1024 * 1024

SOURCES = [
    ("Kerala SDMA", "https://sdma.kerala.gov.in/",
     "kerala disaster landslide hazard risk warning"),
    ("Wayanad District Administration", "https://wayanad.gov.in/",
     "wayanad disaster landslide reports maps"),
    ("Wayanad Disaster Management System",
     "https://sswyn.kerala.gov.in/",
     "wayanad rainfall disaster"),
    ("India Meteorological Department",
     "https://mausam.imd.gov.in/",
     "rainfall weather forecast warning"),
    ("NASA GPM IMERG", "https://gpm.nasa.gov/data/imerg",
     "satellite rainfall precipitation"),
    ("NASA Earthdata", "https://www.earthdata.nasa.gov/",
     "satellite elevation dem rainfall"),
    ("ISRO MOSDAC", "https://mosdac.gov.in/",
     "satellite rainfall weather"),
    ("ISRO Bhuvan", "https://bhuvan.nrsc.gov.in/",
     "gis shapefile boundary elevation"),
    ("Geological Survey of India", "https://www.gsi.gov.in/",
     "geology landslide susceptibility"),
    ("Copernicus Data Space", "https://dataspace.copernicus.eu/",
     "sentinel satellite imagery"),
    ("Open-Meteo", "https://open-meteo.com/",
     "rainfall weather forecast api")
]

FILE_EXTENSIONS = (
    ".zip", ".shp", ".geojson", ".json", ".gpkg",
    ".tif", ".tiff", ".kml", ".kmz", ".csv",
    ".nc", ".nc4", ".grib"
)


def search_public_web(query):
    url = "https://html.duckduckgo.com/html/"
    response = requests.post(
        url,
        data={"q": query},
        headers=HEADERS,
        timeout=20
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    results = []

    for item in soup.select(".result"):
        link = item.select_one(".result__a")
        snippet = item.select_one(".result__snippet")

        if not link:
            continue

        result_url = link.get("href", "")

        if not result_url.startswith("http"):
            continue

        results.append({
            "title": link.get_text(" ", strip=True),
            "url": result_url,
            "description": (
                snippet.get_text(" ", strip=True)
                if snippet else "Open the source for details."
            )
        })

    return results


def matching_sources(query):
    words = set(re.findall(r"[a-z0-9]+", query.lower()))
    matches = []

    for name, url, keywords in SOURCES:
        text = (name + " " + keywords).lower()
        score = sum(
            1 for word in words
            if len(word) > 2 and word in text
        )
        if score:
            matches.append((score, name, url, keywords))

    matches.sort(reverse=True)
    return matches


def direct_file(url):
    return urlparse(url).path.lower().endswith(FILE_EXTENSIONS)


def filename_from_url(url):
    name = unquote(urlparse(url).path.split("/")[-1])
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name)
    return name or "dataset"


def fetch_file(url):
    response = requests.get(
        url,
        headers=HEADERS,
        stream=True,
        timeout=30
    )
    response.raise_for_status()

    content = bytearray()

    for chunk in response.iter_content(256 * 1024):
        if not chunk:
            continue
        content.extend(chunk)
        if len(content) > MAX_SIZE:
            raise ValueError("File is larger than the 200 MB limit.")

    return bytes(content)


st.title("🌧️ WAYANAD LEWS")
st.subheader("Smart Disaster Data Finder & Downloader")

st.write(
    "Find public disaster, landslide, rainfall, GIS and "
    "satellite datasets for Wayanad and Kerala."
)

st.info(
    "Search results are discovered from public web pages. "
    "Some datasets require registration or separate approval."
)

language = st.selectbox(
    "Language / ഭാഷ",
    ["English", "മലയാളം"]
)

if language == "മലയാളം":
    label = "ഏത് ഡാറ്റയാണ് വേണ്ടത്?"
    placeholder = "ഉദാ: വയനാട് ഉരുൾപൊട്ടൽ ഷേപ്പ്ഫയൽ"
    button_label = "തിരയുക"
else:
    label = "What dataset do you need?"
    placeholder = "e.g. Wayanad 2024 landslide shapefile"
    button_label = "Search datasets"

with st.form("search_form"):
    query = st.text_input(label, placeholder=placeholder)
    submitted = st.form_submit_button(
        button_label,
        use_container_width=True
    )

if submitted:
    if not query.strip():
        st.warning("Enter a dataset name first.")
    else:
        st.session_state["query"] = query.strip()

if "query" in st.session_state:
    query = st.session_state["query"]

    st.divider()
    st.subheader("🔎 Dataset search results")

    st.write("Search:", query)

    with st.spinner("Searching public data sources..."):
        try:
            results = search_public_web(
                query + " Wayanad Kerala dataset shapefile download"
            )
            search_error = None
        except requests.RequestException as error:
            results = []
            search_error = str(error)

        sources = matching_sources(query)

    if search_error:
        st.warning(
            "Public web search could not be reached. "
            "Try again later or use the official portals below."
        )

    if results:
        st.success(f"Found {len(results)} public search results.")

        for index, result in enumerate(results):
            with st.container(border=True):
                st.markdown("**" + result["title"] + "**")
                st.write(result["description"])
                st.markdown("[Open source page](" + result["url"] + ")")

                if direct_file(result["url"]):
                    if st.button(
                        "Download dataset",
                        key="download_" + str(index)
                    ):
                        try:
                            with st.spinner("Downloading..."):
                                data = fetch_file(result["url"])

                            st.download_button(
                                "Save file",
                                data=data,
                                file_name=filename_from_url(result["url"]),
                                key="save_" + str(index)
                            )
                        except Exception as error:
                            st.error("Download failed: " + str(error))
                else:
                    st.caption(
                        "Webpage result. Check the page for its actual "
                        "dataset download."
                    )
    else:
        st.warning("No public web results were retrieved.")

    st.divider()
    st.subheader("🏛️ Relevant official data portals")

    if sources:
        for score, name, url, keywords in sources:
            with st.container(border=True):
                st.markdown("**" + name + "**")
                st.write(keywords)
                st.markdown("[Visit official portal](" + url + ")")
    else:
        for name, url, keywords in SOURCES:
            st.markdown("- [" + name + "](" + url + ")")

st.divider()
st.subheader("📁 Supported data formats")

st.write(
    "SHP | ZIP | GeoJSON | GPKG | GeoTIFF | TIFF | "
    "KML | KMZ | CSV | NetCDF | GRIB"
)

st.caption(
    "WAYANAD LEWS | Student prototype | "
    "Public data access only | Not an official warning system"
)
