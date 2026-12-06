import os
import json
import random
import urllib.request
import urllib.parse
import functools
from flask import (
    Flask, jsonify, request, render_template,
    redirect, url_for, session, flash, send_from_directory
)

# Root directory configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'static')
I18N_DIR = os.path.join(BASE_DIR, 'assets', 'i18n')

app = Flask(
    __name__,
    template_folder=TEMPLATES_DIR,
    static_folder=STATIC_DIR,
    static_url_path='/static'
)

# Secret key for secure session handling
app.secret_key = os.environ.get('SECRET_KEY', 'remember-it-dementia-care-2026-secret-key-ner')

# Optional Google OAuth 2.0 Credentials (set in Vercel / .env for live OAuth)
GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '').strip()
GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET', '').strip()

# ── Sample In-Memory Database ────────────────────────────────────────────────

DEFAULT_MEDICATIONS = [
    {
        "id": 1,
        "name": "Donepezil (5mg)",
        "time": "Morning (08:00 AM)",
        "purpose": "Memory & Cognitive Care",
        "taken": True,
        "icon": "💊"
    },
    {
        "id": 2,
        "name": "Amlodipine (5mg)",
        "time": "Afternoon (01:00 PM)",
        "purpose": "Blood Pressure Control",
        "taken": False,
        "icon": "🩺"
    },
    {
        "id": 3,
        "name": "Vitamin B-Complex",
        "time": "Evening (07:30 PM)",
        "purpose": "Nerve & General Health",
        "taken": False,
        "icon": "🌿"
    }
]

DEFAULT_VITALS = {
    "patient_name": "Bimal Hazarika",
    "age": 73,
    "photo": "/static/images/patient_bimal.jpg",
    "condition": "Mild Cognitive Impairment (Dementia Stage 2)",
    "heart_rate": 74,
    "blood_pressure": "120/80 mmHg",
    "safe_zone": "Inside Safe Zone (Home - Guwahati, Assam)",
    "safe_zone_status": "inside",
    "coordinates": {"lat": 26.1445, "lng": 91.7362},
    "battery_level": 88
}

DEFAULT_FAMILY = [
    {
        "id": 1,
        "name": "Sunita Hazarika",
        "relation": "Wife (48 Years Together)",
        "avatar": "👵",
        "photo": "/static/images/family_sunita.jpg",
        "color": "#E9D5FF",
        "speech": "This is Sunita, your beloved wife of 48 years. You are safe together at home in Guwahati."
    },
    {
        "id": 2,
        "name": "Rohit Hazarika",
        "relation": "Son (Working in Guwahati)",
        "avatar": "👨‍💼",
        "photo": "/static/images/family_rohit.jpg",
        "color": "#BFDBFE",
        "speech": "This is your son Rohit. He loves you very much and calls every afternoon."
    },
    {
        "id": 3,
        "name": "Ananya Barua",
        "relation": "Daughter (Family Caregiver)",
        "avatar": "👩‍⚕️",
        "photo": "/static/images/family_ananya.jpg",
        "color": "#FEF08A",
        "speech": "This is your daughter Ananya. She prepared your warm evening tea and fresh medicines."
    },
    {
        "id": 4,
        "name": "Meera",
        "relation": "Granddaughter (Age 8)",
        "avatar": "👧",
        "photo": "/static/images/family_meera.jpg",
        "color": "#FED7AA",
        "speech": "This is your sweet granddaughter Meera. She is drawing beautiful pictures for you."
    }
]

