
import streamlit as st

st.set_page_config(
    page_title="WAYANAD LEWS Data Finder",
    page_icon="🌧️",
    layout="wide"
)

DATASETS = [
    {
        "name": "Wayanad Landslide Susceptibility Shapefile",
        "keywords": ["wayanad", "landslide", "susceptibility", "shapefile", "gsi", "2022", "vector"],
        "provider": "Kerala State Disaster Management Authority / GSI",
        "format": "ZIP containing shapefile data",
        "date": "GSI 2022",
        "coverage": "Wayanad district",
        "url": "https://sdma.kerala.gov.in/wp-content/uploads/2025/08/Wayanad.zip",
        "direct": True,
        "steps": [
            "Click the Download Dataset button.",
            "Save Wayanad.zip to your computer.",
            "Right-click the ZIP file and select Extract All.",
            "Open QGIS.",
            "Select Layer > Add Layer > Add Vector Layer.",
            "Browse to the extracted folder.",
            "Select the .shp file and click Add.",
            "Check the layer coverage and coordinate reference system."
        ],
        "note": "This is a susceptibility map, not a complete inventory of all 2024 landslide events."
    },
    {
        "name": "Wayanad GSI Landslide Susceptibility Map",
        "keywords": ["wayanad", "landslide", "susceptibility", "map", "pdf", "gsi"],
        "provider": "KSDMA / Geological Survey of India",
        "format": "PDF map",
        "date": "GSI 2022",
        "coverage": "Wayanad district",
        "url": "https://sdma.kerala.gov.in/wp-content/uploads/2025/06/Landslide_Susceptibility_Zones_Districts_FINAL.pdf",
        "direct": False,
        "steps": [
            "Open the PDF map.",
            "Find the Wayanad district map.",
            "Inspect low, moderate and high susceptibility zones.",
            "Use the separate ZIP shapefile entry if you need GIS vector data."
        ],
        "note": "PDF map for viewing and reference; use the ZIP dataset for GIS analysis."
    },
    {
        "name": "Wayanad 2024 Meppadi Landslide Assessment",
        "keywords": ["wayanad", "meppadi", "2024", "landslide", "impact", "report", "pdna"],
        "provider": "Kerala State Disaster Management Authority",
        "format": "PDF report",
        "date": "2025 publication",
        "coverage": "Meppadi and Wayanad",
        "url": "https://sdma.kerala.gov.in/wp-content/uploads/2025/10/Meppadi-Landslide-PDNA_final_new1-2_compressed-compressed.pdf",
        "direct": False,
        "steps": [
            "Open the report.",
            "Find the landslide assessment and susceptibility sections.",
            "Inspect the 2024 landslide location map.",
            "Review the documented impacts and disaster management information.",
            "Use the report as supporting evidence in your project."
        ],
        "note": "This is a report, not a downloadable 2024 landslide inventory shapefile."
    },
    {
        "name": "NASA GPM IMERG Rainfall Data",
        "keywords": ["nasa", "gpm", "imerg", "rainfall", "precipitation", "satellite"],
        "provider": "NASA",
        "format": "HDF5 and other supported products",
        "date": "Multiple dates and processing runs",
        "coverage": "Global, including Wayanad",
        "url": "https://gpm.nasa.gov/data/imerg",
        "direct": False,
        "steps": [
            "Open the NASA IMERG data page.",
            "Choose Early, Late or Final Run depending on your requirement.",
            "Open the linked data access service.",
            "Select the required date range.",
            "Select the rainfall product and geographic coverage.",
            "Download the available data product.",
            "Register if the selected download service requires an account.",
            "Use suitable GIS software or conversion tools to process the downloaded data."
        ],
        "note": "Satellite rainfall estimates are not the same as local rain-gauge observations."
    },
    {
        "name": "Wayanad Rainfall Information",
        "keywords": ["wayanad", "rainfall", "rain", "dmsuite", "station", "meppadi"],
        "provider": "Wayanad Disaster Management Suite",
        "format": "Online dashboard information",
        "date": "Dashboard-dependent",
        "coverage": "Wayanad",
        "url": "https://sswyn.kerala.gov.in/",
        "direct": False,
        "steps": [
            "Open the Wayanad Disaster Management Suite.",
            "Find the rainfall dashboard or rainfall map.",
            "Inspect the rainfall values and observation dates.",
            "Record the station or local-body name.",
            "For historical raw station data, contact DDMA Wayanad and request an authorised CSV or Excel export."
        ],
        "note": "The dashboard is not a guaranteed direct download of historical rainfall files."
    },
    {
        "name": "Copernicus Sentinel Satellite Data",
        "keywords": ["copernicus", "sentinel", "satellite", "imagery", "change", "detection"],
        "provider": "European Union Copernicus Data Space",
        "format": "Satellite imagery products",
        "date": "Choose required dates",
        "coverage": "Wayanad / Meppadi",
        "url": "https://dataspace.copernicus.eu/browser/",
        "direct": False,
        "steps": [
            "Open Copernicus Browser.",
            "Create a free account and sign in.",
            "Search for Wayanad or zoom to Meppadi.",
            "Draw an area of interest.",
            "Select Sentinel imagery.",
            "Choose dates before and after the landslide.",
            "Inspect cloud cover and available scenes.",
            "Select the product and use the download or image export option."
        ],
        "note": "Useful for land-cover and pre/post-event change detection."
    },
    {
        "name": "GSI Landslide Hazard Information",
        "keywords": ["gsi", "geology", "landslide", "hazard", "inventory", "bhukosh"],
        "provider": "Geological Survey of India",
        "format": "Maps and geospatial information",
        "date": "Dataset-dependent",
        "coverage": "India, including landslide-prone areas",
        "url": "https://gsi.gov.in/landslide-hazard/",
        "direct": False,
        "steps": [
            "Open the GSI landslide hazard page.",
            "Inspect the National Landslide Susceptibility Mapping information.",
            "Open the linked map or Bhukosh portal.",
            "Search for Wayanad or the required region.",
            "Check available layers and metadata.",
            "Use the authorised download or data-request procedure where available."
        ],
        "note": "Not every displayed layer is available as a direct downloadable shapefile."
    }
]

