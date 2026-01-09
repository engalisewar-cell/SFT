from flask import Flask, request, jsonify
import time
import threading

# Real implementation would use paho-mqtt to bridge HTTP -> MQTT
# import paho.mqtt.client as mqtt

app = Flask(__name__)

# Mock MQTT topics
active_topics = {}

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "connected", "broker": "mock-internal"}), 200

@app.route('/publish', methods=['POST'])
def publish_message():
    """
    Bridge for cloud services to send commands to Edge devices via MQTT
    """
    data = request.get_json()
    topic = data.get('topic')
    message = data.get('message')
    
    print(f" [IoT Gateway] Publishing to {topic}: {message}")
    
    # In reality: client.publish(topic, message)
    active_topics[topic] = message
    
    return jsonify({"status": "published", "timestamp": time.time()}), 200

@app.route('/subscribe', methods=['POST'])
def subscribe_topic():
    # Only for inspection/debugging in this mock
    data = request.get_json()
    topic = data.get('topic')
    last_msg = active_topics.get(topic, None)
    return jsonify({"topic": topic, "last_message": last_msg}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5005, debug=True)
