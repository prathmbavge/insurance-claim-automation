"""
Data Validator Agent for Insurance Claims
Validates claim data structure, formats, and calculates confidence scores.
"""

import re
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any


class DataValidatorAgent:
    """
    Validates insurance claim data and calculates confidence scores.
    
    Checks required fields, validates formats, and provides detailed
    validation results with confidence scoring.
    """
    
    REQUIRED_FIELDS = [
        'claim_id',
        'policy_number',
        'policyholder_name',
        'incident_date',
        'incident_type',
        'description',
        'location'
    ]
    
    CLAIM_ID_PATTERN = r'^CLM-\d{4}-\d{5}$'
    POLICY_NUMBER_PATTERN = r'^POL-\d{5}$'
    EMAIL_PATTERN = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    MIN_DESCRIPTION_LENGTH = 20
    MAX_DESCRIPTION_LENGTH = 5000
    MAX_INCIDENT_AGE_YEARS = 2
    
    # Suspicious keywords that may indicate fraud
    SUSPICIOUS_KEYWORDS = [
        'urgent',
        'emergency payment',
        'immediate',
        'wire transfer',
        'cash only',
        'right away',
        'asap',
        'hurry'
    ]
    
    def __init__(self):
        """Initialize the Data Validator Agent."""
        self.name = "DataValidatorAgent"
    
    async def validate(self, claim_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate insurance claim data and calculate confidence scores.
        
        Args:
            claim_data: Dictionary containing claim information
            
        Returns:
            Dictionary with validation results including:
                - is_valid: Boolean indicating if claim passes validation
                - confidence: Float between 0-1 representing confidence score
                - missing_fields: List of missing required fields
                - validation_issues: List of format/validation errors
                - warnings: List of non-critical issues
                - completeness_score: Float between 0-1 for data completeness
                - data_quality_score: Float between 0-1 for data quality
        """
        try:
            missing_fields = self._check_required_fields(claim_data)
            validation_issues = self._validate_formats(claim_data)
            warnings = self._check_warnings(claim_data)
            
            completeness_score = self._calculate_completeness_score(
                claim_data, missing_fields
            )
            data_quality_score = self._calculate_data_quality_score(
                validation_issues, warnings
            )
            confidence = self._calculate_confidence_score(
                claim_data, missing_fields, validation_issues, warnings
            )
            
            is_valid = len(missing_fields) == 0 and len(validation_issues) == 0
            
            return {
                'is_valid': is_valid,
                'confidence': round(confidence, 2),
                'missing_fields': missing_fields,
                'validation_issues': validation_issues,
                'warnings': warnings,
                'completeness_score': round(completeness_score, 2),
                'data_quality_score': round(data_quality_score, 2)
            }
            
        except Exception as e:
            return {
                'is_valid': False,
                'confidence': 0.0,
                'missing_fields': [],
                'validation_issues': [f"Validation error: {str(e)}"],
                'warnings': [],
                'completeness_score': 0.0,
                'data_quality_score': 0.0
            }
    
    def _check_required_fields(self, claim_data: Dict[str, Any]) -> List[str]:
        """
        Check for missing required fields.
        
        Args:
            claim_data: Claim data dictionary
            
        Returns:
            List of missing field names
        """
        missing = []
        for field in self.REQUIRED_FIELDS:
            if field not in claim_data or not claim_data[field]:
                missing.append(field)
        return missing
    
    def _validate_formats(self, claim_data: Dict[str, Any]) -> List[str]:
        """
        Validate data formats for all fields.
        
        Args:
            claim_data: Claim data dictionary
            
        Returns:
            List of validation error messages
        """
        issues = []
        
        # Validate claim_id format
        if 'claim_id' in claim_data and claim_data['claim_id']:
            if not re.match(self.CLAIM_ID_PATTERN, claim_data['claim_id']):
                issues.append(
                    f"Invalid claim_id format: {claim_data['claim_id']}. "
                    "Expected format: CLM-YYYY-NNNNN"
                )
        
        # Validate policy_number format
        if 'policy_number' in claim_data and claim_data['policy_number']:
            if not re.match(self.POLICY_NUMBER_PATTERN, claim_data['policy_number']):
                issues.append(
                    f"Invalid policy_number format: {claim_data['policy_number']}. "
                    "Expected format: POL-NNNNN"
                )
        
        # Validate incident_date
        if 'incident_date' in claim_data and claim_data['incident_date']:
            date_issues = self._validate_incident_date(claim_data['incident_date'])
            issues.extend(date_issues)
        
        # Validate email if provided
        if 'email' in claim_data and claim_data['email']:
            if not re.match(self.EMAIL_PATTERN, claim_data['email']):
                issues.append(
                    f"Invalid email format: {claim_data['email']}"
                )
        
        # Validate description length
        if 'description' in claim_data and claim_data['description']:
            desc_len = len(claim_data['description'])
            if desc_len < self.MIN_DESCRIPTION_LENGTH:
                issues.append(
                    f"Description too short: {desc_len} characters. "
                    f"Minimum {self.MIN_DESCRIPTION_LENGTH} required"
                )
            elif desc_len > self.MAX_DESCRIPTION_LENGTH:
                issues.append(
                    f"Description too long: {desc_len} characters. "
                    f"Maximum {self.MAX_DESCRIPTION_LENGTH} allowed"
                )
        
        return issues
    
    def _validate_incident_date(self, incident_date: str) -> List[str]:
        """
        Validate incident date format and constraints.
        
        Args:
            incident_date: Date string in ISO format
            
        Returns:
            List of validation issues
        """
        issues = []
        
        try:
            date_obj = datetime.fromisoformat(incident_date.replace('Z', '+00:00'))
            now = datetime.now(date_obj.tzinfo) if date_obj.tzinfo else datetime.now()
            
            # Check if date is in the future
            if date_obj > now:
                issues.append(
                    f"Incident date cannot be in the future: {incident_date}"
                )
            
            # Check if date is older than 2 years
            max_age = now - timedelta(days=self.MAX_INCIDENT_AGE_YEARS * 365)
            if date_obj < max_age:
                issues.append(
                    f"Incident date is older than {self.MAX_INCIDENT_AGE_YEARS} years: {incident_date}"
                )
                
        except (ValueError, AttributeError) as e:
            issues.append(
                f"Invalid incident_date format: {incident_date}. "
                f"Expected ISO format (YYYY-MM-DD). Error: {str(e)}"
            )
        
        return issues
    
    def _check_warnings(self, claim_data: Dict[str, Any]) -> List[str]:
        """
        Check for non-critical issues that generate warnings.
        
        Args:
            claim_data: Claim data dictionary
            
        Returns:
            List of warning messages
        """
        warnings = []
        
        # Check for missing optional but recommended fields
        if 'email' not in claim_data or not claim_data.get('email'):
            warnings.append("Missing email address for communication")
        
        if 'phone' not in claim_data or not claim_data.get('phone'):
            warnings.append("Missing phone number for contact")
        
        # Flag if no contact information at all
        has_email = claim_data.get('email')
        has_phone = claim_data.get('phone')
        if not has_email and not has_phone:
            warnings.append("CRITICAL: No contact information provided (no email or phone)")
        
        if 'supporting_documents' not in claim_data or not claim_data.get('supporting_documents'):
            warnings.append("No supporting documents provided")
        
        # Check description quality
        if 'description' in claim_data and claim_data['description']:
            desc = claim_data['description']
            if len(desc) < 50:
                warnings.append("Description is brief - more detail recommended")
            
            # Check for suspicious keywords
            suspicious_found = self._detect_suspicious_keywords(desc)
            if suspicious_found:
                warnings.append(
                    f"Suspicious keywords detected in description: {', '.join(suspicious_found)}"
                )
        
        # Check for round number estimates (fraud indicator)
        if 'estimated_amount' in claim_data:
            amount = claim_data['estimated_amount']
            if self._is_round_number(amount):
                warnings.append(
                    f"Round number estimate detected: {amount} (possible fraud indicator)"
                )
        
        return warnings
    
    def _detect_suspicious_keywords(self, text: str) -> List[str]:
        """
        Detect suspicious keywords in text that may indicate fraud.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of suspicious keywords found
        """
        text_lower = text.lower()
        found = []
        
        for keyword in self.SUSPICIOUS_KEYWORDS:
            if keyword in text_lower:
                found.append(keyword)
        
        return found
    
    def _is_round_number(self, amount: Any) -> bool:
        """
        Check if an amount is a suspiciously round number.
        
        Args:
            amount: Amount to check (can be string, int, or float)
            
        Returns:
            True if amount is a round number, False otherwise
        """
        try:
            # Convert to float
            if isinstance(amount, str):
                # Remove currency symbols and commas
                amount_clean = amount.replace('$', '').replace(',', '').strip()
                amount_float = float(amount_clean)
            else:
                amount_float = float(amount)
            
            # Check if it's a round number (divisible by 1000 or 500)
            if amount_float >= 1000:
                if amount_float % 1000 == 0:
                    return True
                if amount_float % 500 == 0:
                    return True
            elif amount_float >= 100:
                if amount_float % 100 == 0:
                    return True
            
            return False
            
        except (ValueError, TypeError):
            return False
    
    def _calculate_completeness_score(
        self, 
        claim_data: Dict[str, Any], 
        missing_fields: List[str]
    ) -> float:
        """
        Calculate completeness score based on field presence.
        
        Args:
            claim_data: Claim data dictionary
            missing_fields: List of missing required fields
            
        Returns:
            Completeness score between 0 and 1
        """
        total_fields = len(self.REQUIRED_FIELDS)
        present_fields = total_fields - len(missing_fields)
        
        # Bonus for optional fields
        optional_bonus = 0.0
        if claim_data.get('email'):
            optional_bonus += 0.05
        if claim_data.get('phone'):
            optional_bonus += 0.05
        if claim_data.get('supporting_documents'):
            optional_bonus += 0.1
        
        base_score = present_fields / total_fields
        return min(1.0, base_score + optional_bonus)
    
    def _calculate_data_quality_score(
        self, 
        validation_issues: List[str], 
        warnings: List[str]
    ) -> float:
        """
        Calculate data quality score based on validation issues.
        
        Args:
            validation_issues: List of validation errors
            warnings: List of warnings
            
        Returns:
            Quality score between 0 and 1
        """
        score = 1.0
        
        # Deduct for validation issues
        score -= len(validation_issues) * 0.15
        
        # Deduct for warnings
        score -= len(warnings) * 0.05
        
        return max(0.0, score)
    
    def _calculate_confidence_score(
        self,
        claim_data: Dict[str, Any],
        missing_fields: List[str],
        validation_issues: List[str],
        warnings: List[str]
    ) -> float:
        """
        Calculate overall confidence score for the claim.
        
        Args:
            claim_data: Claim data dictionary
            missing_fields: List of missing required fields
            validation_issues: List of validation errors
            warnings: List of warnings
            
        Returns:
            Confidence score between 0 and 1
        """
        confidence = 1.0
        
        # Deduct for missing fields
        confidence -= len(missing_fields) * 0.15
        
        # Deduct for validation issues
        confidence -= len(validation_issues) * 0.10
        
        # Deduct for warnings
        confidence -= len(warnings) * 0.05
        
        # Bonus for supporting documents
        if 'supporting_documents' in claim_data:
            docs = claim_data['supporting_documents']
            if isinstance(docs, dict):
                if docs.get('photos'):
                    confidence += 0.05
                if docs.get('police_report'):
                    confidence += 0.05
                if docs.get('witnesses'):
                    confidence += 0.03
        
        return max(0.0, min(1.0, confidence))