st.title("🌧️ WAYANAD LEWS")
st.subheader("Smart Disaster Data Finder & Downloader")

st.write(
    "Search for real disaster datasets, access official sources, "
    "follow download instructions and obtain public files."
)

st.info(
    "The catalogue distinguishes direct files from reports, "
    "dashboards and portals that require additional steps."
)

language = st.selectbox(
    "Language / ഭാഷ",
    ["English", "മലയാളം"]
)

if language == "മലയാളം":
    label = "ആവശ്യമായ ഡാറ്റയുടെ പേര് നൽകുക"
    placeholder = "ഉദാ: വയനാട് ലാൻഡ്സ്ലൈഡ് ഷേപ്പ്ഫയൽ"
    button = "ഡാറ്റ തിരയുക"
else:
    label = "What dataset do you need?"
    placeholder = "e.g. Wayanad 2024 landslide shapefile"
    button = "Search datasets"

with st.form("search"):
    query = st.text_input(label, placeholder=placeholder)
    submitted = st.form_submit_button(button, use_container_width=True)

if submitted:
    st.session_state["query"] = query.strip()

if st.session_state.get("query"):
    query = st.session_state["query"].lower()
    words = set(query.replace("-", " ").split())

    results = []

    for dataset in DATASETS:
        searchable = (
            dataset["name"] + " " +
            dataset["provider"] + " " +
            " ".join(dataset["keywords"])
        ).lower()

        score = sum(
            1 for word in words
            if len(word) > 2 and word in searchable
        )

        if score:
            results.append((score, dataset))

    results.sort(key=lambda item: item[0], reverse=True)

    st.divider()
    st.subheader("Search results")

    if not results:
        st.warning(
            "No matching dataset in the current catalogue. "
            "Try terms such as Wayanad, rainfall, landslide, "
            "GSI, NASA, Sentinel or Meppadi."
        )

    for score, dataset in results:
        with st.container(border=True):
            st.markdown("### " + dataset["name"])

            st.write("**Provider:**", dataset["provider"])
            st.write("**Format:**", dataset["format"])
            st.write("**Date:**", dataset["date"])
            st.write("**Coverage:**", dataset["coverage"])

            if dataset["direct"]:
                st.success("Direct dataset file identified")
                st.link_button(
                    "⬇️ Download dataset",
                    dataset["url"],
                    use_container_width=True
                )
            else:
                st.warning(
                    "This resource needs an additional access step. "
                    "Follow the instructions below."
                )
                st.link_button(
                    "Open official data source",
                    dataset["url"],
                    use_container_width=True
                )

            with st.expander("Step-by-step download procedure"):
                for i, step in enumerate(dataset["steps"], 1):
                    st.write(f"{i}. {step}")

            st.caption(dataset["note"])

st.divider()
st.subheader("📂 After downloading: QGIS instructions")

st.markdown("""
1. Extract ZIP files using **Extract All**.
2. Open QGIS.
3. For SHP, GeoJSON or GPKG: Layer → Add Layer → Add Vector Layer.
4. For TIFF: Layer → Add Layer → Add Raster Layer.
5. Select the downloaded file.
6. Check the coordinate reference system.
7. Zoom to the layer to verify the study area.
""")

st.caption(
    "WAYANAD LEWS | Student prototype | "
    "Official-source links | Not an official warning service"
)
