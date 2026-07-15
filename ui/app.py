"""Streamlit coordinator UI placeholder — Phase 3 implements full screens."""

import streamlit as st


def main() -> None:
    st.set_page_config(page_title="Disruption Coordinator", layout="wide")
    st.title("Disruption Coordinator")
    st.info(
        "UI scaffold is ready. Phase 3 will add disruption case views, "
        "ranked options, plain-language recommendations, and approve/reject HITL."
    )
    st.caption("Phase 0 scaffold — Streamlit locked as the coordinator UI.")


if __name__ == "__main__":
    main()
