import requests
import json

# API基础URL
BASE_URL = "http://localhost:8000"

# 测试获取所有设备
def test_get_devices():
    print("=== 测试获取所有设备 ===")
    response = requests.get(f"{BASE_URL}/api/devices")
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.json()}")
    print()

# 测试创建设备
def test_create_device():
    print("=== 测试创建设备 ===")
    device_data = {
        "device_id": "test_device_001",
        "device_name": "测试设备"
    }
    response = requests.post(f"{BASE_URL}/api/devices", json=device_data)
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.json()}")
    print()

# 测试更新设备
def test_update_device():
    print("=== 测试更新设备 ===")
    update_data = {
        "device_name": "更新后的测试设备",
        "status": "running"
    }
    response = requests.put(f"{BASE_URL}/api/devices/test_device_001", json=update_data)
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.json()}")
    print()

# 测试健康检查
def test_health_check():
    print("=== 测试健康检查 ===")
    response = requests.get(f"{BASE_URL}/health")
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.json()}")
    print()

if __name__ == "__main__":
    print("开始测试API接口...\n")
    test_health_check()
    test_get_devices()
    test_create_device()
    test_get_devices()
    test_update_device()
    test_get_devices()
    print("测试完成！")
