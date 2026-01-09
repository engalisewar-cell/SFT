import requests
import time
import json

# Configuration
BASE_URL = "http://localhost"
PORTS = {
    "identity": 5001,
    "room": 5002,
    "orchestrator": 5003,
    "ai": 5004,
    "iot": 5005,
    "audit": 5006
}

def print_header(text):
    print(f"\n{'='*50}")
    print(f" {text}")
    print(f"{'='*50}")

def step(text):
    print(f"\n[STEP] {text}...")
    time.sleep(1)

def main():
    print_header("ROYAL STAY OS - VIP GUEST SCENARIO")
    
    # 1. Identity Service: Login
    step("Authenticating Front Desk System")
    try:
        auth_resp = requests.post(f"{BASE_URL}:{PORTS['identity']}/login", json={
            "username": "admin", "password": "adminpoints123"
        })
        if auth_resp.status_code == 200:
            token = auth_resp.json()['token']
            print(f" ✅ Authenticated! Token: {token[:15]}...")
        else:
            print(" ❌ Authentication Failed")
            return
    except Exception as e:
        print(f" ❌ Service not reachable: {e}")
        return

    # 2. Stay Orchestration: Check-in
    guest_id = "vip_guest_001"
    step(f"Initiating Check-in for VIP Guest: {guest_id}")
    
    try:
        checkin_resp = requests.post(f"{BASE_URL}:{PORTS['orchestrator']}/guests/{guest_id}/checkin")
        
        if checkin_resp.status_code == 200:
            data = checkin_resp.json()
            print(f" ✅ Check-in Successful!")
            print(f"    Message: {data.get('message')}")
            print(f"    AI Optimization: {data.get('ai_optimization')}")
        else:
             print(f" ❌ Check-in Failed: {checkin_resp.status_code}")
    except Exception as e:
        print(f" ❌ Orchestrator Error: {e}")

    # 3. Room Service: Verify State (Digital Twin)
    step("Verifying Room 101 State (Edge Digital Twin)")
    try:
        room_resp = requests.get(f"{BASE_URL}:{PORTS['room']}/rooms/101/state")
        state = room_resp.json()
        print(f" 🏠 Room State:")
        print(f"    - Lights: {state.get('lights')} (Controlled by AI?)")
        print(f"    - Temp:   {state.get('ac_temp')}°C (User Preference)")
        print(f"    - Curtains: {state.get('curtains')}")
    except:
        print(" ❌ Could not read room state")

    # 4. Audit Service: Check Logs
    step("Checking Compliance Logs")
    try:
        logs_resp = requests.get(f"{BASE_URL}:{PORTS['audit']}/logs")
        logs = logs_resp.json()
        print(f" 📜 Total Logs: {len(logs)}")
        if logs:
            last_log = logs[-1]
            print(f"    Last Action: {last_log.get('action')} by {last_log.get('service')}")
    except:
        print(" ❌ Audit service silent")

    print_header("DEMO COMPLETE")

if __name__ == "__main__":
    main()
