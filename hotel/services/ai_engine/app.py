from flask import Flask, request, jsonify
import random

app = Flask(__name__)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ready", "model": "v1.0-rule-based"}), 200

@app.route('/predict/room-settings', methods=['POST'])
def predict_settings():
    """
    Predicts optimal room settings based on guest history and time.
    Internal Service - called by Orchestrator.
    """
    data = request.get_json()
    guest_id = data.get('guest_id')
    time_of_day = data.get('time_of_day', 'evening') # morning, afternoon, evening
    
    # Mock AI Logic
    # In real world: Load .pkl model -> inputs -> inference
    
    prediction = {
        "confidence": 0.95,
        "suggested_actions": []
    }
    
    if time_of_day == 'morning':
        prediction["suggested_actions"] = [
            {"device": "curtains", "value": "OPEN"},
            {"device": "lights", "value": "ON_Cool"}
        ]
    elif time_of_day == 'evening':
        prediction["suggested_actions"] = [
            {"device": "curtains", "value": "CLOSED"},
            {"device": "lights", "value": "DIM_Warm"},
            {"device": "ac_temp", "value": 22}
        ]
        
    return jsonify(prediction), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5004, debug=True)
