
def show_dataset(item, index):
    with st.expander(f"📁 {item.get('title', 'Dataset')}"):
        st.write("**Provider:**", item.get("provider", "Not specified"))
        st.write("**Description:**", item.get("description", "Not specified"))
        st.write("**Coverage:**", item.get("coverage", "Not specified"))
        st.write("**Format:**", item.get("format", "Not specified"))
        st.write("**Access:**", item.get("access", "Check provider"))

        # OPTION 1: OPEN ORIGINAL WEBSITE
        if item.get("url"):
            st.link_button(
                "🌐 Open official website",
                item["url"]
            )

        # OPTION 2: DOWNLOAD ACTUAL FILE
        download_url = item.get("download_url")

        if download_url:
            file_key = f"prepared_file_{index}"

            if st.button(
                "📥 Prepare direct download",
                key=f"prepare_{index}"
            ):
                try:
                    with st.spinner("Fetching the actual file..."):
                        response = requests.get(
                            download_url,
                            headers=HEADERS,
                            timeout=60,
                            stream=True
                        )
                        response.raise_for_status()

                        content = bytearray()

                        for chunk in response.iter_content(
                            chunk_size=256 * 1024
                        ):
                            if chunk:
                                content.extend(chunk)

                            if len(content) > MAX_DOWNLOAD_MB * 1024 * 1024:
                                raise ValueError(
                                    "File exceeds the 100 MB app limit."
                                )

                        file_bytes = bytes(content)
                        content_type = response.headers.get(
                            "Content-Type", "application/octet-stream"
                        )

                        if (
                            "text/html" in content_type.lower()
                            or file_bytes[:20].lower().startswith(
                                b"<!doctype html"
                            )
                        ):
                            raise ValueError(
                                "The website returned a webpage, not a file."
                            )

                        parsed_name = os.path.basename(
                            urlparse(download_url).path
                        ) or f"dataset_{index}"

                        st.session_state[file_key] = {
                            "data": file_bytes,
                            "name": parsed_name,
                            "mime": content_type.split(";")[0]
                        }

                except Exception as error:
                    st.error(f"Download preparation failed: {error}")
                    st.info(
                        "Use the official website link and follow its "
                        "download instructions if direct access is restricted."
                    )

            prepared = st.session_state.get(file_key)

            if prepared:
                st.success("File is ready.")
                st.download_button(
                    "⬇️ DOWNLOAD FILE TO MY DEVICE",
                    data=prepared["data"],
                    file_name=prepared["name"],
                    mime=prepared["mime"],
                    key=f"download_{index}"
                )

        else:
            st.info(
                "A direct public file link has not been verified for this "
                "catalogue result. Open the official source to access its "
                "download options."
            )

        if item.get("instructions"):
            st.markdown("**How to obtain this data**")
            for step_no, step in enumerate(item["instructions"], 1):
                st.write(f"{step_no}. {step}")

        if item.get("limitations"):
            st.warning("Important: " + item["limitations"])
