"""
Report Generator Utility for Insurance Claims
Generates detailed text reports for claim analysis results.
"""

import os
from datetime import datetime
from typing import Dict, Any, Optional


async def generate_report(results: Dict[str, Any]) -> str:
    """
    Generate a detailed text report for claim analysis results.
    
    Args:
        results: Dictionary containing complete claim analysis results with keys:
                - claim_id: Claim identifier
                - timestamp: Processing timestamp
                - processing_time: Time taken to process (seconds)
                - status: Processing status
                - validation: Data validation results
                - severity: Damage severity analysis
                - fraud: Fraud detection results
                - estimation: Cost estimation results
                - recommendation: Final recommendation
                - confidence: Overall confidence score
    
    Returns:
        String path to the generated report file
    
    Raises:
        Exception: If report generation fails (caught and logged)
    
    Note:
        Creates data/reports/ directory if it doesn't exist.
        Report filename format: {claim_id}_report_{timestamp}.txt
    """
    try:
        # Create reports directory if it doesn't exist
        reports_dir = 'data/reports'
        os.makedirs(reports_dir, exist_ok=True)
        
        # Extract basic information
        claim_id = results.get('claim_id', 'UNKNOWN')
        timestamp = results.get('timestamp', datetime.now().isoformat())
        processing_time = results.get('processing_time', 0)
        status = results.get('status', 'UNKNOWN')
        
        # Generate filename with timestamp
        file_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{claim_id}_report_{file_timestamp}.txt"
        filepath = os.path.join(reports_dir, filename)
        
        # Build report content
        report_lines = []
        
        # Header
        report_lines.extend(_generate_header(
            claim_id, timestamp, status, processing_time
        ))
        
        # Data Validation Section
        if 'validation' in results:
            report_lines.extend(_generate_validation_section(results['validation']))
        
        # Damage Severity Section
        if 'severity' in results:
            report_lines.extend(_generate_severity_section(results['severity']))
        
        # Fraud Detection Section
        if 'fraud' in results:
            report_lines.extend(_generate_fraud_section(results['fraud']))
        
        # Cost Estimation Section
        if 'estimation' in results:
            report_lines.extend(_generate_estimation_section(results['estimation']))
        
        # Final Recommendation Section
        report_lines.extend(_generate_recommendation_section(results))
        
        # Footer
        report_lines.extend(_generate_footer())
        
        # Write report to file
        report_content = '\n'.join(report_lines)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"Report generated successfully: {filepath}")
        return filepath
    
    except Exception as e:
        print(f"ERROR: Failed to generate report: {str(e)}")
        # Return empty string on error
        return ""


def _generate_header(
    claim_id: str,
    timestamp: str,
    status: str,
    processing_time: float
) -> list:
    """Generate report header section."""
    lines = [
        "=" * 80,
        "INSURANCE CLAIM ANALYSIS REPORT",
        "=" * 80,
        "",
        f"Claim ID:         {claim_id}",
        f"Generated:        {timestamp}",
        f"Status:           {status}",
        f"Processing Time:  {processing_time:.2f} seconds",
        "",
        "=" * 80,
        ""
    ]
    return lines


def _generate_validation_section(validation: Dict[str, Any]) -> list:
    """Generate data validation section."""
    lines = [
        "DATA VALIDATION",
        "-" * 80,
        ""
    ]
    
    is_valid = validation.get('is_valid', False)
    confidence = validation.get('confidence', 0.0)
    completeness = validation.get('completeness_score', 0.0)
    quality = validation.get('data_quality_score', 0.0)
    
    lines.append(f"Validation Status:    {'PASSED' if is_valid else 'FAILED'}")
    lines.append(f"Confidence:           {confidence * 100:.1f}%")
    lines.append(f"Completeness Score:   {completeness * 100:.1f}%")
    lines.append(f"Data Quality Score:   {quality * 100:.1f}%")
    lines.append("")
    
    # Missing fields
    missing_fields = validation.get('missing_fields', [])
    if missing_fields:
        lines.append("Missing Required Fields:")
        for field in missing_fields:
            lines.append(f"  • {field}")
        lines.append("")
    
    # Validation issues
    validation_issues = validation.get('validation_issues', [])
    if validation_issues:
        lines.append("Validation Issues:")
        for issue in validation_issues:
            lines.append(f"  • {issue}")
        lines.append("")
    
    # Warnings
    warnings = validation.get('warnings', [])
    if warnings:
        lines.append("Warnings:")
        for warning in warnings:
            lines.append(f"  • {warning}")
        lines.append("")
    
    if not missing_fields and not validation_issues and not warnings:
        lines.append("No issues detected.")
        lines.append("")
    
    lines.append("")
    return lines


