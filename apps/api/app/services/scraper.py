"""Lightweight website + GBP scraping for the Brand Profiler agent."""
import re
from urllib.parse import urlparse
import httpx
from bs4 import BeautifulSoup


async def fetch_website(url: str) -> dict:
    if not url:
        return {"text": "", "title": "", "meta_description": "", "og_image": None}
    if not url.startswith("http"):
        url = "https://" + url
    try:
        async with httpx.AsyncClient(timeout=20.0, follow_redirects=True, headers={"User-Agent": "ContentFactoryBot/1.0"}) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "lxml")
            for tag in soup(["script", "style", "noscript"]):
                tag.decompose()
            title = (soup.title.string or "").strip() if soup.title else ""
            md = soup.find("meta", attrs={"name": "description"})
            meta_desc = md["content"].strip() if md and md.get("content") else ""
            og = soup.find("meta", attrs={"property": "og:image"})
            og_image = og["content"] if og and og.get("content") else None
            text = re.sub(r"\s+", " ", soup.get_text(separator=" ")).strip()
            return {"text": text[:8000], "title": title, "meta_description": meta_desc, "og_image": og_image, "domain": urlparse(url).netloc}
    except Exception as e:
        return {"text": "", "title": "", "meta_description": "", "og_image": None, "error": str(e)}


def extract_palette_from_image_bytes(img_bytes: bytes, k: int = 5) -> list[str]:
    """K-means dominant colors from raw image bytes."""
    try:
        from io import BytesIO
        from PIL import Image
        import numpy as np
        from sklearn.cluster import KMeans

        img = Image.open(BytesIO(img_bytes)).convert("RGB")
        img.thumbnail((200, 200))
        arr = np.array(img).reshape(-1, 3)
        if len(arr) < k:
            return []
        km = KMeans(n_clusters=k, n_init=4, random_state=42).fit(arr)
        centers = km.cluster_centers_.astype(int)
        return ["#{:02x}{:02x}{:02x}".format(r, g, b) for r, g, b in centers]
    except Exception:
        return []


async def fetch_palette(image_url: str | None) -> list[str]:
    if not image_url:
        return []
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            r = await client.get(image_url)
            r.raise_for_status()
            return extract_palette_from_image_bytes(r.content)
    except Exception:
        return []
