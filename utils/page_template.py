import streamlit as st


def render_placeholder_page(title: str, description: str) -> None:
    """Render the common layout used by pages that are not implemented yet."""
    st.title(title)
    st.write(description)
    st.info("Coming Soon")