def _generate_severity_section(severity: Dict[str, Any]) -> list:
    """Generate damage severity analysis section."""
    lines = [
        "DAMAGE SEVERITY ANALYSIS",
        "-" * 80,
        ""
    ]
    
    severity_level = severity.get('severity_level', 'UNKNOWN')
    severity_score = severity.get('severity_score', 0.0)
    urgency = severity.get('urgency', 'STANDARD')
    has_injuries = severity.get('has_injuries', False)
    timeline = severity.get('estimated_timeline_days', (0, 0))
    requires_inspection = severity.get('requires_inspection', False)
    confidence = severity.get('confidence', 0.0)
    
    lines.append(f"Severity Level:       {severity_level}")
    lines.append(f"Severity Score:       {severity_score:.2f} / 10.0")
    lines.append(f"Urgency:              {urgency}")
    lines.append(f"Injuries Reported:    {'YES' if has_injuries else 'NO'}")
    lines.append(f"Timeline Estimate:    {timeline[0]}-{timeline[1]} days")
    lines.append(f"Inspection Required:  {'YES' if requires_inspection else 'NO'}")
    lines.append(f"Confidence:           {confidence * 100:.1f}%")
    lines.append("")
    
    # Keywords detected
    keywords_detected = severity.get('keywords_detected', {})
    if any(keywords_detected.values()):
        lines.append("Keywords Detected:")
        for level, keywords in keywords_detected.items():
            if keywords:
                lines.append(f"  {level}: {', '.join(keywords)}")
        lines.append("")
    
    # Reasoning
    reasoning = severity.get('reasoning', '')
    if reasoning:
        lines.append("Analysis Reasoning:")
        lines.append(f"  {reasoning}")
        lines.append("")
    
    lines.append("")
    return lines


def _generate_fraud_section(fraud: Dict[str, Any]) -> list:
    """Generate fraud detection section."""
    lines = [
        "FRAUD DETECTION ANALYSIS",
        "-" * 80,
        ""
    ]
    
    is_duplicate = fraud.get('is_duplicate', False)
    fraud_risk_score = fraud.get('fraud_risk_score', 0)
    fraud_risk_level = fraud.get('fraud_risk_level', 'LOW')
    requires_investigation = fraud.get('requires_investigation', False)
    confidence = fraud.get('confidence', 0.0)
    
    lines.append(f"Duplicate Claim:      {'YES - REJECT' if is_duplicate else 'NO'}")
    lines.append(f"Fraud Risk Score:     {fraud_risk_score} / 100")
    lines.append(f"Fraud Risk Level:     {fraud_risk_level}")
    lines.append(f"Investigation Needed: {'YES' if requires_investigation else 'NO'}")
    lines.append(f"Confidence:           {confidence * 100:.1f}%")
    lines.append("")
    
    # Duplicate claim IDs
    duplicate_ids = fraud.get('duplicate_claim_ids', [])
    if duplicate_ids:
        lines.append("Duplicate of Claims:")
        for claim_id in duplicate_ids:
            lines.append(f"  • {claim_id}")
        lines.append("")
    
    # Similar claims
    similar_claims = fraud.get('similar_claims', [])
    if similar_claims:
        lines.append("Similar Claims Found:")
        for claim in similar_claims:
            lines.append(
                f"  • {claim['claim_id']} "
                f"(Similarity: {claim['similarity_score']}%)"
            )
        lines.append("")
    
    # Fraud indicators
    fraud_indicators = fraud.get('fraud_indicators', [])
    if fraud_indicators:
        lines.append("Fraud Indicators:")
        for indicator in fraud_indicators:
            severity = indicator.get('severity', 'UNKNOWN')
            indicator_type = indicator.get('type', 'UNKNOWN')
            description = indicator.get('description', '')
            lines.append(f"  • [{severity}] {indicator_type}: {description}")
        lines.append("")
    
    # Temporal risk factors
    temporal_factors = fraud.get('temporal_risk_factors', [])
    if temporal_factors:
        lines.append("Temporal Risk Factors:")
        for factor in temporal_factors:
            factor_type = factor.get('type', 'UNKNOWN')
            description = factor.get('description', '')
            lines.append(f"  • {factor_type}: {description}")
        lines.append("")
    
    # Recommendation
    recommendation = fraud.get('recommendation', '')
    if recommendation:
        lines.append(f"Fraud Analysis Recommendation: {recommendation}")
        lines.append("")
    
    lines.append("")
    return lines