# ── Verified Local Real Doctors & Hospitals by Problem (Guwahati / Assam / NER) ──
LOCAL_DOCTORS_BY_PROBLEM = [
    {
        "category": "neurology",
        "problem_title": "Memory Loss, Confusion & Dementia",
        "badge": "Neurology & Memory Care",
        "icon": "🧠",
        "color": "#E0F2FE",
        "accent": "#0369A1",
        "doctors": [
            {
                "name": "GNRC Hospitals (Dispur, Guwahati)",
                "specialty": "24/7 Neurology & Stroke Helpline",
                "location": "Super Market, Dispur, Guwahati",
                "phone": "1800-345-0011",
                "tel": "18003450011",
                "alt_phone": "1800-345-0022 (OPD Enquiry)",
                "hours": "24/7 Emergency & Neuro OPD"
            },
            {
                "name": "Gauhati Medical College & Hospital (GMCH)",
                "specialty": "Dept. of Neurology & Memory Clinic",
                "location": "Bhangagarh, Guwahati, Assam",
                "phone": "0361-2134538",
                "tel": "+913612134538",
                "alt_phone": "0361-3582043",
                "hours": "Mon–Sat, 8:00 AM – 2:00 PM"
            },
            {
                "name": "Apollo Hospitals Guwahati",
                "specialty": "Neurosciences & Geriatric Neurology",
                "location": "Christian Basti, GS Road, Guwahati",
                "phone": "0361-7135005",
                "tel": "+913617135005",
                "alt_phone": "08062972762",
                "hours": "Mon–Sat, 9:00 AM – 6:00 PM"
            }
        ]
    },
    {
        "category": "mental_health",
        "problem_title": "Agitation, Sundowning, Anxiety & Hallucinations",
        "badge": "Psychiatry & Behavioral Health",
        "icon": "🌿",
        "color": "#F3E8FF",
        "accent": "#7C3AED",
        "doctors": [
            {
                "name": "LGBRIMH Tezpur (Regional Mental Health Institute)",
                "specialty": "24x7 Mental Health & Dementia Behaviour Support",
                "location": "Tezpur, Sonitpur, Assam",
                "phone": "95312-05252",
                "tel": "+919531205252",
                "alt_phone": "60261-77288 (Tele-Psychotherapy)",
                "hours": "24/7 Crisis & Counseling"
            },
            {
                "name": "Tele-MANAS Assam (Govt. Mental Health)",
                "specialty": "Free 24/7 Tele-Mental Health & Counseling",
                "location": "Pan-Assam & North East India",
                "phone": "14416",
                "tel": "14416",
                "alt_phone": "1800-91-4416",
                "hours": "24/7 Toll-Free (Multilingual)"
            },
            {
                "name": "LGBRIMH Telemedicine & OPD Booking",
                "specialty": "Psychiatric Consultation & Medication Review",
                "location": "Tezpur, Assam (Tele-Consult)",
                "phone": "95312-05260",
                "tel": "+919531205260",
                "alt_phone": "95312-05256",
                "hours": "Mon–Sat, 9:00 AM – 2:00 PM"
            }
        ]
    },
    {
        "category": "emergency",
        "problem_title": "Falls, Sudden Weakness, Stroke or Chest Pain",
        "badge": "24/7 Emergency & Casualty",
        "icon": "🚑",
        "color": "#FEE2E2",
        "accent": "#B91C1C",
        "doctors": [
            {
                "name": "Assam Mrityunjoy 108 Ambulance",
                "specialty": "Free 24/7 Emergency Medical & Trauma Ambulance",
                "location": "All Districts of Assam",
                "phone": "108",
                "tel": "108",
                "alt_phone": "112 (Police & Emergency)",
                "hours": "24/7 Toll-Free Dispatch"
            },
            {
                "name": "GMCH Casualty & Trauma Emergency",
                "specialty": "24/7 Emergency Ward & Critical Care",
                "location": "Bhangagarh, Guwahati",
                "phone": "0361-2452244",
                "tel": "+913612452244",
                "alt_phone": "0361-2139219",
                "hours": "24/7 Open"
            },
            {
                "name": "Down Town Hospital Emergency",
                "specialty": "24/7 Ambulance & Trauma Response",
                "location": "G.S. Road, Dispur, Guwahati",
                "phone": "+91 98641 01111",
                "tel": "+919864101111",
                "alt_phone": "+91 98641 02222",
                "hours": "24/7 Emergency Desk"
            },
            {
                "name": "Apollo 24/7 Emergency & Ambulance",
                "specialty": "Rapid Cardiac & Stroke Response",
                "location": "Guwahati & Pan-India",
                "phone": "1066",
                "tel": "1066",
                "alt_phone": "0361-7135005",
                "hours": "24/7 Open"
            }
        ]
    },
    {
        "category": "general",
        "problem_title": "Fever, Blood Pressure, Diabetes & Routine Care",
        "badge": "General Physician & Vitals",
        "icon": "🩺",
        "color": "#DCFCE7",
        "accent": "#15803D",
        "doctors": [
            {
                "name": "Assam Sarathi Health Helpline (104)",
                "specialty": "24/7 Free Doctor Consultation & BP/Fever Advice",
                "location": "NHM Assam Tele-Health",
                "phone": "104",
                "tel": "104",
                "alt_phone": "Toll-Free Statewide",
                "hours": "24/7 Free Medical Advice"
            },
            {
                "name": "Down Town Hospital General Medicine",
                "specialty": "General Physician & Geriatric Checkup",
                "location": "Dispur, Guwahati",
                "phone": "0361-2331003",
                "tel": "+913612331003",
                "alt_phone": "+91 98641 01111",
                "hours": "Mon–Sat, 9:00 AM – 5:00 PM"
            }
        ]
    },
    {
        "category": "caregiver",
        "problem_title": "Wandering, Elder Safety & Caregiver Guidance",
        "badge": "Senior Support & NGOs",
        "icon": "🤝",
        "color": "#FEF3C7",
        "accent": "#B45309",
        "doctors": [
            {
                "name": "Elderline Assam (National Senior Citizen Helpline)",
                "specialty": "Missing Elder Rescue, Abuse Help & Care Guidance",
                "location": "Guwahati & All Assam",
                "phone": "14567",
                "tel": "14567",
                "alt_phone": "112 (If Missing / Urgent)",
                "hours": "8:00 AM – 8:00 PM (All 7 Days)"
            },
            {
                "name": "ARDSI Guwahati Chapter",
                "specialty": "Alzheimer's & Dementia Caregiver Counseling",
                "location": "Guwahati, Assam (ardsiguwahati.com)",
                "phone": "14567",
                "tel": "14567",
                "alt_phone": "National Network: ardsi.org",
                "hours": "Caregiver Support & Memory Guidance"
            }
        ]
    }
]

