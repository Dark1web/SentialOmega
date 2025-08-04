from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

router = APIRouter()

class UrgencyLevel(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

class ResourceType(str, Enum):
    MEDICAL = "medical"
    RESCUE = "rescue"
    FOOD_WATER = "food_water"
    SHELTER = "shelter"
    TRANSPORTATION = "transportation"
    COMMUNICATION = "communication"

class HelplineRequest(BaseModel):
    message: str = Field(..., description="Free-text emergency message")
    location: Optional[str] = Field(None, description="Location information")
    phone: Optional[str] = Field(None, description="Contact phone number")
    name: Optional[str] = Field(None, description="Person's name")
    additional_info: Optional[str] = Field(None, description="Additional context")

class TriageResult(BaseModel):
    urgency_score: float = Field(..., ge=0, le=1, description="Urgency score from 0-1")
    triage_level: UrgencyLevel = Field(..., description="Overall urgency classification")
    resource_required: List[ResourceType] = Field(..., description="Required resources")
    estimated_response_time: str = Field(..., description="Estimated response time")
    keywords_detected: List[str] = Field(..., description="Key indicators found")
    location_parsed: Optional[str] = Field(None, description="Parsed location")
    medical_emergency: bool = Field(..., description="Whether this is a medical emergency")
    explanation: str = Field(..., description="Explanation of triage decision")

class BatchTriageRequest(BaseModel):
    requests: List[HelplineRequest]

@router.post("/classify", response_model=TriageResult)
async def classify_helpline_request(request_data: HelplineRequest, request: Request):
    """
    Classify and triage a helpline request based on urgency and resource needs.
    
    Returns:
    - urgency_score: Float (0-1) indicating urgency level
    - triage_level: Classification (CRITICAL/HIGH/MEDIUM/LOW)
    - resource_required: List of required resource types
    - estimated_response_time: Expected response time
    """
    try:
        # Get ML model from app state
        ml_models = request.app.state.ml_models
        triage_model = ml_models.get("triage")
        
        if not triage_model:
            raise HTTPException(status_code=503, detail="Triage model not available")
        
        # Classify the request
        result = await triage_model.classify_request(
            message=request_data.message,
            location=request_data.location,
            additional_info=request_data.additional_info
        )
        
        return TriageResult(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Triage classification failed: {str(e)}")

@router.post("/batch-classify")
async def batch_classify_requests(batch_request: BatchTriageRequest, request: Request):
    """
    Classify multiple helpline requests in batch.
    """
    try:
        ml_models = request.app.state.ml_models
        triage_model = ml_models.get("triage")
        
        if not triage_model:
            raise HTTPException(status_code=503, detail="Triage model not available")
        
        results = []
        for req in batch_request.requests:
            result = await triage_model.classify_request(
                message=req.message,
                location=req.location,
                additional_info=req.additional_info
            )
            results.append(TriageResult(**result))
        
        # Generate batch summary
        summary = {
            "total_requests": len(results),
            "critical_count": sum(1 for r in results if r.triage_level == UrgencyLevel.CRITICAL),
            "high_count": sum(1 for r in results if r.triage_level == UrgencyLevel.HIGH),
            "medical_emergencies": sum(1 for r in results if r.medical_emergency),
            "average_urgency": sum(r.urgency_score for r in results) / len(results),
            "resource_breakdown": {}
        }
        
        # Count resource requirements
        all_resources = [resource for result in results for resource in result.resource_required]
        for resource in ResourceType:
            summary["resource_breakdown"][resource.value] = all_resources.count(resource)
        
        return {
            "results": results,
            "summary": summary
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch triage failed: {str(e)}")

@router.get("/queue")
async def get_triage_queue(
    request: Request,
    urgency_filter: Optional[UrgencyLevel] = None,
    limit: int = 50
):
    """
    Get the current triage queue of pending requests.
    """
    try:
        # Sample queue data (would be from database in real implementation)
        sample_queue = [
            {
                "id": 1,
                "message": "My house is flooding and I'm trapped on the second floor",
                "location": "Downtown District",
                "triage_level": "CRITICAL",
                "urgency_score": 0.95,
                "resource_required": ["rescue", "medical"],
                "timestamp": "2024-01-15T10:45:00Z",
                "status": "pending",
                "estimated_response": "5-10 minutes"
            },
            {
                "id": 2,
                "message": "Need food and water supplies for elderly neighbor",
                "location": "Suburb Area",
                "triage_level": "MEDIUM",
                "urgency_score": 0.4,
                "resource_required": ["food_water"],
                "timestamp": "2024-01-15T10:30:00Z",
                "status": "assigned",
                "estimated_response": "2-4 hours"
            },
            {
                "id": 3,
                "message": "Power outage affecting entire neighborhood",
                "location": "Industrial Zone",
                "triage_level": "LOW",
                "urgency_score": 0.2,
                "resource_required": ["communication"],
                "timestamp": "2024-01-15T09:15:00Z",
                "status": "pending",
                "estimated_response": "12-24 hours"
            }
        ]
        
        # Filter by urgency if specified
        if urgency_filter:
            sample_queue = [req for req in sample_queue if req["triage_level"] == urgency_filter.value]
        
        # Sort by urgency score (highest first)
        sample_queue.sort(key=lambda x: x["urgency_score"], reverse=True)
        
        return {
            "queue": sample_queue[:limit],
            "total": len(sample_queue),
            "filters": {"urgency_level": urgency_filter.value if urgency_filter else None}
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get queue: {str(e)}")

@router.get("/statistics")
async def get_triage_statistics(request: Request):
    """
    Get triage system statistics and performance metrics.
    """
    try:
        return {
            "last_24_hours": {
                "total_requests": 346,
                "critical_requests": 12,
                "average_response_time": "18 minutes",
                "completion_rate": 0.89
            },
            "urgency_distribution": {
                "CRITICAL": 3.5,
                "HIGH": 15.2,
                "MEDIUM": 45.8,
                "LOW": 35.5
            },
            "resource_demand": {
                "medical": 89,
                "rescue": 34,
                "food_water": 156,
                "shelter": 67,
                "transportation": 45,
                "communication": 23
            },
            "location_hotspots": [
                {"area": "Downtown District", "requests": 45, "avg_urgency": 0.72},
                {"area": "Riverside", "requests": 38, "avg_urgency": 0.68},
                {"area": "Industrial Zone", "requests": 29, "avg_urgency": 0.34}
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get statistics: {str(e)}")

@router.post("/simulate")
async def simulate_request(request: Request):
    """
    Generate a simulated emergency request for testing purposes.
    """
    try:
        import random
        
        # Sample emergency scenarios
        scenarios = [
            {
                "message": "House is flooding rapidly, water level rising, need immediate evacuation",
                "location": "Riverside Area",
                "urgency": "CRITICAL"
            },
            {
                "message": "Elderly person having chest pain, can't reach hospital due to blocked roads",
                "location": "Suburb District",
                "urgency": "CRITICAL"
            },
            {
                "message": "Family of 4 without food for 2 days, local stores closed",
                "location": "Downtown",
                "urgency": "HIGH"
            },
            {
                "message": "Internet and phone lines down in entire neighborhood",
                "location": "Tech Park",
                "urgency": "MEDIUM"
            },
            {
                "message": "Minor injury from falling debris, need first aid supplies",
                "location": "Construction Zone",
                "urgency": "LOW"
            }
        ]
        
        scenario = random.choice(scenarios)
        
        # Create and classify the simulated request
        simulated_request = HelplineRequest(
            message=scenario["message"],
            location=scenario["location"],
            name=f"Simulation User {random.randint(1000, 9999)}",
            phone=f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
        )
        
        # Use the existing classification endpoint
        return await classify_helpline_request(simulated_request, request)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")

@router.get("/queue")
async def get_triage_queue(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """Get the current triage queue with filtering options"""
    try:
        import random
        from datetime import datetime, timedelta
        
        current_time = datetime.now()
        queue_items = []
        
        # Generate demo triage queue data
        sample_requests = [
            {"message": "House flooding, need immediate evacuation", "priority": "CRITICAL", "type": "flood"},
            {"message": "Elderly person having chest pain during storm", "priority": "CRITICAL", "type": "medical"},
            {"message": "Tree fell on car, people trapped inside", "priority": "HIGH", "type": "rescue"},
            {"message": "Power outage in residential area", "priority": "MEDIUM", "type": "utility"},
            {"message": "Road blocked by landslide", "priority": "MEDIUM", "type": "infrastructure"},
            {"message": "Need food supplies for family", "priority": "LOW", "type": "supply"},
            {"message": "Lost contact with family member", "priority": "MEDIUM", "type": "missing"},
            {"message": "Building showing cracks after earthquake", "priority": "HIGH", "type": "structural"}
        ]
        
        locations = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad"]
        statuses = ["pending", "assigned", "in_progress", "resolved", "escalated"]
        
        for i in range(min(limit, 30)):
            request_data = random.choice(sample_requests)
            item_status = status or random.choice(statuses)
            item_priority = priority or request_data["priority"]
            
            item = {
                "id": f"TRIAGE-{random.randint(1000, 9999)}",
                "message": request_data["message"],
                "priority": item_priority,
                "status": item_status,
                "type": request_data["type"],
                "location": random.choice(locations),
                "caller_name": f"Caller {random.randint(100, 999)}",
                "phone": f"+91-{random.randint(70000, 99999)}-{random.randint(10000, 99999)}",
                "timestamp": current_time - timedelta(minutes=random.randint(5, 480)),
                "assigned_to": random.choice([None, "Team A", "Team B", "Team C"]) if item_status != "pending" else None,
                "estimated_response": f"{random.randint(5, 60)} minutes",
                "resources_needed": random.sample(["medical", "rescue", "utility", "transport"], random.randint(1, 2))
            }
            queue_items.append(item)
        
        # Sort by priority and timestamp
        priority_order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
        queue_items.sort(key=lambda x: (priority_order.get(x["priority"], 0), x["timestamp"]), reverse=True)
        
        return {
            "queue": queue_items,
            "total": len(queue_items),
            "summary": {
                "critical": len([x for x in queue_items if x["priority"] == "CRITICAL"]),
                "high": len([x for x in queue_items if x["priority"] == "HIGH"]),
                "medium": len([x for x in queue_items if x["priority"] == "MEDIUM"]),
                "low": len([x for x in queue_items if x["priority"] == "LOW"])
            },
            "last_updated": current_time
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get triage queue: {str(e)}")

@router.get("/statistics")
async def get_triage_statistics():
    """Get triage system statistics"""
    try:
        import random
        from datetime import datetime
        
        return {
            "today": {
                "total_requests": random.randint(45, 85),
                "resolved": random.randint(35, 70),
                "pending": random.randint(5, 15),
                "average_response_time": round(random.uniform(3.2, 8.5), 1)
            },
            "this_week": {
                "total_requests": random.randint(280, 450),
                "resolved": random.randint(220, 380),
                "pending": random.randint(15, 35),
                "average_response_time": round(random.uniform(4.1, 9.2), 1)
            },
            "priority_distribution": {
                "critical": random.randint(8, 15),
                "high": random.randint(20, 35),
                "medium": random.randint(40, 60),
                "low": random.randint(15, 25)
            },
            "response_teams": {
                "active": random.randint(12, 18),
                "available": random.randint(3, 8),
                "busy": random.randint(5, 12)
            },
            "last_updated": datetime.now()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get triage statistics: {str(e)}")