def _generate_estimation_section(estimation: Dict[str, Any]) -> list:
    """Generate cost estimation section."""
    lines = [
        "COST ESTIMATION",
        "-" * 80,
        ""
    ]
    
    estimated_amount = estimation.get('estimated_amount', 0)
    amount_range = estimation.get('range', (0, 0))
    currency = estimation.get('currency', 'INR')
    requires_approval = estimation.get('requires_adjuster_approval', False)
    confidence = estimation.get('confidence', 0.0)
    total_adjustment = estimation.get('total_adjustment_percentage', 0.0)
    
    lines.append(f"Estimated Amount:     {currency} {estimated_amount:,}")
    lines.append(f"Estimate Range:       {currency} {amount_range[0]:,} - {currency} {amount_range[1]:,}")
    lines.append(f"Adjuster Approval:    {'REQUIRED' if requires_approval else 'Not Required'}")
    lines.append(f"Confidence:           {confidence * 100:.1f}%")
    lines.append(f"Total Adjustment:     {total_adjustment:+.2f}%")
    lines.append("")
    
    # Cost breakdown
    breakdown = estimation.get('breakdown', {})
    if breakdown:
        lines.append("Cost Breakdown:")
        for category, amount in breakdown.items():
            lines.append(f"  • {category.replace('_', ' ').title()}: {currency} {amount:,}")
        lines.append("")
    
    # Adjustment factors
    adjustment_factors = estimation.get('adjustment_factors', [])
    if adjustment_factors:
        lines.append("Adjustment Factors Applied:")
        for factor in adjustment_factors:
            factor_name = factor.get('factor', 'Unknown')
            adjustment = factor.get('adjustment_percentage', 0.0)
            impact = factor.get('impact_level', 'UNKNOWN')
            lines.append(f"  • {factor_name}: {adjustment:+.1f}% [{impact}]")
        lines.append("")
    
    # Explanation
    explanation = estimation.get('explanation', '')
    if explanation:
        lines.append("Estimation Explanation:")
        for line in explanation.split('. '):
            if line.strip():
                lines.append(f"  {line.strip()}.")
        lines.append("")
    
    lines.append("")
    return lines


def _generate_recommendation_section(results: Dict[str, Any]) -> list:
    """Generate final recommendation section."""
    lines = [
        "FINAL RECOMMENDATION",
        "-" * 80,
        ""
    ]
    
    decision = results.get('decision', 'PENDING')
    recommendation = results.get('recommendation', 'No recommendation available')
    confidence = results.get('confidence', 0.0)
    
    lines.append(f"Decision:             {decision}")
    lines.append(f"Overall Confidence:   {confidence * 100:.1f}%")
    lines.append("")
    lines.append("Recommendation:")
    lines.append(f"  {recommendation}")
    lines.append("")
    
    # Next steps
    lines.append("Next Steps:")
    
    # Determine next steps based on decision
    if decision == 'APPROVED':
        lines.append("  1. Process payment according to estimated amount")
        lines.append("  2. Send approval notification to policyholder")
        lines.append("  3. Close claim file")
    elif decision == 'REJECTED':
        lines.append("  1. Send rejection notification to policyholder")
        lines.append("  2. Document rejection reason")
        lines.append("  3. Close claim file")
    elif decision == 'REVIEW':
        lines.append("  1. Assign to senior adjuster for manual review")
        lines.append("  2. Request additional documentation if needed")
        lines.append("  3. Schedule inspection if required")
        lines.append("  4. Re-evaluate after review")
    else:
        lines.append("  1. Review analysis results")
        lines.append("  2. Make final decision")
        lines.append("  3. Take appropriate action")
    
    lines.append("")
    lines.append("")
    return lines


def _generate_footer() -> list:
    """Generate report footer."""
    lines = [
        "=" * 80,
        "END OF REPORT",
        "=" * 80,
        "",
        "This report was automatically generated by the Insurance Claim Automation System.",
        f"Report generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        ""
    ]
    return lines
