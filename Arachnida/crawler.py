import requests
import beautifulsoup4 as bs4
from urllib.parse import urlsplit, parse_qs

class Spider:
    def __init__(self, url  ,r = True , p = "./data/" , l = 5):
        self.url = url
        self.domain = urlsplit(url).netloc
        print(f"Initialized Spider with URL: {self.url}, Domain: {self.domain}, Recursive: {r}, Path: {p}, Limit: {l}")
        # if urlsplit(url).path == "":
        #     self.path = "/"
        # self.recursive = r
        # self.path = p
        # self.limit = l
        # self.visited = set()


    def crawl_url(self, link, l =0):
        if l >= self.limit:
            return None
        if link in self.visited:
            return None
        self.visited.add(link)
        return self.run()

    def fetch(self):
        response = requests.get(self.url)
        if response.status_code == 200:
            return response.text
        else:
            raise Exception(f"Failed to fetch {self.url}: {response.status_code}")

    def parse(self, html):
        soup = bs4.BeautifulSoup(html, 'html.parser')
        return soup

    def run(self):
        if self.url in self.visited:
            return None
        self.visited.add(self.url)
        html = self.fetch()
        soup = self.parse(html)
        return soup