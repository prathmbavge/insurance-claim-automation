"""
Claim Orchestrator - Central Coordinator for Insurance Claim Processing
Coordinates all agents and manages the claim processing workflow.
"""

import asyncio
import time
from datetime import datetime
from typing import Dict, List, Any, Optional

from agents.data_validator import DataValidatorAgent
from agents.damage_severity import DamageSeverityAgent
from agents.duplicate_detector import DuplicateDetectorAgent
from agents.estimation_agent import EstimationAgent
from utils.email_sender import send_adjuster_email
from utils.report_generator import generate_report


# ANSI Color Codes for Console Output
class Colors:
    """ANSI color codes for terminal output."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    
    # Regular colors
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    
    # Background colors
    BG_RED = '\033[101m'
    BG_GREEN = '\033[102m'
    BG_YELLOW = '\033[103m'


def print_success(message: str) -> None:
    """Print success message in green."""
    print(f"{Colors.GREEN}✓ {message}{Colors.RESET}")


def print_error(message: str) -> None:
    """Print error message in red."""
    print(f"{Colors.RED}✗ {message}{Colors.RESET}")


def print_warning(message: str) -> None:
    """Print warning message in yellow."""
    print(f"{Colors.YELLOW}⚠ {message}{Colors.RESET}")


def print_info(message: str) -> None:
    """Print info message in cyan."""
    print(f"{Colors.CYAN}ℹ {message}{Colors.RESET}")


def print_header(message: str) -> None:
    """Print header message in bold."""
    print(f"{Colors.BOLD}{message}{Colors.RESET}")


class ClaimOrchestrator:
    """
    Central coordinator for insurance claim processing.
    
    Orchestrates multiple AI agents to validate, analyze, and process
    insurance claims with automated decision-making.
    """
    
    def __init__(self):
        """Initialize the Claim Orchestrator with all agents."""
        self.validator = DataValidatorAgent()
        self.severity_analyzer = DamageSeverityAgent()
        self.duplicate_detector = DuplicateDetectorAgent()
        self.estimator = EstimationAgent()
        
        # Processing history
        self.processing_history: List[Dict[str, Any]] = []
        
        print_success("ClaimOrchestrator initialized with all agents")
    
    async def process_claim(self, claim_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process insurance claim through all analysis stages.
        
        Args:
            claim_data: Dictionary containing claim information with keys:
                       - claim_id, policy_number, policyholder_name,
                       - incident_date, incident_type, description, location
        
        Returns:
            Dictionary with complete processing results including:
                - claim_id: Claim identifier
                - decision: APPROVE/ESCALATE/INVESTIGATE/REJECT
                - status: Processing status
                - confidence: Overall confidence score
                - recommendation: Final recommendation text
                - validation: Validation results
                - severity: Severity analysis results
                - fraud: Fraud detection results
                - estimation: Cost estimation results
                - processing_time: Time taken in seconds
                - timestamp: Processing timestamp
                - next_steps: List of action items
                - notes: Additional notes
        """
        start_time = time.time()
        claim_id = claim_data.get('claim_id', 'UNKNOWN')
        
        print(f"\n{Colors.BOLD}{'='*80}")
        print(f"Processing Claim: {claim_id}")
        print(f"{'='*80}{Colors.RESET}\n")
        
        try:
            # STEP 1: Data Validation
            print_info("Step 1: Running data validation...")
            validation_result = await self.validator.validate(claim_data)
            
            if not validation_result['is_valid']:
                print_error("Validation FAILED - Rejecting claim")
                result = self._create_rejection_response(
                    claim_data,
                    "INCOMPLETE_DATA",
                    "Claim rejected due to incomplete or invalid data",
                    validation_result,
                    time.time() - start_time
                )
                await self._finalize_processing(result)
                return result
            
            print_success("Validation PASSED")
            
            # STEP 2: Run Severity Analysis and Duplicate Detection in PARALLEL
            print_info("\nStep 2: Running severity analysis and duplicate detection in parallel...")
            
            severity_result, fraud_result = await asyncio.gather(
                self.severity_analyzer.analyze(claim_data),
                self.duplicate_detector.analyze(claim_data)
            )
            
            severity_level = severity_result.get('severity_level', 'UNKNOWN')
            fraud_level = fraud_result.get('fraud_risk_level', 'UNKNOWN')
            
            # Color code severity
            if severity_level == 'CRITICAL':
                print(f"{Colors.RED}✓ Severity Level: {severity_level}{Colors.RESET}")
            elif severity_level == 'HIGH':
                print(f"{Colors.YELLOW}✓ Severity Level: {severity_level}{Colors.RESET}")
            else:
                print_success(f"Severity Level: {severity_level}")
            
            # Color code fraud risk
            if fraud_level in ['CRITICAL', 'HIGH']:
                print(f"{Colors.RED}✓ Fraud Risk: {fraud_level}{Colors.RESET}")
            elif fraud_level == 'MEDIUM':
                print(f"{Colors.YELLOW}✓ Fraud Risk: {fraud_level}{Colors.RESET}")
            else:
                print_success(f"Fraud Risk: {fraud_level}")
            
            # Check for duplicate
            if fraud_result.get('is_duplicate', False):
                print_error("DUPLICATE CLAIM detected - Rejecting")
                duplicate_ids = fraud_result.get('duplicate_claim_ids', [])
                result = self._create_rejection_response(
                    claim_data,
                    "DUPLICATE_CLAIM",
                    f"Claim is a duplicate of: {', '.join(duplicate_ids)}",
                    validation_result,
                    time.time() - start_time,
                    severity_result,
                    fraud_result
                )
                await self._finalize_processing(result)
                return result
            
            # STEP 3: Cost Estimation
            print_info("\nStep 3: Running cost estimation...")
            estimation_result = await self.estimator.estimate(claim_data, severity_result)
            
            estimated_amount = estimation_result.get('estimated_amount', 0)
            print_success(f"Estimated Amount: ₹{estimated_amount:,}")
            
            # STEP 4: Generate Final Recommendation
            print_info("\nStep 4: Generating final recommendation...")
            decision, confidence, recommendation, notes = self._generate_recommendation(
                severity_result,
                fraud_result,
                estimation_result
            )
            
            # Color code decision
            if decision == 'APPROVE':
                print(f"{Colors.GREEN}✓ Decision: {decision}{Colors.RESET}")
            elif decision == 'REJECT':
                print(f"{Colors.RED}✓ Decision: {decision}{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}✓ Decision: {decision}{Colors.RESET}")
            
            print_success(f"Confidence: {confidence * 100:.1f}%")
            
            # STEP 5: Determine Next Steps
            next_steps = self._determine_next_steps(decision)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Compile final result
            result = {
                'claim_id': claim_id,
                'decision': decision,
                'status': 'COMPLETED',
                'confidence': confidence,
                'recommendation': recommendation,
                'notes': notes,
                'next_steps': next_steps,
                'validation': validation_result,
                'severity': severity_result,
                'severity_level': severity_result.get('severity_level', 'UNKNOWN'),
                'fraud': fraud_result,
                'fraud_risk_level': fraud_result.get('fraud_risk_level', 'UNKNOWN'),
                'estimation': estimation_result,
                'estimated_amount': estimated_amount,
                'processing_time': round(processing_time, 2),
                'timestamp': datetime.now().isoformat()
            }
            
            # Finalize processing
            await self._finalize_processing(result)
            
            print(f"\n{Colors.BOLD}{'='*80}")
            print(f"Claim {claim_id} processing completed in {processing_time:.2f}s")
            print(f"{'='*80}{Colors.RESET}\n")
            
            return result
        
        except Exception as e:
            print_error(f"ERROR processing claim {claim_id}: {str(e)}")
            
            processing_time = time.time() - start_time
            result = {
                'claim_id': claim_id,
                'decision': 'ERROR',
                'status': 'FAILED',
                'confidence': 0.0,
                'recommendation': f'Processing failed: {str(e)}',
                'notes': ['System error occurred during processing'],
                'next_steps': ['Manual review required', 'Contact system administrator'],
                'processing_time': round(processing_time, 2),
                'timestamp': datetime.now().isoformat(),
                'error': str(e)
            }
            
            self.processing_history.append(result)
            return result
    
    def _generate_recommendation(
        self,
        severity_result: Dict[str, Any],
        fraud_result: Dict[str, Any],
        estimation_result: Dict[str, Any]
    ) -> tuple:
        """
        Generate final recommendation based on all analysis results.
        
        Args:
            severity_result: Severity analysis results
            fraud_result: Fraud detection results
            estimation_result: Cost estimation results
        
        Returns:
            Tuple of (decision, confidence, recommendation, notes)
        """
        decision = "APPROVE"
        confidence = 0.95
        notes = []
        
        severity_level = severity_result.get('severity_level', 'UNKNOWN')
        fraud_risk_level = fraud_result.get('fraud_risk_level', 'UNKNOWN')
        estimated_amount = estimation_result.get('estimated_amount', 0)
        
        # Check severity level
        if severity_level == 'CRITICAL':
            decision = "ESCALATE"
            confidence = 0.70
            notes.append("Critical severity level requires senior adjuster review")
        elif severity_level == 'HIGH':
            notes.append("High severity - expedited processing recommended")
        
        # Check fraud risk
        if fraud_risk_level in ['HIGH', 'CRITICAL']:
            decision = "INVESTIGATE"
            confidence = 0.60
            notes.append(f"{fraud_risk_level} fraud risk detected - investigation required")
        elif fraud_risk_level == 'MEDIUM':
            notes.append("Medium fraud risk - additional verification needed")
            if decision == "APPROVE":
                decision = "ESCALATE"
                confidence = min(confidence, 0.80)
        
        # Check estimated amount
        if estimated_amount > 500000:
            decision = "ESCALATE"
            confidence = min(confidence, 0.75)
            notes.append(f"High claim amount (₹{estimated_amount:,}) requires adjuster approval")
        
        # Build recommendation text
        recommendation_parts = [
            f"Claim should be {decision}ED based on analysis.",
            f"Severity: {severity_level}, Fraud Risk: {fraud_risk_level}.",
            f"Estimated settlement: ₹{estimated_amount:,}."
        ]
        
        if notes:
            recommendation_parts.append("Key considerations: " + "; ".join(notes) + ".")
        
        recommendation = " ".join(recommendation_parts)
        
        return decision, confidence, recommendation, notes
    
    def _determine_next_steps(self, decision: str) -> List[str]:
        """
        Determine next steps based on decision.
        
        Args:
            decision: Processing decision
        
        Returns:
            List of next step action items
        """
        next_steps_map = {
            'APPROVE': [
                'Generate settlement letter',
                'Process payment according to estimated amount',
                'Send approval notification to policyholder',
                'Close claim file',
                'Archive documentation'
            ],
            'ESCALATE': [
                'Route to senior adjuster for review',
                'Schedule detailed review meeting',
                'Request additional documentation if needed',
                'Set follow-up reminder for 48 hours',
                'Notify policyholder of review status'
            ],
            'INVESTIGATE': [
                'Flag claim for fraud investigation team',
                'Suspend payment processing',
                'Request additional verification documents',
                'Conduct background investigation',
                'Schedule investigator interview',
                'Document all findings'
            ],
            'REJECT': [
                'Generate rejection letter with detailed reason',
                'Document rejection rationale',
                'Send notification to claimant',
                'Process appeal if requested',
                'Close claim file'
            ]
        }
        
        return next_steps_map.get(decision, ['Manual review required'])
    
    def _create_rejection_response(
        self,
        claim_data: Dict[str, Any],
        reason: str,
        message: str,
        validation_result: Dict[str, Any],
        processing_time: float,
        severity_result: Optional[Dict[str, Any]] = None,
        fraud_result: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create rejection response for failed claims.
        
        Args:
            claim_data: Original claim data
            reason: Rejection reason code
            message: Human-readable rejection message
            validation_result: Validation results
            processing_time: Time taken to process
            severity_result: Optional severity analysis results
            fraud_result: Optional fraud detection results
        
        Returns:
            Rejection response dictionary
        """
        claim_id = claim_data.get('claim_id', 'UNKNOWN')
        
        result = {
            'claim_id': claim_id,
            'decision': 'REJECT',
            'status': 'REJECTED',
            'confidence': 1.0,
            'recommendation': message,
            'rejection_reason': reason,
            'notes': [message],
            'next_steps': self._determine_next_steps('REJECT'),
            'validation': validation_result,
            'processing_time': round(processing_time, 2),
            'timestamp': datetime.now().isoformat()
        }
        
        if severity_result:
            result['severity'] = severity_result
            result['severity_level'] = severity_result.get('severity_level', 'UNKNOWN')
        
        if fraud_result:
            result['fraud'] = fraud_result
            result['fraud_risk_level'] = fraud_result.get('fraud_risk_level', 'UNKNOWN')
        
        return result
    
    async def _finalize_processing(self, result: Dict[str, Any]) -> None:
        """
        Finalize claim processing with reporting and notifications.
        
        Args:
            result: Complete processing result
        """
        # Add to processing history
        self.processing_history.append(result)
        
        # Generate report for all processed claims
        print_info("\nGenerating report...")
        report_path = await generate_report(result)
        
        if report_path:
            print_success(f"Report saved: {report_path}")
            result['report_path'] = report_path
        
        # Send email for escalate/investigate cases
        decision = result.get('decision', '')
        if decision in ['ESCALATE', 'INVESTIGATE']:
            print_info(f"\nSending email notification for {decision} decision...")
            email_sent = await send_adjuster_email(result, report_path)
            
            if email_sent:
                print_success("Email notification sent")
            else:
                print_warning("Email notification skipped (check configuration)")
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """
        Get statistics about processed claims.
        
        Returns:
            Dictionary with processing statistics including:
                - total_claims_processed: Total number of claims
                - average_processing_time_seconds: Average processing time
                - decisions_breakdown: Count by decision type
                - total_estimated_value: Sum of all estimated amounts
        """
        if not self.processing_history:
            return {
                'total_claims_processed': 0,
                'average_processing_time_seconds': 0.0,
                'decisions_breakdown': {},
                'total_estimated_value': 0
            }
        
        total_claims = len(self.processing_history)
        
        # Calculate average processing time
        total_time = sum(
            claim.get('processing_time', 0) 
            for claim in self.processing_history
        )
        avg_time = total_time / total_claims if total_claims > 0 else 0.0
        
        # Count decisions by type
        decisions_breakdown = {}
        for claim in self.processing_history:
            decision = claim.get('decision', 'UNKNOWN')
            decisions_breakdown[decision] = decisions_breakdown.get(decision, 0) + 1
        
        # Calculate total estimated value
        total_value = sum(
            claim.get('estimated_amount', 0)
            for claim in self.processing_history
        )
        
        return {
            'total_claims_processed': total_claims,
            'average_processing_time_seconds': round(avg_time, 2),
            'decisions_breakdown': decisions_breakdown,
            'total_estimated_value': total_value
        }


async def main():
    """
    Example main function demonstrating claim processing.
    """
    print("Insurance Claim Automation System")
    print("=" * 80)
    
    # Initialize orchestrator
    orchestrator = ClaimOrchestrator()
    
    # Sample claim data
    sample_claim = {
        'claim_id': 'CLM-2024-12345',
        'policy_number': 'POL-54321',
        'policyholder_name': 'Rajesh Kumar',
        'incident_date': '2024-12-01',
        'incident_type': 'Auto Accident',
        'description': 'Vehicle was rear-ended at a traffic signal causing significant damage to the rear bumper, trunk, and tail lights. The impact was severe and the car is not drivable. Police report was filed at the scene.',
        'location': 'MG Road, Bangalore',
        'email': 'rajesh.kumar@example.com',
        'phone': '+91-9876543210',
        'estimated_amount': 150000,
        'supporting_documents': {
            'photos': ['photo1.jpg', 'photo2.jpg'],
            'police_report': 'report_12345.pdf',
            'witnesses': ['witness1@example.com']
        }
    }
    
    # Process the claim
    result = await orchestrator.process_claim(sample_claim)
    
    # Display results
    print("\n" + "=" * 80)
    print("PROCESSING RESULTS")
    print("=" * 80)
    print(f"Claim ID:          {result['claim_id']}")
    print(f"Decision:          {result['decision']}")
    print(f"Confidence:        {result['confidence'] * 100:.1f}%")
    print(f"Estimated Amount:  ₹{result.get('estimated_amount', 0):,}")
    print(f"Processing Time:   {result['processing_time']}s")
    print(f"\nRecommendation:")
    print(f"  {result['recommendation']}")
    
    if result.get('notes'):
        print(f"\nNotes:")
        for note in result['notes']:
            print(f"  • {note}")
    
    print(f"\nNext Steps:")
    for step in result.get('next_steps', []):
        print(f"  {step}")
    
    # Display statistics
    print("\n" + "=" * 80)
    print("PROCESSING STATISTICS")
    print("=" * 80)
    stats = orchestrator.get_processing_stats()
    print(f"Total Claims Processed:  {stats['total_claims_processed']}")
    print(f"Average Processing Time: {stats['average_processing_time_seconds']}s")
    print(f"Total Estimated Value:   ₹{stats['total_estimated_value']:,}")
    print(f"\nDecisions Breakdown:")
    for decision, count in stats['decisions_breakdown'].items():
        print(f"  {decision}: {count}")


if __name__ == "__main__":
    asyncio.run(main())
