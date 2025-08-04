from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Dict, List, Optional
import logging

from services.advanced_misinformation_detector import AdvancedMisinformationDetector
from services.offline_risk_predictor import OfflineRiskPredictor
from services.sos_alert_system import SOSAlertSystem
from services.precaution_bot import PrecautionBot
from services.smart_beacon_mesh import SmartBeaconMesh
from services.satellite_imagery_service import SatelliteImageryService

router = APIRouter(prefix="/advanced", tags=["Advanced AI Features"])

# Initialize services
misinformation_detector = AdvancedMisinformationDetector()
risk_predictor = OfflineRiskPredictor()
sos_system = SOSAlertSystem()
precaution_bot = PrecautionBot()
beacon_mesh = SmartBeaconMesh()
satellite_service = SatelliteImageryService()

logger = logging.getLogger(__name__)

# Pydantic models
class TextAnalysisRequest(BaseModel):
    text: str
    source: Optional[str] = "unknown"

class RiskPredictionRequest(BaseModel):
    disaster_type: str
    parameters: Dict

class SOSAlertRequest(BaseModel):
    user_location: Dict
    disaster_type: str
    user_condition: Optional[str] = ""
    panic_level: Optional[str] = "HIGH"

class SafetyAdviceRequest(BaseModel):
    disaster_type: str
    user_location: Dict
    user_condition: Optional[str] = ""
    risk_level: Optional[str] = "HIGH"

class SafetyQuestionRequest(BaseModel):
    question: str
    disaster_type: Optional[str] = None

class BeaconNodeRequest(BaseModel):
    device_type: str
    location: Dict
    has_internet: bool = False
    battery_level: float = 100.0
    capabilities: Optional[List[str]] = None

class MeshSOSRequest(BaseModel):
    sender_id: str
    emergency_data: Dict
    priority: Optional[str] = "critical"

class SatelliteAnalysisRequest(BaseModel):
    disaster_type: str
    location: Dict
    radius_km: Optional[float] = 50

class SensorDataRequest(BaseModel):
    country: Optional[str] = None
    bbox: Optional[List[float]] = None

# Advanced Misinformation Detection
@router.post("/misinformation/analyze")
async def analyze_misinformation(request: TextAnalysisRequest):
    """Analyze text for misinformation using advanced AI"""
    try:
        analysis = await misinformation_detector.analyze_misinformation(request.text)
        return {
            "status": "success",
            "analysis": analysis,
            "source": request.source
        }
    except Exception as e:
        logger.error(f"Error analyzing misinformation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/misinformation/batch-analyze")
