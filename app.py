
import io
import json
import os
import re
import zipfile
from urllib.parse import urlparse

import requests
import streamlit as st

# ---------------------------------------------------------
# UNIVERSAL PROJECT DATA FINDER & DOWNLOADER
# ---------------------------------------------------------

st.set_page_config(
    page_title="Universal Project Data Finder",
    page_icon="🌍",
    layout="wide"
)

APP_TITLE = "Universal Project Data Finder"
HEADERS = {
    "User-Agent": "UniversalProjectDataFinder/1.0 (educational research)"
}
TIMEOUT = 25
MAX_DOWNLOAD_MB = 100

# ---------------------------------------------------------
# PROJECT CATEGORIES
# ---------------------------------------------------------

CATEGORIES = {
    "All project types": [],
    "Civil Engineering": [
        "concrete", "cement", "soil", "structure", "bridge",
        "road", "traffic", "construction", "building",
        "geotechnical", "pavement", "water resources"
    ],
    "Agriculture": [
        "crop", "agriculture", "soil moisture", "yield",
        "irrigation", "plant", "farming", "livestock"
    ],
    "Environment & Climate": [
        "rainfall", "climate", "temperature", "flood",
        "landslide", "drought", "weather", "environment",
        "water quality", "air quality"
    ],
    "GIS & Remote Sensing": [
        "satellite", "sentinel", "landsat", "dem",
        "shapefile", "geojson", "raster", "land use",
        "land cover", "elevation", "gis"
    ],
    "Computer Science & AI": [
        "machine learning", "artificial intelligence",
        "image classification", "computer vision",
        "deep learning", "text", "cybersecurity"
    ],
    "Health & Biology": [
        "health", "medical", "disease", "biology",
        "genomics", "public health", "clinical"
    ],
    "Transport & Urban Planning": [
        "traffic", "transport", "road safety",
        "urban", "population", "mobility", "city"
    ],
    "Research & Education": [
        "research", "paper", "publication", "education",
        "experiment", "survey", "thesis"
    ],
}

# ---------------------------------------------------------
# CURATED DATASET SOURCES
# Add more verified datasets here as the application grows.
# ---------------------------------------------------------

