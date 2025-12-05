"""
Estimation Agent for Insurance Claims
Calculates estimated settlement amounts based on incident type and severity.
"""

from typing import Dict, List, Tuple, Any, Optional


class EstimationAgent:
    """
    Estimates claim settlement amounts with detailed cost breakdowns.
    
    Calculates estimates based on incident type, severity level, and various
    adjustment factors including location, documentation, and injuries.
    """
    
    # Base cost ranges in INR for incident types and severity levels
    BASE_COST_RANGES = {
        'auto accident': {
            'LOW': (15000, 50000),
            'MODERATE': (45000, 150000),
            'HIGH': (140000, 400000),
            'CRITICAL': (350000, 1000000)
        },
        'property damage': {
            'LOW': (10000, 40000),
            'MODERATE': (35000, 120000),
            'HIGH': (110000, 350000),
            'CRITICAL': (300000, 2000000)
        },
        'fire': {
            'LOW': (30000, 80000),
            'MODERATE': (75000, 250000),
            'HIGH': (240000, 800000),
            'CRITICAL': (750000, 5000000)
        },
        'theft': {
            'LOW': (20000, 60000),
            'MODERATE': (55000, 180000),
            'HIGH': (170000, 500000),
            'CRITICAL': (450000, 1500000)
        },
        'water damage': {
            'LOW': (15000, 50000),
            'MODERATE': (45000, 150000),
            'HIGH': (140000, 450000),
            'CRITICAL': (400000, 2500000)
        }
    }
    
    # Cost breakdown percentages by incident type
    COST_BREAKDOWN = {
        'auto accident': {
            'parts': 0.55,
            'labor': 0.30,
            'inspection': 0.05,
            'administrative': 0.05,
            'contingency': 0.05
        },
        'fire': {
            'parts': 0.40,
            'labor': 0.45,
            'inspection': 0.05,
            'administrative': 0.05,
            'contingency': 0.05
        },
        'theft': {
            'parts': 0.80,
            'labor': 0.05,
            'inspection': 0.05,
            'administrative': 0.10,
            'contingency': 0.00
        },
        'default': {
            'parts': 0.50,
            'labor': 0.35,
            'inspection': 0.05,
            'administrative': 0.05,
            'contingency': 0.05
        }
    }
    
    # Metro cities for location adjustment
    METRO_CITIES = ['mumbai', 'delhi', 'bangalore', 'chennai', 'hyderabad']
    
    # Approval threshold
    ADJUSTER_APPROVAL_THRESHOLD = 500000
    
    def __init__(self):
        """Initialize the Estimation Agent."""
        self.name = "EstimationAgent"
    
    async def estimate(
        self,
        claim_data: Dict[str, Any],
        severity_analysis: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Calculate estimated settlement amount for claim.
        
        Args:
            claim_data: Dictionary containing claim information
            severity_analysis: Optional severity analysis results from DamageSeverityAgent
        
        Returns:
            Dictionary with estimation details including:
                - estimated_amount: Estimated settlement in INR (rounded to nearest 1000)
                - range: Tuple of (min, max) estimate
                - breakdown: Cost breakdown by category
                - adjustment_factors: List of applied adjustments
                - total_adjustment_percentage: Total adjustment applied
                - confidence: Float 0-1
                - explanation: Human-readable explanation
                - currency: "INR"
                - requires_adjuster_approval: Boolean
        """
        try:
            # Get incident type and severity
            incident_type = claim_data.get('incident_type', '').lower()
            severity_level = self._get_severity_level(claim_data, severity_analysis)
            
            # Get base cost range
            base_min, base_max = self._get_base_cost_range(incident_type, severity_level)
            base_estimate = (base_min + base_max) / 2
            
            # Calculate adjustment factors
            adjustment_factors = self._calculate_adjustment_factors(
                claim_data, severity_analysis
            )
            
            # Calculate total adjustment percentage
            total_adjustment = sum(
                factor['adjustment_percentage'] for factor in adjustment_factors
            )
            
            # Apply adjustments
            adjusted_estimate = base_estimate * (1 + total_adjustment / 100)
            adjusted_min = base_min * (1 + total_adjustment / 100)
            adjusted_max = base_max * (1 + total_adjustment / 100)
            
            # Round to nearest 1000
            estimated_amount = round(adjusted_estimate / 1000) * 1000
            range_min = round(adjusted_min / 1000) * 1000
            range_max = round(adjusted_max / 1000) * 1000
            
            # Calculate cost breakdown
            breakdown = self._calculate_cost_breakdown(
                estimated_amount, incident_type
            )
            
            # Calculate confidence
            confidence = self._calculate_confidence(
                claim_data, severity_analysis, adjustment_factors
            )
            
            # Generate explanation
            explanation = self._generate_explanation(
                incident_type, severity_level, base_estimate,
                estimated_amount, adjustment_factors, total_adjustment
            )
            
            # Check if adjuster approval required
            requires_approval = estimated_amount > self.ADJUSTER_APPROVAL_THRESHOLD
            
            return {
                'estimated_amount': int(estimated_amount),
                'range': (int(range_min), int(range_max)),
                'breakdown': breakdown,
                'adjustment_factors': adjustment_factors,
                'total_adjustment_percentage': round(total_adjustment, 2),
                'confidence': round(confidence, 2),
                'explanation': explanation,
                'currency': 'INR',
                'requires_adjuster_approval': requires_approval
            }
            
        except Exception as e:
            return {
                'estimated_amount': 0,
                'range': (0, 0),
                'breakdown': {},
                'adjustment_factors': [],
                'total_adjustment_percentage': 0.0,
                'confidence': 0.0,
                'explanation': f'Error calculating estimate: {str(e)}',
                'currency': 'INR',
                'requires_adjuster_approval': True
            }
    
    def _get_severity_level(
        self,
        claim_data: Dict[str, Any],
        severity_analysis: Optional[Dict[str, Any]]
    ) -> str:
        """
        Get severity level from analysis or claim data.
        
        Args:
            claim_data: Claim data dictionary
            severity_analysis: Optional severity analysis results
        
        Returns:
            Severity level string (CRITICAL/HIGH/MODERATE/LOW)
        """
        if severity_analysis and 'severity_level' in severity_analysis:
            return severity_analysis['severity_level']
        
        # Default to MODERATE if not provided
        return claim_data.get('severity_level', 'MODERATE')
    
    def _get_base_cost_range(
        self,
        incident_type: str,
        severity_level: str
    ) -> Tuple[int, int]:
        """
        Get base cost range for incident type and severity.
        
        Args:
            incident_type: Type of incident (lowercase)
            severity_level: Severity level
        
        Returns:
            Tuple of (min_cost, max_cost)
        """
        # Find matching incident type
        for key in self.BASE_COST_RANGES:
            if key in incident_type:
                ranges = self.BASE_COST_RANGES[key]
                if severity_level in ranges:
                    return ranges[severity_level]
        
        # Default to property damage if no match
        default_ranges = self.BASE_COST_RANGES['property damage']
        return default_ranges.get(severity_level, default_ranges['MODERATE'])
    
    def _calculate_adjustment_factors(
        self,
        claim_data: Dict[str, Any],
        severity_analysis: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Calculate all adjustment factors for the estimate.
        
        Args:
            claim_data: Claim data dictionary
            severity_analysis: Optional severity analysis results
        
        Returns:
            List of adjustment factors with details
        """
        factors = []
        
        # Check for injuries
        has_injuries = False
        if severity_analysis:
            has_injuries = severity_analysis.get('has_injuries', False)
        elif 'injury' in claim_data.get('description', '').lower():
            has_injuries = True
        
        if has_injuries:
            factors.append({
                'factor': 'Injuries Reported',
                'adjustment_percentage': 30.0,
                'impact_level': 'HIGH'
            })
        
        # Check documentation
        supporting_docs = claim_data.get('supporting_documents', {})
        if isinstance(supporting_docs, dict):
            has_photos = bool(supporting_docs.get('photos'))
            has_police_report = bool(supporting_docs.get('police_report'))
            
            if has_photos and has_police_report:
                factors.append({
                    'factor': 'Complete Documentation',
                    'adjustment_percentage': 5.0,
                    'impact_level': 'LOW'
                })
            elif not has_photos and not has_police_report:
                factors.append({
                    'factor': 'Limited Documentation',
                    'adjustment_percentage': -10.0,
                    'impact_level': 'MEDIUM'
                })
        
        # Check for witnesses
        witnesses = supporting_docs.get('witnesses', []) if isinstance(supporting_docs, dict) else []
        if witnesses:
            witness_count = len(witnesses) if isinstance(witnesses, list) else 1
            witness_adjustment = min(witness_count * 3, 10)
            factors.append({
                'factor': f'Witnesses Present ({witness_count})',
                'adjustment_percentage': float(witness_adjustment),
                'impact_level': 'LOW'
            })
        
        # Check location for metro city
        location = claim_data.get('location', '').lower()
        is_metro = any(city in location for city in self.METRO_CITIES)
        if is_metro:
            factors.append({
                'factor': 'Metro City Location',
                'adjustment_percentage': 15.0,
                'impact_level': 'MEDIUM'
            })
        
        # Check urgency
        urgency = 'STANDARD'
        if severity_analysis:
            urgency = severity_analysis.get('urgency', 'STANDARD')
        
        if urgency == 'URGENT':
            factors.append({
                'factor': 'Urgent Processing Required',
                'adjustment_percentage': 10.0,
                'impact_level': 'MEDIUM'
            })
        
        # Check severity score
        if severity_analysis:
            severity_score = severity_analysis.get('severity_score', 0)
            if severity_score > 8.0:
                factors.append({
                    'factor': 'Very High Severity Score',
                    'adjustment_percentage': 20.0,
                    'impact_level': 'HIGH'
                })
            elif severity_score < 2.0:
                factors.append({
                    'factor': 'Low Severity Score',
                    'adjustment_percentage': -15.0,
                    'impact_level': 'MEDIUM'
                })
        
        return factors
    
    def _calculate_cost_breakdown(
        self,
        total_amount: float,
        incident_type: str
    ) -> Dict[str, int]:
        """
        Calculate detailed cost breakdown.
        
        Args:
            total_amount: Total estimated amount
            incident_type: Type of incident (lowercase)
        
        Returns:
            Dictionary with cost breakdown by category
        """
        # Get breakdown percentages for incident type
        breakdown_pct = None
        for key in self.COST_BREAKDOWN:
            if key in incident_type:
                breakdown_pct = self.COST_BREAKDOWN[key]
                break
        
        if not breakdown_pct:
            breakdown_pct = self.COST_BREAKDOWN['default']
        
        # Calculate amounts
        breakdown = {}
        for category, percentage in breakdown_pct.items():
            amount = total_amount * percentage
            breakdown[category] = int(round(amount / 1000) * 1000)
        
        return breakdown
    
    def _calculate_confidence(
        self,
        claim_data: Dict[str, Any],
        severity_analysis: Optional[Dict[str, Any]],
        adjustment_factors: List[Dict[str, Any]]
    ) -> float:
        """
        Calculate confidence in the estimate.
        
        Args:
            claim_data: Claim data dictionary
            severity_analysis: Optional severity analysis results
            adjustment_factors: List of adjustment factors
        
        Returns:
            Confidence score between 0 and 1
        """
        confidence = 0.5  # Base confidence
        
        # Increase confidence with severity analysis
        if severity_analysis:
            confidence += 0.2
        
        # Increase confidence with documentation
        supporting_docs = claim_data.get('supporting_documents', {})
        if isinstance(supporting_docs, dict):
            if supporting_docs.get('photos'):
                confidence += 0.1
            if supporting_docs.get('police_report'):
                confidence += 0.1
        
        # Increase confidence with detailed description
        description = claim_data.get('description', '')
        if len(description) > 100:
            confidence += 0.1
        
        return min(1.0, confidence)
    
    def _generate_explanation(
        self,
        incident_type: str,
        severity_level: str,
        base_estimate: float,
        final_estimate: float,
        adjustment_factors: List[Dict[str, Any]],
        total_adjustment: float
    ) -> str:
        """
        Generate human-readable explanation of estimate.
        
        Args:
            incident_type: Type of incident
            severity_level: Severity level
            base_estimate: Base estimate before adjustments
            final_estimate: Final estimate after adjustments
            adjustment_factors: List of adjustment factors
            total_adjustment: Total adjustment percentage
        
        Returns:
            Explanation string
        """
        explanation_parts = []
        
        # Base estimate
        explanation_parts.append(
            f"Base estimate for {severity_level} severity {incident_type}: "
            f"₹{int(base_estimate):,}"
        )
        
        # Adjustments
        if adjustment_factors:
            explanation_parts.append(
                f"Applied {len(adjustment_factors)} adjustment(s) "
                f"({total_adjustment:+.1f}% total)"
            )
            
            for factor in adjustment_factors:
                explanation_parts.append(
                    f"  - {factor['factor']}: {factor['adjustment_percentage']:+.1f}%"
                )
        
        # Final estimate
        explanation_parts.append(
            f"Final estimated settlement: ₹{int(final_estimate):,}"
        )
        
        return ". ".join(explanation_parts) + "."
