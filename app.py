
API_CATALOGUE = [
    {
        "name": "India Meteorological Department API",
        "provider": "IMD, Government of India",
        "purpose": "Weather observations, forecasts and warnings",
        "auth": "Account registration and API access",
        "registration": "https://api.imd.gov.in/public/register.php",
        "docs": "https://api.imd.gov.in/public/index.php",
        "steps": [
            "Open the IMD API Management Platform.",
            "Click Register.",
            "Enter your name, email and password.",
            "Complete the CAPTCHA and submit.",
            "Verify your email address.",
            "Log in and explore the available APIs.",
            "Check the access conditions and obtain the API credentials "
            "or access approval provided by IMD."
        ],
        "relevance": "Important for weather observations, forecasts and warning information."
    },
    {
        "name": "NASA Open APIs",
        "provider": "NASA",
        "purpose": "NASA developer API services",
        "auth": "API key for higher usage limits; some APIs allow unauthenticated access",
        "registration": "https://api.nasa.gov/",
        "docs": "https://api.nasa.gov/",
        "steps": [
            "Open the NASA API portal.",
            "Find the Generate API Key section.",
            "Complete the registration form.",
            "Check your email for the API key.",
            "Read the documentation for the API you intend to use.",
            "Add the key to your application configuration."
        ],
        "relevance": "Useful for NASA developer services. This key is not automatically a GPM IMERG data-access credential."
    },
    {
        "name": "NASA Earthdata",
        "provider": "NASA Earth Science Data Systems",
        "purpose": "Satellite observations, rainfall and Earth science datasets",
        "auth": "Earthdata Login account; service-specific authentication",
        "registration": "https://urs.earthdata.nasa.gov/",
        "docs": "https://www.earthdata.nasa.gov/",
        "steps": [
            "Open NASA Earthdata Login.",
            "Create a free account.",
            "Verify your email.",
            "Open the Earthdata Search portal.",
            "Search for GPM IMERG or another required collection.",
            "Select the geographic area and date range.",
            "Choose the required product.",
            "Follow the service-specific download or API authentication instructions."
        ],
        "relevance": "Important for satellite rainfall and Earth observation datasets."
    },
    {
        "name": "Copernicus Data Space APIs",
        "provider": "European Union Copernicus Programme",
        "purpose": "Sentinel satellite catalogue, imagery and processing",
        "auth": "Free account and OAuth2 authentication for protected services",
        "registration": "https://dataspace.copernicus.eu/",
        "docs": "https://documentation.dataspace.copernicus.eu/APIs.html",
        "steps": [
            "Create an account on Copernicus Data Space.",
            "Verify your account and log in.",
            "Open the API documentation.",
            "Choose STAC, OData, Sentinel Hub or openEO depending on your task.",
            "Read the authentication instructions for that API.",
            "Create the required OAuth2 client credentials if applicable.",
            "Use the documented API endpoint to search for Sentinel imagery.",
            "Download or process the selected satellite products."
        ],
        "relevance": "Useful for landslide pre-event and post-event satellite imagery."
    },
    {
        "name": "Open Government Data India",
        "provider": "Government of India",
        "purpose": "Government datasets and dataset APIs",
        "auth": "Depends on the dataset and API",
        "registration": "https://data.gov.in/",
        "docs": "https://data.gov.in/",
        "steps": [
            "Open the Open Government Data India portal.",
            "Create an account or log in if required.",
            "Search for rainfall, disaster, geography or district datasets.",
            "Open a dataset and inspect its metadata.",
            "Check whether an API is provided.",
            "Follow the portal's API key generation instructions if required.",
            "Copy the documented endpoint and parameters."
        ],
        "relevance": "Useful for discovering Indian public-sector datasets."
    }
]
