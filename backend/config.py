import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
API_KEYS = {
    "NEWS_API": os.getenv("NEWS_API_KEY", "demo_news_api_key"),
    "GNEWS_API": os.getenv("GNEWS_API_KEY", "demo_gnews_api_key"),
    "HUGGINGFACE_API": os.getenv("HUGGINGFACE_API_KEY", "demo_hf_api_key"),
    "OPENWEATHER_API": os.getenv("OPENWEATHER_API_KEY", "demo_weather_api_key"),
    "GEMINI_API": os.getenv("GEMINI_API_KEY", "AIzaSyA6kNDO-hhfwmyOVrNaQ6sJ2WMinpul-D8"),
    "SENTINEL_HUB_CLIENT_ID": os.getenv("SENTINEL_HUB_CLIENT_ID", "demo_sentinel_client_id"),
    "SENTINEL_HUB_CLIENT_SECRET": os.getenv("SENTINEL_HUB_CLIENT_SECRET", "demo_sentinel_secret"),
    "OPENSENSEMAP_API": os.getenv("OPENSENSEMAP_API_KEY", "demo_opensensemap_key"),
    "TWILIO_ACCOUNT_SID": os.getenv("TWILIO_ACCOUNT_SID", "demo_twilio_sid"),
    "TWILIO_AUTH_TOKEN": os.getenv("TWILIO_AUTH_TOKEN", "demo_twilio_token"),
    "FAST2SMS_API": os.getenv("FAST2SMS_API_KEY", "demo_fast2sms_key")
}

# API Endpoints
ENDPOINTS = {
    "NEWS_API": "https://newsapi.org/v2/everything",
    "GNEWS_API": "https://gnews.io/api/v4/search",
    "GOOGLE_NEWS_RSS": "https://news.google.com/rss/search",
    "HUGGINGFACE_API": "https://api-inference.huggingface.co/models",
    "OPENWEATHER_API": "https://api.openweathermap.org/data/2.5",
    "SENTINEL_HUB_API": "https://services.sentinel-hub.com/api/v1",
    "OPENSENSEMAP_API": "https://api.opensensemap.org",
    "TWILIO_API": "https://api.twilio.com/2010-04-01",
    "FAST2SMS_API": "https://www.fast2sms.com/dev/bulkV2"
}

# Disaster-related keywords for news filtering
DISASTER_KEYWORDS = [
    "earthquake", "tsunami", "flood", "flooding", "hurricane", "typhoon", "cyclone",
    "wildfire", "forest fire", "landslide", "avalanche", "tornado", "drought",
    "heatwave", "blizzard", "storm", "volcanic eruption", "dam burst", "building collapse",
    "emergency", "disaster", "evacuation", "rescue", "relief", "crisis", "calamity",
    "natural disaster", "man-made disaster", "infrastructure failure", "power outage",
    "water shortage", "food shortage", "pandemic", "epidemic", "chemical spill",
    "gas leak", "explosion", "fire", "accident", "crash", "derailment"
]

# Geographic regions for disaster monitoring
MONITORED_REGIONS = {
    "india": {
        "coordinates": [20.5937, 78.9629],
        "radius": 2000,  # km
        "priority": "high"
    },
    "south_asia": {
        "coordinates": [23.0, 80.0],
        "radius": 3000,
        "priority": "medium"
    },
    "global": {
        "coordinates": [0.0, 0.0],
        "radius": 20000,
        "priority": "low"
    }
}

# ML Model Configuration
ML_MODELS = {
    "misinformation_detector": {
        "model_name": "distilbert-base-uncased-finetuned-sst-2-english",
        "confidence_threshold": 0.7
    },
    "emotion_classifier": {
        "model_name": "j-hartmann/emotion-english-distilroberta-base",
        "confidence_threshold": 0.6
    },
    "text_classifier": {
        "model_name": "facebook/bart-large-mnli",
        "confidence_threshold": 0.5
    }
}

# Database Configuration
DATABASE_CONFIG = {
    "url": os.getenv("DATABASE_URL", "sqlite:///./sentinelx.db"),
    "echo": os.getenv("DATABASE_ECHO", "false").lower() == "true"
}

# Application Settings
APP_SETTINGS = {
    "debug": os.getenv("DEBUG", "true").lower() == "true",
    "host": os.getenv("HOST", "0.0.0.0"),
    "port": int(os.getenv("PORT", "8000")),
    "reload": os.getenv("RELOAD", "true").lower() == "true",
    "cors_origins": os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
}

# Cache Configuration
CACHE_CONFIG = {
    "ttl": int(os.getenv("CACHE_TTL", "300")),  # 5 minutes
    "max_size": int(os.getenv("CACHE_MAX_SIZE", "1000"))
}

# Rate Limiting
RATE_LIMIT_CONFIG = {
    "requests_per_minute": int(os.getenv("RATE_LIMIT_RPM", "60")),
    "requests_per_hour": int(os.getenv("RATE_LIMIT_RPH", "1000"))
}

def get_api_key(service: str) -> Optional[str]:
    """Get API key for a specific service"""
    return API_KEYS.get(service)

def get_endpoint(service: str) -> Optional[str]:
    """Get endpoint URL for a specific service"""
    return ENDPOINTS.get(service)

def get_model_config(model_name: str) -> Optional[dict]:
    """Get configuration for a specific ML model"""
    return ML_MODELS.get(model_name)

def is_debug_mode() -> bool:
    """Check if application is in debug mode"""
    return APP_SETTINGS["debug"]

def get_database_url() -> str:
    """Get database connection URL"""
    return DATABASE_CONFIG["url"]

def get_cors_origins() -> list:
    """Get allowed CORS origins"""
    return APP_SETTINGS["cors_origins"]

# Logging Configuration
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        },
    },
    "handlers": {
        "default": {
            "formatter": "default",
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
        },
    },
    "root": {
        "level": "INFO",
        "handlers": ["default"],
    },
}

# Demo Mode Configuration
DEMO_MODE = {
    "enabled": os.getenv("DEMO_MODE", "true").lower() == "true",
    "use_mock_data": True,
    "simulate_delays": False,
    "max_delay_seconds": 2
}