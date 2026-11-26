
import streamlit as st
import requests
import re
import zipfile
import io
from urllib.parse import urlparse, unquote

st.set_page_config(
    page_title="WAYANAD LEWS Data Access",
    page_icon="🌧️",
    layout="wide"
)

st.title("🌧️ WAYANAD LEWS")
st.subheader("Smart Disaster Data Finder and Access Assistant")

st.write(
    "Search for a dataset, find its source, follow the download "
    "procedure, and download publicly accessible files."
)

st.info(
    "This application guides users to authentic data sources. "
    "It does not bypass registration, login or restricted access."
)

DATASETS = [
    {
        "name": "Wayanad rainfall station data",
        "keywords": ["rainfall", "rain", "station", "meppadi", "dmsuite"],
        "source": "Wayanad Disaster Management Suite (DDMA)",
        "url": "https://sswyn.kerala.gov.in/",
        "format": "Dashboard information; downloadable time series not guaranteed",
        "access": "Public dashboard",
        "steps": [
            "Open the Wayanad DMSuite portal.",
            "Find the LSG-wise Rainfall Map for Wayanad.",
            "Check rainfall values for Meppadi and other local bodies.",
            "Inspect the highest rainfall stations section.",
            "Record the displayed value, date and time of observation.",
            "For historical station-wise time series or raw CSV files, "
            "contact DDMA Wayanad and request the data."
        ],
        "note": "The portal displays rainfall information from Wayanad rain stations. "
                "Do not assume the dashboard itself provides a CSV download."
    },
    {
        "name": "NASA GPM IMERG rainfall",
        "keywords": ["nasa", "gpm", "imerg", "rainfall", "precipitation"],
        "source": "NASA Global Precipitation Measurement",
        "url": "https://gpm.nasa.gov/data/imerg",
        "format": "GeoTIFF, HDF5, NetCDF and other products",
        "access": "Some download routes require free registration",
        "steps": [
            "Open the NASA IMERG data page.",
            "Choose Early, Late or Final Run.",
            "For near-real-time applications, investigate Early or Late Run.",
            "For research, use Final Run when its longer processing delay is acceptable.",
            "Open the GPM Data Directory or NASA Giovanni.",
            "Select the required date range and rainfall product.",
            "Choose the required file format and download.",
            "For PPS downloads, register for the required NASA data access."
        ],
        "note": "Early Run has lower latency; Final Run is more suitable for "
                "research requiring the higher-quality research product. "
                "Check product units and processing latency."
    },
    {
        "name": "Copernicus Sentinel satellite imagery",
        "keywords": ["copernicus", "sentinel", "satellite", "imagery", "change detection"],
        "source": "Copernicus Data Space Browser",
        "url": "https://dataspace.copernicus.eu/browser/",
        "format": "Satellite products and image exports including GeoTIFF",
        "access": "Free account required for browser use",
        "steps": [
            "Open Copernicus Browser.",
            "Create a free account and sign in.",
            "Search for Wayanad or move the map to the study area.",
            "Draw an Area of Interest around Meppadi.",
            "Select the Sentinel collection and date range.",
            "Inspect available satellite scenes.",
            "Select the required scene.",
            "Use the download option to obtain the product or selected image.",
            "For GIS analysis, choose suitable analytical export options."
        ],
        "note": "Choose suitable dates before and after the landslide "
                "for change detection. Check cloud cover and product type."
    },
    {
        "name": "ISRO Bhuvan GIS data",
        "keywords": ["bhuvan", "isro", "boundary", "gis", "landuse", "soil"],
        "source": "ISRO Bhuvan Geoportal",
        "url": "https://bhuvan.nrsc.gov.in/",
        "format": "Depends on the selected dataset and its access conditions",
        "access": "Some information is view-only; permissions may apply",
        "steps": [
            "Open the Bhuvan Geoportal.",
            "Open the relevant thematic or GIS application.",
            "Find the required theme, such as land use, terrain or boundaries.",
            "Select the relevant geographic area.",
            "Inspect the available layers and metadata.",
            "Look for an official download or data-request option.",
            "Check the terms and permissions before downloading or reusing data.",
            "If the layer is view-only, contact the data provider for an authorised copy."
        ],
        "note": "Do not assume every visible Bhuvan layer can be downloaded "
                "as a shapefile."
    },
    {
        "name": "Geological and landslide information",
        "keywords": ["geology", "landslide", "gsi", "susceptibility", "hazard"],
        "source": "Geological Survey of India",
        "url": "https://www.gsi.gov.in/",
        "format": "Reports, maps and other available products",
        "access": "Depends on the specific product",
        "steps": [
            "Open the Geological Survey of India website.",
            "Search for landslide, Wayanad, Meppadi or Kerala publications.",
            "Open the relevant report or map.",
            "Check the publication date, map scale and study coverage.",
            "Download publicly available reports.",
            "If a GIS vector file is not provided, contact GSI to ask "
            "whether an authorised digital dataset is available."
        ],
        "note": "A PDF landslide map is not the same as a GIS shapefile."
    },
    {
        "name": "Wayanad district disaster reports",
        "keywords": ["wayanad", "district", "report", "2024", "disaster"],
        "source": "Wayanad District Administration",
        "url": "https://wayanad.gov.in/",
        "format": "Public reports and documents where available",
        "access": "Public website",
        "steps": [
            "Open the Wayanad District Administration website.",
            "Check notices, documents and disaster-management sections.",
            "Search for the 2024 landslide event and Meppadi.",
            "Open relevant official reports.",
            "Download available PDF documents.",
            "Check whether the report contains maps, event dates, affected "
            "locations or casualty and damage information.",
            "Contact the district administration or DDMA for raw GIS data "
            "if it is not published."
        ],
        "note": "Official reports may support event validation, but may not "
                "contain downloadable GIS layers."
    }
]