DATASETS = [
    {
        "title": "Wayanad 2022 Landslide Susceptibility Data",
        "provider": "Kerala State Disaster Management Authority",
        "description": "District-level landslide susceptibility data. Check the downloaded archive for included GIS layers and metadata.",
        "keywords": "wayanad kerala landslide susceptibility shapefile gis hazard",
        "coverage": "Wayanad, Kerala, India",
        "format": "ZIP (check contents)",
        "access": "Direct public download",
        "url": "https://sdma.kerala.gov.in/wp-content/uploads/2025/08/Wayanad.zip",
        "instructions": [
            "Open the download link.",
            "Save the ZIP file to your computer.",
            "Extract the ZIP file.",
            "Inspect the included files and metadata.",
            "Load supported GIS layers in QGIS."
        ],
        "limitations": "Confirm the dataset date, coordinate reference system, scale and methodology from its metadata before analysis."
    },
    {
        "title": "Kerala Landslide Susceptibility Map",
        "provider": "Kerala State Disaster Management Authority",
        "description": "Published landslide susceptibility map for Kerala districts.",
        "keywords": "kerala landslide susceptibility hazard map wayanad pdf",
        "coverage": "Kerala, India",
        "format": "PDF",
        "access": "Direct public download",
        "url": "https://sdma.kerala.gov.in/wp-content/uploads/2025/06/Landslide_Susceptibility_Zones_Districts_FINAL.pdf",
        "instructions": [
            "Open the PDF link.",
            "Download the map.",
            "Check the map legend, scale and publication date.",
            "Use it as a reference map, not as a substitute for raw GIS data."
        ],
        "limitations": "A PDF map is not automatically a GIS shapefile."
    },
    {
        "title": "Meppadi Landslide Post Disaster Needs Assessment",
        "provider": "Kerala State Disaster Management Authority",
        "description": "Post-disaster assessment report relating to the Meppadi landslide.",
        "keywords": "meppadi wayanad landslide pdna damage report disaster",
        "coverage": "Meppadi, Wayanad, Kerala, India",
        "format": "PDF",
        "access": "Direct public download",
        "url": "https://sdma.kerala.gov.in/wp-content/uploads/2025/10/Meppadi-Landslide-PDNA_final_new1-2_compressed-compressed.pdf",
        "instructions": [
            "Open the report.",
            "Download the PDF.",
            "Review the damage assessment, affected areas and recommendations.",
            "Record the report title and issuing organisation in your references."
        ],
        "limitations": "Report data may not be supplied as editable GIS layers."
    },
    {
        "title": "NASA Global Precipitation Measurement - IMERG",
        "provider": "NASA",
        "description": "Satellite-derived precipitation estimates for rainfall analysis.",
        "keywords": "nasa gpm imerg rainfall precipitation rain time series climate",
        "coverage": "Global",
        "format": "HDF5, NetCDF and other product-dependent formats",
        "access": "Dataset-specific access; some services require Earthdata login",
        "url": "https://gpm.nasa.gov/data/imerg",
        "instructions": [
            "Open the NASA GPM IMERG page.",
            "Choose the required IMERG product and time period.",
            "Follow the product's data access instructions.",
            "Create or use a NASA Earthdata Login if required.",
            "Download the selected granules and inspect their metadata."
        ],
        "limitations": "Satellite rainfall estimates are not the same as local rain-gauge observations and may have processing latency."
    },
    {
        "title": "Copernicus Data Space Browser",
        "provider": "European Union Copernicus Programme",
        "description": "Search and access Sentinel satellite imagery and other Earth observation products.",
        "keywords": "copernicus sentinel satellite imagery landsat remote sensing land cover",
        "coverage": "Global",
        "format": "Product-dependent raster and image formats",
        "access": "Free account for many services; service-specific authentication may apply",
        "url": "https://dataspace.copernicus.eu/browser/",
        "instructions": [
            "Open the Copernicus Browser.",
            "Register or sign in if requested.",
            "Select the area of interest.",
            "Choose the satellite collection and date range.",
            "Apply cloud-cover or other filters if available.",
            "Preview and download an available product."
        ],
        "limitations": "Available products, formats and download methods depend on the selected service."
    },
    {
        "title": "Wayanad District Official Portal",
        "provider": "District Administration, Wayanad",
        "description": "Official district portal for notices, reports, public information and district resources.",
        "keywords": "wayanad district government reports notices disaster population",
        "coverage": "Wayanad, Kerala, India",
        "format": "Portal; file formats vary",
        "access": "Public portal",
        "url": "https://wayanad.gov.in/",
        "instructions": [
            "Open the official district portal.",
            "Check the notices, documents and department sections.",
            "Search for the relevant report or dataset.",
            "Download the file if it is publicly provided."
        ],
        "limitations": "Not every document on the portal is a machine-readable dataset."
    },
    {
        "title": "Kerala State Disaster Management Authority",
        "provider": "KSDMA",
        "description": "Official disaster management resources, reports, hazard information and public advisories.",
        "keywords": "kerala ksdma disaster landslide flood hazard report data",
        "coverage": "Kerala, India",
        "format": "Portal; formats vary",
        "access": "Public portal; individual resources may have conditions",
        "url": "https://sdma.kerala.gov.in/",
        "instructions": [
            "Open the KSDMA website.",
            "Search the relevant hazard or district.",
            "Open the resource or report.",
            "Check whether a downloadable file is provided."
        ],
        "limitations": "A portal page does not guarantee that raw data or shapefiles are available."
    },
    {
        "title": "Bhuvan - Indian Geo Platform",
        "provider": "ISRO / NRSC",
        "description": "Indian geospatial platform with satellite imagery and thematic information.",
        "keywords": "bhuvan isro nrsc india gis satellite land use land cover",
        "coverage": "India",
        "format": "Service-dependent",
        "access": "Portal and service-specific access",
        "url": "https://bhuvan.nrsc.gov.in/",
        "instructions": [
            "Open Bhuvan.",
            "Choose the relevant thematic or geospatial service.",
            "Select the area and layer.",
            "Check the service's download or data access options."
        ],
        "limitations": "Not every displayed layer is available as a downloadable file."
    },
]