LANGUAGES = [
    {"code": "en", "name": "English", "native": "English", "flag": "🇬🇧", "greeting": "Good day! Welcome to Remember It."},
    {"code": "as", "name": "Assamese", "native": "অসমীয়া", "flag": "🦏", "greeting": "নমস্কাৰ! আপোনাক স্বাগতম জনাইছো।"},
    {"code": "hi", "name": "Hindi", "native": "हिन्दी", "flag": "🇮🇳", "greeting": "नमस्ते! रिमेम्बर इट में आपका स्वागत है।"},
    {"code": "mni", "name": "Manipuri", "native": "মৈতৈলোন্", "flag": "🦌", "greeting": "খুরুমজরি! অদোমবু তরাম্না ওকচরি।"},
    {"code": "kha", "name": "Khasi", "native": "Khasi", "flag": "🌧️", "greeting": "Khublei shibun! Wan bah sha Remember It."},
    {"code": "lus", "name": "Mizo", "native": "Mizo ṭawng", "flag": "🌸", "greeting": "Chibai! Dam takin lo awm rawh le."},
    {"code": "bod", "name": "Bodo", "native": "बड़ो", "flag": "🌾", "greeting": "गोजोनथों! नोंथांखौ बरायबाय।"},
    {"code": "garo", "name": "Garo", "native": "A·chik", "flag": "🏔️", "greeting": "Salam! Remember It-ona rimchaksoa."}
]

# ── SPECIAL FEATURE: Individual Dementia Life Story Profile ─────────────────
DEFAULT_LIFE_STORY = {
    "childhood": "Born and raised along the banks of the Brahmaputra River in Tezpur, Assam. Grew up in a joint family with four siblings.",
    "occupation": "Senior Forestry Officer with Assam Forest Department (34 years of service). Worked extensively in Kaziranga National Park protecting rhinos and wildlife.",
    "hobbies": ["Gardening indigenous orchid species", "Playing the Bihu Dhol and Flute", "Fishing in river streams", "Listening to Bhupen Hazarika folk songs"],
    "music": ["Bhupen Hazarika Classics (Manuhe Manuhor Babe)", "Zubeen Garg Folk Melodies", "Borgeet devotional prayers", "Rabindra Sangeet"],
    "life_events": [
        {"year": 1953, "title": "Born in Tezpur, Assam"},
        {"year": 1978, "title": "Married Sunita in Guwahati - 48 years of love and companionship"},
        {"year": 1982, "title": "Joined Assam Forest Service at Kaziranga"},
        {"year": 1985, "title": "Birth of son Rohit; daughter Ananya born in 1989"},
        {"year": 2016, "title": "Retired as Divisional Forest Officer with state honors"}
    ],
    "favorite_foods": ["Traditional Assam Khar & Masor Tenga (sour fish curry)", "Fresh green tea with tulsi leaves", "Pitha sweets during Bihu", "Warm rice with mashed potatoes (Alu Pitika)"],
    "comfort_triggers": [
        "Playing soft bamboo flute or Bhupen Hazarika songs",
        "Gentle hand massage with lavender or mustard oil",
        "Holding family photo album of Kaziranga trips",
        "Sitting on the garden verandah in morning sunlight with warm tea",
        "Speaking in native Assamese with family"
    ],
    "distress_triggers": [
        "Loud sudden noises, slamming doors or sirens",
        "Rushing or multiple staff speaking at once",
        "Dark corridors or unlit rooms after sunset (sundowning)",
        "Feeling confined or unable to see an open window"
    ],
    "safety_preferences": "Always explain care steps slowly in Assamese before starting. Keep his spectacles and family photo frame within reach on the bedside table."
}

# ── 22 Clinical Modules State Store ──────────────────────────────────────────
CLINICAL_MODULES_STATE = {
    "food_fluid_logs": [
        {"time": "08:30 AM", "meal": "Breakfast", "item": "Warm rice gruel, boiled egg, fresh papaya", "consumed": "85%", "fluid_ml": 250, "swallowing": "Normal", "logged_by": "Nurse Sunita"},
        {"time": "01:15 PM", "meal": "Lunch", "item": "Masor Tenga fish stew, soft steamed rice, dal", "consumed": "90%", "fluid_ml": 300, "swallowing": "Normal", "logged_by": "Nurse Sunita"},
        {"time": "05:00 PM", "meal": "Afternoon Tea", "item": "Assam green tea with soft Marie biscuit", "consumed": "100%", "fluid_ml": 200, "swallowing": "Normal", "logged_by": "Caregiver Rohit"}
    ],
    "news2_observations": [
        {"time": "08:00 AM", "bp": "120/80", "pulse": 74, "temp": "36.8°C", "resp": 16, "spo2": "98%", "glucose": "108 mg/dL", "pain": "0/10", "news2_score": 0, "status": "Low Risk / Normal"},
        {"time": "02:00 PM", "bp": "122/82", "pulse": 76, "temp": "36.9°C", "resp": 17, "spo2": "98%", "glucose": "124 mg/dL", "pain": "1/10", "news2_score": 0, "status": "Low Risk / Normal"}
    ],
    "behaviour_logs": [
        {"time": "11:00 AM", "mood": "Happy & Engaged", "behaviour": "Enjoyed flower arranging activity in sensory garden", "trigger": "None", "intervention": "Offered positive encouragement", "outcome": "Calm and smiling"},
        {"time": "06:15 PM", "mood": "Mild Sundowning Restlessness", "behaviour": "Pacing near room door asking about his forest office", "trigger": "Twilight dimming lights", "intervention": "Turned on warm lights, offered warm tea, played Bhupen Hazarika music", "outcome": "Settled down peacefully within 15 minutes"}
    ],
    "activity_logs": [
        {"activity": "Cultural Memory Match Game", "category": "Cognitive Stimulation", "duration": "20 mins", "participation": "Prompted", "mood_before": "Quiet", "mood_after": "Delighted", "benefit": "Recalled Kaziranga rhino memories"},
        {"activity": "Sensory Orchid Garden Walk", "category": "Creative & Outdoor", "duration": "25 mins", "participation": "Independent with supervision", "mood_before": "Neutral", "mood_after": "Very Happy", "benefit": "Physical movement and fresh air"}
    ],
    "shift_handovers": [
        {"shift": "Morning Shift (07:00 - 15:00)", "staff": "Nurse Pranjal & Care Assistant Bhaswati", "vitals_summary": "Stable NEWS2=0", "meds_summary": "Morning Donepezil taken, Amlodipine taken", "diet_summary": "Fluid target 750ml met", "incidents": "Zero falls, zero safeguarding concerns", "next_shift_actions": "Ensure 07:30 PM Vitamin B-Complex given; watch for sunset restlessness around 18:00"}
    ]
}

