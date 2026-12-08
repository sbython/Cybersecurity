from uuid import uuid4

import requests
import bs4
from urllib.parse import urldefrag, urlsplit, urljoin

COLOR_INFO = "\033[94m"
COLOR_SUCCESS = "\033[92m"
COLOR_ERROR = "\033[91m"
COLOR_RESET = "\033[0m"
allowed_types = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/gif": ".gif",
    "image/bmp": ".bmp",
    "image/x-ms-bmp": ".bmp",
}

class Spider:
    def __init__(self, url  ,r, p , l ):
        self.url, _ = urldefrag(url)
        self.allowed_host = urlsplit(url).hostname
        self.recursive = r
        self.path = p
        self.limit = l
        self.queue = {self.url: 0}
        self.processed_urls = {}
        self.seen_images = set()

    def extract_links(self, soup , depth,  Plink):
        if self.recursive and depth <= self.limit :
            self.crawl(soup, Plink)
        else:
            return
        if depth >= self.limit:
            return 
        next_depth = depth + 1
        for linke in soup.find_all('a', href=True):
            link = linke['href']
            link = urljoin(Plink, link)  # Convert relative URL to absolute URL
            link, _ = urldefrag(link)  # Remove fragment from the link
            parsed = urlsplit(link)
            # Check if the link is an absolute URL
            if parsed.scheme not in ("http", "https") or parsed.hostname != self.allowed_host:
                continue 
            if self.queue.get(link, float('inf')) > next_depth:
                self.queue[link] = next_depth
                print(f"{COLOR_INFO}Found link: {link}{COLOR_RESET}")
                try:
                    self.fetch(link, next_depth)
                except Exception as e:
                    print(f"{COLOR_ERROR}Failed to fetch {link}: {e}{COLOR_RESET}")
        return 
    
    # extract all image in the page and save them in the path 
    def crawl(self, soup , Plink):
        print(f"{COLOR_INFO}Crawling {Plink}{COLOR_RESET}")
        for img in soup.find_all('img'):
            img_url = img.get('src')
            if not img_url or not img_url.strip():
                continue
            img_url = urljoin(Plink, img_url.strip())  # Convert relative URL to absolute URL
            img_url, _ = urldefrag(img_url)  # Remove fragment (example: #section) from the image URL
            parsed = urlsplit(img_url)
            if img_url not in self.seen_images and parsed.scheme in ("http", "https"):
                print(f"{COLOR_INFO}Found image: {img_url}{COLOR_RESET}")
                self.seen_images.add(img_url)
                
                # Save the image to the specified path
                try: 
                    img_data = requests.get(img_url, timeout=30)
                    img_data.raise_for_status()
                    if img_data.status_code != 200:
                        print(
                            f"{COLOR_ERROR}Failed to fetch image {img_url}: "
                            f"{img_data.status_code}{COLOR_RESET}"
                        )
                        continue
                    mime_type = img_data.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
                    if mime_type not in allowed_types:
                        print(f"{COLOR_ERROR}Unsupported image type {mime_type} for {img_url}{COLOR_RESET}")
                        continue
                    with open(f"{self.path}/image_{uuid4()}{allowed_types[mime_type]}", 'wb') as f:
                        f.write(img_data.content)
                    print(f"{COLOR_SUCCESS}Image saved: {img_url}{COLOR_RESET}")
                except Exception as e:
                    print(f"{COLOR_ERROR}Failed to fetch image {img_url}: {e}{COLOR_RESET}")
         
    def fetch(self, link, depth):
        if depth > self.limit:
            return
        response = requests.get(link, timeout=30)
        response.raise_for_status()
        page_url, _ = urldefrag(response.url)
        if urlsplit(page_url).hostname != self.allowed_host:
            print(f"{COLOR_ERROR}Skipping {page_url} as it is outside the allowed host{COLOR_RESET}")
            return
        if self.processed_urls.get(page_url, float("inf")) <= depth:
            return
        if response.status_code == 200:    
            content_type = response.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
            if content_type not in ("text/html", "application/xhtml+xml"):
                print(f"{COLOR_ERROR}Unsupported content type {content_type} for {response.url}{COLOR_RESET}")
                return 
            self.processed_urls[page_url] = depth
            soup =  self.parse(response.text)
            if self.recursive:
                self.extract_links(soup, depth, page_url)
            else:
                self.crawl(soup, page_url)
            return 
        else:
            raise Exception(f"Failed to fetch {link}: {response.status_code}")

    def parse(self, html):
        soup = bs4.BeautifulSoup(html, 'html.parser')
        return soup
    def run(self):
        try:
            self.fetch(self.url, 0)
        except Exception as e:
            print(f"{COLOR_ERROR}Failed to fetch {self.url}: {e}{COLOR_RESET}")