import streamlit as st
from pathlib import Path
from urllib.parse import urlparse


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="News Summarizer",
    page_icon="📰",
    layout="centered"
)


# ==========================================
# 2. PROJECT PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent

LINK_FILE = (
    PROJECT_DIR
    / "data"
    / "input"
    / "link.txt"
)


# ==========================================
# 3. URL VALIDATION
# ==========================================

def is_valid_url(url):

    try:
        parsed_url = urlparse(url.strip())

        return (
            parsed_url.scheme in ["http", "https"]
            and bool(parsed_url.netloc)
        )

    except Exception:
        return False


# ==========================================
# 4. PROCESS ARTICLE
# ==========================================

def process_article(url):

    # Save URL for the existing extractor
    LINK_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    LINK_FILE.write_text(
        url.strip(),
        encoding="utf-8"
    )

    # Import existing modules
    from ingestion.url_text_extractor import extract_text
    from extractive_summariser import summarize_text

    # --------------------------------------
    # STEP 1: EXTRACT ARTICLE
    # --------------------------------------

    st.write("Extracting headline, image and article text...")

    heading, image_url, article_text = extract_text()

    if not heading:
        raise ValueError("Could not extract the article headline.")

    if not article_text or not article_text.strip():
        raise ValueError("Could not extract the article text.")

    # --------------------------------------
    # STEP 2: GENERATE SUMMARY
    # --------------------------------------

    st.write("Generating extractive summary...")

    summary = summarize_text(
        article_text,
        heading=heading,
        num_sentences=7
    )

    if not summary:
        raise ValueError("Could not generate the article summary.")

    # --------------------------------------
    # RETURN RESULTS
    # --------------------------------------

    return {
        "heading": heading,
        "image": image_url,
        "summary": summary,
        "url": url.strip()
    }


# ==========================================
# 5. USER INTERFACE
# ==========================================

st.title("📰 News Summarizer")

st.caption(
    "Extract and summarize news articles automatically."
)

st.divider()

with st.form("article_form"):

    article_url = st.text_input(
        "Enter news article URL",
        placeholder="https://example.com/news-article"
    )

    submit = st.form_submit_button(
        "Summarize Article",
        use_container_width=True
    )


# ==========================================
# 6. HANDLE SUBMISSION
# ==========================================

if submit:

    article_url = article_url.strip()

    if not article_url:

        st.warning("Please enter a news article URL.")

    elif not is_valid_url(article_url):

        st.error("Please enter a valid HTTP or HTTPS URL.")

    else:

        result = None

        # Show loading status until processing finishes
        with st.status(
            "Processing your article...",
            expanded=True
        ) as status:

            try:

                result = process_article(article_url)

                status.update(
                    label="Article processed successfully!",
                    state="complete",
                    expanded=False
                )

            except Exception as error:

                status.update(
                    label="Article processing failed.",
                    state="error",
                    expanded=True
                )

                st.error(f"Error: {error}")

        # ==================================
        # 7. DISPLAY RESULTS
        # ==================================

        if result:

            st.divider()

            # HEADLINE FIRST
            st.header(result["heading"])

            # IMAGE SECOND
            if result["image"]:

                st.image(
                    result["image"],
                    use_container_width=True
                )

            else:

                st.info("No article image available.")

            # SUMMARY THIRD
            st.subheader("Summary")

            st.write(result["summary"])

            # ORIGINAL LINK LAST
            st.divider()

            st.subheader("Original Article")

            st.link_button(
                "Read Full Article ↗",
                result["url"],
                use_container_width=True
            )