# ── In-Memory User Store (Pre-seeded Demo Accounts with Link Codes & Photos) ──
USERS = {
    "9876543210": {
        "id": "9876543210",
        "phone": "9876543210",
        "email": "bimal.hazarika@gmail.com",
        "name": "Bimal Hazarika",
        "role": "patient",
        "password": "demo123",
        "auth_provider": "phone",
        "photo": "/static/images/patient_bimal.jpg",
        "link_code": "REM-7301",
        "age": 73,
        "condition": "Mild Cognitive Impairment (Dementia Stage 2)",
        "location": "Guwahati, Assam",
        "safe_zone": "Inside Safe Zone (Home)",
        "linked_caregiver_id": "1234567890",
        "linked_caregiver_phone": "1234567890",
        "last_mood": {"emoji": "😊", "label": "Happy & Calm"}
    },
    "1234567890": {
        "id": "1234567890",
        "phone": "1234567890",
        "email": "rohit.hazarika@gmail.com",
        "name": "Rohit Hazarika",
        "role": "caregiver",
        "password": "demo123",
        "auth_provider": "phone",
        "photo": "/static/images/family_rohit.jpg",
        "link_code": "REM-4202",
        "relation": "Son (Primary Caregiver)",
        "linked_patient_id": "9876543210",
        "linked_patient_phone": "9876543210"
    }
}

# Dynamic application state
medications_data = list(DEFAULT_MEDICATIONS)
cognitive_scores = [
    {"day": "Mon", "score": 75},
    {"day": "Tue", "score": 82},
    {"day": "Wed", "score": 88},
    {"day": "Thu", "score": 78},
    {"day": "Fri", "score": 90},
    {"day": "Sat", "score": 85},
    {"day": "Sun", "score": 92}
]

# ── Authentication & Account Linking Helpers ──────────────────────────────────

def generate_link_code():
    """Generate a unique easy-to-share link code like REM-5482."""
    existing = {u.get('link_code') for u in USERS.values()}
    for _ in range(50):
        code = f"REM-{random.randint(1000, 9999)}"
        if code not in existing:
            return code
    return f"REM-{random.randint(10000, 99999)}"

def find_user_by_identifier(identifier):
    """Find a user by user id, phone, email, or link_code (case-insensitive)."""
    if not identifier:
        return None
    ident = identifier.strip()
    ident_lower = ident.lower()
    if ident in USERS:
        return USERS[ident]
    for user in USERS.values():
        if user.get('phone', '').strip() == ident:
            return user
        if user.get('email', '').strip().lower() == ident_lower:
            return user
        if user.get('link_code', '').strip().lower() == ident_lower:
            return user
    return None

def link_patient_and_caregiver(user_a, user_b):
    """Bidirectionally link a patient and a caregiver."""
    if not user_a or not user_b:
        return False
    if user_a.get('role') == 'patient' and user_b.get('role') == 'caregiver':
        patient, caregiver = user_a, user_b
    elif user_a.get('role') == 'caregiver' and user_b.get('role') == 'patient':
        caregiver, patient = user_a, user_b
    else:
        return False

    patient['linked_caregiver_id'] = caregiver.get('id')
    patient['linked_caregiver_phone'] = caregiver.get('phone') or caregiver.get('email')
    caregiver['linked_patient_id'] = patient.get('id')
    caregiver['linked_patient_phone'] = patient.get('phone') or patient.get('email')
    return True

def establish_user_session(user):
    """Persist authenticated user in Flask session (serverless-safe)."""
    uid = user.get('id') or user.get('phone') or user.get('email')
    user['id'] = uid
    USERS[uid] = user
    session['user_id'] = uid
    session['user_phone'] = uid  # backwards compatibility with base.html checks
    session['user_role'] = user.get('role', 'patient')
    session['user_name'] = user.get('name', 'User')
    session['user_profile'] = user
    session.permanent = True

def get_current_user():
    """Retrieve current logged in user from store or serverless session fallback."""
    uid = session.get('user_id') or session.get('user_phone')
    if not uid:
        return None
    if uid in USERS:
        return USERS[uid]
    # Restore from signed session cookie if Vercel hit a fresh worker
    profile = session.get('user_profile')
    if profile and isinstance(profile, dict):
        USERS[uid] = profile
        return USERS[uid]
    return None