# ---------------------------------------------------------
# API DIRECTORY
# Authentication types are deliberately distinguished.
# ---------------------------------------------------------

API_CATALOGUE = [
    {
        "name": "NASA Earthdata CMR Search API",
        "provider": "NASA",
        "purpose": "Search Earth science datasets and granules.",
        "keywords": "nasa earthdata rainfall climate satellite imerg land atmosphere",
        "auth": "Public metadata search; Earthdata Login/token may be required for protected downloads.",
        "register": "https://urs.earthdata.nasa.gov/",
        "docs": "https://cmr.earthdata.nasa.gov/search/site/docs/search/api.html",
        "endpoint": "https://cmr.earthdata.nasa.gov/search/collections",
        "steps": [
            "Search collections using the CMR API.",
            "Choose the required dataset collection.",
            "Search its granules for the required dates and location.",
            "Use Earthdata Login if the selected download requires authentication."
        ]
    },
    {
        "name": "Copernicus Data Space STAC API",
        "provider": "Copernicus",
        "purpose": "Search satellite imagery collections and products.",
        "keywords": "copernicus sentinel satellite imagery stac remote sensing",
        "auth": "Public catalogue discovery; account/OAuth2 may be required for protected services and downloads.",
        "register": "https://dataspace.copernicus.eu/",
        "docs": "https://documentation.dataspace.copernicus.eu/APIs/STAC.html",
        "endpoint": "https://stac.dataspace.copernicus.eu/v1/",
        "steps": [
            "Open the STAC API documentation.",
            "Inspect available collections.",
            "Search the selected collection and area.",
            "Use the documented authentication flow if the product service requires it."
        ]
    },
    {
        "name": "Copernicus OData Catalogue API",
        "provider": "Copernicus",
        "purpose": "Search product metadata and access satellite products.",
        "keywords": "copernicus odata sentinel download satellite",
        "auth": "Catalogue discovery is available; product download may require account authentication.",
        "register": "https://dataspace.copernicus.eu/",
        "docs": "https://documentation.dataspace.copernicus.eu/APIs.html",
        "endpoint": "https://catalogue.dataspace.copernicus.eu/odata/v1/Products",
        "steps": [
            "Read the OData API documentation.",
            "Search products using collection, date and location filters.",
            "Check product identifiers and download availability.",
            "Authenticate when required by the download service."
        ]
    },
    {
        "name": "USGS ScienceBase API",
        "provider": "United States Geological Survey",
        "purpose": "Search scientific datasets, reports and geospatial resources.",
        "keywords": "usgs geology earthquake water elevation sciencebase research",
        "auth": "Public item search; editing or restricted resources may need permissions.",
        "register": "https://www.usgs.gov/",
        "docs": "https://www.usgs.gov/sciencebase-instructions-and-documentation/api-and-web-services",
        "endpoint": "https://www.sciencebase.gov/catalog/items",
        "steps": [
            "Search ScienceBase for a subject or dataset.",
            "Open the item record.",
            "Inspect attached files and metadata.",
            "Download available public files."
        ]
    },
    {
        "name": "NASA Open APIs",
        "provider": "NASA",
        "purpose": "Access selected NASA services such as astronomy and other developer APIs.",
        "keywords": "nasa api space astronomy earth developer",
        "auth": "Many services use a NASA API key. This key is not an Earthdata Login and does not unlock every NASA dataset.",
        "register": "https://api.nasa.gov/",
        "docs": "https://api.nasa.gov/",
        "endpoint": "Service-specific",
        "steps": [
            "Open the NASA API portal.",
            "Request a developer API key if the selected API requires one.",
            "Read the documentation for that specific service.",
            "Use the key only with the API for which it is intended."
        ]
    },
    {
        "name": "India Open Government Data Portal",
        "provider": "Government of India",
        "purpose": "Discover Indian government datasets and API resources.",
        "keywords": "india government data agriculture population transport health rainfall",
        "auth": "Depends on the dataset/API; some API resources require a registered API key.",
        "register": "https://data.gov.in/",
        "docs": "https://data.gov.in/",
        "endpoint": "Dataset-specific",
        "steps": [
            "Search the portal for a dataset.",
            "Open the dataset record.",
            "Check its resources and API availability.",
            "Follow the portal's registration and API key instructions if required."
        ]
    },
    {
        "name": "IMD API Platform",
        "provider": "India Meteorological Department",
        "purpose": "Weather observations, forecasts, warnings and meteorological information.",
        "keywords": "imd india weather rainfall forecast temperature warning",
        "auth": "Registration and access conditions depend on the service. Some registration categories may require an eligible institutional email.",
        "register": "https://api.imd.gov.in/public/register.php",
        "docs": "https://api.imd.gov.in/public/index.php",
        "endpoint": "Service-specific",
        "steps": [
            "Open the IMD API portal.",
            "Read the registration requirements.",
            "Check whether your user category is eligible.",
            "Register using the required details.",
            "Follow the portal's instructions for API access."
        ]
    },
]

