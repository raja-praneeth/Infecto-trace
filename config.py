"""
InfectioTrace Configuration
Contains disease definitions, symptoms, and model parameters
"""

# Disease Knowledge Base
DISEASES = {
    "COVID-19": {
        "symptoms": ["fever", "cough", "fatigue", "loss_of_taste", "shortness_of_breath", "body_aches"],
        "severity": "high",
        "color": "#e74c3c",
        "incubation_days": 5,
        "contagious_days": 14
    },
    "Dengue": {
        "symptoms": ["fever", "headache", "joint_pain", "rash", "nausea", "vomiting"],
        "severity": "high",
        "color": "#f39c12",
        "incubation_days": 7,
        "contagious_days": 10
    },
    "Malaria": {
        "symptoms": ["fever", "chills", "sweating", "headache", "fatigue", "nausea"],
        "severity": "high",
        "color": "#9b59b6",
        "incubation_days": 10,
        "contagious_days": 7
    },
    "Typhoid": {
        "symptoms": ["fever", "weakness", "abdominal_pain", "headache", "loss_of_appetite"],
        "severity": "medium",
        "color": "#3498db",
        "incubation_days": 12,
        "contagious_days": 14
    },
    "Influenza": {
        "symptoms": ["fever", "cough", "sore_throat", "body_aches", "fatigue", "headache"],
        "severity": "medium",
        "color": "#1abc9c",
        "incubation_days": 2,
        "contagious_days": 7
    },
    "Cholera": {
        "symptoms": ["diarrhea", "vomiting", "dehydration", "abdominal_cramps"],
        "severity": "high",
        "color": "#e67e22",
        "incubation_days": 3,
        "contagious_days": 5
    },
    "Tuberculosis": {
        "symptoms": ["cough", "chest_pain", "fatigue", "weight_loss", "night_sweats", "fever"],
        "severity": "high",
        "color": "#c0392b",
        "incubation_days": 60,
        "contagious_days": 90
    },
    "Common_Cold": {
        "symptoms": ["runny_nose", "sneezing", "sore_throat", "cough", "congestion"],
        "severity": "low",
        "color": "#95a5a6",
        "incubation_days": 2,
        "contagious_days": 5
    }
}

# All possible symptoms
ALL_SYMPTOMS = list(set(
    symptom 
    for disease_info in DISEASES.values() 
    for symptom in disease_info["symptoms"]
))

# Model Parameters
MODEL_CONFIG = {
    "cluster_distance_km": 20,  # Maximum distance for cluster detection
    "cluster_time_days": 14,     # Maximum time window for cluster detection
    "min_cluster_size": 5,       # Minimum number of cases to form a cluster
    "confidence_threshold": 0.6  # Minimum confidence for disease diagnosis
}

# Indian States for data generation
INDIAN_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand",
    "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur",
    "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
    "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal"
]

# Approximate coordinates for states (center points)
STATE_COORDINATES = {
    "Andhra Pradesh": (15.9129, 79.7400),
    "Karnataka": (15.3173, 75.7139),
    "Kerala": (10.8505, 76.2711),
    "Tamil Nadu": (11.1271, 78.6569),
    "Telangana": (18.1124, 79.0193),
    "Maharashtra": (19.7515, 75.7139),
    "Gujarat": (22.2587, 71.1924),
    "Rajasthan": (27.0238, 74.2179),
    "Uttar Pradesh": (26.8467, 80.9462),
    "Bihar": (25.0961, 85.3131),
    "West Bengal": (22.9868, 87.8550),
    "Odisha": (20.9517, 85.0985),
    "Madhya Pradesh": (22.9734, 78.6569),
    "Chhattisgarh": (21.2787, 81.8661),
    "Jharkhand": (23.6102, 85.2799),
    "Punjab": (31.1471, 75.3412),
    "Haryana": (29.0588, 76.0856),
    "Delhi": (28.7041, 77.1025),
    "Himachal Pradesh": (31.1048, 77.1734),
    "Uttarakhand": (30.0668, 79.0193),
    "Assam": (26.2006, 92.9376),
    "Meghalaya": (25.4670, 91.3662),
    "Manipur": (24.6637, 93.9063),
    "Mizoram": (23.1645, 92.9376),
    "Nagaland": (26.1584, 94.5624),
    "Tripura": (23.9408, 91.9882),
    "Arunachal Pradesh": (28.2180, 94.7278),
    "Sikkim": (27.5330, 88.5122),
    "Goa": (15.2993, 74.1240)
}

# UI Configuration
UI_CONFIG = {
    "page_title": "InfectioTrace - Disease Surveillance System",
    "page_icon": "🦠",
    "layout": "wide",
    "sidebar_state": "expanded"
}

# Color schemes for visualization
CLUSTER_COLORS = ["#e74c3c", "#f39c12", "#9b59b6", "#3498db", "#1abc9c", "#e67e22", "#c0392b"]
