from flask import Flask, request, jsonify
import jwt
import datetime
import os
import uuid

app = Flask(__name__)
# Secret key should be in env vars in production
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'royal_stay_secret_key_2026')

# Mock Database for MVP
users_db = {
    "admin": {"password": "adminpoints123", "role": "admin", "id": str(uuid.uuid4())},
    "guest_vip": {"password": "vip_password", "role": "guest", "id": "vip_guest_001"}
}

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "service": "identity-service"}), 200

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = users_db.get(username)
    
    if user and user['password'] == password:
        # Generate JWT Token
        token = jwt.encode({
            'user_id': user['id'],
            'role': user['role'],
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, app.config['SECRET_KEY'], algorithm="HS256")

        return jsonify({
            "token": token,
            "user_id": user['id'],
            "role": user['role']
        }), 200
    
    return jsonify({"error": "Invalid credentials"}), 401

@app.route('/verify', methods=['POST'])
def verify_token():
    token = request.json.get('token')
    if not token:
        return jsonify({"valid": False}), 400
    
    try:
        data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
        return jsonify({"valid": True, "data": data}), 200
    except jwt.ExpiredSignatureError:
        return jsonify({"valid": False, "error": "Expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"valid": False, "error": "Invalid"}), 401

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
