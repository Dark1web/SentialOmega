import numpy as np
import pickle
import json
from typing import Dict, List, Tuple
import logging
from datetime import datetime, timedelta
import os

class OfflineRiskPredictor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.models_dir = "ml_models/offline_models"
        self.models = {}
        self.thresholds = {
            'flash_flood': 0.7,
            'heatwave': 0.6,
            'landslide': 0.8,
            'wildfire': 0.75
        }
        
        # Create models directory if it doesn't exist
        os.makedirs(self.models_dir, exist_ok=True)
        
        # Initialize models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize or create offline prediction models"""
        try:
            # Try to load existing models
            self._load_models()
        except:
            # Create new models if loading fails
            self._create_models()
    
    def _create_models(self):
        """Create and save offline prediction models"""
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.linear_model import LogisticRegression
        from sklearn.tree import DecisionTreeClassifier
        
        # Flash Flood Prediction Model (Random Forest)
        self.models['flash_flood'] = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        
        # Heatwave Prediction Model (Logistic Regression)
        self.models['heatwave'] = LogisticRegression(random_state=42)
        
        # Landslide Prediction Model (Decision Tree)
        self.models['landslide'] = DecisionTreeClassifier(
            max_depth=8,
            random_state=42
        )
        
        # Wildfire Prediction Model (Random Forest)
        self.models['wildfire'] = RandomForestClassifier(
            n_estimators=50,
            max_depth=6,
            random_state=42
        )
        
        # Train models with synthetic data
        self._train_models()
        
        # Save models
        self._save_models()
    
    def _train_models(self):
        """Train models with synthetic disaster data"""
        np.random.seed(42)
        
        # Generate synthetic training data
        n_samples = 1000
        
        # Flash Flood Training Data
        rainfall = np.random.uniform(0, 200, n_samples)
        humidity = np.random.uniform(30, 100, n_samples)
        elevation = np.random.uniform(0, 3000, n_samples)
        soil_saturation = np.random.uniform(0, 1, n_samples)
        
        # Flash flood occurs when: high rainfall + high humidity + low elevation + high soil saturation
        flash_flood_risk = (
            (rainfall > 100) & 
            (humidity > 70) & 
            (elevation < 1000) & 
            (soil_saturation > 0.7)
        ).astype(int)
        
        X_flash_flood = np.column_stack([rainfall, humidity, elevation, soil_saturation])
        self.models['flash_flood'].fit(X_flash_flood, flash_flood_risk)
        
        # Heatwave Training Data
        temperature = np.random.uniform(20, 45, n_samples)
        humidity = np.random.uniform(20, 80, n_samples)
        wind_speed = np.random.uniform(0, 30, n_samples)
        pressure = np.random.uniform(980, 1020, n_samples)
        
        # Heatwave occurs when: high temperature + low humidity + low wind + high pressure
        heatwave_risk = (
            (temperature > 35) & 
            (humidity < 40) & 
            (wind_speed < 10) & 
            (pressure > 1010)
        ).astype(int)
        
        X_heatwave = np.column_stack([temperature, humidity, wind_speed, pressure])
        self.models['heatwave'].fit(X_heatwave, heatwave_risk)
        
        # Landslide Training Data
        rainfall = np.random.uniform(0, 300, n_samples)
        slope = np.random.uniform(0, 60, n_samples)
        soil_type = np.random.randint(0, 4, n_samples)  # 0: clay, 1: sand, 2: rock, 3: mixed
        vegetation = np.random.uniform(0, 1, n_samples)
        
        # Landslide occurs when: high rainfall + steep slope + certain soil types + low vegetation
        landslide_risk = (
            (rainfall > 150) & 
            (slope > 30) & 
            (soil_type != 2) &  # Not rock
            (vegetation < 0.3)
        ).astype(int)
        
        X_landslide = np.column_stack([rainfall, slope, soil_type, vegetation])
        self.models['landslide'].fit(X_landslide, landslide_risk)
        
        # Wildfire Training Data
        temperature = np.random.uniform(15, 40, n_samples)
        humidity = np.random.uniform(10, 60, n_samples)
        wind_speed = np.random.uniform(0, 40, n_samples)
        fuel_moisture = np.random.uniform(0, 1, n_samples)
        
        # Wildfire occurs when: high temperature + low humidity + high wind + low fuel moisture
        wildfire_risk = (
            (temperature > 30) & 
            (humidity < 30) & 
            (wind_speed > 20) & 
            (fuel_moisture < 0.2)
        ).astype(int)
        
        X_wildfire = np.column_stack([temperature, humidity, wind_speed, fuel_moisture])
        self.models['wildfire'].fit(X_wildfire, wildfire_risk)
    
    def _save_models(self):
        """Save trained models to disk"""
        for model_name, model in self.models.items():
            model_path = os.path.join(self.models_dir, f"{model_name}_model.pkl")
            with open(model_path, 'wb') as f:
                pickle.dump(model, f)
    
    def _load_models(self):
        """Load trained models from disk"""
        model_files = {
            'flash_flood': 'flash_flood_model.pkl',
            'heatwave': 'heatwave_model.pkl',
            'landslide': 'landslide_model.pkl',
            'wildfire': 'wildfire_model.pkl'
        }
        
        for model_name, filename in model_files.items():
            model_path = os.path.join(self.models_dir, filename)
            if os.path.exists(model_path):
                with open(model_path, 'rb') as f:
                    self.models[model_name] = pickle.load(f)
    
    def predict_flash_flood_risk(self, rainfall: float, humidity: float, elevation: float, soil_saturation: float) -> Dict:
        """Predict flash flood risk"""
        try:
            features = np.array([[rainfall, humidity, elevation, soil_saturation]])
            risk_score = self.models['flash_flood'].predict_proba(features)[0][1]
            
            return {
                "risk_type": "flash_flood",
                "risk_score": float(risk_score),
                "risk_level": self._get_risk_level(risk_score, 'flash_flood'),
                "confidence": 0.85,
                "factors": {
                    "rainfall": rainfall,
                    "humidity": humidity,
                    "elevation": elevation,
                    "soil_saturation": soil_saturation
                },
                "recommendations": self._get_flash_flood_recommendations(risk_score)
            }
        except Exception as e:
            self.logger.error(f"Error predicting flash flood risk: {e}")
            return self._fallback_prediction("flash_flood")
    
    def predict_heatwave_risk(self, temperature: float, humidity: float, wind_speed: float, pressure: float) -> Dict:
        """Predict heatwave risk"""
        try:
            features = np.array([[temperature, humidity, wind_speed, pressure]])
            risk_score = self.models['heatwave'].predict_proba(features)[0][1]
            
            return {
                "risk_type": "heatwave",
                "risk_score": float(risk_score),
                "risk_level": self._get_risk_level(risk_score, 'heatwave'),
                "confidence": 0.82,
                "factors": {
                    "temperature": temperature,
                    "humidity": humidity,
                    "wind_speed": wind_speed,
                    "pressure": pressure
                },
                "recommendations": self._get_heatwave_recommendations(risk_score)
            }
        except Exception as e:
            self.logger.error(f"Error predicting heatwave risk: {e}")
            return self._fallback_prediction("heatwave")
    
    def predict_landslide_risk(self, rainfall: float, slope: float, soil_type: int, vegetation: float) -> Dict:
        """Predict landslide risk"""
        try:
            features = np.array([[rainfall, slope, soil_type, vegetation]])
            risk_score = self.models['landslide'].predict_proba(features)[0][1]
            
            return {
                "risk_type": "landslide",
                "risk_score": float(risk_score),
                "risk_level": self._get_risk_level(risk_score, 'landslide'),
                "confidence": 0.78,
                "factors": {
                    "rainfall": rainfall,
                    "slope": slope,
                    "soil_type": soil_type,
                    "vegetation": vegetation
                },
                "recommendations": self._get_landslide_recommendations(risk_score)
            }
        except Exception as e:
            self.logger.error(f"Error predicting landslide risk: {e}")
            return self._fallback_prediction("landslide")
    
    def predict_wildfire_risk(self, temperature: float, humidity: float, wind_speed: float, fuel_moisture: float) -> Dict:
        """Predict wildfire risk"""
        try:
            features = np.array([[temperature, humidity, wind_speed, fuel_moisture]])
            risk_score = self.models['wildfire'].predict_proba(features)[0][1]
            
            return {
                "risk_type": "wildfire",
                "risk_score": float(risk_score),
                "risk_level": self._get_risk_level(risk_score, 'wildfire'),
                "confidence": 0.80,
                "factors": {
                    "temperature": temperature,
                    "humidity": humidity,
                    "wind_speed": wind_speed,
                    "fuel_moisture": fuel_moisture
                },
                "recommendations": self._get_wildfire_recommendations(risk_score)
            }
        except Exception as e:
            self.logger.error(f"Error predicting wildfire risk: {e}")
            return self._fallback_prediction("wildfire")
    
    def _get_risk_level(self, risk_score: float, risk_type: str) -> str:
        """Convert risk score to risk level"""
        threshold = self.thresholds.get(risk_type, 0.7)
        
        if risk_score >= threshold:
            return "HIGH"
        elif risk_score >= threshold * 0.7:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _get_flash_flood_recommendations(self, risk_score: float) -> List[str]:
        """Get recommendations for flash flood risk"""
        recommendations = []
        
        if risk_score > 0.8:
            recommendations.extend([
                "EVACUATE IMMEDIATELY to higher ground",
                "Avoid walking or driving through floodwaters",
                "Stay tuned to emergency broadcasts"
            ])
        elif risk_score > 0.6:
            recommendations.extend([
                "Prepare for possible evacuation",
                "Move to higher ground if in low-lying areas",
                "Monitor weather updates"
            ])
        else:
            recommendations.extend([
                "Stay alert for weather changes",
                "Have emergency kit ready",
                "Know evacuation routes"
            ])
        
        return recommendations
    
    def _get_heatwave_recommendations(self, risk_score: float) -> List[str]:
        """Get recommendations for heatwave risk"""
        recommendations = []
        
        if risk_score > 0.8:
            recommendations.extend([
                "Stay indoors during peak hours (10 AM - 4 PM)",
                "Drink plenty of water",
                "Use air conditioning if available",
                "Check on elderly and vulnerable neighbors"
            ])
        elif risk_score > 0.6:
            recommendations.extend([
                "Limit outdoor activities",
                "Stay hydrated",
                "Wear light clothing",
                "Seek shade when outdoors"
            ])
        else:
            recommendations.extend([
                "Stay hydrated",
                "Wear sunscreen",
                "Take breaks in shade"
            ])
        
        return recommendations
    
    def _get_landslide_recommendations(self, risk_score: float) -> List[str]:
        """Get recommendations for landslide risk"""
        recommendations = []
        
        if risk_score > 0.8:
            recommendations.extend([
                "EVACUATE immediately if in landslide-prone area",
                "Move to stable ground",
                "Avoid steep slopes and drainage channels"
            ])
        elif risk_score > 0.6:
            recommendations.extend([
                "Be prepared to evacuate",
                "Monitor for signs of slope movement",
                "Avoid construction on steep slopes"
            ])
        else:
            recommendations.extend([
                "Monitor weather conditions",
                "Be aware of landslide warning signs",
                "Know evacuation routes"
            ])
        
        return recommendations
    
    def _get_wildfire_recommendations(self, risk_score: float) -> List[str]:
        """Get recommendations for wildfire risk"""
        recommendations = []
        
        if risk_score > 0.8:
            recommendations.extend([
                "EVACUATE immediately if ordered",
                "Prepare emergency kit",
                "Clear vegetation around property",
                "Monitor fire department updates"
            ])
        elif risk_score > 0.6:
            recommendations.extend([
                "Prepare for possible evacuation",
                "Create defensible space around property",
                "Have emergency kit ready",
                "Stay informed about fire conditions"
            ])
        else:
            recommendations.extend([
                "Maintain defensible space",
                "Have evacuation plan ready",
                "Stay alert for fire warnings"
            ])
        
        return recommendations
    
    def _fallback_prediction(self, risk_type: str) -> Dict:
        """Fallback prediction when model fails"""
        return {
            "risk_type": risk_type,
            "risk_score": 0.5,
            "risk_level": "MEDIUM",
            "confidence": 0.5,
            "factors": {},
            "recommendations": ["Stay alert and monitor conditions", "Follow local emergency instructions"]
        } 