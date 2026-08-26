from flask import Flask, request, jsonify
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# --- CONFIGURATION (Update these TWO when you get to the new Wi-Fi) ---
# 1. Run 'ipconfig' on your laptop and put the new IPv4 here:
LAPTOP_IP = "192.168.0.104" 
# 2. Check the IP shown inside the Traccar App on Phone A:
PHONE_A_IP = "192.168.0.102" 

TRACCAR_URL = f"http://{PHONE_A_IP}:8082/api/send"
TRACCAR_TOKEN = "7356a82c-cee1-4107-9baf-c579da9eb194"

user_sessions = {}

def send_sms_via_traccar(to_number, message_body):
    headers = {"Authorization": f"{TRACCAR_TOKEN}", "Content-Type": "application/json"}
    payload = {"to": to_number.replace(" ", "").strip(), "message": message_body}
    try:
        response = requests.post(TRACCAR_URL, json=payload, headers=headers, timeout=10)
        if response.status_code not in [200, 201, 202]:
            # Fallback for different Traccar versions
            headers["Authorization"] = f"Bearer {TRACCAR_TOKEN}"
            requests.post(TRACCAR_URL, json=payload, headers=headers, timeout=10)
    except Exception as e:
        print(f"📡 Traccar Connection Error: {e}")

@app.route('/webhook/sms', methods=['POST'])
def webhook():
    try:
        data = request.get_json() if request.is_json else request.form
        
        # --- DYNAMIC RECOVERY (Fixes the %from and %msg issues) ---
        raw_phone = str(data.get('from', '')).strip()
        # If the app fails to send the number, we use the IP of the phone as the ID
        user_id = raw_phone if ("%" not in raw_phone and raw_phone != "") else request.remote_addr

        raw_text = str(data.get('text', '')).strip()
        # If the app sends %msg, we force a "HI" to start the logic flow
        incoming_msg = raw_text.upper() if ("%" not in raw_text and raw_text != "") else "HI"

        print(f"📩 Webhook Triggered | Source: {request.remote_addr} | User: {user_id} | Msg: {incoming_msg}")

        # Initialize Session
        if user_id not in user_sessions:
            user_sessions[user_id] = {"step": "START", "lang": None}
        
        state = user_sessions[user_id]
        reply = ""

        # --- AROGYAMITRA LOGIC ---
        if incoming_msg in ["NAMASTE", "HELLO", "HI"] or (state["step"] == "START" and state["lang"] is None):
            reply = "आरोग्यमित्र में आपका स्वागत है। \n\nमराठी साठी 'M' दाबा\nதமிழுக்கு 'T' அழுத்தவும்\nहिंदी के लिए 'H' दबाएँ"
            state["step"] = "CHOOSE_LANG"

        elif state["step"] == "CHOOSE_LANG":
            state["lang"] = incoming_msg
            if incoming_msg == "M":
                reply = "तुमच्याकडे रेशन कार्ड आहे का? १ दाबा.\n आयुष्मान भारत कार्ड आहे का? २ दाबा.\n नसेल तर ३ दाबा."
            elif incoming_msg == "T":
                reply = "உங்களிடம் ரேஷன் கார்டு இருக்கிறதா? 1 அழுத்தவும்."
            else:
                reply = "क्या आपके पास राशन कार्ड है? 1 दबाएं।"
            state["step"] = "CHOOSE_CARD"

        elif state["step"] == "CHOOSE_CARD":
            city_list = "\n1: Mumbai\n2: Thane\n3: Pune\n4: Ratnagiri\n5: Raigad"
            reply = f"Select City / शहर निवडा / நகரம்:{city_list}"
            state["step"] = "CHOOSE_CITY"

        elif state["step"] == "CHOOSE_CITY":
            hospitals = {
                "1": "1. BYL Nair\n2. JJ\n3. KEM\n4. Sion\n5. Kasturba",
                "2": "1. CSMH\n2. DY Patil\n3. NMMC\n4. Indravati\n5. VSGH",
                "3": "District Pune, Sassoon, Symbiosis, YCM, Bharti",
                "4": "1. Civil Hospital Ratnagiri\n2. B.K.L. Walawalkar Hospital",
                "5": "Civil Alibag, Life Line, MGM"
            }
            selected = hospitals.get(incoming_msg, "Data not found.")
            reply = f"Hospitals:\n{selected}\n\nधन्यवाद!"
            state["step"] = "START"

        # If ID is an IP, send to a test number so the code doesn't break
        final_to = user_id if not user_id.startswith("192.") else "+91XXXXXXXXXX"
        
        if reply:
            send_sms_via_traccar(final_to, reply)
            return jsonify({"status": "success"}), 200

    except Exception as e:
        print(f"🔥 Critical Error: {e}")
        return jsonify({"status": "error"}), 500

if __name__ == '__main__':
    print(f"🚀 ArogyaMitra Backend starting on http://{LAPTOP_IP}:5000")    
    # host='0.0.0.0' allows ANY device on the Wi-Fi to connect
    app.run(host='0.0.0.0', port=5000, debug=True)
