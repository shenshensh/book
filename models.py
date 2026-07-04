import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'library.db')

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")  # 启用外键支持
    return conn

def init_db_schema():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. 创建图书表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        isbn TEXT UNIQUE NOT NULL,
        publish_date TEXT,
        stock INTEGER DEFAULT 1,
        available INTEGER DEFAULT 1,
        category TEXT,
        cover_url TEXT,
        description TEXT
    )
    ''')
    
    # 2. 创建读者表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS readers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT UNIQUE NOT NULL,
        email TEXT,
        join_date TEXT DEFAULT (DATE('now'))
    )
    ''')
    
    # 3. 创建借阅记录表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS borrow_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL,
        reader_id INTEGER NOT NULL,
        borrow_date TEXT NOT NULL,
        return_date TEXT,
        status TEXT DEFAULT 'borrowed',
        FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE CASCADE,
        FOREIGN KEY (reader_id) REFERENCES readers (id) ON DELETE CASCADE
    )
    ''')
    
    conn.commit()
    conn.close()

# --- 图书管理 API 的数据库操作 ---

def get_all_books(keyword=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    if keyword:
        cursor.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ?",
            (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')
        )
    else:
        cursor.execute("SELECT * FROM books")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_book_by_id(book_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_book_by_isbn(isbn):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books WHERE isbn = ?", (isbn,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def create_book(title, author, isbn, publish_date, stock, category=None, cover_url=None, description=None):
    # 初始时，可借数量 available 等于库存 stock
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO books (title, author, isbn, publish_date, stock, available, category, cover_url, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (title, author, isbn, publish_date, stock, stock, category, cover_url, description)
        )
        conn.commit()
        book_id = cursor.lastrowid
        return book_id
    except sqlite3.IntegrityError as e:
        conn.rollback()
        raise ValueError("ISBN 必须唯一且不为空") from e
    finally:
        conn.close()

def update_book(book_id, title, author, isbn, publish_date, stock, category=None, cover_url=None, description=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 首先查询现有的图书信息，以调整 available 的数量
        cursor.execute("SELECT stock, available FROM books WHERE id = ?", (book_id,))
        row = cursor.fetchone()
        if not row:
            raise ValueError("未找到该图书")
        
        old_stock = row['stock']
        old_available = row['available']
        
        # 计算新 stock 下的可用数量
        # 简单公式： new_available = old_available + (new_stock - old_stock)
        diff = stock - old_stock
        new_available = old_available + diff
        if new_available < 0:
            new_available = 0 # 兜底
            
        cursor.execute(
            "UPDATE books SET title = ?, author = ?, isbn = ?, publish_date = ?, stock = ?, available = ?, category = ?, cover_url = ?, description = ? WHERE id = ?",
            (title, author, isbn, publish_date, stock, new_available, category, cover_url, description, book_id)
        )
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.IntegrityError as e:
        conn.rollback()
        raise ValueError("ISBN 已经存在") from e
    finally:
        conn.close()

def delete_book(book_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 检查是否还有未归还的借阅记录
        cursor.execute("SELECT COUNT(*) as count FROM borrow_records WHERE book_id = ? AND status = 'borrowed'", (book_id,))
        row = cursor.fetchone()
        if row['count'] > 0:
            raise ValueError("该图书尚有读者借阅未还，无法删除")
            
        cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


# --- 读者管理 API 的数据库操作 ---

def get_all_readers(keyword=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    if keyword:
        cursor.execute(
            "SELECT * FROM readers WHERE name LIKE ? OR phone LIKE ? OR email LIKE ?",
            (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')
        )
    else:
        cursor.execute("SELECT * FROM readers")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_reader_by_id(reader_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM readers WHERE id = ?", (reader_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_reader_by_phone(phone):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM readers WHERE phone = ?", (phone,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def create_reader(name, phone, email):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO readers (name, phone, email) VALUES (?, ?, ?)",
            (name, phone, email)
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as e:
        conn.rollback()
        raise ValueError("手机号必须唯一且不为空") from e
    finally:
        conn.close()

def update_reader(reader_id, name, phone, email):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE readers SET name = ?, phone = ?, email = ? WHERE id = ?",
            (name, phone, email, reader_id)
        )
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.IntegrityError as e:
        conn.rollback()
        raise ValueError("手机号已存在") from e
    finally:
        conn.close()

def delete_reader(reader_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 检查是否还有未归还的图书
        cursor.execute("SELECT COUNT(*) as count FROM borrow_records WHERE reader_id = ? AND status = 'borrowed'", (reader_id,))
        row = cursor.fetchone()
        if row['count'] > 0:
            raise ValueError("该读者尚有借阅图书未归还，无法删除")
            
        cursor.execute("DELETE FROM readers WHERE id = ?", (reader_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


# --- 借阅记录 API 的数据库操作 ---

def borrow_book(book_id, reader_id, borrow_date):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 开启事务
        # 1. 检查图书是否存在及库存
        cursor.execute("SELECT available, stock, title FROM books WHERE id = ?", (book_id,))
        book = cursor.fetchone()
        if not book:
            raise ValueError("图书不存在")
        if book['available'] <= 0:
            raise ValueError(f"图书《{book['title']}》库存不足，无法借阅")
        
        # 2. 检查读者是否存在
        cursor.execute("SELECT name FROM readers WHERE id = ?", (reader_id,))
        reader = cursor.fetchone()
        if not reader:
            raise ValueError("读者不存在")
            
        # 3. 检查该读者是否已经借了同一本书且尚未归还
        cursor.execute(
            "SELECT id FROM borrow_records WHERE book_id = ? AND reader_id = ? AND status = 'borrowed'",
            (book_id, reader_id)
        )
        existing = cursor.fetchone()
        if existing:
            raise ValueError(f"读者 {reader['name']} 已经借阅了《{book['title']}》且尚未归还，不可重复借阅")

        # 4. 更新图书可用数量
        cursor.execute(
            "UPDATE books SET available = available - 1 WHERE id = ?",
            (book_id,)
        )
        
        # 5. 插入借阅记录
        cursor.execute(
            "INSERT INTO borrow_records (book_id, reader_id, borrow_date, status) VALUES (?, ?, ?, 'borrowed')",
            (book_id, reader_id, borrow_date)
        )
        
        record_id = cursor.lastrowid
        conn.commit()
        return record_id
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def return_book(record_id, return_date):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 开启事务
        # 1. 查找借阅记录
        cursor.execute("SELECT book_id, status FROM borrow_records WHERE id = ?", (record_id,))
        record = cursor.fetchone()
        if not record:
            raise ValueError("借阅记录不存在")
        if record['status'] == 'returned':
            raise ValueError("该记录已归还，无需重复归还")
            
        book_id = record['book_id']
        
        # 2. 更新图书可用数量
        cursor.execute(
            "UPDATE books SET available = available + 1 WHERE id = ?",
            (book_id,)
        )
        
        # 3. 更新借阅记录状态
        cursor.execute(
            "UPDATE borrow_records SET return_date = ?, status = 'returned' WHERE id = ?",
            (return_date, record_id)
        )
        
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_all_borrow_records(status=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = '''
    SELECT br.*, b.title as book_title, b.author as book_author, b.isbn as book_isbn,
           r.name as reader_name, r.phone as reader_phone
    FROM borrow_records br
    JOIN books b ON br.book_id = b.id
    JOIN readers r ON br.reader_id = r.id
    '''
    params = []
    if status:
        query += " WHERE br.status = ?"
        params.append(status)
        
    query += " ORDER BY br.id DESC"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_borrow_record_by_id(record_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
    SELECT br.*, b.title as book_title, b.author as book_author, b.isbn as book_isbn,
           r.name as reader_name, r.phone as reader_phone
    FROM borrow_records br
    JOIN books b ON br.book_id = b.id
    JOIN readers r ON br.reader_id = r.id
    WHERE br.id = ?
    ''', (record_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


# --- 仪表盘统计 API ---

def get_dashboard_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. 基础数据统计
    # 图书种类数
    cursor.execute("SELECT COUNT(*) as total_books FROM books")
    total_books = cursor.fetchone()['total_books']
    
    # 图书总库存
    cursor.execute("SELECT SUM(stock) as total_stock FROM books")
    row = cursor.fetchone()
    total_stock = row['total_stock'] if row['total_stock'] is not None else 0
    
    # 可用图书总数
    cursor.execute("SELECT SUM(available) as total_available FROM books")
    row = cursor.fetchone()
    total_available = row['total_available'] if row['total_available'] is not None else 0
    
    # 读者总数
    cursor.execute("SELECT COUNT(*) as total_readers FROM readers")
    total_readers = cursor.fetchone()['total_readers']
    
    # 历史借阅总次数
    cursor.execute("SELECT COUNT(*) as total_borrows FROM borrow_records")
    total_borrows = cursor.fetchone()['total_borrows']
    
    # 当前借出数 (未归还)
    cursor.execute("SELECT COUNT(*) as active_borrows FROM borrow_records WHERE status = 'borrowed'")
    active_borrows = cursor.fetchone()['active_borrows']

    # 2. 统计图表数据
    # 2.1 最受欢迎图书 (借阅次数最多的前5本书)
    cursor.execute('''
        SELECT b.id, b.title, b.author, COUNT(br.id) as borrow_count
        FROM books b
        LEFT JOIN borrow_records br ON b.id = br.book_id
        GROUP BY b.id
        ORDER BY borrow_count DESC, b.title ASC
        LIMIT 5
    ''')
    popular_books = [dict(row) for row in cursor.fetchall()]

    # 2.2 借阅最活跃读者 (借阅次数最多的前5名读者)
    cursor.execute('''
        SELECT r.id, r.name, r.phone, COUNT(br.id) as borrow_count
        FROM readers r
        LEFT JOIN borrow_records br ON r.id = br.reader_id
        GROUP BY r.id
        ORDER BY borrow_count DESC, r.name ASC
        LIMIT 5
    ''')
    active_readers = [dict(row) for row in cursor.fetchall()]

    # 2.3 最近借阅动态 (最近 5 条借阅记录)
    cursor.execute('''
        SELECT br.id, br.borrow_date, br.status, b.title as book_title, r.name as reader_name
        FROM borrow_records br
        JOIN books b ON br.book_id = b.id
        JOIN readers r ON br.reader_id = r.id
        ORDER BY br.borrow_date DESC, br.id DESC
        LIMIT 5
    ''')
    recent_activities = [dict(row) for row in cursor.fetchall()]

    conn.close()
    
    return {
        "summary": {
            "book_types_count": total_books,      # 图书种类
            "total_stock": total_stock,            # 总库存册数
            "total_available": total_available,    # 当前在馆可用册数
            "total_readers": total_readers,        # 读者总数
            "total_borrow_records": total_borrows, # 累计借阅次数
            "active_borrow_records": active_borrows # 当前借出册数
        },
        "popular_books": popular_books,
        "active_readers": active_readers,
        "recent_activities": recent_activities
    }