# ---------------------------------------------------------
# COMMON HELPERS
# ---------------------------------------------------------

def safe_get(url, params=None, headers=None):
    try:
        response = requests.get(
            url,
            params=params,
            headers={**HEADERS, **(headers or {})},
            timeout=TIMEOUT
        )
        response.raise_for_status()
        return response
    except requests.RequestException as exc:
        st.warning(f"Could not access this source right now: {exc}")
        return None


def words(text):
    return set(re.findall(r"[a-zA-Z0-9]+", (text or "").lower()))


def relevance(query, text):
    q = words(query)
    t = words(text)
    if not q:
        return 0
    return len(q.intersection(t))


def show_dataset(item, index):
    with st.expander(f"📁 {item.get('title', 'Dataset')}"):
        st.write("**Provider:**", item.get("provider", "Not specified"))
        st.write("**Description:**", item.get("description", "Not specified"))
        st.write("**Coverage:**", item.get("coverage", "Not specified"))
        st.write("**Format:**", item.get("format", "Not specified"))
        st.write("**Access:**", item.get("access", "Check provider"))

        if item.get("url"):
            st.link_button("Open source / download", item["url"])

        if item.get("instructions"):
            st.markdown("**How to obtain this data**")
            for step_no, step in enumerate(item["instructions"], 1):
                st.write(f"{step_no}. {step}")

        if item.get("limitations"):
            st.info("Important: " + item["limitations"])


def show_api(api):
    with st.expander(f"🔌 {api['name']}"):
        st.write("**Provider:**", api["provider"])
        st.write("**Purpose:**", api["purpose"])
        st.write("**Authentication:**", api["auth"])
        st.code(api["endpoint"], language="text")
        st.link_button("Registration / provider portal", api["register"])
        st.link_button("API documentation", api["docs"])
        st.markdown("**Steps to access**")
        for i, step in enumerate(api["steps"], 1):
            st.write(f"{i}. {step}")


# ---------------------------------------------------------
# LIVE DATA SEARCH: NASA EARTHDATA CMR
# ---------------------------------------------------------

def search_nasa_cmr(query, limit=10):
    url = "https://cmr.earthdata.nasa.gov/search/collections"
    params = {
        "keyword": query,
        "page_size": limit,
        "sort_key": "score",
        "pretty": "true"
    }
    response = safe_get(url, params=params)
    if not response:
        return []

    try:
        data = response.json()
        entries = data.get("feed", {}).get("entry", [])
        results = []

        for entry in entries:
            results.append({
                "title": entry.get("title", "NASA dataset"),
                "provider": "NASA Earthdata / CMR",
                "description": entry.get("summary", "NASA Earth science collection."),
                "coverage": "Check collection metadata",
                "format": "Collection-specific",
                "access": "Check Earthdata access conditions",
                "url": entry.get("links", [{}])[0].get(
                    "href", "https://search.earthdata.nasa.gov/"
                ),
                "instructions": [
                    "Open the collection record.",
                    "Review spatial and temporal coverage.",
                    "Check the available granules.",
                    "Use Earthdata Login if the download requires authentication."
                ],
                "limitations": "A collection result is metadata, not necessarily a direct file download."
            })
        return results
    except (ValueError, TypeError, AttributeError):
        return []


# ---------------------------------------------------------
# LIVE DATA SEARCH: COPERNICUS STAC COLLECTIONS
# ---------------------------------------------------------

