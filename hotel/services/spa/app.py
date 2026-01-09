from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

BILLING_URL = "http://localhost:5007"

SERVICES = [
    {"id": "sauna_1h", "name": "Private Sauna Access (1h)", "price": 150},
    {"id": "massage_royal", "name": "Royal Thai Massage (90m)", "price": 600}
]

@app.route('/services', methods=['GET'])
def get_services():
    return jsonify(SERVICES), 200

@app.route('/book', methods=['POST'])
def book_service():
    data = request.get_json()
    guest_id = data.get('guest_id')
    service_id = data.get('service_id')
    
    service = next((s for s in SERVICES if s['id'] == service_id), None)
    if not service:
        return jsonify({"error": "Service not found"}), 404
        
    # Charge Room
    try:
        requests.post(f"{BILLING_URL}/charge", json={
            "guest_id": guest_id,
            "amount": service['price'],
            "description": f"Spa Booking: {service['name']}",
            "service": "Spa & Wellness"
        })
        return jsonify({"status": "booked", "message": "Your slot is confirmed. Please arrive 10m early."}), 200
    except:
        return jsonify({"error": "Billing failed"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5009, debug=True)
