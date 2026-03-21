from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import devices, alarms, operation_logs, user_params
from database import engine, Base
from mqtt_client import connect_mqtt, disconnect_mqtt

# 删除并重新创建数据库表
from sqlalchemy import text

# 禁用外键约束
with engine.connect() as conn:
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
    # 先删除可能存在的表（如果存在）
    conn.execute(text("DROP TABLE IF EXISTS operation_data"))
    conn.execute(text("DROP TABLE IF EXISTS parameters"))
    conn.commit()

# 删除所有表
Base.metadata.drop_all(bind=engine)

# 重新创建所有表
Base.metadata.create_all(bind=engine)

# 重新启用外键约束
with engine.connect() as conn:
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
    conn.commit()

print("Database tables recreated successfully")

# 创建FastAPI应用实例
app = FastAPI(
    title="Oil Pump System API",
    description="API for oil pump monitoring and control system",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3001", "http://localhost:3002", "http://localhost:3003", "http://localhost:3004"],  # 前端地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 集成路由
app.include_router(devices.router)
app.include_router(alarms.router)
app.include_router(operation_logs.router)
app.include_router(user_params.router)

# 启动事件
@app.on_event("startup")
def startup_event():
    # 连接MQTT
    connect_mqtt()
    print("Application startup complete")

# 关闭事件
@app.on_event("shutdown")
def shutdown_event():
    # 断开MQTT连接
    disconnect_mqtt()
    print("Application shutdown complete")

# 根路径
@app.get("/")
def read_root():
    return {"message": "Welcome to Oil Pump System API"}

# 健康检查
@app.get("/health")
def health_check():
    return {"status": "healthy"}

# 启动服务器
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