def search_copernicus(query, limit=10):
    url = "https://stac.dataspace.copernicus.eu/v1/collections"
    response = safe_get(url)
    if not response:
        return []

    try:
        data = response.json()
        collections = data.get("collections", [])
        q = words(query)
        results = []

        for collection in collections:
            title = collection.get("title") or collection.get("id", "")
            description = collection.get("description", "")
            keywords = " ".join(collection.get("keywords", []))
            searchable = f"{title} {description} {keywords} {collection.get('id', '')}"

            if relevance(query, searchable) > 0 or not q:
                results.append({
                    "title": title,
                    "provider": "Copernicus Data Space",
                    "description": description or "Earth observation collection.",
                    "coverage": "Check collection metadata",
                    "format": "Product-specific",
                    "access": "Catalogue discovery is public; downloads may require authentication",
                    "url": "https://browser.stac.dataspace.copernicus.eu/",
                    "instructions": [
                        "Open the Copernicus STAC Browser.",
                        "Search for this collection.",
                        "Choose the required area and date range.",
                        "Check available products and download conditions."
                    ],
                    "limitations": "This is a collection match, not a confirmed downloadable scene."
                })

            if len(results) >= limit:
                break
        return results
    except (ValueError, TypeError, AttributeError):
        return []


# ---------------------------------------------------------
# LIVE DATA SEARCH: USGS SCIENCEBASE
# ---------------------------------------------------------

def search_usgs(query, limit=10):
    url = "https://www.sciencebase.gov/catalog/items"
    params = {
        "q": query,
        "format": "json",
        "max": limit
    }
    response = safe_get(url, params=params)
    if not response:
        return []

    try:
        data = response.json()
        items = data.get("items", [])
        results = []

        for item in items:
            item_id = item.get("id", "")
            results.append({
                "title": item.get("title", "USGS item"),
                "provider": "USGS ScienceBase",
                "description": item.get("summary", "USGS ScienceBase catalogue record."),
                "coverage": "Check item metadata",
                "format": "Check attached files",
                "access": "Check item access conditions",
                "url": (
                    f"https://www.sciencebase.gov/catalog/item/{item_id}"
                    if item_id else "https://www.sciencebase.gov/"
                ),
                "instructions": [
                    "Open the ScienceBase item.",
                    "Review the description and metadata.",
                    "Inspect the attached files section.",
                    "Download a public file if one is available."
                ],
                "limitations": "Some catalogue records do not contain downloadable attachments."
            })
        return results
    except (ValueError, TypeError, AttributeError):
        return []


# ---------------------------------------------------------
# SEARCH AND DOWNLOAD A PUBLIC FILE
# ---------------------------------------------------------

def download_from_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        st.error("Only HTTP or HTTPS download links are supported.")
        return

    if not parsed.netloc:
        st.error("Invalid download address.")
        return

    try:
        with st.spinner("Retrieving file..."):
            response = requests.get(
                url,
                headers=HEADERS,
                timeout=60,
                stream=True
            )
            response.raise_for_status()

            content_length = response.headers.get("content-length")
            if content_length and int(content_length) > MAX_DOWNLOAD_MB * 1024 * 1024:
                st.error(f"File is larger than the {MAX_DOWNLOAD_MB} MB app limit.")
                return

            content = bytearray()
            for chunk in response.iter_content(chunk_size=1024 * 256):
                if chunk:
                    content.extend(chunk)
                    if len(content) > MAX_DOWNLOAD_MB * 1024 * 1024:
                        st.error(f"File exceeded the {MAX_DOWNLOAD_MB} MB app limit.")
                        return

        filename = os.path.basename(parsed.path) or "downloaded_file"
        st.success(f"Retrieved: {filename}")
        st.download_button(
            "⬇️ Save downloaded file",
            data=bytes(content),
            file_name=filename,
            mime=response.headers.get("content-type", "application/octet-stream")
        )

    except requests.RequestException as exc:
        st.error(f"Download failed: {exc}")
        st.write("The provider may require login, a different download procedure or an authenticated API.")


# ---------------------------------------------------------
# ZIP INSPECTOR AND SAFE EXTRACTOR
# ---------------------------------------------------------

