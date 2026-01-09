from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# Mock Guest Data (Profile Service needs a DB)
guest_profiles = {
    "vip_guest_001": {
        "name": "Mr. Bruce Wayne",
        "tier": "Royal VIP",
        "preferences": {
            "temp": 21,
            "lighting": "Dark",
            "drinks": ["Black Coffee", "Sparkling Water"]
        },
        "current_room": "101"
    }
}

ROOM_SERVICE_URL = "http://localhost:5002"
AI_SERVICE_URL = "http://localhost:5004"
AUDIT_SERVICE_URL = "http://localhost:5006"

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "alive", "service": "guest-orchestrator"}), 200

@app.route('/guests/<guest_id>', methods=['GET'])
def get_profile(guest_id):
    profile = guest_profiles.get(guest_id)
    if not profile:
        return jsonify({"error": "Guest not found"}), 404
    return jsonify(profile), 200

@app.route('/guests/<guest_id>/checkin', methods=['POST'])
def guest_checkin(guest_id):
    """
    Complex Orchestration:
    1. Retrieve Preferences
    2. Configure Room (Call Room Service)
    3. Notify Staff (Mock)
    """
    profile = guest_profiles.get(guest_id)
    if not profile:
        return jsonify({"error": "Guest not found"}), 404
    
    room_id = profile['current_room']
    prefs = profile['preferences']
    
    # Orchestration Logic
    try:
        # 1. Audit Log: Start Check-in
        requests.post(f"{AUDIT_SERVICE_URL}/log", json={
            "service": "orchestrator", "action": "checkin_start", "details": f"Guest {guest_id}"
        })

        # 2. AI Prediction
        # Ask AI what the best settings are for "now"
        ai_response = requests.post(f"{AI_SERVICE_URL}/predict/room-settings", json={
            "guest_id": guest_id,
            "time_of_day": "evening" # Dynamic in real usage
        })
        ai_suggestions = ai_response.json().get('suggested_actions', [])
        
        # 3. Apply Preferences (Merge AI suggestions with profile prefs)
        # Priority: User Prefs > AI Suggestions
        
        # Basic Room Control
        requests.post(f"{ROOM_SERVICE_URL}/rooms/{room_id}/control", json={
            "device": "ac_temp",
            "value": prefs['temp']
        })
        
        # Apply AI suggestions
        for action in ai_suggestions:
             requests.post(f"{ROOM_SERVICE_URL}/rooms/{room_id}/control", json=action)
        
        # 4. Success Log
        requests.post(f"{AUDIT_SERVICE_URL}/log", json={
            "service": "orchestrator", "action": "checkin_complete", "details": f"Room {room_id} ready"
        })
        
        return jsonify({
            "status": "Check-in complete",
            "room_prepared": True,
            "ai_optimization": True,
            "message": f"Welcome {profile['name']}"
        }), 200
        
    except requests.exceptions.ConnectionError as e:
        return jsonify({"error": f"Service communication failed: {str(e)}"}), 503

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003, debug=True)
