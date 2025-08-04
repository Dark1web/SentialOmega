import re
import random
from typing import Dict, List, Tuple
import logging
from textblob import TextBlob

class AdvancedMisinformationDetector:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize rule-based patterns for demo
        self.misinformation_patterns = {
            "sensational": [
                r"BREAKING\s*[:\-]?\s*URGENT",
                r"SHOCKING\s*(TRUTH|NEWS|REVELATION)",
                r"GOVERNMENT\s*DOESN'T\s*WANT\s*YOU\s*TO\s*KNOW",
                r"100%\s*CONFIRMED",
                r"EXCLUSIVE\s*LEAK",
                r"MUST\s*SHARE\s*IMMEDIATELY"
            ],
            "conspiracy": [
                r"COVER[\s\-]*UP",
                r"HIDDEN\s*AGENDA",
                r"FAKE\s*MEDIA",
                r"THEY\s*DON'T\s*WANT\s*US\s*TO\s*KNOW",
                r"WAKE\s*UP\s*PEOPLE",
                r"TRUTH\s*REVEALED"
            ],
            "false_urgency": [
                r"SHARE\s*BEFORE\s*IT'S\s*DELETED",
                r"FORWARD\s*TO\s*SAVE\s*LIVES",
                r"SHARE\s*IN\s*24\s*HOURS",
                r"URGENT\s*FORWARD",
                r"DON'T\s*IGNORE\s*THIS",
                r"SHARE\s*THIS\s*IMMEDIATELY",
                r"SAVE\s*LIVES\s*BEFORE.*DELET",
                r"GOVERNMENT\s*DELETES?\s*THIS"
            ],
            "medical_misinformation": [
                r"MIRACLE\s*CURE",
                r"DOCTORS\s*HATE\s*THIS",
                r"NATURAL\s*REMEDY\s*CURES\s*EVERYTHING",
                r"BIG\s*PHARMA\s*CONSPIRACY",
                r"VACCINE\s*DANGER",
                r"CURE\s*(FOR\s*)?(CORONAVIRUS|COVID|CANCER|DIABETES)",
                r"DRINKING\s*HOT\s*WATER\s*CAN\s*CURE",
                r"SCIENTISTS\s*HAVE\s*DISCOVERED.*CURE",
                r"GOVERNMENT\s*DELETES?\s*THIS\s*INFORMATION"
            ]
        }
        
        self.credibility_indicators = {
            "positive": [
                "according to experts",
                "research shows",
                "study published",
                "official statement",
                "verified by",
                "confirmed by authorities"
            ],
            "negative": [
                "unnamed sources",
                "leaked information",
                "insider reveals",
                "secret document",
                "whistleblower claims"
            ]
        }
        
        self.logger.info("Advanced Misinformation Detector initialized with rule-based patterns")

    async def analyze_misinformation(self, text: str, context: Dict = None) -> Dict:
        """
        Analyze text for misinformation patterns using rule-based approach
        """
        try:
            # Basic text analysis
            blob = TextBlob(text)
            sentiment = blob.sentiment
            
            # Calculate misinformation score based on patterns
            misinformation_score = self._calculate_misinformation_score(text)
            
            # Analyze credibility
            credibility_score = self._analyze_credibility(text)
            
            # Detect emotional manipulation
            emotion_score = self._detect_emotional_manipulation(text, sentiment)
            
            # Generate risk factors
            risk_factors = self._identify_risk_factors(text)
            
            # Overall confidence (inverse of misinformation likelihood)
            confidence = max(0.1, 1.0 - misinformation_score)
            
            result = {
                "misinformation_probability": misinformation_score,
                "confidence": confidence,
                "credibility_score": credibility_score,
                "emotion_manipulation_score": emotion_score,
                "sentiment": {
                    "polarity": sentiment.polarity,
                    "subjectivity": sentiment.subjectivity
                },
                "risk_factors": risk_factors,
                "classification": self._classify_content(misinformation_score),
                "recommendations": self._generate_recommendations(misinformation_score, risk_factors),
                "analysis_metadata": {
                    "method": "rule_based_analysis",
                    "text_length": len(text),
                    "word_count": len(text.split()),
                    "timestamp": "2024-01-01T00:00:00Z"
                }
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in misinformation analysis: {e}")
            return {
                "misinformation_probability": 0.5,
                "confidence": 0.1,
                "error": str(e),
                "classification": "unknown"
            }

    def _calculate_misinformation_score(self, text: str) -> float:
        """Calculate misinformation score based on pattern matching"""
        text_upper = text.upper()
        score = 0.0
        max_score = 0.0
        
        for category, patterns in self.misinformation_patterns.items():
            category_score = 0.0
            for pattern in patterns:
                if re.search(pattern, text_upper):
                    category_score += 0.2
            
            # Weight different categories
            weights = {
                "sensational": 0.4,
                "conspiracy": 0.5,
                "false_urgency": 0.6,
                "medical_misinformation": 0.7
            }
            
            weighted_score = min(1.0, category_score) * weights.get(category, 0.1)
            score += weighted_score
            max_score += weights.get(category, 0.1)
        
        return min(1.0, score / max_score if max_score > 0 else 0.0)

    def _analyze_credibility(self, text: str) -> float:
        """Analyze text credibility based on indicators"""
        text_lower = text.lower()
        positive_score = 0
        negative_score = 0
        
        for indicator in self.credibility_indicators["positive"]:
            if indicator in text_lower:
                positive_score += 1
        
        for indicator in self.credibility_indicators["negative"]:
            if indicator in text_lower:
                negative_score += 1
        
        # Base credibility score
        if positive_score > negative_score:
            return min(1.0, 0.7 + (positive_score - negative_score) * 0.1)
        elif negative_score > positive_score:
            return max(0.0, 0.3 - (negative_score - positive_score) * 0.1)
        else:
            return 0.5

    def _detect_emotional_manipulation(self, text: str, sentiment) -> float:
        """Detect emotional manipulation patterns"""
        # High subjectivity and extreme polarity suggest emotional manipulation
        emotion_score = 0.0
        
        if sentiment.subjectivity > 0.7:
            emotion_score += 0.3
        
        if abs(sentiment.polarity) > 0.7:
            emotion_score += 0.3
        
        # Check for emotional triggers
        emotional_triggers = [
            "shocking", "terrifying", "amazing", "incredible", "unbelievable",
            "outrageous", "devastating", "horrifying", "miraculous"
        ]
        
        text_lower = text.lower()
        trigger_count = sum(1 for trigger in emotional_triggers if trigger in text_lower)
        emotion_score += min(0.4, trigger_count * 0.1)
        
        return min(1.0, emotion_score)

    def _identify_risk_factors(self, text: str) -> List[str]:
        """Identify specific risk factors in the text"""
        risk_factors = []
        text_upper = text.upper()
        
        # Pattern-based risk identification
        if re.search(r"SHARE\s*IMMEDIATELY|FORWARD\s*NOW", text_upper):
            risk_factors.append("Urgent sharing request")
        
        if re.search(r"GOVERNMENT|AUTHORITY|OFFICIAL", text_upper) and re.search(r"COVER[\s\-]*UP|HIDE|SECRET", text_upper):
            risk_factors.append("Anti-authority conspiracy")
        
        if re.search(r"CURE|TREATMENT|MEDICINE", text_upper) and re.search(r"MIRACLE|NATURAL|SECRET", text_upper):
            risk_factors.append("Medical misinformation")
        
        if re.search(r"BREAKING|URGENT|ALERT", text_upper):
            risk_factors.append("Sensational language")
        
        if re.search(r"UNNAMED\s*SOURCE|INSIDER|LEAK", text_upper):
            risk_factors.append("Unverified sources")
        
        return risk_factors

    def _classify_content(self, misinformation_score: float) -> str:
        """Classify content based on misinformation score"""
        if misinformation_score >= 0.8:
            return "highly_likely_misinformation"
        elif misinformation_score >= 0.6:
            return "likely_misinformation"
        elif misinformation_score >= 0.4:
            return "potentially_misleading"
        elif misinformation_score >= 0.2:
            return "requires_verification"
        else:
            return "likely_reliable"

    def _generate_recommendations(self, misinformation_score: float, risk_factors: List[str]) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        if misinformation_score >= 0.6:
            recommendations.append("Do not share this content without verification")
            recommendations.append("Check with official sources before believing")
        
        if "Urgent sharing request" in risk_factors:
            recommendations.append("Be suspicious of content that pressures immediate sharing")
        
        if "Medical misinformation" in risk_factors:
            recommendations.append("Consult healthcare professionals for medical advice")
        
        if "Unverified sources" in risk_factors:
            recommendations.append("Look for content from verified, credible sources")
        
        if not recommendations:
            recommendations.append("Content appears relatively reliable, but always verify important information")
        
        return recommendations

    async def batch_analyze(self, texts: List[str]) -> List[Dict]:
        """Analyze multiple texts in batch"""
        results = []
        for text in texts:
            result = await self.analyze_misinformation(text)
            results.append(result)
        return results 