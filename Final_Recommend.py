import pymongo

# Kết nối đến MongoDB
client = pymongo.MongoClient("mongodb://localhost:27017")  # Kết nối MongoDB

# Kết nối đến database Clickstream và Frequency
clickstream_db = client['BI']  # Database BI chứa Clickstream
clickstream_collection = clickstream_db['Clickstream']  # Collection Clickstream
frequency_collection = clickstream_db['Frequency_Spark2']  # Collection Frequency
output_collection = clickstream_db['Final_Recommendations']  # Tạo collection để lưu các gợi ý

# Hàm để lấy tất cả sản phẩm người dùng đã xem từ Clickstream (cùng session ID)
def get_all_viewed_products():
    # Sử dụng aggregate để lấy tất cả sản phẩm mà người dùng đã xem theo session ID
    pipeline = [
        {
            "$group": {
                "_id": "$session ID",  # Nhóm theo session ID
                "viewed_products": {"$push": "$page 2 (clothing model)"}  # Lưu danh sách sản phẩm đã xem trong mỗi session
            }
        }
    ]
    
    cursor = clickstream_collection.aggregate(pipeline)
    viewed_products_by_session = {doc['_id']: doc['viewed_products'] for doc in cursor}
    return viewed_products_by_session

# Hàm để lấy tất cả cặp sản phẩm từ Frequency collection
def get_all_product_pairs():
    # Sử dụng aggregate để lấy tất cả các cặp sản phẩm từ Frequency collection
    pipeline = [
        {
            "$project": {
                "pair": 1,
                "count": 1  # Chọn các cặp sản phẩm và tần suất của chúng
            }
        }
    ]
    
    cursor = frequency_collection.aggregate(pipeline)
    product_pairs = []
    
    # Lưu các cặp sản phẩm với tần suất tương ứng
    for rec in cursor:
        pair = tuple(sorted(rec["pair"]))  # Đảm bảo cặp sản phẩm không bị đảo ngược
        product_pairs.append((pair, rec["count"]))
    
    return product_pairs

# Hàm để lấy gợi ý sản phẩm dựa trên sản phẩm đã xem, chỉ gợi ý sản phẩm có tần suất cao nhất
def get_recommendations(viewed_products, all_product_pairs):
    recommendations = {}
    
    for product in viewed_products:
        # Tạo danh sách các cặp sản phẩm có liên quan đến sản phẩm đã xem
        related_pairs = []
        
        for (pair, count) in all_product_pairs:
            if product in pair:
                related_pairs.append((pair, count))
        
        # Sắp xếp các cặp theo tần suất cao nhất
        related_pairs.sort(key=lambda x: x[1], reverse=True)
        
        # Lọc cặp có tần suất cao nhất và gợi ý sản phẩm
        if related_pairs:
            pair, _ = related_pairs[0]  # Lấy cặp có tần suất cao nhất
            # Gợi ý sản phẩm từ cặp (không phải sản phẩm đã xem)
            if pair[0] != product:
                recommendations[pair[0]] = product
            else:
                recommendations[pair[1]] = product
    
    return list(recommendations.keys())

# Hàm lưu gợi ý vào database mới
def save_recommendations(session_id, recommendations):
    # Lưu vào collection Recommendations trong ProductRecommendationsDB
    if recommendations:
        data = {"session ID": session_id, "recommendations": recommendations}
        output_collection.insert_one(data)
        print(f"Recommendations for session {session_id} saved successfully.")
    else:
        print(f"No recommendations found for session {session_id}.")

# Lấy tất cả sản phẩm người dùng đã xem và cặp sản phẩm từ Frequency
viewed_products_by_session = get_all_viewed_products()
all_product_pairs = get_all_product_pairs()

# Lấy gợi ý cho tất cả session ID
for session_id, viewed_products in viewed_products_by_session.items():
    recommendations = get_recommendations(viewed_products, all_product_pairs)
    save_recommendations(session_id, recommendations)
