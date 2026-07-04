import os
import sys
from datetime import datetime, timedelta

# 引入 models 中的函数
from models import DATABASE_PATH, init_db_schema, create_book, create_reader, borrow_book, return_book

def main():
    print("正在初始化图书馆管理系统数据库...")
    
    # 1. 干净地重新创建数据库文件
    if os.path.exists(DATABASE_PATH):
        try:
            os.remove(DATABASE_PATH)
            print(f"已删除旧的数据库文件: {DATABASE_PATH}")
        except Exception as e:
            print(f"删除旧数据库文件失败，将清空表: {e}")
            
    # 2. 初始化表结构
    init_db_schema()
    print("数据库表结构创建成功。")

    # 3. 准备中文图书的示例数据 (18 本)
    # 3. 准备中文图书的示例数据 (18 本)
    books_data = [
        {"title": "红楼梦", "author": "曹雪芹", "isbn": "9787020002207", "publish_date": "1996-12-01", "stock": 5, "category": "文学", "description": "四大名著之首，探讨封建家族兴衰与人生悲欢。", "cover_url": "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=300&auto=format&fit=crop&q=80"},
        {"title": "西游记", "author": "吴承恩", "isbn": "9787020002214", "publish_date": "1998-05-01", "stock": 4, "category": "文学", "description": "四大名著之一，浪漫主义长篇神魔小说，玄奘取经奇幻经历。", "cover_url": "https://images.unsplash.com/photo-1543002588-bfa74002ed7e?w=300&auto=format&fit=crop&q=80"},
        {"title": "三国演义", "author": "罗贯中", "isbn": "9787020002221", "publish_date": "1998-05-01", "stock": 4, "category": "历史", "description": "四大名著之一，东汉末年历史风云演义，群雄逐鹿的战争史诗。", "cover_url": "https://images.unsplash.com/photo-1463320352580-c150f647e287?w=300&auto=format&fit=crop&q=80"},
        {"title": "水浒传", "author": "施耐庵", "isbn": "9787020002238", "publish_date": "1997-08-01", "stock": 3, "category": "文学", "description": "四大名著之一，北宋末年梁山好汉惩恶扬善的侠义故事。", "cover_url": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=300&auto=format&fit=crop&q=80"},
        {"title": "活着", "author": "余华", "isbn": "9787506365437", "publish_date": "2012-08-01", "stock": 6, "category": "文学", "description": "叙述了地主少爷福贵在动荡时代中经历的种种苦难与生活挣扎。", "cover_url": "https://images.unsplash.com/photo-1506880018603-83d5b814b5a6?w=300&auto=format&fit=crop&q=80"},
        {"title": "百年孤独", "author": "加西亚·马尔克斯", "isbn": "9787544253994", "publish_date": "2011-06-01", "stock": 3, "category": "文学", "description": "魔幻现实主义的代表作，书写布恩迪亚家族七代人在马孔多的兴衰荣辱。", "cover_url": "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=300&auto=format&fit=crop&q=80"},
        {"title": "围城", "author": "钱钟书", "isbn": "9787020018277", "publish_date": "1991-02-01", "stock": 3, "category": "文学", "description": "钱钟书代表长篇小说，深刻讽刺了中产阶级知识分子的“围城”生活心态。", "cover_url": "https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?w=300&auto=format&fit=crop&q=80"},
        {"title": "三体", "author": "刘慈欣", "isbn": "9787536692930", "publish_date": "2008-01-01", "stock": 8, "category": "科技", "description": "中国科幻文学的里程碑之作，探讨人类文明与三体文明在宇宙中的碰撞。", "cover_url": "https://images.unsplash.com/photo-1555066931-4365d14bab8c?w=300&auto=format&fit=crop&q=80"},
        {"title": "白夜行", "author": "东野圭吾", "isbn": "9787544258609", "publish_date": "2013-01-01", "stock": 4, "category": "文学", "description": "东野圭吾的巅峰之作，讲述一段绝望的深情与冰冷的宿命纠缠。", "cover_url": "https://images.unsplash.com/photo-1463320352580-c150f647e287?w=300&auto=format&fit=crop&q=80"},
        {"title": "平凡的世界", "author": "路遥", "isbn": "9787530211724", "publish_date": "2012-03-01", "stock": 5, "category": "文学", "description": "陕北黄土高原上普通农家青年的奋斗与情感历程，时代沧桑史诗。", "cover_url": "https://images.unsplash.com/photo-1506880018603-83d5b814b5a6?w=300&auto=format&fit=crop&q=80"},
        {"title": "朝花夕拾", "author": "鲁迅", "isbn": "9787020009626", "publish_date": "2000-01-01", "stock": 3, "category": "文学", "description": "鲁迅先生的回忆性散文集，展现了对旧时光的温馨回忆与冷峻思考。", "cover_url": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=300&auto=format&fit=crop&q=80"},
        {"title": "边城", "author": "沈从文", "isbn": "9787108006769", "publish_date": "2002-04-01", "stock": 2, "category": "艺术", "description": "湘西茶峒山水间纯真的人情与纯美的爱情，沈从文的诗意抒情名作。", "cover_url": "https://images.unsplash.com/photo-1543002588-bfa74002ed7e?w=300&auto=format&fit=crop&q=80"},
        {"title": "骆驼祥子", "author": "老舍", "isbn": "9787020009749", "publish_date": "1999-01-01", "stock": 4, "category": "历史", "description": "老舍代表作，讲述旧北京洋车夫祥子三起三落、最终堕落的悲惨命运。", "cover_url": "https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?w=300&auto=format&fit=crop&q=80"},
        {"title": "解忧杂货店", "author": "东野圭吾", "isbn": "9787544270014", "publish_date": "2014-05-01", "stock": 5, "category": "文学", "description": "穿越时空的奇妙来信，五个关于抉择与救赎的温馨故事。", "cover_url": "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=300&auto=format&fit=crop&q=80"},
        {"title": "追风筝的人", "author": "卡勒德·胡赛尼", "isbn": "9787208061644", "publish_date": "2006-05-01", "stock": 3, "category": "文学", "description": "阿富汗富家少年哈桑的童年阴影与长达数十年的心灵自我救赎。", "cover_url": "https://images.unsplash.com/photo-1506880018603-83d5b814b5a6?w=300&auto=format&fit=crop&q=80"},
        {"title": "小王子", "author": "安托万·德·圣-埃克苏佩里", "isbn": "9787532754694", "publish_date": "2011-08-01", "stock": 6, "category": "艺术", "description": "献给成人的纯真童话，通过旅行小王子的视角探讨爱、责任与生命的意义。", "cover_url": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=300&auto=format&fit=crop&q=80"},
        {"title": "嫌疑人X的献身", "author": "东野圭吾", "isbn": "9787544241694", "publish_date": "2008-09-01", "stock": 4, "category": "哲学", "description": "数学天才与刑警的智力对决，关于纯爱与献身的悬疑名作。", "cover_url": "https://images.unsplash.com/photo-1555066931-4365d14bab8c?w=300&auto=format&fit=crop&q=80"},
        {"title": "白鹿原", "author": "陈忠实", "isbn": "9787020009756", "publish_date": "1997-12-01", "stock": 3, "category": "历史", "description": "关中平原白、鹿两大家族半个世纪的恩怨纠葛与时代巨变。", "cover_url": "https://images.unsplash.com/photo-1463320352580-c150f647e287?w=300&auto=format&fit=crop&q=80"}
    ]
    
    book_ids = {}
    for book in books_data:
        bid = create_book(
            title=book["title"],
            author=book["author"],
            isbn=book["isbn"],
            publish_date=book["publish_date"],
            stock=book["stock"],
            category=book["category"],
            cover_url=book["cover_url"],
            description=book["description"]
        )
        book_ids[book["title"]] = bid
    
    print(f"成功导入 {len(books_data)} 本图书示例数据。")

    # 4. 插入读者数据 (5 个读者)
    readers_data = [
        {"name": "张伟", "phone": "13800138000", "email": "zhangwei@example.com"},
        {"name": "王芳", "phone": "13900139000", "email": "wangfang@example.com"},
        {"name": "李娜", "phone": "13600136000", "email": "lina@example.com"},
        {"name": "刘洋", "phone": "13700137000", "email": "liuyang@example.com"},
        {"name": "陈静", "phone": "13500135000", "email": "chenjing@example.com"}
    ]
    
    reader_ids = {}
    for reader in readers_data:
        rid = create_reader(
            name=reader["name"],
            phone=reader["phone"],
            email=reader["email"]
        )
        reader_ids[reader["name"]] = rid
        
    print(f"成功导入 {len(readers_data)} 名读者示例数据。")

    # 5. 插入借阅记录 (部分已还，部分未还)
    today = datetime.now()
    date_10_days_ago = (today - timedelta(days=10)).strftime("%Y-%m-%d")
    date_8_days_ago = (today - timedelta(days=8)).strftime("%Y-%m-%d")
    date_5_days_ago = (today - timedelta(days=5)).strftime("%Y-%m-%d")
    date_3_days_ago = (today - timedelta(days=3)).strftime("%Y-%m-%d")
    date_2_days_ago = (today - timedelta(days=2)).strftime("%Y-%m-%d")
    date_1_days_ago = (today - timedelta(days=1)).strftime("%Y-%m-%d")
    
    # 5.1 张伟 10 天前借了《红楼梦》，5 天前归还
    rec_id1 = borrow_book(book_ids["红楼梦"], reader_ids["张伟"], date_10_days_ago)
    return_book(rec_id1, date_5_days_ago)
    
    # 5.2 王芳 8 天前借了《三体》，3 天前归还
    rec_id2 = borrow_book(book_ids["三体"], reader_ids["王芳"], date_8_days_ago)
    return_book(rec_id2, date_3_days_ago)
    
    # 5.3 李娜 5 天前借了《百年孤独》，未归还
    borrow_book(book_ids["百年孤独"], reader_ids["李娜"], date_5_days_ago)
    
    # 5.4 张伟 2 天前又借了《三体》，未归还
    borrow_book(book_ids["三体"], reader_ids["张伟"], date_2_days_ago)
    
    # 5.5 刘洋 1 天前借了《围城》，未归还
    borrow_book(book_ids["围城"], reader_ids["刘洋"], date_1_days_ago)
    
    # 5.6 王芳 1 天前借了《活着》，未归还
    borrow_book(book_ids["活着"], reader_ids["王芳"], date_1_days_ago)
    
    print("成功导入借阅记录示例数据。")
    print("数据库初始化完成！")

if __name__ == "__main__":
    main()
