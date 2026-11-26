
st.divider()

st.title("🔑 API Finder")
st.write(
    "Find API services, registration pages, authentication "
    "requirements and step-by-step instructions."
)

api_query = st.text_input(
    "Search for an API",
    placeholder="e.g. rainfall API, IMD weather API, NASA GPM API"
)

if api_query:
    query_words = set(api_query.lower().split())
    api_matches = []

    for api in API_CATALOGUE:
        searchable = (
            api["name"] + " " +
            api["provider"] + " " +
            api["purpose"] + " " +
            api["relevance"]
        ).lower()

        score = sum(
            1 for word in query_words
            if len(word) > 2 and word in searchable
        )

        if score:
            api_matches.append((score, api))

    api_matches.sort(key=lambda x: x[0], reverse=True)

    if api_matches:
        for score, api in api_matches:
            with st.expander(api["name"], expanded=True):
                st.write("**Provider:**", api["provider"])
                st.write("**Purpose:**", api["purpose"])
                st.write("**Authentication:**", api["auth"])

                st.markdown(
                    f"[OPEN REGISTRATION PAGE ↗]({api['registration']})"
                )

                st.markdown(
                    f"[OPEN API DOCUMENTATION ↗]({api['docs']})"
                )

                st.markdown("### Registration procedure")

                for number, step in enumerate(api["steps"], 1):
                    st.write(f"{number}. {step}")

                st.info(api["relevance"])
    else:
        st.warning(
            "No matching API in the current catalogue. "
            "Try IMD, NASA, Earthdata, Copernicus or government data."
        )
else:
    st.write("Example searches:")
    st.write(
        "- Rainfall API\n"
        "- IMD weather API\n"
        "- NASA Earthdata API\n"
        "- Copernicus satellite API\n"
        "- Government data API"
    )
