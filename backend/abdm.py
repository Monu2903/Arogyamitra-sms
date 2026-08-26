"""ABDM facility registry helper (lightweight).

This helper provides a simple JSON/CSV loader and a small lookup API by pincode
and intent type. It's intentionally minimal — it allows you to drop a pre-downloaded
ABDM export (JSON list) into `backend/data/abdm_facilities.json` or provide a
CSV with columns: name,type,pincode,contact,distance.
"""
from pathlib import Path
import json
import csv
import logging
from typing import List, Dict

# Complete list of hospitals for your demo
FACILITIES: List[Dict] = [
    {
        "name": "Jupiter Hospital",
        "pincode": "400601",
        "contact": "022-21725555",
        "type": "General"
    },
    {
        "name": "Bethany Hospital",
        "pincode": "400610",
        "contact": "022-21725111",
        "type": "General"
    },
    {
        "name": "Hiranandani Hospital",
        "pincode": "400607",
        "contact": "022-25862700",
        "type": "Multi-specialty"
    },
    {
        "name": "Civil Hospital Thane",
        "pincode": "400601",
        "contact": "022-25471541",
        "type": "Government"
    }
]

def find_by_pincode(pincode: str) -> List[Dict]:
    """Returns hospitals matching the given pincode."""
    return [f for f in FACILITIES if f['pincode'] == pincode]
    
def find_nearest(pincode: str, intent: str) -> Optional[Dict]:
    """Return best matching facility for pincode and intent, or None."""
    candidates = find_by_pincode(pincode)
    if not candidates:
        return None
    if intent == 'maternal':
        for f in candidates:
            if 'maternal' in (f.get('type') or '').lower() or 'delivery' in (f.get('type') or '').lower():
                return f
    if intent == 'emergency':
        for f in candidates:
            if 'emergency' in (f.get('type') or '').lower() or 'trauma' in (f.get('type') or '').lower():
                return f
    # fallback to first candidate
    return candidates[0]


def facilities_count() -> int:
    return len(_FACILITIES)