async def batch_analyze_misinformation(texts: List[str]):
    """Analyze multiple texts for misinformation"""
    try:
        analyses = misinformation_detector.batch_analyze(texts)
        return {
            "status": "success",
            "analyses": analyses,
            "count": len(analyses)
        }
    except Exception as e:
        logger.error(f"Error batch analyzing misinformation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Offline Risk Prediction
@router.post("/risk/flash-flood")
async def predict_flash_flood_risk(request: RiskPredictionRequest):
    """Predict flash flood risk using offline AI models"""
    try:
        params = request.parameters
        prediction = risk_predictor.predict_flash_flood_risk(
            rainfall=params.get("rainfall", 0),
            humidity=params.get("humidity", 50),
            elevation=params.get("elevation", 100),
            soil_saturation=params.get("soil_saturation", 0.5)
        )
        return {
            "status": "success",
            "prediction": prediction
        }
    except Exception as e:
        logger.error(f"Error predicting flash flood risk: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/risk/heatwave")
async def predict_heatwave_risk(request: RiskPredictionRequest):
    """Predict heatwave risk using offline AI models"""
    try:
        params = request.parameters
        prediction = risk_predictor.predict_heatwave_risk(
            temperature=params.get("temperature", 25),
            humidity=params.get("humidity", 50),
            wind_speed=params.get("wind_speed", 10),
            pressure=params.get("pressure", 1013)
        )
        return {
            "status": "success",
            "prediction": prediction
        }
    except Exception as e:
        logger.error(f"Error predicting heatwave risk: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/risk/landslide")
async def predict_landslide_risk(request: RiskPredictionRequest):
    """Predict landslide risk using offline AI models"""
    try:
        params = request.parameters
        prediction = risk_predictor.predict_landslide_risk(
            rainfall=params.get("rainfall", 0),
            slope=params.get("slope", 15),
            soil_type=params.get("soil_type", 0),
            vegetation=params.get("vegetation", 0.5)
        )
        return {
            "status": "success",
            "prediction": prediction
        }
    except Exception as e:
        logger.error(f"Error predicting landslide risk: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/risk/wildfire")
async def predict_wildfire_risk(request: RiskPredictionRequest):
    """Predict wildfire risk using offline AI models"""
    try:
        params = request.parameters
        prediction = risk_predictor.predict_wildfire_risk(
            temperature=params.get("temperature", 25),
            humidity=params.get("humidity", 50),
            wind_speed=params.get("wind_speed", 10),
            fuel_moisture=params.get("fuel_moisture", 0.5)
        )
        return {
            "status": "success",
            "prediction": prediction
        }
    except Exception as e:
        logger.error(f"Error predicting wildfire risk: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# SOS Alert System
@router.post("/sos/trigger")
async def trigger_sos_alert(request: SOSAlertRequest, background_tasks: BackgroundTasks):
    """Trigger SOS alert system"""
    try:
        # Add to background tasks to avoid blocking
        background_tasks.add_task(
            sos_system.trigger_sos_alert,
            request.user_location,
            request.disaster_type,
            request.user_condition,
            request.panic_level
        )
        
        return {
            "status": "success",
            "message": "SOS alert triggered successfully",
            "disaster_type": request.disaster_type,
            "panic_level": request.panic_level
        }
    except Exception as e:
        logger.error(f"Error triggering SOS alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sos/contacts")
async def get_emergency_contacts():
    """Get list of emergency contacts"""
    try:
        contacts = sos_system.get_emergency_contacts()
        return {
            "status": "success",
            "contacts": contacts
        }
    except Exception as e:
        logger.error(f"Error getting emergency contacts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sos/contacts/add")
async def add_emergency_contact(name: str, phone: str, email: str, contact_type: str):
    """Add new emergency contact"""
    try:
        sos_system.add_emergency_contact(name, phone, email, contact_type)
        return {
            "status": "success",
            "message": f"Emergency contact {name} added successfully"
        }
    except Exception as e:
        logger.error(f"Error adding emergency contact: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Precaution Bot
@router.post("/safety/advice")
async def get_safety_advice(request: SafetyAdviceRequest):
    """Get AI-generated safety advice"""
    try:
        advice = precaution_bot.get_safety_advice(
            request.disaster_type,
            request.user_location,
            request.user_condition,
            request.risk_level
        )
        return {
            "status": "success",
            "advice": advice
        }
    except Exception as e:
        logger.error(f"Error getting safety advice: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/safety/question")
async def answer_safety_question(request: SafetyQuestionRequest):
    """Answer safety questions using AI"""
    try:
        answer = precaution_bot.answer_safety_question(
            request.question,
            request.disaster_type
        )
        return {
            "status": "success",
            "answer": answer
        }
    except Exception as e:
        logger.error(f"Error answering safety question: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Smart Beacon Mesh
@router.post("/mesh/register")
async def register_mesh_node(request: BeaconNodeRequest):
    """Register a new node in the mesh network"""
    try:
        node_id = beacon_mesh.register_node(
            request.device_type,
            request.location,
            request.has_internet,
            request.battery_level,
            request.capabilities
        )
        return {
            "status": "success",
            "node_id": node_id,
            "message": "Node registered successfully"
        }
    except Exception as e:
        logger.error(f"Error registering mesh node: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/mesh/{node_id}/update")
async def update_mesh_node(node_id: str, location: Optional[Dict] = None, 
                          has_internet: Optional[bool] = None, 
                          battery_level: Optional[float] = None):
    """Update mesh node status"""
    try:
        success = beacon_mesh.update_node_status(
            node_id, location, has_internet, battery_level
        )
        if success:
            return {
                "status": "success",
                "message": "Node status updated successfully"
            }
        else:
            raise HTTPException(status_code=404, detail="Node not found")
    except Exception as e:
        logger.error(f"Error updating mesh node: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/mesh/sos")
async def send_mesh_sos(request: MeshSOSRequest):
    """Send SOS message through mesh network"""
    try:
        message_id = beacon_mesh.send_sos_message(
            request.sender_id,
            request.emergency_data,
            request.priority
        )
        return {
            "status": "success",
            "message_id": message_id,
            "message": "SOS message sent through mesh network"
        }
    except Exception as e:
        logger.error(f"Error sending mesh SOS: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/mesh/status")
async def get_mesh_status():
    """Get current mesh network status"""
    try:
        status = beacon_mesh.get_mesh_status()
        return {
            "status": "success",
            "mesh_status": status
        }
    except Exception as e:
        logger.error(f"Error getting mesh status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/mesh/{node_id}/messages")
async def get_node_messages(node_id: str):
    """Get messages for a specific mesh node"""
    try:
        messages = beacon_mesh.get_node_messages(node_id)
        return {
            "status": "success",
            "node_id": node_id,
            "messages": messages
        }
    except Exception as e:
        logger.error(f"Error getting node messages: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Satellite Imagery and Sensor Integration
@router.post("/satellite/sensors")
async def get_sensor_data(request: SensorDataRequest):
    """Get live environmental sensor data from OpenSenseMap"""
    try:
        sensors = satellite_service.get_opensensemap_sensors(
            country=request.country,
            bbox=request.bbox
        )
        return {
            "status": "success",
            "data": sensors
        }
    except Exception as e:
        logger.error(f"Error fetching sensor data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/satellite/tiles")
async def get_satellite_tiles(layer_type: str = "TRUE_COLOR", bbox: List[float] = None):
    """Get Sentinel Hub satellite tile URLs"""
    try:
        tiles = satellite_service.get_sentinel_hub_tiles(
            layer_type=layer_type,
            bbox=bbox
        )
        return {
            "status": "success",
            "data": tiles
        }
    except Exception as e:
        logger.error(f"Error fetching satellite tiles: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/satellite/analysis")
async def analyze_disaster_area(request: SatelliteAnalysisRequest):
    """Analyze satellite and sensor data for disaster detection"""
    try:
        analysis = satellite_service.get_disaster_analysis(
            disaster_type=request.disaster_type,
            location=request.location,
            radius_km=request.radius_km
        )
        return {
            "status": "success",
            "analysis": analysis
        }
    except Exception as e:
        logger.error(f"Error analyzing disaster area: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/satellite/health")
async def satellite_health():
    """Health check for satellite imagery services"""
    try:
        # Test sensor data fetch
        sensors = satellite_service.get_opensensemap_sensors()
        sensor_status = len(sensors.get('sensors', [])) > 0
        
        # Test tile generation
        tiles = satellite_service.get_sentinel_hub_tiles()
        tile_status = 'wms_url' in tiles
        
        return {
            "status": "healthy" if sensor_status and tile_status else "degraded",
            "services": {
                "opensensemap": sensor_status,
                "sentinel_hub": tile_status
            },
            "message": "Satellite services operational" if sensor_status and tile_status else "Some satellite services unavailable"
        }
    except Exception as e:
        logger.error(f"Error checking satellite health: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }

# Health check for advanced features
@router.get("/health")
async def advanced_features_health():
    """Health check for advanced AI features"""
    try:
        # Check if all services are initialized
        services_status = {
            "misinformation_detector": misinformation_detector.classifier is not None,
            "risk_predictor": len(risk_predictor.models) > 0,
            "sos_system": len(sos_system.emergency_contacts) > 0,
            "precaution_bot": len(precaution_bot.safety_checklists) > 0,
            "beacon_mesh": beacon_mesh.running,
            "satellite_service": True  # Always available with fallback
        }
        
        all_healthy = all(services_status.values())
        
        return {
            "status": "healthy" if all_healthy else "degraded",
            "services": services_status,
            "message": "Advanced AI features are operational" if all_healthy else "Some services may be unavailable"
        }
    except Exception as e:
        logger.error(f"Error checking advanced features health: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        } 