import requests
import csv
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://movie.douban.com/top250"

def fetch_page(url):
    try:
        #response = requests.get(url, timeout=5)
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
            'Referer': 'https://movie.douban.com/top250',
            'Connection': 'keep-alive',
        }
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            return response.text
        else:
            return None
    except Exception as e:
        print(f"Failed to fetch {url}: {str(e)}")
        return None

def parse_list_page(html, base_url):
    soup = BeautifulSoup(html, 'html.parser')
    links = []

    for names in soup.find_all("div", class_="item"):
    #for names in soup.find_all("span", class_='subject-card-item-title-text'):
    #<span class="subject-card-item-title-text">爱情抓马</span>
        a_tag = names.find('a')
        if a_tag:
            link = a_tag['href']
            full_link = urljoin(base_url, link)
            links.append(full_link)

    return links

def parse_detail_page(html):
    soup = BeautifulSoup(html, 'html.parser')
    print(html[:500])
    data = {}

    title_tag = soup.find("span", property="v:itemreviewed")
    #title_tag = soup.find("span", class_='subject-card-item-title-text')
    #year_tag = soup.find("span", class_='year')
    point_tag = soup.find("strong", class_='ll rating_num', attrs={'property': 'v:average'})
    #point_tag = soup.find("strong", class_='ll rating_num',property_='v:average')
#<span property="v:itemreviewed">爱情抓马 The Drama</span>
#<span class="year">(2026)</span>
#<strong class="ll rating_num" property="v:average">7.0</strong>

    # 修复：缩进错误导致语法错误
    if not (title_tag and point_tag):
        return None

    data['title'] = title_tag.text.strip()
    #data['year'] = year_tag.text.strip()
    data['point'] = point_tag.text.strip()
    return data

def main():
    html = fetch_page(BASE_URL)
    if not html:
        print("Failed to fetch main page")
        return

    links = parse_list_page(html, BASE_URL)

    for link in links[:5]:
        detail_html = fetch_page(link)
        if not detail_html:
            continue

        data = parse_detail_page(detail_html)
        if data is None:
            print("Failed to parse", link)
            continue

        print(f"Title: {data['title']}")
        #print(f"Year: {data['year']}")
        print(f"Point: {data['point']}")

if __name__ == "__main__":
    main()
