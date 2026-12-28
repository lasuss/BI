from pymongo import MongoClient

# Kết nối với MongoDB
client = MongoClient("mongodb://localhost:27017/")

# Chọn database và collection
db = client["BI"]  
collection = db["Clickstream"] 

#Hàm gọi collection 
def get_collection():
    return collection

# Kiểm tra kết nối bằng cách lấy một bản ghi
for record in collection.find().limit(5):
    print(record)