def zip_tools():
    st.subheader("ZIP file inspector and extractor")
    uploaded = st.file_uploader(
        "Upload a ZIP archive",
        type=["zip"],
        key="zip_upload"
    )

    if not uploaded:
        st.caption("Upload a ZIP file to inspect its contents and extract selected files.")
        return

    try:
        archive = zipfile.ZipFile(uploaded)
        entries = [
            item for item in archive.infolist()
            if not item.is_dir()
            and not item.filename.startswith("/")
            and ".." not in item.filename.replace("\\", "/").split("/")
        ]

        if not entries:
            st.warning("No safe files were found in this ZIP archive.")
            return

        names = [item.filename for item in entries]
        st.write(f"Found {len(names)} files.")
        selected = st.multiselect(
            "Choose files to extract",
            names,
            default=names[:1]
        )

        for filename in selected:
            info = archive.getinfo(filename)
            if info.file_size > MAX_DOWNLOAD_MB * 1024 * 1024:
                st.warning(f"Skipped {filename}: larger than the app limit.")
                continue

            data = archive.read(filename)
            st.download_button(
                f"⬇️ Extract {filename}",
                data=data,
                file_name=os.path.basename(filename) or "extracted_file",
                key=f"extract_{filename}"
            )

    except (zipfile.BadZipFile, OSError, RuntimeError) as exc:
        st.error(f"Could not read this ZIP archive: {exc}")


# ---------------------------------------------------------
# USER INTERFACE
# ---------------------------------------------------------

st.title("🌍 Universal Project Data Finder & Downloader")
st.caption(
    "Discover project datasets, official data portals, APIs and downloadable files."
)

with st.sidebar:
    st.header("Settings")
    language = st.selectbox("Interface language", ["English", "മലയാളം"])
    category = st.selectbox("Project category", list(CATEGORIES.keys()))
    st.divider()
    st.write("**Supported project areas**")
    st.write("Civil • Agriculture • Environment • GIS • AI • Health • Transport • Research")
    st.caption("The search sources and available data depend on each provider.")

tabs = st.tabs([
    "🔎 Dataset Finder",
    "🔌 API Finder",
    "⬇️ Download a File",
    "🗂️ ZIP Extractor",
    "📘 How to Use"
])

# ---------------------------------------------------------
# TAB 1: DATASET FINDER
# ---------------------------------------------------------

with tabs[0]:
    st.header("Find datasets for your project")
    query = st.text_input(
        "Describe the data you need",
        placeholder="Example: rainfall data for Wayanad from 2020 to 2026"
    )

    selected_format = st.multiselect(
        "Preferred file formats",
        ["CSV", "XLSX", "PDF", "ZIP", "SHP", "GeoJSON", "TIFF", "NetCDF", "JSON", "Any"],
        default=["Any"]
    )

    live_search = st.checkbox("Search live online catalogues", value=True)

    if st.button("Search datasets", type="primary", key="dataset_search"):
        if not query.strip():
            st.warning("Enter a dataset requirement first.")
        else:
            results = []

            # Curated sources
            for item in DATASETS:
                category_terms = CATEGORIES.get(category, [])
                text = (
                    item["title"] + " " + item["description"] + " "
                    + item["keywords"] + " " + item["provider"]
                )
                score = relevance(query, text)

                if category_terms:
                    if not any(term in text.lower() for term in category_terms):
                        continue

                if score > 0:
                    results.append((score + 2, item))

            # Live catalogues
            if live_search:
                with st.spinner("Searching live catalogues..."):
                    live_results = []
                    live_results.extend(search_nasa_cmr(query))
                    live_results.extend(search_copernicus(query))
                    live_results.extend(search_usgs(query))

                    for item in live_results:
                        score = relevance(
                            query,
                            item.get("title", "") + " " + item.get("description", "")
                        )
                        results.append((score + 1, item))

            # Sort and display
            results.sort(key=lambda x: x[0], reverse=True)

            # Remove duplicate titles
            unique = []
            seen = set()
            for score, item in results:
                title_key = item.get("title", "").strip().lower()
                if title_key and title_key not in seen:
                    seen.add(title_key)
                    unique.append(item)

            st.session_state["dataset_results"] = unique
            st.session_state["dataset_query"] = query

    if "dataset_results" in st.session_state:
        results = st.session_state["dataset_results"]
        st.write(f"**Results found: {len(results)}**")

        if not results:
            st.info(
                "No matching result was found in the currently connected catalogues. "
                "Try a shorter search phrase, a different keyword or another category."
            )
        else:
            for index, item in enumerate(results):
                show_dataset(item, index)