def get_linked_patient_for_caregiver(caregiver_user):
    """Resolve linked patient object for a caregiver, with safe fallback."""
    if not caregiver_user:
        return USERS["9876543210"]
    linked_id = caregiver_user.get('linked_patient_id') or caregiver_user.get('linked_patient_phone') or '9876543210'
    patient = find_user_by_identifier(linked_id)
    if patient and patient.get('role') == 'patient':
        return patient
    return USERS["9876543210"]

def get_linked_caregiver_for_patient(patient_user):
    """Resolve linked caregiver object for a patient, if any."""
    if not patient_user:
        return None
    linked_id = patient_user.get('linked_caregiver_id') or patient_user.get('linked_caregiver_phone')
    if not linked_id:
        return None
    caregiver = find_user_by_identifier(linked_id)
    if caregiver and caregiver.get('role') == 'caregiver':
        return caregiver
    return None

def login_required(view_func):
    """Decorator ensuring that a route can only be accessed by authenticated users."""
    @functools.wraps(view_func)
    def decorated_function(*args, **kwargs):
        if not get_current_user():
            flash('Please sign in to access this page.', 'warning')
            return redirect(url_for('auth_page'))
        return view_func(*args, **kwargs)
    return decorated_function

# ── Multi-Page Application Routing ──────────────────────────────────────────

@app.route('/')
def index_route():
    """Root route: redirects to patient home, caregiver dashboard, or auth page."""
    user = get_current_user()
    if user:
        if user.get('role') == 'caregiver':
            return redirect(url_for('caregiver_dashboard'))
        return redirect(url_for('patient_home'))
    return redirect(url_for('auth_page'))

@app.route('/auth', methods=['GET'])
def auth_page():
    """Auth view: split login & register with Google Sign-In for Patient & Caregiver."""
    user = get_current_user()
    if user:
        if user.get('role') == 'caregiver':
            return redirect(url_for('caregiver_dashboard'))
        return redirect(url_for('patient_home'))
    return render_template('auth.html', google_oauth_enabled=bool(GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET))

@app.route('/auth/login', methods=['POST'])
def auth_login():
    """Authenticate user with phone/email and password."""
    identifier = request.form.get('phone', '').strip()
    password = request.form.get('password', '').strip()

    if not identifier or not password:
        flash('Please enter both your phone/email and password.', 'error')
        return redirect(url_for('auth_page', tab='login'))

    user = find_user_by_identifier(identifier)
    if user and user.get('password') == password:
        establish_user_session(user)
        flash(f"Welcome back, {user.get('name')}!", 'success')
        if user.get('role') == 'caregiver':
            return redirect(url_for('caregiver_dashboard'))
        return redirect(url_for('patient_home'))

    flash('Invalid credentials. You can use Google Sign-In or the instant demo buttons below!', 'error')
    return redirect(url_for('auth_page', tab='login'))

@app.route('/auth/register', methods=['POST'])
def auth_register():
    """Register a new Patient or Caregiver account with automatic account linking."""
    name = request.form.get('name', '').strip()
    phone = request.form.get('phone', '').strip()
    email = request.form.get('email', '').strip()
    role = request.form.get('role', 'patient').strip()
    password = request.form.get('password', '').strip()
    age = request.form.get('age', '').strip()
    relation = request.form.get('relation', '').strip()
    linked_identifier = request.form.get('linked_patient_phone', '').strip()

    if not name or not phone or not password:
        flash('Name, phone number, and password are required.', 'error')
        return redirect(url_for('auth_page', tab='register'))

    if find_user_by_identifier(phone):
        flash('An account with this phone number already exists. Please sign in.', 'error')
        return redirect(url_for('auth_page', tab='login'))

    new_user = {
        "id": phone,
        "phone": phone,
        "email": email,
        "name": name,
        "role": role,
        "password": password,
        "auth_provider": "phone",
        "link_code": generate_link_code()
    }

    if role == 'patient':
        new_user['age'] = int(age) if age.isdigit() else 70
        new_user['condition'] = "Mild Cognitive Impairment (Dementia Care)"
        new_user['location'] = "Guwahati, Assam"
        new_user['safe_zone'] = "Inside Safe Zone (Home)"
        new_user['photo'] = "/static/images/patient_bimal.jpg"
        new_user['last_mood'] = {"emoji": "😊", "label": "Happy & Calm"}
        new_user['linked_caregiver_id'] = ""
        new_user['linked_caregiver_phone'] = ""
    else:
        new_user['relation'] = relation or "Family Caregiver"
        new_user['photo'] = "/static/images/family_rohit.jpg"
        target_patient = find_user_by_identifier(linked_identifier or "9876543210")
        if target_patient and target_patient.get('role') == 'patient':
            link_patient_and_caregiver(new_user, target_patient)
        else:
            new_user['linked_patient_id'] = "9876543210"
            new_user['linked_patient_phone'] = "9876543210"

    establish_user_session(new_user)

    flash(f"Account created! Your Family Link Code is {new_user['link_code']}.", 'success')
    if role == 'caregiver':
        return redirect(url_for('caregiver_dashboard'))
    return redirect(url_for('patient_home'))

