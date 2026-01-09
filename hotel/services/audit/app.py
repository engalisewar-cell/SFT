from flask import Flask, request, jsonify
import datetime

app = Flask(__name__)

audit_log = []

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "logging", "count": len(audit_log)}), 200

@app.route('/log', methods=['POST'])
def log_event():
    data = request.get_json()
    entry = {
        "id": len(audit_log) + 1,
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "service": data.get('service'),
        "action": data.get('action'),
        "details": data.get('details'),
        "severity": data.get('severity', 'INFO')
    }
    
    audit_log.append(entry)
    print(f" [AUDIT] {entry['timestamp']} - {entry['service']}: {entry['action']}")
    
    return jsonify({"logged": True, "id": entry['id']}), 201

@app.route('/logs', methods=['GET'])
def get_logs():
    return jsonify(audit_log), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5006, debug=True)
