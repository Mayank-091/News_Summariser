import re
from pathlib import Path
from urllib.parse import urljoin, urlparse

import trafilatura
from bs4 import BeautifulSoup


# --------------------------------------------------
# 1. FETCH ARTICLE PAGE
# --------------------------------------------------

def fetch_article_page(url):
    try:
        downloaded = trafilatura.fetch_url(url)

        if not downloaded:
            print("Could not download the webpage.")
            return None

        return downloaded

    except Exception as e:
        print(f"Error fetching webpage: {e}")
        return None


# --------------------------------------------------
# 2. EXTRACT HEADLINE
# --------------------------------------------------

def extract_heading(soup):
    heading = soup.find("h1")

    if heading and heading.get_text(strip=True):
        return heading.get_text(" ", strip=True)

    meta_tags = [
        ("property", "og:title"),
        ("name", "twitter:title"),
    ]

    for attribute, value in meta_tags:
        tag = soup.find("meta", attrs={attribute: value})

        if tag and tag.get("content"):
            return tag["content"].strip()

    if soup.title:
        return soup.title.get_text(" ", strip=True)

    return "Headline not found"


# --------------------------------------------------
# 3. EXTRACT MAIN IMAGE
# --------------------------------------------------

def extract_main_image(soup, url):
    meta_tags = [
        ("property", "og:image"),
        ("name", "twitter:image"),
    ]

    for attribute, value in meta_tags:
        tag = soup.find("meta", attrs={attribute: value})

        if tag and tag.get("content"):
            return urljoin(url, tag["content"])

    # Fallback: first image inside an article
    article = soup.find("article")

    if article:
        image = article.find("img")

        if image:
            image_url = (
                image.get("src")
                or image.get("data-src")
                or image.get("data-original")
            )

            if image_url:
                return urljoin(url, image_url)

    return None


# --------------------------------------------------
# 4. CLEAN ARTICLE TEXT
# --------------------------------------------------

def clean_article_text(article_text, heading=None):

    if not article_text:
        return ""

    heading_normalized = " ".join(
        (heading or "").lower().split()
    )

    lines = article_text.splitlines()
    cleaned_lines = []

    # Phrases that indicate the beginning of author information
    author_bio_patterns = [
        "is a senior content producer",
        "is a content producer",
        "is a senior journalist",
        "is a journalist",
        "is a reporter",
        "is a correspondent",
        "began his career at",
        "began her career at",
    ]

    # Content that should be skipped
    unwanted_markers = [
        "about the author",
        "author profile",
        "related stories",
        "related articles",
        "also read",
        "latest news",
        "recommended for you",
        "advertisement",
        "read more",
        "follow us",
        "subscribe now",
    ]

    # Promotional content
    unwanted_phrases = [
        "download our app",
        "follow us on facebook",
        "follow us on twitter",
        "follow us on instagram",
        "click here to read",
        "sign up for our newsletter",
    ]

    for line in lines:

        line = line.strip()

        if not line:
            continue

        normalized_line = " ".join(line.lower().split())

        # Remove the exact headline if repeated in article text
        if (
            heading_normalized
            and normalized_line == heading_normalized
        ):
            continue

        # Stop processing when author biography begins
        if any(
            pattern in normalized_line
            for pattern in author_bio_patterns
        ):
            break

        # Skip related content and unwanted sections
        if any(
            marker in normalized_line
            for marker in unwanted_markers
        ):
            continue

        # Skip promotional lines
        if any(
            phrase in normalized_line
            for phrase in unwanted_phrases
        ):
            continue

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip()


# --------------------------------------------------
# 5. EXTRACT ARTICLE BODY
# --------------------------------------------------

def extract_article_body(soup, downloaded, heading=None):

    # Strategy 1: Trafilatura
    article_text = trafilatura.extract(
        downloaded,
        include_comments=False,
        include_tables=False,
        include_links=False,
        favor_precision=True
    )

    if article_text:

        article_text = clean_article_text(
            article_text,
            heading
        )

        word_count = len(article_text.split())

        if word_count >= 100:
            print("Article extracted using Trafilatura.")
            return article_text

    # Strategy 2: BeautifulSoup fallback
    print("Trafilatura extraction insufficient. Trying BeautifulSoup...")

    selectors = [
        '[itemprop="articleBody"]',
        "article",
        "main",
        ".article-content",
        ".article-body",
        ".articleContent",
        ".articleBody",
        ".story-content",
        ".storyContent",
        ".storyDetail",
        ".story-details",
        ".storyDetails",
        ".news-detail",
        ".newsDetail",
    ]

    best_text = ""
    best_word_count = 0

    for selector in selectors:

        containers = soup.select(selector)

        for container in containers:

            paragraphs = container.find_all("p")

            paragraph_texts = []

            for paragraph in paragraphs:

                text = paragraph.get_text(" ", strip=True)

                if len(text.split()) >= 5:
                    paragraph_texts.append(text)

            # Remove duplicate paragraphs
            unique_paragraphs = list(dict.fromkeys(paragraph_texts))

            candidate_text = "\n".join(unique_paragraphs)

            candidate_text = clean_article_text(
                candidate_text,
                heading
            )

            word_count = len(candidate_text.split())

            if word_count > best_word_count:
                best_text = candidate_text
                best_word_count = word_count

    if best_word_count >= 100:
        print("Article extracted using BeautifulSoup.")
        return best_text

    print("Could not extract sufficient article text.")
    return best_text


# --------------------------------------------------
# 6. MAIN EXTRACTION FUNCTION
# --------------------------------------------------

def extract_text():

    project_root = Path(__file__).resolve().parent.parent

    link_file = (
        project_root
        / "data"
        / "input"
        / "link.txt"
    )

    if not link_file.exists():
        print(f"Link file not found: {link_file}")
        return None, None, None

    url = link_file.read_text(encoding="utf-8").strip()

    if not url:
        print("No URL found in link.txt.")
        return None, None, None

    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        print("Invalid URL.")
        return None, None, None

    # Fetch webpage
    downloaded = fetch_article_page(url)

    if not downloaded:
        return None, None, None

    # Parse webpage
    soup = BeautifulSoup(downloaded, "html.parser")

    # Extract headline
    heading = extract_heading(soup)

    # Extract image
    image_url = extract_main_image(soup, url)

    # Extract article body
    article_text = extract_article_body(
        soup,
        downloaded,
        heading
    )

    return heading, image_url, article_text


# --------------------------------------------------
# 7. TEST THE EXTRACTION MODULE
# --------------------------------------------------

if __name__ == "__main__":

    heading, image_url, article_text = extract_text()

    print("\n" + "=" * 60)
    print("EXTRACTED ARTICLE")
    print("=" * 60)

    print("\nHeadline:")
    print(heading)

    print("\nMain Image:")
    print(image_url)

    print("\nArticle Text:")
    print(article_text)

    if article_text:
        print("\nTotal Word Count:", len(article_text.split()))
    else:
        print("\nNo article text extracted.")
