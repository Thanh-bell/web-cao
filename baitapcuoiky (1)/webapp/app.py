# webapp/app.py
from flask import Flask, render_template, request, jsonify
import pandas as pd
import os

app = Flask(__name__)

# Đường dẫn đến file dữ liệu books_data.xlsx (được scraper tạo ra)
# ../data/books_data.xlsx (nằm trong thư mục "data" ngang cấp với folder webapp)
DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'books_data.xlsx')

# -----------------------------
# HÀM TẢI DỮ LIỆU
# -----------------------------
def load_data():
    # Nếu file không tồn tại → trả về DataFrame rỗng
    if not os.path.exists(DATA_PATH):
        return pd.DataFrame(columns=['id','title','link','price','rating','availability','image_url'])

    # Đọc file Excel
    df = pd.read_excel(DATA_PATH)

    # Reset index và đặt index thành cột 'id' để dùng trong URL
    df = df.reset_index().rename(columns={'index': 'id'})
    return df


# -----------------------------
# TRANG HOME — LIỆT KÊ SÁCH
# -----------------------------
@app.route('/')
def index():
    df = load_data()

    # Lấy tham số tìm kiếm từ URL
    q = request.args.get('q', '').strip().lower()
    min_rating = request.args.get('min_rating')

    # Lọc theo từ khóa trong tiêu đề
    if q:
        df = df[df['title'].str.lower().str.contains(q)]

    # Lọc theo rating tối thiểu
    if min_rating:
        try:
            mr = int(min_rating)
            df = df[df['rating'] >= mr]
        except:
            pass  # Nếu không phải số thì bỏ qua

    # Chuyển DataFrame sang list của dictionary để render vào HTML
    books = df.to_dict(orient='records')

    # Trả HTML template
    return render_template('index.html', books=books, q=q, min_rating=min_rating)


# -----------------------------
# TRANG CHI TIẾT SÁCH
# -----------------------------
@app.route('/book/<int:book_id>')
def book_detail(book_id):
    df = load_data()

    # Lấy ra sách có id khớp
    row = df[df['id'] == book_id]
    if row.empty:
        return 'Book not found', 404

    book = row.iloc[0].to_dict()

    # Lấy danh sách sách khác
    df_other = df[df['id'] != book_id]

    # Gợi ý các sách có cùng rating
    same_rating = df_other[df_other['rating'] == book['rating']]

    # Nếu không có sách cùng rating → lấy 3 quyển rẻ nhất
    if same_rating.empty:
        recs = df_other.nsmallest(3, 'price')
    else:
        # Tính độ chênh lệch giá rồi chọn 3 quyển gần nhất
        recs = (
            same_rating.assign(price_diff=(same_rating['price'] - book['price']).abs())
            .nsmallest(3, 'price_diff')
        )

    recs = recs.to_dict(orient='records')

    return render_template('detail.html', book=book, recs=recs)


# -----------------------------
# TRANG DASHBOARD BIỂU ĐỒ
# -----------------------------
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


# -----------------------------
# API TOP 10 SÁCH GIÁ CAO NHẤT
# -----------------------------
@app.route('/api/top10')
def api_top10():
    df = load_data()
    if df.empty:
        return jsonify([])

    # Lấy 10 sách có giá cao nhất, chỉ lấy title và price
    top10 = df.nlargest(10, 'price')[['title', 'price']]
    return jsonify(top10.to_dict(orient='records'))


# -----------------------------
# API ĐẾM SỐ LƯỢNG SÁCH THEO RATING
# -----------------------------
@app.route('/api/rating_counts')
def api_rating_counts():
    df = load_data()
    if df.empty:
        return jsonify([])

    # Đếm số lượng từng rating
    counts = df['rating'].value_counts().sort_index()

    # Chuyển sang list dictionary để trả JSON
    data = [{'rating': int(idx), 'count': int(v)} for idx, v in counts.items()]
    return jsonify(data)


# -----------------------------
# CHẠY FLASK APP
# -----------------------------
if __name__ == '__main__':
    app.run(debug=True)