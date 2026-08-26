"""
ArogyaMitra - SMS Conversation Logic
Supports: English, Hindi, Marathi
Flow: Language -> Card Type -> Pincode -> Hospital Recommendations
"""
import logging
from abdm import find_by_pincode

log = logging.getLogger(__name__)

# ─── Session Store ────────────────────────────────────────────────────────────
# In-memory session to track user progress (Step-by-Step)
sessions = {}

# ─── Multilingual Content ─────────────────────────────────────────────────────
MESSAGES = {
    "en": {
        "welcome": "Welcome to ArogyaMitra.\nPress 1 for English\nPress 2 for Hindi\nPress 3 for Marathi",
        "card_prompt": "Please select your health scheme:\n1. Ration Card\n2. Ayushman Bharat Card\n3. None of the above",
        "location_prompt": "Which city/village are you from? Please enter your 6-digit Pincode:",
        "not_eligible": "Note: You are not eligible for card-specific schemes, but here are the nearest general facilities:",
        "hospital_header": "Nearest hospitals in your region:\n",
        "no_hospitals": "Sorry, no hospitals were found for this Pincode in our database.",
        "invalid": "Invalid choice. Please reply with a number (1, 2, or 3).",
        "pincode_error": "Please enter a valid 6-digit Pincode (e.g., 400601)."
    },
    "hi": {
        "welcome": "ArogyaMitra में आपका स्वागत है।\nअंग्रेजी के लिए 1 दबाएं\nहिंदी के लिए 2 दबाएं\nमराठी के लिए 3 दबाएं",
        "card_prompt": "कृपया अपनी स्वास्थ्य योजना चुनें:\n1. राशन कार्ड\n2. आयुष्मान भारत कार्ड\n3. उपरोक्त में से कोई नहीं",
        "location_prompt": "आप किस शहर/गांव से हैं? कृपया अपना 6 अंकों का पिनकोड दर्ज करें:",
        "not_eligible": "नोट: आप कार्ड-विशिष्ट योजनाओं के लिए पात्र नहीं हैं, लेकिन यहाँ निकटतम सामान्य सुविधाएं हैं:",
        "hospital_header": "आपके क्षेत्र के निकटतम अस्पताल:\n",
        "no_hospitals": "क्षमा करें, हमारे डेटाबेस में इस पिनकोड के लिए कोई अस्पताल नहीं मिला।",
        "invalid": "अमान्य विकल्प। कृपया संख्या (1, 2, या 3) के साथ उत्तर दें।",
        "pincode_error": "कृपया एक वैध 6-अंकीय पिनकोड दर्ज करें (जैसे, 400601)।"
    },
    "mr": {
        "welcome": "ArogyaMitra मध्ये आपले स्वागत आहे.\nइंग्रजीसाठी 1 दाबा\nहिंदीसाठी 2 दाबा\nमराठीसाठी 3 दाबा",
        "card_prompt": "कृपया तुमची आरोग्य योजना निवडा:\n1. रेशन कार्ड\n2. आयुष्मान भारत कार्ड\n3. यापैकी काहीही नाही",
        "location_prompt": "तुम्ही कोणत्या शहरातून/गावातून आहात? कृपया तुमच्या प्रदेशाचा 6-अंकी पिनकोड टाका:",
        "not_eligible": "टीप: तुम्ही कार्ड-विशिष्ट योजनांसाठी पात्र नाही, परंतु येथे जवळच्या सामान्य सुविधा आहेत:",
        "hospital_header": "तुमच्या क्षेत्रातील जवळची रुग्णालये:\n",
        "no_hospitals": "क्षमस्व, आमच्या डेटाबेसमध्ये या पिनकोडसाठी कोणतीही रुग्णालये आढळली नाहीत.",
        "invalid": "अवैध पर्याय. कृपया नंबर (1, 2, किंवा 3) ने उत्तर द्या.",
        "pincode_error": "कृपया वैध 6-अंकी पिनकोड प्रविष्ट करा (उदा. 400601)."
    }
}

# ─── Core Logic Functions ──────────────────────────────────────────────────────

def get_session(phone):
    if phone not in sessions:
        sessions[phone] = {"step": "language", "lang": "en", "answers": {}}
    return sessions[phone]

def reset_session(phone):
    if phone in sessions:
        del sessions[phone]

def build_reply(phone, message_body):
    message_body = message_body.strip()
    session = get_session(phone)
    current_step = session["step"]
    
    # --- STEP 1: LANGUAGE SELECTION ---
    if current_step == "language":
        if message_body == "1": session["lang"] = "en"
        elif message_body == "2": session["lang"] = "hi"
        elif message_body == "3": session["lang"] = "mr"
        else:
            return MESSAGES["en"]["welcome"] # Default welcome
        
        session["step"] = "card"
        return MESSAGES[session["lang"]]["card_prompt"]

    # --- STEP 2: CARD SELECTION ---
    elif current_step == "card":
        lang = session["lang"]
        if message_body in ["1", "2", "3"]:
            session["answers"]["card_type"] = message_body
            session["step"] = "pincode"
            return MESSAGES[lang]["location_prompt"]
        else:
            return MESSAGES[lang]["invalid"]

    # --- STEP 3: PINCODE & FINAL LIST ---
    elif current_step == "pincode":
        lang = session["lang"]
        msgs = MESSAGES[lang]
        
        # Validate Pincode (6 digits)
        if not message_body.isdigit() or len(message_body) != 6:
            return msgs["pincode_error"]
        
        pincode = message_body
        card_type = session["answers"].get("card_type")
        
        # Hospital Lookup using your abdm.py
        hospitals = find_by_pincode(pincode)
        
        # Build the final message
        final_reply = ""
        
        # If "None" selected (Option 3)
        if card_type == "3":
            final_reply += msgs["not_eligible"] + "\n\n"
            
        if not hospitals:
            final_reply += msgs["no_hospitals"]
        else:
            final_reply += msgs["hospital_header"]
            for h in hospitals[:3]: # Show top 3
                final_reply += f"- {h['name']}\n  Type: {h.get('type', 'General')}\n  Contact: {h.get('contact', 'N/A')}\n\n"
        
        # End conversation and reset
        reset_session(phone)
        return final_reply

    return MESSAGES["en"]["welcome"]