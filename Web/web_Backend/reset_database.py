import mysql.connector
from mysql.connector import Error

# 数据库连接配置
config = {
    'user': 'root',
    'password': '123456',
    'host': 'localhost',
    'database': 'oil_pump_db'
}

try:
    # 连接到数据库
    connection = mysql.connector.connect(**config)
    cursor = connection.cursor()
    
    # 删除现有表
    tables = ['operation_logs', 'user_params', 'alarms', 'devices']
    for table in tables:
        try:
            cursor.execute(f"DROP TABLE IF EXISTS {table}")
            print(f"Table {table} dropped successfully")
        except Error as e:
            print(f"Error dropping table {table}: {e}")
    
    # 提交更改
    connection.commit()
    print("Database reset successfully")
    
except Error as e:
    print(f"Error connecting to database: {e}")
finally:
    if connection.is_connected():
        cursor.close()
        connection.close()
        print("Connection closed")
