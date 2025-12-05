"""
Damage Severity Agent for Insurance Claims
Analyzes damage severity from claim descriptions and incident details.
"""

from typing import Dict, List, Tuple, Any


class DamageSeverityAgent:
    """
    Analyzes damage severity from insurance claim descriptions.
    
    Uses keyword detection, incident type multipliers, and special conditions
    to calculate severity scores and determine urgency levels.
    """
    
    # Severity keyword mappings with point values
    SEVERITY_KEYWORDS = {
        'CRITICAL': {
            'keywords': [
                'total loss', 'destroyed', 'catastrophic', 'severe structural',
                'life-threatening', 'demolished', 'obliterated', 'complete destruction',
                'uninhabitable', 'totaled'
            ],
            'points': 3.0
        },
        'HIGH': {
            'keywords': [
                'major damage', 'extensive', 'severe', 'substantial', 'injury',
                'hospitalization', 'serious', 'significant', 'critical condition',
                'major structural', 'widespread'
            ],
            'points': 2.0
        },
        'MODERATE': {
            'keywords': [
                'moderate damage', 'considerable', 'damaged', 'broken', 'collision',
                'cracked', 'dented', 'impacted', 'affected', 'compromised'
            ],
            'points': 1.0
        },
        'LOW': {
            'keywords': [
                'minor damage', 'slight', 'cosmetic', 'scratch', 'superficial',
                'small', 'minimal', 'light', 'minor', 'trivial'
            ],
            'points': 0.5
        }
    }
    
    # Incident type multipliers
    INCIDENT_MULTIPLIERS = {
        'fire': 1.5,
        'natural disaster': 1.5,
        'auto accident': 1.2,
        'water damage': 1.3,
        'theft': 1.1,
        'other': 1.0
    }
    
    # Injury-related keywords
    INJURY_KEYWORDS = [
        'injury', 'injured', 'hurt', 'hospitalization', 'hospital',
        'ambulance', 'medical', 'emergency room', 'er visit', 'paramedic',
        'broken bone', 'fracture', 'bleeding', 'unconscious'
    ]
    
    # Structural damage keywords
    STRUCTURAL_KEYWORDS = [
        'structural', 'foundation', 'roof', 'wall', 'ceiling',
        'support beam', 'load bearing', 'frame', 'structure'
    ]
    
    # Multiple items indicators
    MULTIPLE_ITEMS_KEYWORDS = [
        'multiple', 'several', 'many', 'numerous', 'various',
        'all', 'entire', 'whole', 'throughout'
    ]
    
    def __init__(self):
        """Initialize the Damage Severity Agent."""
        self.name = "DamageSeverityAgent"
    
    async def analyze(self, claim_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze damage severity from claim data.
        
        Args:
            claim_data: Dictionary containing claim information including
                       description, incident_type, and supporting_documents
        
        Returns:
            Dictionary with severity analysis including:
                - severity_level: CRITICAL/HIGH/MODERATE/LOW
                - severity_score: Float between 0-10
                - urgency: URGENT/HIGH/STANDARD/LOW
                - has_injuries: Boolean indicating if injuries detected
                - estimated_timeline_days: Tuple with (min, max) days
                - reasoning: Human-readable explanation
                - keywords_detected: Dict of detected keywords by category
                - requires_inspection: Boolean
                - confidence: Float between 0-1
        """
        try:
            description = claim_data.get('description', '').lower()
            incident_type = claim_data.get('incident_type', 'other').lower()
            
            # Detect keywords and calculate base score
            keywords_detected = self._detect_keywords(description)
            base_score = self._calculate_base_score(keywords_detected)
            
            # Apply incident type multiplier
            multiplier = self._get_incident_multiplier(incident_type)
            score_with_multiplier = base_score * multiplier
            
            # Apply special conditions
            has_injuries = self._detect_injuries(description)
            has_structural = self._detect_structural_damage(description)
            has_multiple_items = self._detect_multiple_items(description)
            has_police_report = self._check_police_report(claim_data)
            
            # Add bonuses
            final_score = score_with_multiplier
            if has_injuries:
                final_score += 2.0
            if has_structural:
                final_score += 1.0
            if has_multiple_items:
                final_score += 0.5
            if has_police_report:
                final_score += 0.5
            
            # Cap score at 10
            final_score = min(10.0, final_score)
            
            # Determine severity level
            severity_level = self._map_severity_level(final_score)
            
            # Determine urgency
            urgency = self._determine_urgency(severity_level, has_injuries)
            
            # Estimate timeline
            estimated_timeline = self._estimate_timeline(severity_level)
            
            # Determine if inspection required
            requires_inspection = self._requires_inspection(
                severity_level, has_structural, final_score
            )
            
            # Calculate confidence
            confidence = self._calculate_confidence(
                description, keywords_detected, claim_data
            )
            
            # Generate reasoning
            reasoning = self._generate_reasoning(
                severity_level, keywords_detected, has_injuries,
                has_structural, has_multiple_items, incident_type,
                multiplier
            )
            
            return {
                'severity_level': severity_level,
                'severity_score': round(final_score, 2),
                'urgency': urgency,
                'has_injuries': has_injuries,
                'estimated_timeline_days': estimated_timeline,
                'reasoning': reasoning,
                'keywords_detected': keywords_detected,
                'requires_inspection': requires_inspection,
                'confidence': round(confidence, 2)
            }
            
        except Exception as e:
            return {
                'severity_level': 'UNKNOWN',
                'severity_score': 0.0,
                'urgency': 'STANDARD',
                'has_injuries': False,
                'estimated_timeline_days': (30, 60),
                'reasoning': f"Error analyzing severity: {str(e)}",
                'keywords_detected': {},
                'requires_inspection': True,
                'confidence': 0.0
            }
    
    def _detect_keywords(self, description: str) -> Dict[str, List[str]]:
        """
        Detect severity keywords in description.
        
        Args:
            description: Claim description text (lowercase)
        
        Returns:
            Dictionary mapping severity levels to detected keywords
        """
        detected = {
            'CRITICAL': [],
            'HIGH': [],
            'MODERATE': [],
            'LOW': []
        }
        
        for severity_level, config in self.SEVERITY_KEYWORDS.items():
            for keyword in config['keywords']:
                if keyword in description:
                    detected[severity_level].append(keyword)
        
        return detected
    
    def _calculate_base_score(self, keywords_detected: Dict[str, List[str]]) -> float:
        """
        Calculate base severity score from detected keywords.
        
        Args:
            keywords_detected: Dictionary of detected keywords by severity level
        
        Returns:
            Base severity score
        """
        score = 0.0
        
        for severity_level, keywords in keywords_detected.items():
            points = self.SEVERITY_KEYWORDS[severity_level]['points']
            score += len(keywords) * points
        
        return score
    
    def _get_incident_multiplier(self, incident_type: str) -> float:
        """
        Get multiplier for incident type.
        
        Args:
            incident_type: Type of incident (lowercase)
        
        Returns:
            Multiplier value
        """
        for key, multiplier in self.INCIDENT_MULTIPLIERS.items():
            if key in incident_type:
                return multiplier
        
        return self.INCIDENT_MULTIPLIERS['other']
    
    def _detect_injuries(self, description: str) -> bool:
        """
        Detect if injuries are mentioned in description.
        
        Args:
            description: Claim description text (lowercase)
        
        Returns:
            True if injuries detected, False otherwise
        """
        return any(keyword in description for keyword in self.INJURY_KEYWORDS)
    
    def _detect_structural_damage(self, description: str) -> bool:
        """
        Detect if structural damage is mentioned.
        
        Args:
            description: Claim description text (lowercase)
        
        Returns:
            True if structural damage detected, False otherwise
        """
        return any(keyword in description for keyword in self.STRUCTURAL_KEYWORDS)
    
    def _detect_multiple_items(self, description: str) -> bool:
        """
        Detect if multiple items are affected.
        
        Args:
            description: Claim description text (lowercase)
        
        Returns:
            True if multiple items detected, False otherwise
        """
        return any(keyword in description for keyword in self.MULTIPLE_ITEMS_KEYWORDS)
    
    def _check_police_report(self, claim_data: Dict[str, Any]) -> bool:
        """
        Check if police report was filed.
        
        Args:
            claim_data: Claim data dictionary
        
        Returns:
            True if police report filed, False otherwise
        """
        supporting_docs = claim_data.get('supporting_documents', {})
        if isinstance(supporting_docs, dict):
            return bool(supporting_docs.get('police_report'))
        return False
    
    def _map_severity_level(self, score: float) -> str:
        """
        Map severity score to severity level.
        
        Args:
            score: Severity score (0-10)
        
        Returns:
            Severity level string
        """
        if score >= 7.0:
            return 'CRITICAL'
        elif score >= 5.0:
            return 'HIGH'
        elif score >= 2.5:
            return 'MODERATE'
        else:
            return 'LOW'
    
    def _determine_urgency(self, severity_level: str, has_injuries: bool) -> str:
        """
        Determine urgency level based on severity and injuries.
        
        Args:
            severity_level: Severity level string
            has_injuries: Whether injuries are present
        
        Returns:
            Urgency level string
        """
        if severity_level == 'CRITICAL' or has_injuries:
            return 'URGENT'
        elif severity_level == 'HIGH':
            return 'HIGH'
        elif severity_level == 'MODERATE':
            return 'STANDARD'
        else:
            return 'LOW'
    
    def _estimate_timeline(self, severity_level: str) -> Tuple[int, int]:
        """
        Estimate processing timeline in days based on severity.
        
        Args:
            severity_level: Severity level string
        
        Returns:
            Tuple of (min_days, max_days)
        """
        timelines = {
            'CRITICAL': (1, 3),
            'HIGH': (3, 7),
            'MODERATE': (7, 14),
            'LOW': (14, 30)
        }
        
        return timelines.get(severity_level, (30, 60))
    
    def _requires_inspection(
        self, 
        severity_level: str, 
        has_structural: bool, 
        score: float
    ) -> bool:
        """
        Determine if physical inspection is required.
        
        Args:
            severity_level: Severity level string
            has_structural: Whether structural damage detected
            score: Severity score
        
        Returns:
            True if inspection required, False otherwise
        """
        if severity_level in ['CRITICAL', 'HIGH']:
            return True
        if has_structural:
            return True
        if score >= 4.0:
            return True
        
        return False
    
    def _calculate_confidence(
        self,
        description: str,
        keywords_detected: Dict[str, List[str]],
        claim_data: Dict[str, Any]
    ) -> float:
        """
        Calculate confidence in severity assessment.
        
        Args:
            description: Claim description text
            keywords_detected: Dictionary of detected keywords
            claim_data: Full claim data
        
        Returns:
            Confidence score between 0 and 1
        """
        confidence = 0.5  # Base confidence
        
        # Increase confidence based on description length
        if len(description) > 100:
            confidence += 0.1
        if len(description) > 200:
            confidence += 0.1
        
        # Increase confidence based on keywords detected
        total_keywords = sum(len(kw) for kw in keywords_detected.values())
        if total_keywords > 0:
            confidence += min(0.2, total_keywords * 0.05)
        
        # Increase confidence if supporting documents present
        if claim_data.get('supporting_documents'):
            confidence += 0.1
        
        return min(1.0, confidence)
    
    def _generate_reasoning(
        self,
        severity_level: str,
        keywords_detected: Dict[str, List[str]],
        has_injuries: bool,
        has_structural: bool,
        has_multiple_items: bool,
        incident_type: str,
        multiplier: float
    ) -> str:
        """
        Generate human-readable reasoning for severity assessment.
        
        Args:
            severity_level: Determined severity level
            keywords_detected: Dictionary of detected keywords
            has_injuries: Whether injuries detected
            has_structural: Whether structural damage detected
            has_multiple_items: Whether multiple items affected
            incident_type: Type of incident
            multiplier: Applied incident multiplier
        
        Returns:
            Reasoning string
        """
        reasons = []
        
        # Add severity level
        reasons.append(f"Assessed as {severity_level} severity")
        
        # Add keyword information
        for level, keywords in keywords_detected.items():
            if keywords:
                reasons.append(
                    f"Detected {len(keywords)} {level} severity indicator(s)"
                )
        
        # Add special conditions
        if has_injuries:
            reasons.append("Injuries reported - elevated priority")
        
        if has_structural:
            reasons.append("Structural damage detected")
        
        if has_multiple_items:
            reasons.append("Multiple items affected")
        
        # Add incident type info
        if multiplier > 1.0:
            reasons.append(
                f"Incident type '{incident_type}' increases severity "
                f"(multiplier: {multiplier}x)"
            )
        
        return ". ".join(reasons) + "."
