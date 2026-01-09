from flask import Flask, request, jsonify
import requests

app = Flask(__name__)
BILLING_URL = "http://localhost:5007"

MENU = [
    {"id": 1, "name": "Wagyu Beef Burger", "price": 120},
    {"id": 2, "name": "Lobster Thermidor", "price": 280},
    {"id": 3, "name": "Royal Caviar", "price": 450},
    {"id": 4, "name": "Voss Water", "price": 45}
]

@app.route('/menu', methods=['GET'])
def get_menu():
    return jsonify(MENU), 200

@app.route('/order', methods=['POST'])
def place_order():
    data = request.get_json()
    guest_id = data.get('guest_id')
    items = data.get('item_ids')
    
    total = sum([next((m['price'] for m in MENU if m['id'] == int(i)), 0) for i in items])
    if total == 0: return jsonify({"error": "Empty"}), 400
    
    try:
        requests.post(f"{BILLING_URL}/charge", json={
            "guest_id": guest_id, "amount": total, 
            "description": f"Dining Order ({len(items)} items)", "service": "Restaurant"
        })
        return jsonify({"status": "confirmed"}), 200
    except:
        return jsonify({"error": "Billing failed"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5008, debug=True)