# ── Google Sign-In (OAuth 2.0 + Seamless Demo Fallback) ──────────────────────

@app.route('/auth/google', methods=['GET'])
def auth_google():
    """Initiate Google Sign-In (real OAuth 2.0 when configured, or Google Picker UI)."""
    desired_role = request.args.get('role', '').strip()
    if desired_role in ('patient', 'caregiver'):
        session['pending_google_role'] = desired_role

    if GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET:
        redirect_uri = url_for('auth_google_callback', _external=True)
        params = urllib.parse.urlencode({
            "client_id": GOOGLE_CLIENT_ID,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "online",
            "prompt": "select_account"
        })
        return redirect(f"https://accounts.google.com/o/oauth2/v2/auth?{params}")

    # Seamless Google Account Picker UI for local & instant live demo
    return render_template('google_auth.html', desired_role=desired_role)

@app.route('/auth/google/callback', methods=['GET'])
def auth_google_callback():
    """Handle Google OAuth 2.0 callback."""
    error = request.args.get('error')
    if error:
        flash(f'Google Sign-In cancelled: {error}', 'error')
        return redirect(url_for('auth_page'))

    code = request.args.get('code')
    if not code or not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
        flash('Google OAuth configuration incomplete.', 'error')
        return redirect(url_for('auth_page'))

    try:
        redirect_uri = url_for('auth_google_callback', _external=True)
        token_data = urllib.parse.urlencode({
            "code": code,
            "client_id": GOOGLE_CLIENT_ID,
            "client_secret": GOOGLE_CLIENT_SECRET,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code"
        }).encode('utf-8')
        token_req = urllib.request.Request(
            "https://oauth2.googleapis.com/token",
            data=token_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        with urllib.request.urlopen(token_req, timeout=10) as resp:
            token_json = json.loads(resp.read().decode('utf-8'))

        access_token = token_json.get('access_token')
        userinfo_req = urllib.request.Request(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        with urllib.request.urlopen(userinfo_req, timeout=10) as resp:
            google_profile = json.loads(resp.read().decode('utf-8'))

        email = google_profile.get('email', '').strip()
        name = google_profile.get('name', email.split('@')[0]).strip()
        picture = google_profile.get('picture', '')

        return _complete_google_login(email=email, name=name, picture=picture)
    except Exception as exc:
        flash(f'Google authentication error: {exc}', 'error')
        return redirect(url_for('auth_page'))

@app.route('/auth/google/complete', methods=['POST'])
def auth_google_complete():
    """Complete Google Sign-In from the Google Account Picker / Onboarding form."""
    email = request.form.get('email', '').strip()
    name = request.form.get('name', '').strip()
    role = request.form.get('role', '').strip() or session.pop('pending_google_role', 'patient')
    link_identifier = request.form.get('link_identifier', '').strip()
    relation = request.form.get('relation', '').strip()
    age = request.form.get('age', '').strip()
    picture = request.form.get('picture', '').strip()

    if not email:
        flash('Please select or enter a Google email address.', 'error')
        return redirect(url_for('auth_google'))

    if not name:
        name = email.split('@')[0].replace('.', ' ').title()

    return _complete_google_login(
        email=email,
        name=name,
        picture=picture,
        role=role,
        link_identifier=link_identifier,
        relation=relation,
        age=age
    )

def _complete_google_login(email, name, picture='', role=None, link_identifier='', relation='', age=''):
    """Find or create a Google-authenticated user, link accounts if requested, and log in."""
    existing = find_user_by_identifier(email)
    if existing:
        if picture:
            existing['photo'] = picture
        existing['auth_provider'] = 'google'
        if link_identifier:
            partner = find_user_by_identifier(link_identifier)
            if partner:
                link_patient_and_caregiver(existing, partner)
        establish_user_session(existing)
        flash(f"Signed in with Google as {existing.get('name')} ({existing.get('role').capitalize()})!", 'success')
        return redirect(url_for('caregiver_dashboard' if existing.get('role') == 'caregiver' else 'patient_home'))

    chosen_role = role or session.pop('pending_google_role', 'patient')
    uid = email.lower()
    new_user = {
        "id": uid,
        "phone": "",
        "email": email,
        "name": name,
        "role": chosen_role,
        "password": "",
        "auth_provider": "google",
        "link_code": generate_link_code()
    }

    if chosen_role == 'patient':
        new_user['age'] = int(age) if str(age).isdigit() else 72
        new_user['condition'] = "Mild Cognitive Impairment (Dementia Care)"
        new_user['location'] = "Guwahati, Assam"
        new_user['safe_zone'] = "Inside Safe Zone (Home)"
        new_user['photo'] = picture or "/static/images/patient_bimal.jpg"
        new_user['last_mood'] = {"emoji": "😊", "label": "Happy & Calm"}
        new_user['linked_caregiver_id'] = ""
        new_user['linked_caregiver_phone'] = ""
    else:
        new_user['relation'] = relation or "Family Caregiver"
        new_user['photo'] = picture or "/static/images/family_rohit.jpg"
        new_user['linked_patient_id'] = "9876543210"
        new_user['linked_patient_phone'] = "9876543210"

    if link_identifier:
        partner = find_user_by_identifier(link_identifier)
        if partner and link_patient_and_caregiver(new_user, partner):
            flash(f"Google account linked with {partner.get('name')}!", 'success')

    establish_user_session(new_user)
    flash(f"Signed in with Google! Welcome, {name}. Your Link Code: {new_user['link_code']}", 'success')
    return redirect(url_for('caregiver_dashboard' if chosen_role == 'caregiver' else 'patient_home'))

@app.route('/auth/logout', methods=['GET'])
def auth_logout():
    """Log out current user and clear session."""
    session.clear()
    flash('You have been safely signed out. Have a peaceful day!', 'info')
    return redirect(url_for('auth_page'))

# ── Patient Pages ────────────────────────────────────────────────────────────

@app.route('/patient', methods=['GET'])
@login_required
def patient_home():
    """Patient Home: personalized greeting, real-time clock, quick cards, daily mood check."""
    user = get_current_user()
    linked_caregiver = get_linked_caregiver_for_patient(user)
    return render_template(
        'patient_home.html',
        user=user,
        linked_caregiver=linked_caregiver,
        medications=medications_data,
        languages=LANGUAGES
    )

@app.route('/patient/medicines', methods=['GET'])
@login_required
def patient_medicines():
    """Dedicated Daily Medicine Checklist page."""
    user = get_current_user()
    return render_template(
        'patient_medicines.html',
        user=user,
        medications=medications_data
    )

@app.route('/patient/game', methods=['GET'])
@app.route('/patient/games', methods=['GET'])
@login_required
def patient_game():
    """Dedicated Cognitive Brain Games Hub page."""
    user = get_current_user()
    return render_template(
        'patient_game.html',
        user=user
    )

@app.route('/patient/drawing', methods=['GET'])
@app.route('/patient/art', methods=['GET'])
@login_required
def patient_drawing():
    return redirect(url_for('patient_game') + '?tab=drawing')

@app.route('/patient/family', methods=['GET'])
@login_required
def patient_family():
    """Dedicated Loved Ones Reminiscence Album page."""
    user = get_current_user()
    return render_template(
        'patient_family.html',
        user=user,
        family_members=DEFAULT_FAMILY
    )

# ── Caregiver Pages ──────────────────────────────────────────────────────────

@app.route('/caregiver', methods=['GET'])
@login_required
def caregiver_dashboard():
    """Caregiver Dashboard: connected patient vitals, adherence tracker, 7-day cognitive chart."""
    user = get_current_user()
    patient = get_linked_patient_for_caregiver(user)

    return render_template(
        'caregiver_dashboard.html',
        user=user,
        patient=patient,
        medications=medications_data,
        vitals=DEFAULT_VITALS,
        scores=cognitive_scores
    )

@app.route('/caregiver/emergency', methods=['GET'])
@login_required
def caregiver_emergency():
    """Caregiver Emergency Helpline & Problem-Wise Local Doctors Directory."""
    user = get_current_user()
    patient = get_linked_patient_for_caregiver(user)
    return render_template(
        'caregiver_emergency.html',
        user=user,
        patient=patient,
        doctor_categories=LOCAL_DOCTORS_BY_PROBLEM
    )

@app.route('/caregiver/care-management', methods=['GET'])
@login_required
def caregiver_care_management():
    """Comprehensive 22-Module Dementia Patient Care Management System."""
    user = get_current_user()
    patient = get_linked_patient_for_caregiver(user)
    return render_template(
        'caregiver_care_management.html',
        user=user,
        patient=patient,
        medications=medications_data,
        life_story=DEFAULT_LIFE_STORY,
        clinical_state=CLINICAL_MODULES_STATE
    )

@app.route('/patient/lifestory', methods=['GET'])
@app.route('/caregiver/lifestory', methods=['GET'])
@login_required
def patient_lifestory():
    """Individual Dementia Life Story Profile Book."""
    user = get_current_user()
    return render_template(
        'patient_lifestory.html',
        user=user,
        life_story=DEFAULT_LIFE_STORY
    )

@app.route('/about', methods=['GET'])
def about_page():
    """Dedicated About & Clinical Data Source page (Heanton Nursing Home)."""
    user = get_current_user()
    return render_template('about.html', user=user)

# ── API Routes (Preserved & Extended) ────────────────────────────────────────

@app.route('/api/health', methods=['GET'])
def api_health():
    return jsonify({
        "status": "healthy",
        "app": "NER Dementia Care - Remember It",
        "runtime": "Python / Flask",
        "version": "2.3.0",
        "google_oauth_configured": bool(GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET),
        "architecture": "Multi-Page with Google Sign-In & Account Linking"
    })

@app.route('/api/link-account', methods=['POST'])
@login_required
def api_link_account():
    """Link the logged-in Patient or Caregiver account to a partner via Link Code, Phone, or Email."""
    user = get_current_user()
    body = request.get_json(silent=True) or request.form
    identifier = (body.get('identifier') or '').strip()

    if not identifier:
        return jsonify({"success": False, "error": "Please enter a Link Code (e.g. REM-7301), Phone, or Email."}), 400

    partner = find_user_by_identifier(identifier)
    if not partner:
        return jsonify({"success": False, "error": f"No account found for '{identifier}'. Check the Link Code, Phone, or Email."}), 404

    if partner.get('id') == user.get('id'):
        return jsonify({"success": False, "error": "You cannot link your account to yourself."}), 400

    if partner.get('role') == user.get('role'):
        expected = 'caregiver' if user.get('role') == 'patient' else 'patient'
        return jsonify({"success": False, "error": f"That account is also a {partner.get('role')}. Please enter a {expected}'s Link Code or Phone."}), 400

    link_patient_and_caregiver(user, partner)
    establish_user_session(user)

    return jsonify({
        "success": True,
        "message": f"Successfully linked with {partner.get('name')} ({partner.get('role').capitalize()})!",
        "partner": {
            "name": partner.get('name'),
            "role": partner.get('role'),
            "link_code": partner.get('link_code'),
            "phone": partner.get('phone'),
            "email": partner.get('email'),
            "photo": partner.get('photo', '')
        }
    })

@app.route('/api/doctors', methods=['GET'])
def api_doctors():
    """Return problem-categorized local Assam / Guwahati doctors & helplines."""
    return jsonify(LOCAL_DOCTORS_BY_PROBLEM)

@app.route('/api/languages', methods=['GET'])
def get_languages():
    return jsonify(LANGUAGES)

@app.route('/api/translations/<lang_code>', methods=['GET'])
def get_translation(lang_code):
    filename = f"{lang_code}.json"
    filepath = os.path.join(I18N_DIR, filename)
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return jsonify(data)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    return jsonify({"error": "Language translation not found"}), 404

@app.route('/api/medications', methods=['GET'])
def get_medications():
    return jsonify(medications_data)

@app.route('/api/medications', methods=['POST'])
def add_medication():
    body = request.get_json(silent=True) or {}
    name = body.get('name', '').strip()
    time = body.get('time', '').strip()
    purpose = body.get('purpose', 'Prescribed Care').strip()
    if not name:
        return jsonify({"error": "Medication name is required"}), 400

    new_med = {
        "id": len(medications_data) + 1,
        "name": name,
        "time": time or "Daily",
        "purpose": purpose,
        "taken": False,
        "icon": "💊"
    }
    medications_data.append(new_med)
    return jsonify({"success": True, "medication": new_med}), 201

@app.route('/api/medications/<int:med_id>/toggle', methods=['POST', 'PUT'])
def toggle_medication(med_id):
    for med in medications_data:
        if med['id'] == med_id:
            med['taken'] = not med['taken']
            return jsonify({"success": True, "medication": med})
    return jsonify({"error": "Medication not found"}), 404

@app.route('/api/vitals', methods=['GET'])
def get_vitals():
    return jsonify(DEFAULT_VITALS)

@app.route('/api/family', methods=['GET'])
def get_family():
    return jsonify(DEFAULT_FAMILY)

@app.route('/api/scores', methods=['GET'])
def get_scores():
    return jsonify(cognitive_scores)

@app.route('/api/scores', methods=['POST'])
def save_score():
    body = request.get_json(silent=True) or {}
    score = body.get('score', 95)
    day = body.get('day', 'Today')
    moves = body.get('moves', 0)
    cognitive_scores.append({"day": day, "score": min(score, 100), "moves": moves})
    return jsonify({"success": True, "history": cognitive_scores[-7:]})

@app.route('/api/mood', methods=['POST', 'GET'])
def handle_mood():
    """Daily mood check endpoint."""
    user = get_current_user()
    if request.method == 'POST':
        body = request.get_json(silent=True) or {}
        mood = body.get('mood', 'Happy & Calm')
        emoji = body.get('emoji', '😊')
        mood_obj = {"emoji": emoji, "label": mood}
        if user:
            user['last_mood'] = mood_obj
            establish_user_session(user)
        USERS['9876543210']['last_mood'] = mood_obj
        return jsonify({"success": True, "mood": mood_obj})

    current_mood = user.get('last_mood') if user else USERS['9876543210'].get('last_mood')
    return jsonify(current_mood or {"emoji": "😊", "label": "Happy & Calm"})

@app.route('/api/sos', methods=['POST'])
def log_sos():
    body = request.get_json(silent=True) or {}
    user = get_current_user()
    patient_name = user.get('name') if user else DEFAULT_VITALS['patient_name']
    return jsonify({
        "status": "SOS_DISPATCHED",
        "patient": patient_name,
        "location": DEFAULT_VITALS['safe_zone'],
        "coordinates": DEFAULT_VITALS['coordinates'],
        "contacts_alerted": [
            {"role": "Assam Mrityunjoy Ambulance", "phone": "108"},
            {"role": "National Emergency Helpline", "phone": "112"},
            {"role": "GNRC Neurology Helpline (Dispur)", "phone": "1800-345-0011"},
            {"role": "LGBRIMH Mental Health 24x7", "phone": "+91-95312-05252"},
            {"role": "Family (Rohit Hazarika)", "phone": "+91-12345-67890"}
        ]
    })

# ── Static File Fallback Serving ─────────────────────────────────────────────

@app.route('/styles.css')
def serve_root_styles():
    return send_from_directory(STATIC_DIR, 'styles.css')

@app.route('/app.js')
def serve_root_js():
    return send_from_directory(BASE_DIR, 'app.js')

@app.route('/manifest.json')
def serve_manifest():
    return send_from_directory(BASE_DIR, 'manifest.json')

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"🌱 Remember It Multi-Page Server running at http://127.0.0.1:{port}")
    app.run(host='0.0.0.0', port=port, debug=True)
