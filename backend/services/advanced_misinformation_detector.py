import torch
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
from typing import Dict, List, Tuple
import logging

class AdvancedMisinformationDetector:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Initialize the classifier
        try:
            # Using a pre-trained model for text classification
            model_name = "distilbert-base-uncased"
            self.classifier = pipeline(
                "text-classification",
                model=model_name,
                device=0 if self.device == "cuda" else -1
            )
            
            # Load tokenizer and model for custom classification
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
            self.model.to(self.device)
            
            self.logger.info(f"Advanced Misinformation Detector initialized on {self.device}")
        except Exception as e:
            self.logger.error(f"Error initializing misinformation detector: {e}")
            self.classifier = None
    
    def analyze_text(self, text: str) -> Dict:
        """
        Analyze text for misinformation using multiple approaches
        """
        if not self.classifier:
            return self._fallback_analysis(text)
        
        try:
            # Basic classification
            result = self.classifier(text[:512])  # Limit text length
            
            # Enhanced analysis
            analysis = {
                "text": text[:200] + "..." if len(text) > 200 else text,
                "classification": self._classify_misinformation(text),
                "confidence_score": self._calculate_confidence(text),
                "risk_factors": self._identify_risk_factors(text),
                "correction_suggestion": self._generate_correction(text),
                "timestamp": "2025-08-04T10:00:00Z"
            }
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing text: {e}")
            return self._fallback_analysis(text)
    
    def _classify_misinformation(self, text: str) -> str:
        """Classify text as Fake/Real/Uncertain"""
        # Simple keyword-based classification for demo
        fake_keywords = ['fake', 'hoax', 'conspiracy', 'false', 'debunked', 'misleading']
        real_keywords = ['confirmed', 'verified', 'official', 'factual', 'evidence']
        
        text_lower = text.lower()
        
        fake_count = sum(1 for keyword in fake_keywords if keyword in text_lower)
        real_count = sum(1 for keyword in real_keywords if keyword in text_lower)
        
        if fake_count > real_count:
            return "FAKE"
        elif real_count > fake_count:
            return "REAL"
        else:
            return "UNCERTAIN"
    
    def _calculate_confidence(self, text: str) -> float:
        """Calculate confidence score (0-1)"""
        # Simple heuristic-based confidence
        factors = {
            'length': min(len(text) / 1000, 1.0),  # Longer texts get higher confidence
            'punctuation': text.count('.') / max(text.count(' '), 1),  # Well-structured
            'numbers': len([c for c in text if c.isdigit()]) / len(text),  # Factual content
        }
        
        confidence = sum(factors.values()) / len(factors)
        return min(max(confidence, 0.1), 0.95)  # Between 0.1 and 0.95
    
    def _identify_risk_factors(self, text: str) -> List[str]:
        """Identify potential risk factors in the text"""
        risk_factors = []
        
        # Check for sensational language
        sensational_words = ['breaking', 'urgent', 'shocking', 'exclusive', 'emergency']
        if any(word in text.lower() for word in sensational_words):
            risk_factors.append("Sensational Language")
        
        # Check for unverified claims
        unverified_indicators = ['sources say', 'rumors', 'allegedly', 'unconfirmed']
        if any(phrase in text.lower() for phrase in unverified_indicators):
            risk_factors.append("Unverified Claims")
        
        # Check for emotional manipulation
        emotional_words = ['panic', 'fear', 'danger', 'threat', 'crisis']
        if any(word in text.lower() for word in emotional_words):
            risk_factors.append("Emotional Manipulation")
        
        return risk_factors
    
    def _generate_correction(self, text: str) -> str:
        """Generate correction suggestion"""
        classification = self._classify_misinformation(text)
        
        if classification == "FAKE":
            return "This information appears to be false. Please verify with official sources before sharing."
        elif classification == "UNCERTAIN":
            return "This information cannot be verified. Please check multiple reliable sources."
        else:
            return "This information appears to be factual, but always verify with official sources."
    
    def _fallback_analysis(self, text: str) -> Dict:
        """Fallback analysis when AI model is not available"""
        return {
            "text": text[:200] + "..." if len(text) > 200 else text,
            "classification": "UNCERTAIN",
            "confidence_score": 0.5,
            "risk_factors": ["AI Model Unavailable"],
            "correction_suggestion": "Please verify this information with official sources.",
            "timestamp": "2025-08-04T10:00:00Z"
        }
    
    def batch_analyze(self, texts: List[str]) -> List[Dict]:
        """Analyze multiple texts at once"""
        return [self.analyze_text(text) for text in texts] 