import streamlit as st

from shared.translations import t

def render_related_resources():
    """Render the Related Resources links."""
    st.markdown("<div style='height: 30px;'></div>", unsafe_allow_html=True)
    st.markdown(f"### {t('related_resources')}")
    st.markdown("<div style='height: 30px;'></div>", unsafe_allow_html=True)

    resources_html = """<div style="display: flex; gap: 15px; flex-wrap: wrap;"> <a href="https://data.apps.fao.org/wapor/?lang=en" target="_blank" class="resource-btn-fao"> 🌍 FAO WaPOR Data Portal </a> <a href="https://www.un-ihe.org/" target="_blank" class="resource-btn-ihe"> 🎓 IHE Delft Institute for Water Education </a> </div>"""

    st.markdown(resources_html, unsafe_allow_html=True)
    st.markdown("<div style='height: 60px;'></div>", unsafe_allow_html=True)


def render_footer():
    """Render the shared footer: About This Tool / Contact Us / Donate / M&E Water Resources."""
    col_about, col_contact, col_donate, col_me = st.columns([1, 1, 1, 1])

    with col_about:
        with st.container(key="about_wrap"):
            with st.expander(t("about_tool")):
                video_filename = t("about_video")
                video_url = f"https://raw.githubusercontent.com/Amer-2026/Groundwater-Analysis-Dashboard-ERBIL/main/{video_filename.replace(' ', '%20')}"
                try:
                    st.video(video_url)
                except Exception as e:
                    st.warning(f"Could not load video: {e}")

    with col_contact:
        with st.container(key="contact_wrap"):
            with st.popover(t("contact_tool"), use_container_width=True):
                st.markdown(t("contact_text"))

    with col_donate:
        with st.container(key="donate_wrap"):
            with st.popover(t("donate_tool"), use_container_width=True):
                st.markdown(t("donate_text"))

    with col_me:
        with st.container(key="me_wrap"):
            with st.popover(t("me_tool"), use_container_width=True):
                st.markdown(t("me_text"))

    # Invisible spacer so popovers open downward
    st.markdown("<div style='height: 500px;'></div>", unsafe_allow_html=True)
