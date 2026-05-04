# scraper/scrape_books.py
import requests
from bs4 import BeautifulSoup
import pandas as pd
import os
from urllib.parse import urljoin
#url gốc của website thật cần cào
BASE_URL = 'https://books.toscrape.com/'
#map giữa chữ rating và số rating
RATING_MAP = {
    'One': 1,
    'Two': 2,
    'Three': 3,
    'Four': 4,
    'Five': 5
}

#
def parse_book(item, base=BASE_URL):
    #lấy tiêu đề sách từ titile trong thẻ a
    title = item.h3.a['title'].strip()
    #lấy link tương đối của sách và chuyển thành link tuyệt đối
    rel_link = item.h3.a['href']
    link = urljoin(base, rel_link)
    #lấy giá sách và chuyển thành số thực
    price_text = item.find('p', class_='price_color').text.strip()
    price = float(price_text.replace('£', '').replace('Â', ''))

    #lấy rating từ class
    rating_class = item.p.get('class', [])
    rating_word = None
    if len(rating_class) >= 2:
        rating_word = rating_class[1]
    rating = RATING_MAP.get(rating_word, None)

    #lấy tình trạng còn hàng
    availability = item.find('p', class_='instock availability').text.strip()

    #lấy URL ảnh bìa sách
    img_tag = item.find('img')
    img_rel = img_tag['src']

    #sửa lại đường dẫn ảnh vì website dùng nhiều ../
    img_url = urljoin(base, img_rel.replace('../../', ''))

    #trả về dictionary chứa thông tin sách
    return {
        'title': title,
        'link': link,
        'price': price,
        'rating': rating,
        'availability': availability,
        'image_url': img_url
    }

def scrape_pages(num_pages=3):
    results = []
    for page in range(1, num_pages + 1):
        #trang 1 có url đach biệt, các trang sau có dạng page-2.html, page-3.html,...
        if page == 1:
            url = BASE_URL
        else:
            url = urljoin(BASE_URL, f'catalogue/page-{page}.html')

        print(f'Scraping: {url}')
        #gửi yêu cầu HTTP và lấy nội dung trang
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        #phân tích HTML bằng BeautifulSoup
        soup = BeautifulSoup(resp.text, 'html.parser')
        #lấy tất cả các thẻ chứa thông tin sách
        items = soup.select('article.product_pod')
        #parse từng sách và thêm vào kết quả
        for it in items:
            try:
                book = parse_book(it, base=BASE_URL)
                results.append(book)
            except Exception as e:
                print('Parse error:', e)

    #chuyển kết quả thành DataFrame
    df = pd.DataFrame(results)

    df.drop_duplicates(subset=['title', 'link'], inplace=True)

    #chuyển kiểu dữ liệu cho cột price và rating
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    df['rating'] = pd.to_numeric(df['rating'], errors='coerce')

    out_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    os.makedirs(out_dir, exist_ok=True)
    
    #đường dẫn file đầu ra
    out_path = os.path.join(out_dir, 'books_data.xlsx')
    #Lưu file Excel
    df.to_excel(out_path, index=False)
    print('Saved to', out_path)

if __name__ == '__main__':
    #chạy cào 3 trang đầu tiên
    scrape_pages(num_pages=3)
