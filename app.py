import os
from datetime import datetime
from flask import Flask, request, jsonify

import models

app = Flask(__name__, static_folder='static', static_url_path='')

# 确保 JSON 返回 UTF-8 编码，不转义中文
app.config['JSON_AS_ASCII'] = False
app.json.ensure_ascii = False

@app.route('/')
def index():
    # 默认返回静态文件夹下的 index.html
    return app.send_static_file('index.html')

# --- 错误处理 ---
@app.errorhandler(ValueError)
def handle_value_error(e):
    return jsonify({
        "success": False,
        "message": str(e)
    }), 400

@app.errorhandler(404)
def handle_not_found(e):
    return jsonify({
        "success": False,
        "message": "请求的资源未找到"
    }), 404

@app.errorhandler(Exception)
def handle_general_exception(e):
    return jsonify({
        "success": False,
        "message": f"系统内部错误: {str(e)}"
    }), 500


# --- 图书接口 (Books API) ---

@app.route('/api/books', methods=['GET'])
def get_books():
    keyword = request.args.get('keyword', '').strip()
    books = models.get_all_books(keyword if keyword else None)
    return jsonify({
        "success": True,
        "data": books
    })

@app.route('/api/books/<int:book_id>', methods=['GET'])
def get_book(book_id):
    book = models.get_book_by_id(book_id)
    if not book:
        return jsonify({"success": False, "message": "图书未找到"}), 404
    return jsonify({
        "success": True,
        "data": book
    })

@app.route('/api/books', methods=['POST'])
def add_book():
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    author = data.get('author', '').strip()
    isbn = data.get('isbn', '').strip()
    publish_date = data.get('publish_date', '').strip()
    stock_val = data.get('stock')
    category = data.get('category', '').strip()
    cover_url = data.get('cover_url', '').strip()
    description = data.get('description', '').strip()
    
    # 校验
    if not title or not author or not isbn:
        return jsonify({"success": False, "message": "书名、作者、ISBN为必填项"}), 400
        
    try:
        stock = int(stock_val) if stock_val is not None else 1
        if stock < 0:
            raise ValueError("库存不能为负数")
    except ValueError:
        return jsonify({"success": False, "message": "库存必须是有效的正整数"}), 400

    book_id = models.create_book(title, author, isbn, publish_date, stock, category, cover_url, description)
    new_book = models.get_book_by_id(book_id)
    return jsonify({
        "success": True,
        "message": "添加图书成功",
        "data": new_book
    }), 201

