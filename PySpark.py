import pymongo
from pyspark import SparkContext
from itertools import combinations

# Kết nối đến MongoDB
client = pymongo.MongoClient("mongodb://localhost:27017")  # Kết nối MongoDB
db = client['BI']  #Database
collection = db['Clickstream']   #Table

# Lấy dữ liệu từ MongoDB và chuyển thành danh sách
cursor = collection.find({})  # Lấy tất cả dữ liệu
data = list(cursor)  # Chuyển dữ liệu thành dạng list

# Khởi tạo SparkContext
sc = SparkContext("local", "MapReduceExample")

# Chuyển dữ liệu MongoDB thành RDD
rdd = sc.parallelize(data)

# Hàm map: Mỗi session sẽ phát sinh các cặp khóa-giá trị (pair) từ các món hàng
def map_function(record):
    # Mỗi session ID sẽ có nhiều món hàng
    session_id = record['session ID']
    item = record['page 2 (clothing model)']  # Lấy món hàng từ 'page 2'
    return (session_id, item)

# Hàm reduce: Nhóm các món hàng theo session ID và tạo cặp từ mỗi session
def reduce_function(a, b):
    return a + b

# Áp dụng Map và Reduce
mapped_rdd = rdd.map(map_function)  # Phát sinh session ID và món hàng
grouped_rdd = mapped_rdd.groupByKey()  # Nhóm theo session ID

# Hàm tạo cặp từ mỗi session ID
def create_pairs(session_data):
    session_id, items = session_data  # session_id và danh sách các món hàng
    pairs = []
    
    # Tạo tất cả các cặp từ danh sách các món hàng trong mỗi session
    for pair in combinations(items, 2):
        pairs.append(pair)
    
    return pairs

# Tính toán cặp món hàng cho tất cả session
final_rdd = grouped_rdd.flatMap(lambda x: create_pairs(x))

# Tính tần suất các cặp món hàng
pair_rdd = final_rdd.map(lambda x: (x, 1)).reduceByKey(lambda a, b: a + b)

# Kiểm tra kết quả thu thập từ final_rdd
result = pair_rdd.collect()  # Lấy kết quả từ RDD
print("Collected result:", result)  # In ra kết quả

# Lưu kết quả vào collection mới trong MongoDB
if result:
    output_collection = db['Demo_Frequency']  # Tạo collection Frequency để lưu kết quả
    output_data = [{"pair": pair, "count": count} for pair, count in result]
    output_collection.insert_many(output_data)  # Lưu vào collection Frequency
    print("Data has been saved to MongoDB in the 'Frequency_Spark2' collection.")
else:
    print("No pairs generated. Nothing to save.")

# Dừng SparkContext
sc.stop()
