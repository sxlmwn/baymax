import os
import json
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import requests

class MedicalDataAPI:
    """Interface with medical data APIs for health info"""
    
    def __init__(self):
        # Free medical APIs
        self.symptom_api = "https://api.api-ninjas.com/v1/symptoms"
        self.headers = {"X-Api-Key": "demo"}  # Using demo mode, users can add their own key
    
    def get_symptom_info(self, symptom: str) -> Dict:
        """Get information about a symptom"""
        try:
            # Using open health data - no key required
            # This is a simplified implementation
            symptoms_db = {
                "headache": {
                    "common_causes": ["stress", "dehydration", "eye strain", "migraine"],
                    "home_remedies": ["rest", "hydration", "cold compress", "pain reliever"],
                    "when_to_see_doctor": "if severe, persistent, or accompanied by fever/vision changes",
                    "duration": "usually 30 mins to few hours"
                },
                "fever": {
                    "common_causes": ["infection", "inflammation", "heat exposure"],
                    "home_remedies": ["rest", "hydration", "cool compress", "light clothing"],
                    "when_to_see_doctor": "if above 103°F (39.4°C), lasts >3 days, or with severe symptoms",
                    "duration": "varies by cause"
                },
                "cough": {
                    "common_causes": ["cold", "flu", "allergies", "dry air"],
                    "home_remedies": ["hydration", "honey tea", "humidifier", "throat lozenges"],
                    "when_to_see_doctor": "if lasts >3 weeks, or with chest pain/blood",
                    "duration": "usually 1-3 weeks"
                },
                "sore throat": {
                    "common_causes": ["cold", "flu", "strep", "allergies"],
                    "home_remedies": ["warm salt water gargle", "honey", "rest", "throat lozenges"],
                    "when_to_see_doctor": "if severe, high fever, or difficulty swallowing",
                    "duration": "usually 3-7 days"
                },
                "fatigue": {
                    "common_causes": ["lack of sleep", "stress", "anemia", "thyroid issues"],
                    "home_remedies": ["rest", "exercise", "nutrition", "sleep hygiene"],
                    "when_to_see_doctor": "if persistent despite adequate rest",
                    "duration": "varies"
                },
                "nausea": {
                    "common_causes": ["food poisoning", "motion sickness", "stress", "medications"],
                    "home_remedies": ["ginger tea", "rest", "hydration", "light foods"],
                    "when_to_see_doctor": "if lasts >1 day or with vomiting/fever",
                    "duration": "usually minutes to hours"
                }
            }
            
            symptom_lower = symptom.lower().strip()
            if symptom_lower in symptoms_db:
                return symptoms_db[symptom_lower]
            else:
                return {
                    "error": f"Symptom '{symptom}' not in our database",
                    "tip": "Describe your symptoms to Baymax for personalized advice",
                    "reminder": "Always see a doctor for accurate diagnosis"
                }
        
        except Exception as e:
            return {"error": str(e)}
    
    def get_medication_info(self, medication: str) -> Dict:
        """Get general info about common medications"""
        medications_db = {
            "aspirin": {
                "uses": "pain relief, fever reduction, blood thinner",
                "dosage": "typically 325-500mg every 4-6 hours",
                "side_effects": "stomach upset, nausea, heartburn",
                "interactions": "avoid with blood thinners, NSAIDs"
            },
            "ibuprofen": {
                "uses": "pain relief, fever reduction, inflammation",
                "dosage": "typically 200-400mg every 4-6 hours",
                "side_effects": "stomach upset, dizziness, headache",
                "interactions": "avoid with aspirin, other NSAIDs"
            },
            "acetaminophen": {
                "uses": "pain relief, fever reduction",
                "dosage": "typically 325-650mg every 4-6 hours",
                "side_effects": "rare at normal doses",
                "interactions": "avoid excessive alcohol use"
            },
            "cough syrup": {
                "uses": "cough suppression, congestion relief",
                "dosage": "follow package instructions",
                "side_effects": "drowsiness, dizziness",
                "interactions": "avoid alcohol and other sedatives"
            }
        }
        
        med_lower = medication.lower().strip()
        if med_lower in medications_db:
            return medications_db[med_lower]
        else:
            return {
                "reminder": "⚠️  Always consult doctor or pharmacist about specific medications",
                "tip": "We have limited medication data. Check with your pharmacist!"
            }
    
    def get_wellness_tips(self, category: str = "general") -> List[str]:
        """Get wellness tips"""
        tips_db = {
            "general": [
                "Get 7-9 hours of sleep daily",
                "Drink at least 8 glasses of water",
                "Exercise 30 minutes daily",
                "Eat balanced meals with vegetables",
                "Take breaks from screens every 20 mins"
            ],
            "stress": [
                "Practice deep breathing exercises",
                "Try meditation or mindfulness",
                "Exercise regularly",
                "Talk to someone you trust",
                "Limit caffeine intake"
            ],
            "sleep": [
                "Keep consistent sleep schedule",
                "Avoid screens 1 hour before bed",
                "Keep room cool and dark",
                "Avoid caffeine after 2 PM",
                "Try relaxation techniques"
            ],
            "nutrition": [
                "Eat rainbow of vegetables",
                "Include protein at each meal",
                "Limit sugar and processed foods",
                "Drink water instead of soda",
                "Plan meals ahead"
            ]
        }
        
        category_lower = category.lower()
        return tips_db.get(category_lower, tips_db["general"])
    
    def check_emergency_symptoms(self, symptoms: List[str]) -> Dict:
        """Check if symptoms might indicate emergency"""
        emergency_indicators = {
            "chest pain": "🚨 EMERGENCY",
            "difficulty breathing": "🚨 EMERGENCY",
            "severe headache": "🚨 EMERGENCY",
            "loss of consciousness": "🚨 EMERGENCY",
            "severe bleeding": "🚨 EMERGENCY",
            "suicidal thoughts": "🚨 EMERGENCY",
            "severe allergic reaction": "🚨 EMERGENCY"
        }
        
        for symptom in symptoms:
            symptom_lower = symptom.lower()
            for indicator, level in emergency_indicators.items():
                if indicator in symptom_lower:
                    return {
                        "level": level,
                        "action": "CALL 911 OR YOUR LOCAL EMERGENCY NUMBER IMMEDIATELY",
                        "reason": f"'{indicator}' requires immediate medical attention"
                    }
        
        return {"level": "NOT_EMERGENCY", "action": "Monitor symptoms and see doctor if worsens"}
