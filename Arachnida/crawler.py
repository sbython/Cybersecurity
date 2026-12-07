import mimetypes
from uuid import uuid4

import requests
import bs4
from urllib.parse import urlsplit, urljoin
from collections import deque

class Spider:
    def __init__(self, url  ,r, p , l ):
        self.url = url
        self.allowed_host = urlsplit(url).netloc
        self.recursive = r
        self.path = p
        self.limit = l
        self.visited = set()
        self.links = deque()

    def extract_links(self, soup , depth,  Plink):
        if depth >= self.limit:
            return 
        if self.recursive and depth < self.limit and Plink not in self.visited:
            self.crawl(soup)
        for linke in soup.find_all('a', href=True):
            link = linke['href']
            parsed = urlsplit(link)
            # Check if the link is an absolute URL
            if parsed.scheme in ("http", "https") and parsed.hostname == self.allowed_host:
                if link not in self.visited:
                    self.visited.add(link)
                    self.links.append((link, depth))
                    try:
                        self.fetch(link, depth + 1)
                    except Exception as e:
                        print(f"Failed to fetch {link}: {e}")
            # Check if the link is a relative URL
            if not parsed.scheme and not parsed.netloc :
                # change the relative URL to an absolute URL using urljoin
                l = urljoin(Plink, link)
                if l not in self.visited:
                    self.links.append((l, depth))
                    self.visited.add(l)
                    try:
                        self.fetch(l, depth + 1)
                    except Exception as e:
                        print(f"Failed to fetch {l}: {e}") 
        return 
    # extract all image in the page and save them in the path 
    def crawl(self, soup ):
        for img in soup.find_all('img'):
            img_url = img.get('src')
            if img_url:
                print(f"Found image: {img_url}")
                # Save the image to the specified path
                try: 
                    img_data = requests.get(img_url, timeout=30)
                    if img_data.status_code != 200:
                        print(f"Failed to fetch image {img_url}: {img_data.status_code}")
                        continue
                    mime_type = img_data.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
                    extension = mimetypes.guess_extension(mime_type) or "img"
                    with open(f"{self.path}/image_{uuid4()}{extension}", 'wb') as f:
                        f.write(img_data.content)
                    print(f" \033[92mImage saved: {img_url}\033[0m")
                except Exception as e:
                    print(f"Failed to fetch image {img_url}: {e}")
         
    def fetch(self, link, depth):
        if depth >= self.limit:
            return
        response = requests.get(link, timeout=30)
        if response.status_code == 200:    
            soup =  self.parse(response.text)
            if self.recursive:
                self.extract_links(soup, depth, self.url)
            else:
                self.crawl(soup)
            return response.text
        else:
            raise Exception(f"Failed to fetch {link}: {response.status_code}")

    def parse(self, html):
        soup = bs4.BeautifulSoup(html, 'html.parser')
        return soup
