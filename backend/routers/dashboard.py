from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import random

router = APIRouter()

class DashboardMetrics(BaseModel):
    total_alerts: int
    active_incidents: int
    resolved_incidents: int
    misinformation_detected: int
    triage_requests: int
    network_outages: int
    response_time_avg: float
    accuracy_rate: float

class AlertSummary(BaseModel):
    id: str
    type: str
    severity: str
    location: str
    timestamp: datetime
    status: str

class DashboardData(BaseModel):
    metrics: DashboardMetrics
    recent_alerts: List[AlertSummary]
    system_status: str
    last_updated: datetime

@router.get("/", response_model=DashboardData)
async def get_dashboard_data():
    """Get comprehensive dashboard data including metrics and recent alerts"""
    
    # Generate demo data with realistic values
    current_time = datetime.now()
    
    # Create realistic metrics
    metrics = DashboardMetrics(
        total_alerts=random.randint(150, 200),
        active_incidents=random.randint(5, 15),
        resolved_incidents=random.randint(80, 120),
        misinformation_detected=random.randint(20, 40),
        triage_requests=random.randint(30, 60),
        network_outages=random.randint(0, 3),
        response_time_avg=round(random.uniform(2.1, 4.8), 1),
        accuracy_rate=round(random.uniform(0.88, 0.96), 2)
    )
    
    # Generate recent alerts
    alert_types = ["flood", "fire", "earthquake", "storm", "landslide", "misinformation"]
    severities = ["low", "medium", "high", "critical"]
    locations = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad"]
    statuses = ["active", "investigating", "resolved", "monitoring"]
    
    recent_alerts = []
    for i in range(8):
        alert = AlertSummary(
            id=f"ALERT-{random.randint(1000, 9999)}",
            type=random.choice(alert_types),
            severity=random.choice(severities),
            location=random.choice(locations),
            timestamp=current_time - timedelta(minutes=random.randint(5, 180)),
            status=random.choice(statuses)
        )
        recent_alerts.append(alert)
    
    # Sort alerts by timestamp (most recent first)
    recent_alerts.sort(key=lambda x: x.timestamp, reverse=True)
    
    return DashboardData(
        metrics=metrics,
        recent_alerts=recent_alerts,
        system_status="operational",
        last_updated=current_time
    )

@router.get("/metrics")
async def get_dashboard_metrics():
    """Get just the dashboard metrics"""
    return {
        "total_alerts": random.randint(150, 200),
        "active_incidents": random.randint(5, 15),
        "resolved_incidents": random.randint(80, 120),
        "misinformation_detected": random.randint(20, 40),
        "triage_requests": random.randint(30, 60),
        "network_outages": random.randint(0, 3),
        "response_time_avg": round(random.uniform(2.1, 4.8), 1),
        "accuracy_rate": round(random.uniform(0.88, 0.96), 2),
        "last_updated": datetime.now()
    }

@router.get("/alerts/recent")
async def get_recent_alerts(limit: int = 10):
    """Get recent alerts for the dashboard"""
    
    alert_types = ["flood", "fire", "earthquake", "storm", "landslide", "misinformation"]
    severities = ["low", "medium", "high", "critical"]
    locations = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad"]
    statuses = ["active", "investigating", "resolved", "monitoring"]
    
    current_time = datetime.now()
    alerts = []
    
    for i in range(min(limit, 20)):
        alert = {
            "id": f"ALERT-{random.randint(1000, 9999)}",
            "type": random.choice(alert_types),
            "severity": random.choice(severities),
            "location": random.choice(locations),
            "timestamp": current_time - timedelta(minutes=random.randint(5, 180)),
            "status": random.choice(statuses),
            "description": f"Alert detected in {random.choice(locations)} - {random.choice(alert_types)} event"
        }
        alerts.append(alert)
    
    # Sort by timestamp (most recent first)
    alerts.sort(key=lambda x: x["timestamp"], reverse=True)
    
    return {
        "alerts": alerts,
        "total": len(alerts),
        "last_updated": current_time
    }

@router.get("/system/status")
async def get_system_status():
    """Get overall system status"""
    
    # Simulate various system components
    components = {
        "api_server": random.choice(["operational", "operational", "operational", "degraded"]),
        "database": random.choice(["operational", "operational", "operational"]),
        "ml_models": random.choice(["operational", "operational", "operational"]),
        "external_apis": random.choice(["operational", "operational", "degraded", "partial"]),
        "notification_system": random.choice(["operational", "operational", "operational"]),
        "monitoring": random.choice(["operational", "operational", "operational"])
    }
    
    # Determine overall status
    if all(status == "operational" for status in components.values()):
        overall_status = "operational"
    elif any(status == "degraded" for status in components.values()):
        overall_status = "degraded"
    else:
        overall_status = "partial"
    
    return {
        "overall_status": overall_status,
        "components": components,
        "uptime_percentage": round(random.uniform(99.1, 99.9), 2),
        "last_incident": current_time - timedelta(hours=random.randint(2, 48)),
        "last_updated": datetime.now()
    }

@router.get("/statistics/summary")
async def get_statistics_summary():
    """Get summary statistics for the dashboard"""
    
    current_time = datetime.now()
    
    return {
        "today": {
            "alerts_processed": random.randint(45, 85),
            "misinformation_flagged": random.randint(8, 18),
            "emergency_responses": random.randint(12, 25),
            "accuracy_rate": round(random.uniform(0.91, 0.97), 2)
        },
        "this_week": {
            "alerts_processed": random.randint(280, 450),
            "misinformation_flagged": random.randint(45, 85),
            "emergency_responses": random.randint(75, 140),
            "accuracy_rate": round(random.uniform(0.89, 0.95), 2)
        },
        "this_month": {
            "alerts_processed": random.randint(1200, 2000),
            "misinformation_flagged": random.randint(180, 320),
            "emergency_responses": random.randint(320, 580),
            "accuracy_rate": round(random.uniform(0.87, 0.93), 2)
        },
        "trends": {
            "alerts_trend": random.choice(["up", "down", "stable"]),
            "accuracy_trend": random.choice(["up", "stable"]),
            "response_time_trend": random.choice(["down", "stable", "up"])
        },
        "last_updated": current_time
    }