import time
import requests
import pandas as pd
from bs4 import BeautifulSoup
from urllib.robotparser import RobotFileParser
from urllib.parse import urlparse

from WorldExplorer.config import SCRAPED_PAGES_CSV


HEADERS = {
    "User-Agent": "WorldExplorerSlovakiaStudentProject/1.0"
}


PAGES_TO_SCRAPE = [
    {
        "source": "Slovakia.travel",
        "url": "https://slovakia.travel/en/national-park-of-high-tatras",
        "category": "Nature & Wildlife",
        "destination": "High Tatras",
        "region": "Presov Region",
    },
    {
        "source": "Visit Bratislava",
        "url": "https://www.visitbratislava.com/",
        "category": "Citytrip",
        "destination": "Bratislava",
        "region": "Bratislava Region",
    },
    {
        "source": "10Adventures",
        "url": "https://www.10adventures.com/slovakia-travel-guide/",
        "category": "Adventure",
        "destination": "Slovakia Adventure Travel",
        "region": "Multiple Regions",
    },
    {
        "source": "Visit Liptov",
        "url": "https://www.visitliptov.sk/en/",
        "category": "Nature & Wildlife",
        "destination": "Liptov",
        "region": "Zilina Region",
    },
    {
        "source": "Tatry Region",
        "url": "https://www.regiontatry.sk/en/",
        "category": "Adventure",
        "destination": "High Tatras",
        "region": "Presov Region",
    },
    {
        "source": "Slovakia.com",
        "url": "https://www.slovakia.com/",
        "category": "Culture & History",
        "destination": "Slovakia Travel Overview",
        "region": "Multiple Regions",
    },
]


def can_fetch(url):
    """Check robots.txt before scraping a page."""
    parsed_url = urlparse(url)
    robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"

    parser = RobotFileParser()
    parser.set_url(robots_url)

    try:
        parser.read()
        return parser.can_fetch(HEADERS["User-Agent"], url)
    except Exception:
        return True


def scrape_page(page):
    """Scrape one tourism page and return its title and short summary."""
    url = page["url"]

    if not can_fetch(url):
        return {
            "source": page["source"],
            "url": url,
            "category": page["category"],
            "destination": page["destination"],
            "region": page["region"],
            "title": "",
            "summary": "",
            "status": "blocked_by_robots",
        }

    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    title = soup.title.get_text(strip=True) if soup.title else ""

    paragraphs = []
    for paragraph in soup.find_all("p"):
        text = paragraph.get_text(" ", strip=True)

        if text:
            paragraphs.append(text)

    summary = " ".join(paragraphs[:6])

    return {
        "source": page["source"],
        "url": url,
        "category": page["category"],
        "destination": page["destination"],
        "region": page["region"],
        "title": title,
        "summary": summary[:1200],
        "status": "scraped",
    }


def scrape_tourism_sources(delay=2):
    """Scrape three tourism websites and save the results to scraped_pages.csv."""
    results = []

    for page in PAGES_TO_SCRAPE:
        try:
            result = scrape_page(page)
            results.append(result)
            print(f"{result['status']}: {page['url']}")

        except Exception as error:
            results.append(
                {
                    "source": page["source"],
                    "url": page["url"],
                    "category": page["category"],
                    "destination": page["destination"],
                    "region": page["region"],
                    "title": "",
                    "summary": "",
                    "status": f"error: {error}",
                }
            )
            print(f"error: {page['url']}")

        time.sleep(delay)

    scraped_df = pd.DataFrame(results)
    scraped_df.to_csv(SCRAPED_PAGES_CSV, index=False)

    print(f"Scraped source data saved to {SCRAPED_PAGES_CSV}")
    return scraped_df