# ---------------------------------------------------------
# TAB 2: API FINDER
# ---------------------------------------------------------

with tabs[1]:
    st.header("Find APIs and learn how to get access")
    api_query = st.text_input(
        "What data or API do you need?",
        placeholder="Example: free rainfall API for India"
    )

    if st.button("Search APIs", type="primary", key="api_search"):
        if not api_query.strip():
            st.warning("Enter what you need an API for.")
        else:
            matches = []
            for api in API_CATALOGUE:
                text = (
                    api["name"] + " " + api["purpose"] + " "
                    + api["keywords"] + " " + api["provider"]
                )
                score = relevance(api_query, text)
                if score > 0:
                    matches.append((score, api))

            matches.sort(key=lambda x: x[0], reverse=True)
            st.session_state["api_results"] = [x[1] for x in matches]

    if "api_results" in st.session_state:
        api_results = st.session_state["api_results"]
        st.write(f"**Matching API resources: {len(api_results)}**")
        if not api_results:
            st.info(
                "No exact match in the current API directory. "
                "Try a broader keyword such as rainfall, satellite, population or geology."
            )
        for api in api_results:
            show_api(api)

    st.divider()
    st.subheader("Important: API keys are not all the same")
    st.markdown(
        """
        - **API key:** A provider-issued key for a particular service.
        - **Account login:** A user account used to access a provider's services.
        - **OAuth/token:** A time-limited access credential.
        - **No authentication:** Some public catalogue searches need no key.
        
        A NASA developer key does not automatically provide access to NASA Earthdata.
        Never publish passwords, tokens or API keys in a public GitHub repository.
        """
    )

# ---------------------------------------------------------
# TAB 3: DIRECT DOWNLOAD
# ---------------------------------------------------------

with tabs[2]:
    st.header("Download a public file")
    st.write(
        "Paste a direct public file URL. This tool retrieves the file "
        "and provides a save button if the provider permits access."
    )
    download_url = st.text_input(
        "Direct file URL",
        placeholder="https://example.org/data/file.zip"
    )

    if st.button("Retrieve file", type="primary"):
        if not download_url.strip():
            st.warning("Paste a file URL first.")
        else:
            download_from_url(download_url.strip())

    st.caption(
        f"Maximum retrieval size: {MAX_DOWNLOAD_MB} MB. "
        "Login-protected pages and interactive download portals may not work as direct URLs."
    )

# ---------------------------------------------------------
# TAB 4: ZIP EXTRACTOR
# ---------------------------------------------------------

with tabs[3]:
    zip_tools()

# ---------------------------------------------------------
# TAB 5: HOW TO USE
# ---------------------------------------------------------

with tabs[4]:
    st.header("How to use this application")

    st.markdown(
        """
        ### 1. Search for a dataset
        Enter a natural-language requirement. Include the subject, location,
        time period and file format if known.

        ### 2. Review the results
        Check the provider, coverage, file type, source and access conditions.
        A catalogue record is not always a downloadable file.

        ### 3. Follow the acquisition procedure
        If a direct public file is available, open its link. If registration
        or authentication is required, use the provider's official instructions.

        ### 4. Find APIs
        Search the API Finder for a provider and review the authentication type,
        registration page, endpoint and documentation.

        ### 5. Download and extract
        Use the direct downloader for public file URLs. Use the ZIP Extractor
        to inspect and extract files from a ZIP archive.

        ### 6. Verify before using in a project
        Always check the source, publication date, spatial coverage, units,
        coordinate reference system, methodology and licence.
        """
    )

    st.warning(
        "This is a data-discovery prototype. It cannot guarantee that every "
        "website, private dataset or login-protected file can be accessed automatically."
    )

st.divider()
st.caption(
    "Universal Project Data Finder | Educational prototype | "
    "Always verify data with the original provider."
)
