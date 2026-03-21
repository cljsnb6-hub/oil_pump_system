import paho.mqtt.client as mqtt
import json
import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from database import SessionLocal
from models import Device
import time

load_dotenv()

MQTT_BROKER_HOST = os.getenv("MQTT_BROKER_HOST", "127.0.0.1")
MQTT_BROKER_PORT = int(os.getenv("MQTT_BROKER_PORT", "1883"))
MQTT_TOPIC_PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "pump")
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "chen")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "cl20030724")

print(f"[INFO] MQTT Config: host={MQTT_BROKER_HOST}, port={MQTT_BROKER_PORT}, username={MQTT_USERNAME}")

mqtt_client = None
mqtt_connected = False

def on_connect(client, userdata, flags, rc, properties=None):
    global mqtt_connected
    print(f"[INFO] MQTT connection callback: rc={rc}")
    if rc == 0:
        print("[INFO] Connected to MQTT broker successfully!")
        mqtt_connected = True
        client.subscribe(f"{MQTT_TOPIC_PREFIX}/+/sensor")
    else:
        print(f"[WARNING] MQTT connection failed with code {rc}")

def on_message(client, userdata, msg):
    try:
        topic_parts = msg.topic.split("/")
        if len(topic_parts) >= 3:
            device_id = topic_parts[1]
            payload = json.loads(msg.payload.decode())
            
            db = SessionLocal()
            try:
                device = db.query(Device).filter(Device.device_id == device_id).first()
                if device:
                    device.last_online = datetime.now()
                    if device.status == "stopped":
                        device.status = "running"
                    db.commit()
                    print(f"[INFO] Updated device {device_id} status and last_online time")
                else:
                    print(f"[INFO] Device {device_id} not found in database")
            finally:
                db.close()
    except Exception as e:
        print(f"[ERROR] Error processing MQTT message: {e}")

def connect_mqtt():
    global mqtt_client, mqtt_connected
    
    try:
        mqtt_client = mqtt.Client()
        # 设置用户名和密码，使用认证连接
        mqtt_client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
        mqtt_client.on_connect = on_connect
        mqtt_client.on_message = on_message
        
        print(f"[INFO] Attempting to connect to MQTT broker at {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}")
        result = mqtt_client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, 60)
        print(f"[INFO] MQTT connect() returned: {result}")
        mqtt_client.loop_start()
        
        for i in range(5):
            if mqtt_connected:
                break
            time.sleep(1)
            
        if not mqtt_connected:
            print("[WARNING] MQTT connection not established after 5 seconds, continuing without MQTT...")
            
    except Exception as e:
        print(f"[WARNING] MQTT connection error: {type(e).__name__}: {e}")
        print("[INFO] Continuing without MQTT functionality...")

def disconnect_mqtt():
    global mqtt_client
    if mqtt_client:
        try:
            mqtt_client.loop_stop()
            mqtt_client.disconnect()
            print("[INFO] MQTT client stopped")
        except:
            pass
