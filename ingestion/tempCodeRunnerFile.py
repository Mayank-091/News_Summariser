
import trafilatura
from bs4 import BeautifulSoup
from urllib.parse import urljoin


def extract_text():

    try:
        print("\nFetching news article...")

        # Read URL
        with open("data/input/link.txt", "r", encoding="utf-8") as file:
            link = file.read().strip()

        if not link.startswith(("http://", "https://")):
            print("Invalid URL.")
            return None, None, None

        # Fetch webpage
        downloaded = trafilatura.fetch_url(link)

        if not downloaded:
            print("Unable to fetch webpage.")
            return None, None, None

        # Parse HTML
        soup = BeautifulSoup(downloaded, "html.parser")

        # =================================
        # 1. EXTRACT NEWS HEADING
        # =================================

        heading = None

        # Open Graph title
        og_title = soup.find("meta", property="og:title")

        # Twitter title
        twitter_title = soup.find(
            "meta",
            attrs={"name": "twitter:title"}
        )

        # Main heading
        h1 = soup.find("h1")

        # Prioritize article heading
        if h1 and h1.get_text(strip=True):
            heading = h1.get_text(strip=True)

        elif og_title and og_title.get("content"):
            heading = og_title["content"].strip()

        elif twitter_title and twitter_title.get("content"):
            heading = twitter_title["content"].strip()

        elif soup.title:
            heading = soup.title.get_text(strip=True)

        # =================================
        # 2. EXTRACT MAIN ARTICLE IMAGE
        # =================================

        first_image = None

        # Priority 1: Open Graph image
        og_image = soup.find(
            "meta",
            property="og:image"
        )

        if og_image and og_image.get("content"):
            first_image = og_image["content"]

        # Priority 2: Twitter image
        if not first_image:
            twitter_image = soup.find(
                "meta",
                attrs={"name": "twitter:image"}
            )

            if twitter_image and twitter_image.get("content"):
                first_image = twitter_image["content"]

        # Priority 3: Article-specific image
        if not first_image:

            article = soup.find("article")

            if article:
                image = article.find("img")

                if image:
                    first_image = (
                        image.get("src")
                        or image.get("data-src")
                        or image.get("data-original")
                    )

        # Convert relative URL to absolute URL
        if first_image:
            first_image = urljoin(link, first_image)

        # =================================
        # 3. EXTRACT ARTICLE TEXT
        # =================================

        extracted_text = trafilatura.extract(
            downloaded,
            include_comments=False,
            include_tables=True,
            include_links=False,
            favor_precision=True
        )

        if not extracted_text:
            print("No readable article text found.")

        return heading, first_image, extracted_text

    except Exception as e:

        print("Error:", e)

        return None, None, None


# =================================
# MAIN
# =================================

if __name__ == "__main__":

    print("=" * 50)
    print("          NEWS ARTICLE EXTRACTOR")
    print("=" * 50)

    heading, first_image, extracted_text = extract_text()

    print("\n" + "=" * 50)
    print("NEWS HEADING")
    print("=" * 50)
    print(heading)

    print("\n" + "=" * 50)
    print("MAIN ARTICLE IMAGE")
    print("=" * 50)
    print(first_image)

    print("\n" + "=" * 50)
    print("EXTRACTED ARTICLE TEXT")
    print("=" * 50)
    print(extracted_text)
