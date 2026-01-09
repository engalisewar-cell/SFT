from flask import Flask, request, jsonify
import uuid
import datetime

app = Flask(__name__)

# Mock Database: Guest Folios
folios = {
    # guest_id: { total: float, transactions: [] }
    "vip_guest_001": {
        "name": "Bruce Wayne",
        "room": "101",
        "total": 5500.00, # Room base rate included
        "currency": "AED",
        "transactions": [
            {"id": "tx_init", "date": "2026-01-03 14:00", "desc": "Room Rate (3 Nights)", "amount": 5500.00, "service": "Front Desk"}
        ]
    }
}

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "cashier_ready"}), 200

@app.route('/folios', methods=['GET'])
def get_all_folios():
    return jsonify(folios), 200

@app.route('/folio/<guest_id>', methods=['GET'])
def get_folio(guest_id):
    folio = folios.get(guest_id)
    if not folio:
        return jsonify({"error": "Folio not found"}), 404
    return jsonify(folio), 200

@app.route('/charge', methods=['POST'])
def charge_room():
    data = request.get_json()
    guest_id = data.get('guest_id')
    amount = float(data.get('amount'))
    desc = data.get('description')
    service = data.get('service') # e.g. 'Restaurant', 'Spa'
    
    if guest_id not in folios:
        return jsonify({"error": "Guest folio not found"}), 404
        
    tx = {
        "id": str(uuid.uuid4())[:8],
        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "desc": desc,
        "amount": amount,
        "service": service
    }
    
    folios[guest_id]['transactions'].append(tx)
    folios[guest_id]['total'] += amount
    return jsonify({"success": True}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5007, debug=True)
