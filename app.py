from pathlib import Path

import streamlit as st


ASSETS_DIRECTORY = Path(__file__).parent / "assets"
LOGO_FILE = ASSETS_DIRECTORY / "logo.png"
FAVICON_FILE = ASSETS_DIRECTORY / "favicon.png"
PAGES_DIRECTORY = Path(__file__).parent / "pages"


def discover_pages() -> list[st.Page]:
    """Create a Streamlit page for every Python file in the pages folder."""
    page_files = sorted(
        PAGES_DIRECTORY.glob("*.py"),
        key=lambda page_file: (page_file.stem != "🏠_Home", page_file.stem),
    )
    return [
        st.Page(
            str(page_file),
            title=(
                "Home"
                if page_file.stem == "🏠_Home"
                else page_file.stem.replace("_", " ").title()
            ),
            icon="🏠" if page_file.stem == "🏠_Home" else None,
        )
        for page_file in page_files
    ]


st.set_page_config(page_title="Vins GeoHealth", page_icon=str(FAVICON_FILE))

navigation = st.navigation(discover_pages(), position="sidebar")
with st.sidebar:
    st.image(str(LOGO_FILE), width=112)
    st.markdown("### Vins GeoHealth")
    st.caption("Environmental & Public Health Intelligence")
    st.divider()

navigation.run()