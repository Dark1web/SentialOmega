import requests
import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import os

class SatelliteImageryService:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # API endpoints
        self.opensensemap_api = "https://api.opensensemap.org"
        self.sentinel_hub_wms = "https://services.sentinel-hub.com/ogc/wms"
        
        # Configuration
        self.sentinel_instance_id = os.getenv('SENTINEL_INSTANCE_ID', 'demo_instance')
        self.max_sensors = 50
        self.cache_duration = 300  # 5 minutes
        
        # Cache for sensor data
        self._sensor_cache = {}
        self._cache_timestamp = None
    
    def get_opensensemap_sensors(self, country: str = None, bbox: List[float] = None) -> Dict:
        """Fetch live environmental sensor data from OpenSenseMap"""
        try:
            # Check cache first
            if self._is_cache_valid():
                return self._sensor_cache
            
            # Build API parameters
            params = {}
            if country:
                params["country"] = country
            if bbox:
                params["bbox"] = ",".join(map(str, bbox))
            
            # Fetch sensor data
            response = requests.get(f"{self.opensensemap_api}/boxes", params=params, timeout=10)
            response.raise_for_status()
            
            sensors_data = response.json()
            
            # Process and filter sensors
            processed_sensors = []
            for sensor in sensors_data[:self.max_sensors]:
                try:
                    processed_sensor = self._process_sensor_data(sensor)
                    if processed_sensor:
                        processed_sensors.append(processed_sensor)
                except Exception as e:
                    self.logger.warning(f"Error processing sensor {sensor.get('_id', 'unknown')}: {e}")
                    continue
            
            # Cache the results
            self._sensor_cache = {
                "sensors": processed_sensors,
                "total_count": len(sensors_data),
                "processed_count": len(processed_sensors),
                "timestamp": datetime.now().isoformat(),
                "source": "OpenSenseMap"
            }
            self._cache_timestamp = datetime.now()
            
            return self._sensor_cache
            
        except Exception as e:
            self.logger.error(f"Error fetching OpenSenseMap sensors: {e}")
            return self._get_fallback_sensor_data()
    
    def _process_sensor_data(self, sensor: Dict) -> Optional[Dict]:
        """Process raw sensor data into standardized format"""
        try:
            # Extract basic info
            sensor_id = sensor.get('_id', 'unknown')
            name = sensor.get('name', 'Unknown Sensor')
            location = sensor.get('loc', [0, 0])
            
            # Extract sensor measurements
            sensors = sensor.get('sensors', [])
            measurements = {}
            
            for sensor_item in sensors:
                sensor_type = sensor_item.get('title', 'unknown')
                last_measurement = sensor_item.get('lastMeasurement', {})
                
                if last_measurement:
                    measurements[sensor_type] = {
                        "value": last_measurement.get('value'),
                        "unit": sensor_item.get('unit', ''),
                        "timestamp": last_measurement.get('createdAt'),
                        "sensor_id": sensor_item.get('_id')
                    }
            
            # Only return sensors with valid measurements
            if measurements:
                return {
                    "id": sensor_id,
                    "name": name,
                    "location": {
                        "lat": location[1] if len(location) > 1 else 0,
                        "lng": location[0] if len(location) > 0 else 0
                    },
                    "measurements": measurements,
                    "last_updated": datetime.now().isoformat(),
                    "status": "active"
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error processing sensor data: {e}")
            return None
    
    def get_sentinel_hub_tiles(self, 
                              layer_type: str = "TRUE_COLOR",
                              bbox: List[float] = None,
                              time_range: str = None) -> Dict:
        """Generate Sentinel Hub WMS tile URLs"""
        try:
            # Default time range (last 7 days)
            if not time_range:
                end_date = datetime.now()
                start_date = end_date - timedelta(days=7)
                time_range = f"{start_date.strftime('%Y-%m-%d')}/{end_date.strftime('%Y-%m-%d')}"
            
            # Default bounding box (world)
            if not bbox:
                bbox = [-180, -90, 180, 90]
            
            # Build WMS URL
            wms_params = {
                "LAYERS": layer_type,
                "MAXCC": 20,  # Maximum cloud coverage
                "TIME": time_range,
                "FORMAT": "image/png",
                "TRANSPARENT": "true",
                "VERSION": "1.3.0"
            }
            
            wms_url = f"{self.sentinel_hub_wms}/{self.sentinel_instance_id}"
            
            # Add parameters to URL
            param_string = "&".join([f"{k}={v}" for k, v in wms_params.items()])
            full_url = f"{wms_url}?{param_string}"
            
            return {
                "wms_url": full_url,
                "tile_url": f"{wms_url}/tiles/1.0.0/{layer_type}/{{z}}/{{x}}/{{y}}.png?{param_string}",
                "layer_type": layer_type,
                "time_range": time_range,
                "bbox": bbox,
                "attribution": "Sentinel-2 © Copernicus",
                "max_zoom": 18
            }
            
        except Exception as e:
            self.logger.error(f"Error generating Sentinel Hub tiles: {e}")
            return self._get_fallback_tile_data()
    
    def get_disaster_analysis(self, 
                             disaster_type: str,
                             location: Dict,
                             radius_km: float = 50) -> Dict:
        """Analyze satellite and sensor data for disaster detection"""
        try:
            # Calculate bounding box from location and radius
            bbox = self._calculate_bbox(location, radius_km)
            
            # Get sensor data for the area
            sensors = self.get_opensensemap_sensors(bbox=bbox)
            
            # Get satellite imagery
            satellite_data = self.get_sentinel_hub_tiles(
                layer_type=self._get_layer_for_disaster(disaster_type),
                bbox=bbox
            )
            
            # Analyze sensor data for disaster indicators
            analysis = self._analyze_sensor_data(sensors, disaster_type)
            
            # Combine analysis
            return {
                "disaster_type": disaster_type,
                "location": location,
                "radius_km": radius_km,
                "bbox": bbox,
                "sensor_analysis": analysis,
                "satellite_data": satellite_data,
                "risk_assessment": self._assess_risk(analysis, disaster_type),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error in disaster analysis: {e}")
            return self._get_fallback_analysis(disaster_type, location)
    
    def _calculate_bbox(self, location: Dict, radius_km: float) -> List[float]:
        """Calculate bounding box from center point and radius"""
        try:
            lat, lng = location.get('lat', 0), location.get('lng', 0)
            
            # Approximate conversion (1 degree ≈ 111 km)
            lat_delta = radius_km / 111.0
            lng_delta = radius_km / (111.0 * abs(lat) / 90.0)
            
            return [
                lng - lng_delta,  # min_lng
                lat - lat_delta,  # min_lat
                lng + lng_delta,  # max_lng
                lat + lat_delta   # max_lat
            ]
        except Exception as e:
            self.logger.error(f"Error calculating bbox: {e}")
            return [-180, -90, 180, 90]
    
    def _get_layer_for_disaster(self, disaster_type: str) -> str:
        """Get appropriate Sentinel layer for disaster type"""
        layer_mapping = {
            "flood": "NDWI",  # Normalized Difference Water Index
            "wildfire": "NDVI",  # Normalized Difference Vegetation Index
            "drought": "NDVI",
            "landslide": "NDVI",
            "earthquake": "TRUE_COLOR",
            "tsunami": "NDWI",
            "heatwave": "TRUE_COLOR"
        }
        return layer_mapping.get(disaster_type.lower(), "TRUE_COLOR")
    
    def _analyze_sensor_data(self, sensors_data: Dict, disaster_type: str) -> Dict:
        """Analyze sensor data for disaster indicators"""
        try:
            sensors = sensors_data.get('sensors', [])
            
            # Initialize analysis
            analysis = {
                "total_sensors": len(sensors),
                "active_sensors": 0,
                "anomalies_detected": 0,
                "measurements": {},
                "risk_indicators": []
            }
            
            # Analyze each sensor
            for sensor in sensors:
                measurements = sensor.get('measurements', {})
                
                if measurements:
                    analysis["active_sensors"] += 1
                    
                    # Check for anomalies based on disaster type
                    anomalies = self._check_anomalies(measurements, disaster_type)
                    if anomalies:
                        analysis["anomalies_detected"] += 1
                        analysis["risk_indicators"].extend(anomalies)
                    
                    # Aggregate measurements
                    for sensor_type, data in measurements.items():
                        if sensor_type not in analysis["measurements"]:
                            analysis["measurements"][sensor_type] = []
                        analysis["measurements"][sensor_type].append(data)
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing sensor data: {e}")
            return {"error": str(e)}
    
    def _check_anomalies(self, measurements: Dict, disaster_type: str) -> List[str]:
        """Check for anomalies in sensor measurements"""
        anomalies = []
        
        try:
            if disaster_type.lower() == "flood":
                # Check for high humidity and rainfall
                if "humidity" in measurements:
                    humidity = measurements["humidity"]["value"]
                    if humidity and humidity > 90:
                        anomalies.append(f"High humidity detected: {humidity}%")
                
                if "rainfall" in measurements:
                    rainfall = measurements["rainfall"]["value"]
                    if rainfall and rainfall > 50:
                        anomalies.append(f"High rainfall detected: {rainfall}mm")
            
            elif disaster_type.lower() == "wildfire":
                # Check for high temperature and low humidity
                if "temperature" in measurements:
                    temp = measurements["temperature"]["value"]
                    if temp and temp > 40:
                        anomalies.append(f"High temperature detected: {temp}°C")
                
                if "humidity" in measurements:
                    humidity = measurements["humidity"]["value"]
                    if humidity and humidity < 20:
                        anomalies.append(f"Low humidity detected: {humidity}%")
            
            elif disaster_type.lower() == "heatwave":
                # Check for sustained high temperature
                if "temperature" in measurements:
                    temp = measurements["temperature"]["value"]
                    if temp and temp > 35:
                        anomalies.append(f"High temperature detected: {temp}°C")
            
            elif disaster_type.lower() == "earthquake":
                # Check for seismic activity (if available)
                if "seismic" in measurements:
                    seismic = measurements["seismic"]["value"]
                    if seismic and seismic > 5.0:
                        anomalies.append(f"Seismic activity detected: {seismic}")
        
        except Exception as e:
            self.logger.error(f"Error checking anomalies: {e}")
        
        return anomalies
    
    def _assess_risk(self, analysis: Dict, disaster_type: str) -> Dict:
        """Assess overall risk based on analysis"""
        try:
            anomalies = len(analysis.get("risk_indicators", []))
            active_sensors = analysis.get("active_sensors", 0)
            
            # Calculate risk score
            if active_sensors == 0:
                risk_score = 0.5  # Unknown risk
            else:
                risk_score = min(anomalies / max(active_sensors, 1), 1.0)
            
            # Determine risk level
            if risk_score > 0.7:
                risk_level = "HIGH"
            elif risk_score > 0.3:
                risk_level = "MEDIUM"
            else:
                risk_level = "LOW"
            
            return {
                "risk_score": risk_score,
                "risk_level": risk_level,
                "confidence": min(active_sensors / 10.0, 1.0),
                "anomalies_count": anomalies,
                "sensors_analyzed": active_sensors
            }
            
        except Exception as e:
            self.logger.error(f"Error assessing risk: {e}")
            return {
                "risk_score": 0.5,
                "risk_level": "UNKNOWN",
                "confidence": 0.0,
                "anomalies_count": 0,
                "sensors_analyzed": 0
            }
    
    def _is_cache_valid(self) -> bool:
        """Check if cached data is still valid"""
        if not self._cache_timestamp:
            return False
        
        age = (datetime.now() - self._cache_timestamp).total_seconds()
        return age < self.cache_duration
    
    def _get_fallback_sensor_data(self) -> Dict:
        """Return fallback sensor data when API fails"""
        return {
            "sensors": [
                {
                    "id": "demo_sensor_1",
                    "name": "Demo Weather Station",
                    "location": {"lat": 40.7128, "lng": -74.0060},
                    "measurements": {
                        "temperature": {"value": 25.5, "unit": "°C", "timestamp": datetime.now().isoformat()},
                        "humidity": {"value": 65.2, "unit": "%", "timestamp": datetime.now().isoformat()}
                    },
                    "last_updated": datetime.now().isoformat(),
                    "status": "active"
                }
            ],
            "total_count": 1,
            "processed_count": 1,
            "timestamp": datetime.now().isoformat(),
            "source": "Demo Data"
        }
    
    def _get_fallback_tile_data(self) -> Dict:
        """Return fallback tile data when API fails"""
        return {
            "wms_url": "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
            "tile_url": "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
            "layer_type": "OSM",
            "time_range": "fallback",
            "bbox": [-180, -90, 180, 90],
            "attribution": "OpenStreetMap",
            "max_zoom": 18
        }
    
    def _get_fallback_analysis(self, disaster_type: str, location: Dict) -> Dict:
        """Return fallback analysis when processing fails"""
        return {
            "disaster_type": disaster_type,
            "location": location,
            "radius_km": 50,
            "bbox": [-180, -90, 180, 90],
            "sensor_analysis": {"error": "Analysis unavailable"},
            "satellite_data": self._get_fallback_tile_data(),
            "risk_assessment": {
                "risk_score": 0.5,
                "risk_level": "UNKNOWN",
                "confidence": 0.0
            },
            "timestamp": datetime.now().isoformat()
        } 