@app.route('/api/books/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    author = data.get('author', '').strip()
    isbn = data.get('isbn', '').strip()
    publish_date = data.get('publish_date', '').strip()
    stock_val = data.get('stock')
    category = data.get('category', '').strip()
    cover_url = data.get('cover_url', '').strip()
    description = data.get('description', '').strip()
    
    if not title or not author or not isbn:
        return jsonify({"success": False, "message": "书名、作者、ISBN为必填项"}), 400
        
    try:
        stock = int(stock_val) if stock_val is not None else 1
        if stock < 0:
            raise ValueError("库存不能为负数")
    except ValueError:
        return jsonify({"success": False, "message": "库存必须是有效的正整数"}), 400

    success = models.update_book(book_id, title, author, isbn, publish_date, stock, category, cover_url, description)
    if not success:
        return jsonify({"success": False, "message": "图书更新失败，请重试"}), 404
        
    updated_book = models.get_book_by_id(book_id)
    return jsonify({
        "success": True,
        "message": "更新图书成功",
        "data": updated_book
    })

@app.route('/api/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    models.delete_book(book_id)
    return jsonify({
        "success": True,
        "message": "删除图书成功"
    })


# --- 读者接口 (Readers API) ---

@app.route('/api/readers', methods=['GET'])
def get_readers():
    keyword = request.args.get('keyword', '').strip()
    readers = models.get_all_readers(keyword if keyword else None)
    return jsonify({
        "success": True,
        "data": readers
    })

@app.route('/api/readers/<int:reader_id>', methods=['GET'])
def get_reader(reader_id):
    reader = models.get_reader_by_id(reader_id)
    if not reader:
        return jsonify({"success": False, "message": "读者未找到"}), 404
    return jsonify({
        "success": True,
        "data": reader
    })

@app.route('/api/readers', methods=['POST'])
def add_reader():
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    phone = data.get('phone', '').strip()
    email = data.get('email', '').strip()
    
    if not name or not phone:
        return jsonify({"success": False, "message": "读者姓名、手机号为必填项"}), 400
        
    reader_id = models.create_reader(name, phone, email)
    new_reader = models.get_reader_by_id(reader_id)
    return jsonify({
        "success": True,
        "message": "登记读者成功",
        "data": new_reader
    }), 201

@app.route('/api/readers/<int:reader_id>', methods=['PUT'])
def update_reader(reader_id):
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    phone = data.get('phone', '').strip()
    email = data.get('email', '').strip()
    
    if not name or not phone:
        return jsonify({"success": False, "message": "读者姓名、手机号为必填项"}), 400

    success = models.update_reader(reader_id, name, phone, email)
    if not success:
        return jsonify({"success": False, "message": "读者更新失败，请重试"}), 404
        
    updated_reader = models.get_reader_by_id(reader_id)
    return jsonify({
        "success": True,
        "message": "更新读者信息成功",
        "data": updated_reader
    })

@app.route('/api/readers/<int:reader_id>', methods=['DELETE'])
def delete_reader(reader_id):
    models.delete_reader(reader_id)
    return jsonify({
        "success": True,
        "message": "注销读者成功"
    })


# --- 借阅接口 (Borrow Records API) ---

@app.route('/api/borrows', methods=['GET'])
def get_borrows():
    status = request.args.get('status', '').strip()
    records = models.get_all_borrow_records(status if status else None)
    return jsonify({
        "success": True,
        "data": records
    })

@app.route('/api/borrows/<int:record_id>', methods=['GET'])
def get_borrow(record_id):
    record = models.get_borrow_record_by_id(record_id)
    if not record:
        return jsonify({"success": False, "message": "借阅记录未找到"}), 404
    return jsonify({
        "success": True,
        "data": record
    })

@app.route('/api/borrows', methods=['POST'])
def add_borrow():
    data = request.get_json() or {}
    book_id = data.get('book_id')
    reader_id = data.get('reader_id')
    borrow_date = data.get('borrow_date')
    
    if not book_id or not reader_id:
        return jsonify({"success": False, "message": "图书ID、读者ID为必填项"}), 400
        
    if not borrow_date:
        borrow_date = datetime.now().strftime("%Y-%m-%d")
        
    record_id = models.borrow_book(book_id, reader_id, borrow_date)
    record = models.get_borrow_record_by_id(record_id)
    return jsonify({
        "success": True,
        "message": "借书办理成功",
        "data": record
    }), 201

@app.route('/api/borrows/<int:record_id>/return', methods=['POST'])
def return_borrow(record_id):
    data = request.get_json() or {}
    return_date = data.get('return_date')
    
    if not return_date:
        return_date = datetime.now().strftime("%Y-%m-%d")
        
    models.return_book(record_id, return_date)
    record = models.get_borrow_record_by_id(record_id)
    return jsonify({
        "success": True,
        "message": "还书办理成功",
        "data": record
    })


# --- 仪表盘统计接口 (Dashboard Stats API) ---

@app.route('/api/dashboard/stats', methods=['GET'])
def get_stats():
    stats = models.get_dashboard_stats()
    return jsonify({
        "success": True,
        "data": stats
    })


if __name__ == '__main__':
    # 启动 Flask 应用程序
    app.run(host='127.0.0.1', port=5000, debug=True)
