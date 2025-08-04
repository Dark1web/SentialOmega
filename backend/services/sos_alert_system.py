import requests
import json
import logging
from typing import Dict, List, Optional
from datetime import datetime
import os
from dataclasses import dataclass

@dataclass
class EmergencyContact:
    name: str
    phone: str
    email: str
    type: str  # 'government', 'rescue', 'personal', 'family'

class SOSAlertSystem:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Emergency contacts (in real implementation, these would be stored in database)
        self.emergency_contacts = [
            EmergencyContact("Local Police", "+1234567890", "police@local.gov", "government"),
            EmergencyContact("Fire Department", "+1234567891", "fire@local.gov", "government"),
            EmergencyContact("Emergency Services", "+1234567892", "emergency@local.gov", "government"),
            EmergencyContact("Family Contact", "+1234567893", "family@example.com", "family"),
            EmergencyContact("Personal Emergency", "+1234567894", "personal@example.com", "personal")
        ]
        
        # API Keys (in real implementation, these would be environment variables)
        self.twilio_account_sid = os.getenv('TWILIO_ACCOUNT_SID', 'demo_sid')
        self.twilio_auth_token = os.getenv('TWILIO_AUTH_TOKEN', 'demo_token')
        self.twilio_phone_number = os.getenv('TWILIO_PHONE_NUMBER', '+1234567890')
        
        # Fast2SMS API (for Indian numbers)
        self.fast2sms_api_key = os.getenv('FAST2SMS_API_KEY', 'demo_key')
        
        # Government webhook endpoints (simulated)
        self.government_webhooks = {
            'police': 'https://api.local.gov/police/emergency',
            'fire': 'https://api.local.gov/fire/emergency',
            'ambulance': 'https://api.local.gov/ambulance/emergency',
            'disaster_management': 'https://api.local.gov/disaster/emergency'
        }
    
    def trigger_sos_alert(self, 
                         user_location: Dict,
                         disaster_type: str,
                         user_condition: str = "",
                         panic_level: str = "HIGH") -> Dict:
        """
        Trigger SOS alert when user is in danger
        """
        try:
            # Create emergency message
            emergency_message = self._create_emergency_message(
                user_location, disaster_type, user_condition, panic_level
            )
            
            # Send alerts through multiple channels
            results = {
                "timestamp": datetime.now().isoformat(),
                "user_location": user_location,
                "disaster_type": disaster_type,
                "panic_level": panic_level,
                "alerts_sent": {}
            }
            
            # Send SMS alerts
            sms_results = self._send_sms_alerts(emergency_message)
            results["alerts_sent"]["sms"] = sms_results
            
            # Send email alerts
            email_results = self._send_email_alerts(emergency_message)
            results["alerts_sent"]["email"] = email_results
            
            # Send government webhook alerts
            webhook_results = self._send_webhook_alerts(emergency_message)
            results["alerts_sent"]["webhook"] = webhook_results
            
            # Log the emergency
            self._log_emergency(results)
            
            return {
                "status": "success",
                "message": "SOS alerts sent successfully",
                "results": results
            }
            
        except Exception as e:
            self.logger.error(f"Error triggering SOS alert: {e}")
            return {
                "status": "error",
                "message": f"Failed to send SOS alerts: {str(e)}"
            }
    
    def _create_emergency_message(self, 
                                 user_location: Dict,
                                 disaster_type: str,
                                 user_condition: str,
                                 panic_level: str) -> Dict:
        """Create emergency message with all necessary information"""
        
        # Format GPS coordinates
        gps_coords = f"{user_location.get('lat', 'Unknown')}, {user_location.get('lng', 'Unknown')}"
        
        # Create SMS message (limited to 160 characters)
        sms_message = f"SOS! {disaster_type.upper()} at {gps_coords}. "
        if user_condition:
            sms_message += f"User: {user_condition[:50]}"
        
        # Create detailed message for email/webhook
        detailed_message = {
            "emergency_type": "SOS_ALERT",
            "disaster_type": disaster_type,
            "panic_level": panic_level,
            "location": {
                "latitude": user_location.get('lat'),
                "longitude": user_location.get('lng'),
                "address": user_location.get('address', 'Unknown'),
                "timestamp": datetime.now().isoformat()
            },
            "user_condition": user_condition,
            "message": f"EMERGENCY SOS ALERT: {disaster_type.upper()} detected at location {gps_coords}. "
                      f"User condition: {user_condition if user_condition else 'Unknown'}. "
                      f"Panic level: {panic_level}. Immediate response required.",
            "priority": "CRITICAL",
            "response_required": True
        }
        
        return {
            "sms": sms_message,
            "detailed": detailed_message,
            "gps_coords": gps_coords
        }
    
    def _send_sms_alerts(self, emergency_message: Dict) -> Dict:
        """Send SMS alerts to emergency contacts"""
        results = {
            "sent": 0,
            "failed": 0,
            "details": []
        }
        
        for contact in self.emergency_contacts:
            try:
                # Try Twilio first (international)
                if contact.phone.startswith('+1'):
                    success = self._send_twilio_sms(contact.phone, emergency_message["sms"])
                else:
                    # Try Fast2SMS for Indian numbers
                    success = self._send_fast2sms(contact.phone, emergency_message["sms"])
                
                if success:
                    results["sent"] += 1
                    results["details"].append({
                        "contact": contact.name,
                        "phone": contact.phone,
                        "status": "sent"
                    })
                else:
                    results["failed"] += 1
                    results["details"].append({
                        "contact": contact.name,
                        "phone": contact.phone,
                        "status": "failed"
                    })
                    
            except Exception as e:
                self.logger.error(f"Error sending SMS to {contact.name}: {e}")
                results["failed"] += 1
                results["details"].append({
                    "contact": contact.name,
                    "phone": contact.phone,
                    "status": "error",
                    "error": str(e)
                })
        
        return results
    
    def _send_twilio_sms(self, phone_number: str, message: str) -> bool:
        """Send SMS via Twilio"""
        try:
            # In real implementation, this would use actual Twilio API
            # For demo purposes, we'll simulate success
            if self.twilio_account_sid == 'demo_sid':
                self.logger.info(f"DEMO: Twilio SMS would be sent to {phone_number}: {message}")
                return True
            
            # Real Twilio implementation would go here
            # from twilio.rest import Client
            # client = Client(self.twilio_account_sid, self.twilio_auth_token)
            # message = client.messages.create(
            #     body=message,
            #     from_=self.twilio_phone_number,
            #     to=phone_number
            # )
            # return message.sid is not None
            
            return True
            
        except Exception as e:
            self.logger.error(f"Twilio SMS error: {e}")
            return False
    
    def _send_fast2sms(self, phone_number: str, message: str) -> bool:
        """Send SMS via Fast2SMS (for Indian numbers)"""
        try:
            # In real implementation, this would use actual Fast2SMS API
            # For demo purposes, we'll simulate success
            if self.fast2sms_api_key == 'demo_key':
                self.logger.info(f"DEMO: Fast2SMS would be sent to {phone_number}: {message}")
                return True
            
            # Real Fast2SMS implementation would go here
            # url = "https://www.fast2sms.com/dev/bulk"
            # payload = {
            #     "authorization": self.fast2sms_api_key,
            #     "message": message,
            #     "language": "english",
            #     "route": "p",
            #     "numbers": phone_number
            # }
            # response = requests.post(url, data=payload)
            # return response.status_code == 200
            
            return True
            
        except Exception as e:
            self.logger.error(f"Fast2SMS error: {e}")
            return False
    
    def _send_email_alerts(self, emergency_message: Dict) -> Dict:
        """Send email alerts to emergency contacts"""
        results = {
            "sent": 0,
            "failed": 0,
            "details": []
        }
        
        for contact in self.emergency_contacts:
            try:
                # In real implementation, this would use actual email service
                # For demo purposes, we'll simulate success
                self.logger.info(f"DEMO: Email would be sent to {contact.email}: {emergency_message['detailed']['message']}")
                
                results["sent"] += 1
                results["details"].append({
                    "contact": contact.name,
                    "email": contact.email,
                    "status": "sent"
                })
                
            except Exception as e:
                self.logger.error(f"Error sending email to {contact.name}: {e}")
                results["failed"] += 1
                results["details"].append({
                    "contact": contact.name,
                    "email": contact.email,
                    "status": "error",
                    "error": str(e)
                })
        
        return results
    
    def _send_webhook_alerts(self, emergency_message: Dict) -> Dict:
        """Send alerts to government webhook endpoints"""
        results = {
            "sent": 0,
            "failed": 0,
            "details": []
        }
        
        for service, webhook_url in self.government_webhooks.items():
            try:
                # In real implementation, this would send actual HTTP requests
                # For demo purposes, we'll simulate success
                self.logger.info(f"DEMO: Webhook would be sent to {service}: {webhook_url}")
                
                # Simulate webhook call
                # response = requests.post(
                #     webhook_url,
                #     json=emergency_message["detailed"],
                #     headers={"Content-Type": "application/json"},
                #     timeout=10
                # )
                # success = response.status_code in [200, 201, 202]
                
                success = True  # Demo simulation
                
                if success:
                    results["sent"] += 1
                    results["details"].append({
                        "service": service,
                        "webhook": webhook_url,
                        "status": "sent"
                    })
                else:
                    results["failed"] += 1
                    results["details"].append({
                        "service": service,
                        "webhook": webhook_url,
                        "status": "failed"
                    })
                    
            except Exception as e:
                self.logger.error(f"Error sending webhook to {service}: {e}")
                results["failed"] += 1
                results["details"].append({
                    "service": service,
                    "webhook": webhook_url,
                    "status": "error",
                    "error": str(e)
                })
        
        return results
    
    def _log_emergency(self, results: Dict):
        """Log emergency for audit trail"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "emergency_type": "SOS_ALERT",
            "results": results
        }
        
        # In real implementation, this would be stored in database
        self.logger.info(f"Emergency logged: {json.dumps(log_entry, indent=2)}")
    
    def add_emergency_contact(self, name: str, phone: str, email: str, contact_type: str):
        """Add new emergency contact"""
        new_contact = EmergencyContact(name, phone, email, contact_type)
        self.emergency_contacts.append(new_contact)
        self.logger.info(f"Added emergency contact: {name}")
    
    def remove_emergency_contact(self, phone: str):
        """Remove emergency contact by phone number"""
        self.emergency_contacts = [c for c in self.emergency_contacts if c.phone != phone]
        self.logger.info(f"Removed emergency contact with phone: {phone}")
    
    def get_emergency_contacts(self) -> List[Dict]:
        """Get list of emergency contacts"""
        return [
            {
                "name": contact.name,
                "phone": contact.phone,
                "email": contact.email,
                "type": contact.type
            }
            for contact in self.emergency_contacts
        ] 