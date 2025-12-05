"""
Duplicate Detector Agent for Insurance Claims
Detects duplicate claims, similar claims, and fraud indicators.
"""

import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional


class DuplicateDetectorAgent:
    """
    Detects duplicate claims and analyzes fraud risk indicators.
    
    Uses fingerprinting for exact duplicates, fuzzy matching for similar claims,
    and pattern analysis for fraud detection.
    """
    
    # Suspicious language phrases for fraud detection
    SUSPICIOUS_PHRASES = [
        'total loss',
        'maximum coverage',
        'urgent',
        'immediate payment',
        'wire transfer',
        'cash only',
        'right away',
        'emergency payment'
    ]
    
    # Mock historical claims database for demo
    HISTORICAL_CLAIMS = [
        {
            'claim_id': 'CLM-2024-00001',
            'policy_number': 'POL-12345',
            'policyholder_name': 'John Smith',
            'incident_date': '2024-11-15',
            'incident_type': 'Auto Accident',
            'location': '123 Main St, Springfield',
            'description': 'Rear-ended at traffic light. Moderate damage to rear bumper and trunk.',
            'estimated_amount': 3500
        },
        {
            'claim_id': 'CLM-2024-00002',
            'policy_number': 'POL-12345',
            'incident_date': '2024-10-20',
            'incident_type': 'Water Damage',
            'location': '456 Oak Ave, Springfield',
            'description': 'Pipe burst in basement causing water damage to floor and walls.',
            'estimated_amount': 5000
        },
        {
            'claim_id': 'CLM-2024-00003',
            'policy_number': 'POL-67890',
            'policyholder_name': 'Jane Doe',
            'incident_date': '2024-11-20',
            'incident_type': 'Auto Accident',
            'location': '123 Main St, Springfield',
            'description': 'Side collision at intersection. Damage to driver side door and mirror.',
            'estimated_amount': 2800
        },
        {
            'claim_id': 'CLM-2024-00004',
            'policy_number': 'POL-11111',
            'policyholder_name': 'Bob Johnson',
            'incident_date': '2024-08-10',
            'incident_type': 'Theft',
            'location': '789 Elm St, Springfield',
            'description': 'Vehicle stolen from parking lot. Total loss.',
            'estimated_amount': 25000
        }
    ]
    
    def __init__(self):
        """Initialize the Duplicate Detector Agent."""
        self.name = "DuplicateDetectorAgent"
        self.historical_claims = self.HISTORICAL_CLAIMS.copy()
    
    async def analyze(self, claim_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze claim for duplicates and fraud indicators.
        
        Args:
            claim_data: Dictionary containing claim information
        
        Returns:
            Dictionary with duplicate and fraud analysis including:
                - is_duplicate: Boolean indicating exact duplicate
                - duplicate_claim_ids: List of duplicate claim IDs
                - similar_claims: List of top 3 similar claims with scores
                - fraud_risk_score: Integer 0-100
                - fraud_risk_level: CRITICAL/HIGH/MEDIUM/LOW
                - fraud_indicators: List of detected fraud indicators
                - temporal_risk_factors: List of temporal patterns
                - recommendation: Action recommendation string
                - requires_investigation: Boolean
                - confidence: Float 0-1
        """
        try:
            # Check for exact duplicates
            is_duplicate, duplicate_ids = self._check_exact_duplicate(claim_data)
            
            # Find similar claims
            similar_claims = self._find_similar_claims(claim_data)
            
            # Detect fraud indicators
            fraud_indicators = self._detect_fraud_indicators(claim_data)
            
            # Analyze temporal patterns
            temporal_factors = self._analyze_temporal_patterns(claim_data)
            
            # Calculate fraud risk score
            fraud_score = self._calculate_fraud_score(
                fraud_indicators, temporal_factors, similar_claims
            )
            
            # Map to risk level
            fraud_risk_level = self._map_fraud_risk_level(fraud_score)
            
            # Generate recommendation
            recommendation = self._generate_recommendation(
                is_duplicate, fraud_risk_level, fraud_score
            )
            
            # Determine if investigation required
            requires_investigation = self._requires_investigation(
                is_duplicate, fraud_risk_level, fraud_score
            )
            
            # Calculate confidence
            confidence = self._calculate_confidence(
                claim_data, fraud_indicators, similar_claims
            )
            
            return {
                'is_duplicate': is_duplicate,
                'duplicate_claim_ids': duplicate_ids,
                'similar_claims': similar_claims[:3],  # Top 3
                'fraud_risk_score': fraud_score,
                'fraud_risk_level': fraud_risk_level,
                'fraud_indicators': fraud_indicators,
                'temporal_risk_factors': temporal_factors,
                'recommendation': recommendation,
                'requires_investigation': requires_investigation,
                'confidence': round(confidence, 2)
            }
            
        except Exception as e:
            return {
                'is_duplicate': False,
                'duplicate_claim_ids': [],
                'similar_claims': [],
                'fraud_risk_score': 0,
                'fraud_risk_level': 'LOW',
                'fraud_indicators': [
                    {
                        'type': 'ANALYSIS_ERROR',
                        'severity': 'HIGH',
                        'description': f'Error during analysis: {str(e)}'
                    }
                ],
                'temporal_risk_factors': [],
                'recommendation': 'Manual review required due to analysis error',
                'requires_investigation': True,
                'confidence': 0.0
            }
    
    def _create_fingerprint(self, claim_data: Dict[str, Any]) -> str:
        """
        Create unique fingerprint for claim using MD5 hash.
        
        Args:
            claim_data: Claim data dictionary
        
        Returns:
            MD5 hash string
        """
        # Extract key fields
        policy_number = claim_data.get('policy_number', '')
        incident_date = claim_data.get('incident_date', '')
        incident_type = claim_data.get('incident_type', '')
        location = claim_data.get('location', '')
        description = claim_data.get('description', '')[:100]
        
        # Create fingerprint string
        fingerprint_str = f"{policy_number}|{incident_date}|{incident_type}|{location}|{description}"
        
        # Generate MD5 hash
        return hashlib.md5(fingerprint_str.encode()).hexdigest()
    
    def _check_exact_duplicate(
        self, 
        claim_data: Dict[str, Any]
    ) -> Tuple[bool, List[str]]:
        """
        Check for exact duplicate claims using fingerprinting.
        
        Args:
            claim_data: Claim data dictionary
        
        Returns:
            Tuple of (is_duplicate, list of duplicate claim IDs)
        """
        current_fingerprint = self._create_fingerprint(claim_data)
        duplicate_ids = []
        
        for historical_claim in self.historical_claims:
            historical_fingerprint = self._create_fingerprint(historical_claim)
            if current_fingerprint == historical_fingerprint:
                duplicate_ids.append(historical_claim['claim_id'])
        
        return len(duplicate_ids) > 0, duplicate_ids
    
    def _find_similar_claims(self, claim_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Find similar claims using fuzzy matching.
        
        Args:
            claim_data: Claim data dictionary
        
        Returns:
            List of similar claims with similarity scores, sorted by score
        """
        similar_claims = []
        
        for historical_claim in self.historical_claims:
            similarity_score = self._calculate_similarity_score(
                claim_data, historical_claim
            )
            
            if similarity_score >= 50:
                similar_claims.append({
                    'claim_id': historical_claim['claim_id'],
                    'similarity_score': similarity_score,
                    'policy_number': historical_claim['policy_number'],
                    'incident_date': historical_claim['incident_date'],
                    'incident_type': historical_claim['incident_type'],
                    'location': historical_claim['location']
                })
        
        # Sort by similarity score descending
        similar_claims.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        return similar_claims
    
    def _calculate_similarity_score(
        self,
        claim1: Dict[str, Any],
        claim2: Dict[str, Any]
    ) -> int:
        """
        Calculate similarity score between two claims.
        
        Args:
            claim1: First claim data
            claim2: Second claim data
        
        Returns:
            Similarity score (0-100+)
        """
        score = 0
        
        # Same policyholder: +40 points
        if claim1.get('policyholder_name') == claim2.get('policyholder_name'):
            score += 40
        
        # Same location: +20 points
        if claim1.get('location', '').lower() == claim2.get('location', '').lower():
            score += 20
        
        # Same incident type: +20 points
        if claim1.get('incident_type', '').lower() == claim2.get('incident_type', '').lower():
            score += 20
        
        # Similar timeframe (within 30 days): +20 points
        if self._within_timeframe(
            claim1.get('incident_date'),
            claim2.get('incident_date'),
            days=30
        ):
            score += 20
        
        # Description similarity: up to +20 points
        desc_similarity = self._calculate_description_similarity(
            claim1.get('description', ''),
            claim2.get('description', '')
        )
        score += int(desc_similarity * 20)
        
        return score
    
    def _within_timeframe(
        self,
        date1: Optional[str],
        date2: Optional[str],
        days: int
    ) -> bool:
        """
        Check if two dates are within specified timeframe.
        
        Args:
            date1: First date string (ISO format)
            date2: Second date string (ISO format)
            days: Number of days for timeframe
        
        Returns:
            True if within timeframe, False otherwise
        """
        try:
            if not date1 or not date2:
                return False
            
            d1 = datetime.fromisoformat(date1.replace('Z', '+00:00'))
            d2 = datetime.fromisoformat(date2.replace('Z', '+00:00'))
            
            diff = abs((d1 - d2).days)
            return diff <= days
            
        except (ValueError, AttributeError):
            return False
    
    def _calculate_description_similarity(self, desc1: str, desc2: str) -> float:
        """
        Calculate similarity between two descriptions using word overlap.
        
        Args:
            desc1: First description
            desc2: Second description
        
        Returns:
            Similarity score between 0 and 1
        """
        if not desc1 or not desc2:
            return 0.0
        
        # Tokenize and normalize
        words1 = set(desc1.lower().split())
        words2 = set(desc2.lower().split())
        
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'}
        words1 = words1 - stop_words
        words2 = words2 - stop_words
        
        if not words1 or not words2:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def _detect_fraud_indicators(self, claim_data: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Detect fraud indicators in claim data.
        
        Args:
            claim_data: Claim data dictionary
        
        Returns:
            List of fraud indicators with type, severity, and description
        """
        indicators = []
        
        # Check for multiple recent claims
        recent_claims = self._count_recent_claims(
            claim_data.get('policy_number'),
            months=6
        )
        if recent_claims >= 2:
            indicators.append({
                'type': 'MULTIPLE_RECENT_CLAIMS',
                'severity': 'HIGH',
                'description': f'{recent_claims} claims in past 6 months',
                'risk_score': 30
            })
        
        # Check for suspicious language
        description = claim_data.get('description', '').lower()
        suspicious_found = []
        for phrase in self.SUSPICIOUS_PHRASES:
            if phrase in description:
                suspicious_found.append(phrase)
        
        if suspicious_found:
            indicators.append({
                'type': 'SUSPICIOUS_LANGUAGE',
                'severity': 'MEDIUM',
                'description': f'Suspicious phrases detected: {", ".join(suspicious_found)}',
                'risk_score': len(suspicious_found) * 10
            })
        
        # Check for insufficient detail
        if len(description) < 50:
            indicators.append({
                'type': 'INSUFFICIENT_DETAIL',
                'severity': 'LOW',
                'description': f'Description too brief ({len(description)} characters)',
                'risk_score': 5
            })
        
        # Check for no documentation
        supporting_docs = claim_data.get('supporting_documents', {})
        has_photos = supporting_docs.get('photos') if isinstance(supporting_docs, dict) else False
        has_police_report = supporting_docs.get('police_report') if isinstance(supporting_docs, dict) else False
        
        if not has_photos and not has_police_report:
            indicators.append({
                'type': 'NO_DOCUMENTATION',
                'severity': 'MEDIUM',
                'description': 'No photos or police report provided',
                'risk_score': 15
            })
        
        # Check for round number estimates
        estimated_amount = claim_data.get('estimated_amount')
        if estimated_amount and self._is_round_number(estimated_amount):
            indicators.append({
                'type': 'ROUND_NUMBER_ESTIMATE',
                'severity': 'LOW',
                'description': f'Suspiciously round estimate: {estimated_amount}',
                'risk_score': 5
            })
        
        return indicators
    
    def _count_recent_claims(self, policy_number: Optional[str], months: int) -> int:
        """
        Count recent claims for a policy.
        
        Args:
            policy_number: Policy number to check
            months: Number of months to look back
        
        Returns:
            Count of recent claims
        """
        if not policy_number:
            return 0
        
        cutoff_date = datetime.now() - timedelta(days=months * 30)
        count = 0
        
        for claim in self.historical_claims:
            if claim.get('policy_number') == policy_number:
                try:
                    claim_date = datetime.fromisoformat(
                        claim['incident_date'].replace('Z', '+00:00')
                    )
                    if claim_date >= cutoff_date:
                        count += 1
                except (ValueError, KeyError):
                    continue
        
        return count
    
    def _is_round_number(self, amount: Any) -> bool:
        """
        Check if amount is a suspiciously round number.
        
        Args:
            amount: Amount to check
        
        Returns:
            True if round number, False otherwise
        """
        try:
            if isinstance(amount, str):
                amount_clean = amount.replace('$', '').replace(',', '').strip()
                amount_float = float(amount_clean)
            else:
                amount_float = float(amount)
            
            if amount_float >= 1000:
                return amount_float % 1000 == 0 or amount_float % 500 == 0
            elif amount_float >= 100:
                return amount_float % 100 == 0
            
            return False
            
        except (ValueError, TypeError):
            return False
    
    def _analyze_temporal_patterns(self, claim_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Analyze temporal patterns for fraud indicators.
        
        Args:
            claim_data: Claim data dictionary
        
        Returns:
            List of temporal risk factors
        """
        factors = []
        
        try:
            incident_date_str = claim_data.get('incident_date')
            claim_filed_date_str = claim_data.get('claim_filed_date')
            
            if incident_date_str:
                incident_date = datetime.fromisoformat(
                    incident_date_str.replace('Z', '+00:00')
                )
                
                # Check if incident on weekend
                if incident_date.weekday() >= 5:  # Saturday or Sunday
                    factors.append({
                        'type': 'WEEKEND_INCIDENT',
                        'description': 'Incident occurred on weekend',
                        'risk_score': 5
                    })
                
                # Check if claim filed very quickly
                if claim_filed_date_str:
                    filed_date = datetime.fromisoformat(
                        claim_filed_date_str.replace('Z', '+00:00')
                    )
                    time_diff = (filed_date - incident_date).total_seconds() / 3600
                    
                    if time_diff < 1:
                        factors.append({
                            'type': 'RAPID_FILING',
                            'description': f'Claim filed {time_diff:.1f} hours after incident',
                            'risk_score': 10
                        })
        
        except (ValueError, AttributeError):
            pass
        
        return factors
    
    def _calculate_fraud_score(
        self,
        fraud_indicators: List[Dict[str, Any]],
        temporal_factors: List[Dict[str, Any]],
        similar_claims: List[Dict[str, Any]]
    ) -> int:
        """
        Calculate overall fraud risk score.
        
        Args:
            fraud_indicators: List of fraud indicators
            temporal_factors: List of temporal risk factors
            similar_claims: List of similar claims
        
        Returns:
            Fraud score (0-100)
        """
        score = 0
        
        # Add fraud indicator scores
        for indicator in fraud_indicators:
            score += indicator.get('risk_score', 0)
        
        # Add temporal factor scores
        for factor in temporal_factors:
            score += factor.get('risk_score', 0)
        
        # Add score for high similarity matches
        for similar_claim in similar_claims:
            if similar_claim['similarity_score'] >= 80:
                score += 15
            elif similar_claim['similarity_score'] >= 70:
                score += 10
        
        return min(100, score)
    
    def _map_fraud_risk_level(self, score: int) -> str:
        """
        Map fraud score to risk level.
        
        Args:
            score: Fraud score (0-100)
        
        Returns:
            Risk level string
        """
        if score >= 70:
            return 'CRITICAL'
        elif score >= 50:
            return 'HIGH'
        elif score >= 25:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def _generate_recommendation(
        self,
        is_duplicate: bool,
        fraud_risk_level: str,
        fraud_score: int
    ) -> str:
        """
        Generate action recommendation based on analysis.
        
        Args:
            is_duplicate: Whether claim is duplicate
            fraud_risk_level: Fraud risk level
            fraud_score: Fraud score
        
        Returns:
            Recommendation string
        """
        if is_duplicate:
            return 'REJECT - Exact duplicate claim detected'
        
        if fraud_risk_level == 'CRITICAL':
            return 'ESCALATE - Critical fraud risk, immediate investigation required'
        elif fraud_risk_level == 'HIGH':
            return 'INVESTIGATE - High fraud risk, thorough review needed'
        elif fraud_risk_level == 'MEDIUM':
            return 'REVIEW - Medium fraud risk, additional verification recommended'
        else:
            return 'PROCEED - Low fraud risk, standard processing'
    
    def _requires_investigation(
        self,
        is_duplicate: bool,
        fraud_risk_level: str,
        fraud_score: int
    ) -> bool:
        """
        Determine if claim requires investigation.
        
        Args:
            is_duplicate: Whether claim is duplicate
            fraud_risk_level: Fraud risk level
            fraud_score: Fraud score
        
        Returns:
            True if investigation required, False otherwise
        """
        if is_duplicate:
            return True
        
        if fraud_risk_level in ['CRITICAL', 'HIGH']:
            return True
        
        if fraud_score >= 40:
            return True
        
        return False
    
    def _calculate_confidence(
        self,
        claim_data: Dict[str, Any],
        fraud_indicators: List[Dict[str, Any]],
        similar_claims: List[Dict[str, Any]]
    ) -> float:
        """
        Calculate confidence in duplicate/fraud analysis.
        
        Args:
            claim_data: Claim data dictionary
            fraud_indicators: List of fraud indicators
            similar_claims: List of similar claims
        
        Returns:
            Confidence score between 0 and 1
        """
        confidence = 0.6  # Base confidence
        
        # Increase confidence with more data
        if claim_data.get('description') and len(claim_data['description']) > 100:
            confidence += 0.1
        
        if claim_data.get('supporting_documents'):
            confidence += 0.1
        
        # Increase confidence with clear indicators
        if len(fraud_indicators) > 0:
            confidence += 0.1
        
        if len(similar_claims) > 0:
            confidence += 0.1
        
        return min(1.0, confidence)
