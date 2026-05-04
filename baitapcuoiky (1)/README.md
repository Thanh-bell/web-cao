# Book Analytics Web App

## Setup (VS Code)

1. Mở folder `book_analytics` trong VS Code.
2. Mở Terminal (Ctrl+`).
3. Tạo virtual environment (khuyến nghị):

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # mac/linux
   source venv/bin/activate
   ```

4. Cài dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Chạy scraper để tạo `data/books_data.xlsx`:

   ```bash
   python scraper/scrape_books.py
   ```

6. Chạy web app:

   ```bash
   python webapp/app.py
   ```

7. Mở trình duyệt: http://127.0.0.1:5000/
