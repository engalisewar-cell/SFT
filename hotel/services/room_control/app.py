from flask import Flask, request, jsonify
import threading
import time

app = Flask(__name__)

# Mock Hardware State (Digital Twin)
room_state = {
    "101": {
        "lights": "OFF",
        "curtains": "CLOSED",
        "ac_temp": 24,
        "door": "LOCKED",
        "privacy": "OFF"
    }
}

# In a real scenario, this connects to MQTT
def publish_mqtt_command(room_id, device, value):
    # Simulation of MQTT publish
    print(f"[MQTT OUT] hotel/rooms/{room_id}/sys/{device}/set -> {value}")
    return True

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "online", "type": "edge-service"}), 200

@app.route('/rooms/<room_id>/state', methods=['GET'])
def get_room_state(room_id):
    state = room_state.get(room_id)
    if not state:
        return jsonify({"error": "Room not found"}), 404
    return jsonify(state), 200

@app.route('/rooms/<room_id>/control', methods=['POST'])
def control_room(room_id):
    """
    Low Latency Endpoint (~10-20ms processing time)
    """
    if room_id not in room_state:
        return jsonify({"error": "Room not found"}), 404
        
    data = request.get_json()
    command_type = data.get('device') # lights, curtains, ac
    value = data.get('value')
    
    # Update Digital Twin
    if command_type in room_state[room_id]:
        room_state[room_id][command_type] = value
        
        # Fire and forget MQTT command (Async in real world)
        publish_mqtt_command(room_id, command_type, value)
        
        return jsonify({
            "success": True, 
            "new_state": room_state[room_id]
        }), 200
    else:
        return jsonify({"error": "Invalid device"}), 400

@app.route('/rooms/<room_id>/scene', methods=['POST'])
def set_scene(room_id):
    data = request.get_json()
    scene = data.get('scene') # 'relax', 'focus', 'sleep'
    
    if room_id not in room_state:
        return jsonify({"error": "Room not found"}), 404
        
    changes = {}
    if scene == 'relax':
        changes = {"lights": "DIM_Warm", "curtains": "CLOSED", "privacy": "ON"}
    elif scene == 'morning':
        changes = {"lights": "ON_Cool", "curtains": "OPEN", "privacy": "OFF"}
    elif scene == 'sleep':
        changes = {"lights": "OFF", "curtains": "CLOSED", "ac_temp": 22}
        
    room_state[room_id].update(changes)
    
    # Send multiple MQTT commands
    for dev, val in changes.items():
        publish_mqtt_command(room_id, dev, val)
        
    return jsonify({"success": True, "scene": scene, "state": room_state[room_id]}), 200

if __name__ == '__main__':
    # Edge services runs on a different port
    app.run(host='0.0.0.0', port=5002, debug=True)