st.divider()

language = st.selectbox(
    "Language / ഭാഷ",
    ["English", "മലയാളം"]
)

if language == "മലയാളം":
    st.caption("ആവശ്യമായ ഡാറ്റയുടെ പേര് നൽകി തിരയുക.")
    search_label = "ഏത് ഡാറ്റയാണ് വേണ്ടത്?"
    search_placeholder = "ഉദാ: വയനാട് മഴയുടെ വിവരങ്ങൾ"
    search_button = "ഡാറ്റ തിരയുക"
else:
    search_label = "What dataset do you need?"
    search_placeholder = "e.g. Wayanad 2024 landslide shapefile"
    search_button = "Find dataset"

with st.form("dataset_form"):
    query = st.text_input(search_label, placeholder=search_placeholder)
    submitted = st.form_submit_button(
        search_button,
        use_container_width=True
    )

if submitted:
    st.session_state["query"] = query.strip()

if st.session_state.get("query"):
    query = st.session_state["query"].lower()
    words = set(re.findall(r"[a-z0-9]+", query))

    matches = []

    for dataset in DATASETS:
        searchable = (
            dataset["name"] + " " +
            dataset["source"] + " " +
            " ".join(dataset["keywords"])
        ).lower()

        score = sum(
            1 for word in words
            if len(word) > 2 and word in searchable
        )

        if score > 0:
            matches.append((score, dataset))

    matches.sort(key=lambda x: x[0], reverse=True)

    st.divider()
    st.subheader("Matching data sources")

    if matches:
        for score, dataset in matches:
            with st.expander(dataset["name"], expanded=True):
                st.write("**Provider:**", dataset["source"])
                st.write("**Available formats:**", dataset["format"])
                st.write("**Access:**", dataset["access"])

                st.markdown(
                    f"[OPEN DATA SOURCE ↗]({dataset['url']})"
                )

                st.markdown("### Procedure to obtain the data")

                for number, step in enumerate(dataset["steps"], 1):
                    st.write(f"{number}. {step}")

                st.warning(dataset["note"])

    else:
        st.warning(
            "No exact guide found. Try searching for rainfall, "
            "IMERG, Sentinel, Bhuvan, geology, landslide or Wayanad."
        )

        st.markdown("### Official data portals")
        for dataset in DATASETS:
            st.markdown(
                f"- [{dataset['source']}]({dataset['url']})"
            )

st.divider()

st.subheader("📥 Download a publicly accessible file")

st.write(
    "If you have the direct URL of a public dataset file, "
    "paste it here. The application will attempt to download it."
)

file_url = st.text_input(
    "Direct file URL",
    placeholder="Paste a public ZIP, GeoTIFF, CSV or GeoJSON URL"
)

if st.button("Fetch file"):
    if not file_url.startswith("https://"):
        st.error("Please enter a valid HTTPS file URL.")
    else:
        try:
            response = requests.get(
                file_url,
                timeout=30,
                stream=True,
                headers={"User-Agent": "Mozilla/5.0"}
            )
            response.raise_for_status()

            content = bytearray()

            for chunk in response.iter_content(256 * 1024):
                if chunk:
                    content.extend(chunk)
                if len(content) > MAX_SIZE:
                    raise ValueError("File exceeds the 200 MB limit.")

            filename = unquote(
                urlparse(file_url).path.split("/")[-1]
            )
            filename = re.sub(r"[^A-Za-z0-9._-]", "_", filename)

            if not filename:
                filename = "dataset_download"

            st.success("File retrieved successfully.")

            st.download_button(
                "⬇️ Download dataset",
                data=bytes(content),
                file_name=filename,
                mime="application/octet-stream"
            )

            if filename.lower().endswith(".zip"):
                with zipfile.ZipFile(io.BytesIO(content)) as archive:
                    names = archive.namelist()
                    st.write("Files inside ZIP:")
                    for name in names[:100]:
                        st.write("- " + name)

                    st.caption(
                        "The ZIP contents are listed here. "
                        "Download the ZIP and extract it to use the files."
                    )

        except Exception as error:
            st.error(
                "Could not retrieve this file. The source may require "
                "login, block automated downloads, or use a non-direct URL. "
                + str(error)
            )

st.divider()

st.subheader("🗺️ After downloading: use the data in QGIS")

st.markdown("""
1. Download the dataset to your computer.
2. If it is a ZIP file, right-click and select **Extract All**.
3. Open QGIS.
4. Select **Layer → Add Layer → Add Vector Layer** for SHP, GeoJSON or GPKG.
5. Select **Layer → Add Layer → Add Raster Layer** for GeoTIFF.
6. For CSV, use **Add Delimited Text Layer** when it contains coordinates.
7. Check the coordinate reference system and study-area coverage.
""")

st.caption(
    "WAYANAD LEWS | Data access prototype | "
    "Not an official disaster warning system"
)
