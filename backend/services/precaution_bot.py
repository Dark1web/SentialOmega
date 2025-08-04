import logging
from typing import Dict, List, Optional
from datetime import datetime
import json
import os

class PrecautionBot:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Safety checklists for different disasters
        self.safety_checklists = {
            "flash_flood": [
                "Move to higher ground immediately",
                "Avoid walking or driving through floodwaters",
                "Stay tuned to emergency broadcasts",
                "Have emergency kit ready",
                "Know evacuation routes",
                "Turn off electricity and gas if safe to do so",
                "Stay away from downed power lines"
            ],
            "heatwave": [
                "Stay indoors during peak hours (10 AM - 4 PM)",
                "Drink plenty of water",
                "Use air conditioning if available",
                "Take cool showers or baths",
                "Wear light, loose-fitting clothing",
                "Check on elderly and vulnerable neighbors",
                "Never leave children or pets in parked vehicles"
            ],
            "landslide": [
                "EVACUATE immediately if in landslide-prone area",
                "Move to stable ground",
                "Avoid steep slopes and drainage channels",
                "Listen for unusual sounds (trees cracking, rocks falling)",
                "Watch for signs of slope movement",
                "Stay away from the slide area",
                "Follow evacuation orders"
            ],
            "wildfire": [
                "EVACUATE immediately if ordered",
                "Prepare emergency kit",
                "Clear vegetation around property",
                "Monitor fire department updates",
                "Have evacuation plan ready",
                "Keep important documents in fireproof container",
                "Know multiple evacuation routes"
            ],
            "earthquake": [
                "Drop, Cover, and Hold On",
                "Stay indoors until shaking stops",
                "Stay away from windows and heavy objects",
                "If outdoors, move to open area",
                "If in vehicle, pull over and stop",
                "Check for injuries and damage",
                "Listen to emergency broadcasts"
            ],
            "tsunami": [
                "Move to higher ground immediately",
                "Follow evacuation routes",
                "Stay away from beaches and coastal areas",
                "Listen to emergency broadcasts",
                "Do not return until authorities say it's safe",
                "Have emergency kit ready",
                "Know evacuation routes"
            ]
        }
        
        # Local shelter information (in real implementation, this would be from database)
        self.local_shelters = {
            "flash_flood": [
                {"name": "Community Center", "address": "123 Main St", "capacity": 200},
                {"name": "High School Gym", "address": "456 Oak Ave", "capacity": 500},
                {"name": "Church Hall", "address": "789 Pine Rd", "capacity": 150}
            ],
            "heatwave": [
                {"name": "Public Library", "address": "321 Elm St", "capacity": 100},
                {"name": "Shopping Mall", "address": "654 Maple Dr", "capacity": 1000},
                {"name": "Community Pool", "address": "987 Cedar Ln", "capacity": 50}
            ],
            "general": [
                {"name": "Emergency Shelter", "address": "Emergency Services Building", "capacity": 300},
                {"name": "Red Cross Shelter", "address": "Red Cross Center", "capacity": 250}
            ]
        }
    
    def get_safety_advice(self, 
                         disaster_type: str,
                         user_location: Dict,
                         user_condition: str = "",
                         risk_level: str = "HIGH") -> Dict:
        """
        Get AI-generated safety advice for the current situation
        """
        try:
            # Generate contextual advice
            advice = self._generate_contextual_advice(disaster_type, user_location, user_condition, risk_level)
            
            # Get relevant checklist
            checklist = self.safety_checklists.get(disaster_type.lower(), self.safety_checklists["general"])
            
            # Get nearby shelters
            shelters = self._get_nearby_shelters(disaster_type, user_location)
            
            # Generate emergency response plan
            response_plan = self._generate_response_plan(disaster_type, risk_level, user_condition)
            
            return {
                "timestamp": datetime.now().isoformat(),
                "disaster_type": disaster_type,
                "risk_level": risk_level,
                "user_location": user_location,
                "user_condition": user_condition,
                "safety_advice": advice,
                "checklist": checklist,
                "nearby_shelters": shelters,
                "response_plan": response_plan,
                "emergency_contacts": self._get_emergency_contacts(disaster_type),
                "priority_actions": self._get_priority_actions(disaster_type, risk_level)
            }
            
        except Exception as e:
            self.logger.error(f"Error generating safety advice: {e}")
            return self._fallback_advice(disaster_type)
    
    def _generate_contextual_advice(self, 
                                  disaster_type: str,
                                  user_location: Dict,
                                  user_condition: str,
                                  risk_level: str) -> str:
        """Generate contextual safety advice based on situation"""
        
        base_advice = {
            "flash_flood": {
                "HIGH": "CRITICAL: You are in immediate danger. Move to higher ground immediately. Do not attempt to walk or drive through floodwaters. Call emergency services if trapped.",
                "MEDIUM": "CAUTION: Flash flood conditions detected. Prepare to evacuate. Move to higher ground if in low-lying areas. Monitor weather updates.",
                "LOW": "ALERT: Be prepared for possible flash flood conditions. Know your evacuation routes and have emergency kit ready."
            },
            "heatwave": {
                "HIGH": "CRITICAL: Extreme heat conditions. Stay indoors with air conditioning. Drink plenty of water. Check on vulnerable neighbors.",
                "MEDIUM": "CAUTION: High temperatures detected. Limit outdoor activities. Stay hydrated and seek shade when outdoors.",
                "LOW": "ALERT: Elevated temperatures. Stay hydrated and take breaks in shade when outdoors."
            },
            "landslide": {
                "HIGH": "CRITICAL: Landslide risk is extremely high. EVACUATE immediately if in landslide-prone area. Move to stable ground.",
                "MEDIUM": "CAUTION: Landslide conditions detected. Be prepared to evacuate. Monitor for signs of slope movement.",
                "LOW": "ALERT: Be aware of landslide warning signs. Know evacuation routes and monitor weather conditions."
            },
            "wildfire": {
                "HIGH": "CRITICAL: Wildfire danger is extreme. EVACUATE immediately if ordered. Prepare emergency kit and clear vegetation around property.",
                "MEDIUM": "CAUTION: High wildfire risk. Prepare for possible evacuation. Create defensible space around property.",
                "LOW": "ALERT: Maintain defensible space around property. Have evacuation plan ready and stay alert for fire warnings."
            }
        }
        
        # Get base advice for disaster type and risk level
        advice = base_advice.get(disaster_type.lower(), {}).get(risk_level, 
            "Stay alert and follow local emergency instructions.")
        
        # Add location-specific advice
        if user_location:
            lat = user_location.get('lat')
            lng = user_location.get('lng')
            if lat and lng:
                advice += f" Your current location (GPS: {lat}, {lng}) has been logged for emergency response."
        
        # Add condition-specific advice
        if user_condition:
            if "trapped" in user_condition.lower():
                advice += " If you are trapped, stay calm and call emergency services immediately. Make noise to attract attention."
            elif "injured" in user_condition.lower():
                advice += " If injured, try to stay still and call for medical assistance. Apply first aid if possible."
            elif "elderly" in user_condition.lower() or "disabled" in user_condition.lower():
                advice += " Special assistance may be available. Contact emergency services for support."
        
        return advice
    
    def _get_nearby_shelters(self, disaster_type: str, user_location: Dict) -> List[Dict]:
        """Get nearby shelters for the disaster type"""
        shelters = self.local_shelters.get(disaster_type.lower(), [])
        shelters.extend(self.local_shelters.get("general", []))
        
        # In real implementation, this would filter by distance from user_location
        # For demo, return all shelters
        return shelters[:3]  # Return top 3 shelters
    
    def _generate_response_plan(self, disaster_type: str, risk_level: str, user_condition: str) -> Dict:
        """Generate emergency response plan"""
        
        immediate_actions = []
        short_term_actions = []
        long_term_actions = []
        
        if risk_level == "HIGH":
            immediate_actions = [
                "EVACUATE immediately if ordered",
                "Call emergency services (911)",
                "Move to safe location",
                "Alert family and neighbors"
            ]
            short_term_actions = [
                "Follow emergency broadcasts",
                "Stay in safe location",
                "Monitor situation updates",
                "Prepare emergency kit"
            ]
            long_term_actions = [
                "Wait for all-clear signal",
                "Assess damage and injuries",
                "Contact insurance if needed",
                "Follow recovery instructions"
            ]
        elif risk_level == "MEDIUM":
            immediate_actions = [
                "Prepare for possible evacuation",
                "Gather essential items",
                "Monitor emergency broadcasts",
                "Alert family members"
            ]
            short_term_actions = [
                "Stay informed about situation",
                "Have evacuation plan ready",
                "Keep emergency kit accessible",
                "Monitor weather conditions"
            ]
            long_term_actions = [
                "Follow local instructions",
                "Stay prepared for escalation",
                "Keep family informed",
                "Monitor recovery updates"
            ]
        else:  # LOW
            immediate_actions = [
                "Stay alert for changes",
                "Have emergency plan ready",
                "Monitor local news",
                "Keep emergency contacts handy"
            ]
            short_term_actions = [
                "Continue monitoring situation",
                "Review emergency procedures",
                "Update emergency kit if needed",
                "Stay informed"
            ]
            long_term_actions = [
                "Follow normal safety procedures",
                "Stay prepared for emergencies",
                "Keep emergency plans updated",
                "Participate in community preparedness"
            ]
        
        return {
            "immediate_actions": immediate_actions,
            "short_term_actions": short_term_actions,
            "long_term_actions": long_term_actions,
            "estimated_timeline": self._get_estimated_timeline(disaster_type, risk_level)
        }
    
    def _get_estimated_timeline(self, disaster_type: str, risk_level: str) -> Dict:
        """Get estimated timeline for response"""
        timelines = {
            "flash_flood": {
                "HIGH": {"immediate": "0-30 minutes", "short_term": "30 min - 2 hours", "long_term": "2-24 hours"},
                "MEDIUM": {"immediate": "0-1 hour", "short_term": "1-4 hours", "long_term": "4-48 hours"},
                "LOW": {"immediate": "0-2 hours", "short_term": "2-6 hours", "long_term": "6-72 hours"}
            },
            "heatwave": {
                "HIGH": {"immediate": "0-1 hour", "short_term": "1-6 hours", "long_term": "6-24 hours"},
                "MEDIUM": {"immediate": "0-2 hours", "short_term": "2-12 hours", "long_term": "12-48 hours"},
                "LOW": {"immediate": "0-4 hours", "short_term": "4-24 hours", "long_term": "24-72 hours"}
            }
        }
        
        return timelines.get(disaster_type.lower(), {
            "immediate": "0-1 hour",
            "short_term": "1-6 hours", 
            "long_term": "6-24 hours"
        })
    
    def _get_emergency_contacts(self, disaster_type: str) -> List[Dict]:
        """Get emergency contacts for the disaster type"""
        contacts = [
            {"name": "Emergency Services", "number": "911", "type": "emergency"},
            {"name": "Local Police", "number": "+1234567890", "type": "government"},
            {"name": "Fire Department", "number": "+1234567891", "type": "government"},
            {"name": "Weather Service", "number": "+1234567892", "type": "information"}
        ]
        
        # Add disaster-specific contacts
        if disaster_type.lower() == "flash_flood":
            contacts.append({"name": "Flood Control", "number": "+1234567893", "type": "specialized"})
        elif disaster_type.lower() == "wildfire":
            contacts.append({"name": "Fire Control", "number": "+1234567894", "type": "specialized"})
        
        return contacts
    
    def _get_priority_actions(self, disaster_type: str, risk_level: str) -> List[str]:
        """Get priority actions based on disaster type and risk level"""
        if risk_level == "HIGH":
            return [
                "EVACUATE IMMEDIATELY",
                "Call 911",
                "Move to safe location",
                "Alert others"
            ]
        elif risk_level == "MEDIUM":
            return [
                "Prepare to evacuate",
                "Monitor situation",
                "Gather essentials",
                "Stay informed"
            ]
        else:
            return [
                "Stay alert",
                "Monitor conditions",
                "Be prepared",
                "Follow instructions"
            ]
    
    def answer_safety_question(self, question: str, disaster_type: str = None) -> Dict:
        """Answer user safety questions using AI"""
        
        # Pre-defined answers for common questions
        common_answers = {
            "What should I do if floodwater rises?": {
                "answer": "If floodwater is rising, move to higher ground immediately. Do not attempt to walk or drive through floodwaters. Call emergency services if trapped. Stay tuned to emergency broadcasts for updates.",
                "priority": "HIGH",
                "actions": ["Move to higher ground", "Call emergency services", "Stay informed"]
            },
            "How do I prepare for a heatwave?": {
                "answer": "To prepare for a heatwave: stay indoors during peak hours (10 AM - 4 PM), drink plenty of water, use air conditioning if available, wear light clothing, and check on vulnerable neighbors. Have emergency kit ready.",
                "priority": "MEDIUM",
                "actions": ["Stay hydrated", "Stay indoors", "Check on others"]
            },
            "What should I do during an earthquake?": {
                "answer": "During an earthquake: Drop, Cover, and Hold On. Stay indoors until shaking stops. Stay away from windows and heavy objects. If outdoors, move to open area. If in vehicle, pull over and stop.",
                "priority": "HIGH",
                "actions": ["Drop, Cover, Hold On", "Stay indoors", "Move to open area if outside"]
            },
            "How do I evacuate safely?": {
                "answer": "To evacuate safely: follow official evacuation orders, use designated evacuation routes, bring essential items only, stay with family/group, and follow emergency personnel instructions. Do not return until authorities say it's safe.",
                "priority": "HIGH",
                "actions": ["Follow orders", "Use designated routes", "Bring essentials", "Stay with group"]
            }
        }
        
        # Check for exact match first
        if question in common_answers:
            return {
                "question": question,
                "answer": common_answers[question]["answer"],
                "priority": common_answers[question]["priority"],
                "recommended_actions": common_answers[question]["actions"],
                "timestamp": datetime.now().isoformat()
            }
        
        # Generate contextual answer based on disaster type
        if disaster_type:
            contextual_answer = self._generate_contextual_answer(question, disaster_type)
            return {
                "question": question,
                "answer": contextual_answer,
                "priority": "MEDIUM",
                "recommended_actions": ["Follow local instructions", "Stay informed", "Be prepared"],
                "timestamp": datetime.now().isoformat()
            }
        
        # Generic answer
        return {
            "question": question,
            "answer": "For your safety, please follow local emergency instructions and stay informed through official channels. Contact emergency services if you need immediate assistance.",
            "priority": "MEDIUM",
            "recommended_actions": ["Follow instructions", "Stay informed", "Contact emergency services if needed"],
            "timestamp": datetime.now().isoformat()
        }
    
    def _generate_contextual_answer(self, question: str, disaster_type: str) -> str:
        """Generate contextual answer based on disaster type"""
        
        # Simple keyword-based answer generation
        question_lower = question.lower()
        
        if "what" in question_lower and "do" in question_lower:
            if disaster_type.lower() == "flash_flood":
                return "For flash floods: move to higher ground immediately, avoid floodwaters, and call emergency services if trapped."
            elif disaster_type.lower() == "heatwave":
                return "For heatwaves: stay indoors during peak hours, drink plenty of water, and use air conditioning if available."
            elif disaster_type.lower() == "wildfire":
                return "For wildfires: evacuate immediately if ordered, prepare emergency kit, and clear vegetation around property."
            else:
                return "Follow local emergency instructions and stay informed through official channels."
        
        elif "how" in question_lower and "prepare" in question_lower:
            return f"To prepare for {disaster_type}: have emergency kit ready, know evacuation routes, and stay informed about local conditions."
        
        elif "when" in question_lower and "evacuate" in question_lower:
            return "Evacuate when ordered by authorities, when conditions become dangerous, or when you feel unsafe. Follow official evacuation orders."
        
        else:
            return f"For {disaster_type} situations: follow local emergency instructions, stay informed, and contact emergency services if needed."
    
    def _fallback_advice(self, disaster_type: str) -> Dict:
        """Fallback advice when AI generation fails"""
        return {
            "timestamp": datetime.now().isoformat(),
            "disaster_type": disaster_type,
            "risk_level": "UNKNOWN",
            "safety_advice": "Stay alert and follow local emergency instructions. Contact emergency services if you need immediate assistance.",
            "checklist": ["Stay informed", "Follow instructions", "Contact emergency services if needed"],
            "nearby_shelters": [],
            "response_plan": {
                "immediate_actions": ["Stay calm", "Follow instructions", "Contact emergency services"],
                "short_term_actions": ["Stay informed", "Be prepared"],
                "long_term_actions": ["Follow recovery instructions"]
            },
            "emergency_contacts": [{"name": "Emergency Services", "number": "911", "type": "emergency"}],
            "priority_actions": ["Stay alert", "Follow instructions", "Contact emergency services"]
        } 