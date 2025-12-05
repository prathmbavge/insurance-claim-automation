"""
Email Sender Utility for Insurance Claims
Sends notification emails to adjusters with claim analysis results.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from typing import Dict, Optional, Any


async def send_adjuster_email(
    results: Dict[str, Any],
    report_path: Optional[str] = None
) -> bool:
    """
    Send email notification to adjuster with claim analysis results.
    
    Args:
        results: Dictionary containing claim analysis results with keys:
                - claim_id: Claim identifier
                - decision: Processing decision
                - estimated_amount: Estimated settlement amount
                - severity_level: Damage severity level
                - fraud_risk_level: Fraud risk assessment
                - confidence: Overall confidence score (0-1)
                - recommendation: Processing recommendation with notes
        report_path: Optional path to PDF report file to attach
    
    Returns:
        Boolean indicating if email was sent successfully
    
    Environment Variables Required:
        - SMTP_SERVER: SMTP server address (default: smtp.gmail.com)
        - SMTP_PORT: SMTP server port (default: 587)
        - SENDER_EMAIL: Email address to send from
        - SENDER_PASSWORD: Password for sender email
        - ADJUSTER_EMAIL: Email address of adjuster to notify
    
    Note:
        If SENDER_PASSWORD is not set, function will print a warning
        and return False without raising an exception.
    """
    try:
        # Get SMTP configuration from environment
        smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        sender_email = os.getenv('SENDER_EMAIL')
        sender_password = os.getenv('SENDER_PASSWORD')
        adjuster_email = os.getenv('ADJUSTER_EMAIL')
        
        # Validate required configuration
        if not sender_password:
            print("WARNING: SENDER_PASSWORD not set. Email notification skipped.")
            return False
        
        if not sender_email:
            print("WARNING: SENDER_EMAIL not set. Email notification skipped.")
            return False
        
        if not adjuster_email:
            print("WARNING: ADJUSTER_EMAIL not set. Email notification skipped.")
            return False
        
        # Extract claim information
        claim_id = results.get('claim_id', 'UNKNOWN')
        decision = results.get('decision', 'PENDING')
        estimated_amount = results.get('estimated_amount', 0)
        severity_level = results.get('severity_level', 'UNKNOWN')
        fraud_risk_level = results.get('fraud_risk_level', 'UNKNOWN')
        confidence = results.get('confidence', 0.0)
        recommendation = results.get('recommendation', '')
        
        # Create email message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = adjuster_email
        msg['Subject'] = f"REVIEW REQUIRED: Claim {claim_id}"
        
        # Format estimated amount with commas and rupee symbol
        formatted_amount = f"₹{estimated_amount:,}" if estimated_amount else "Not calculated"
        
        # Format confidence as percentage
        confidence_pct = f"{confidence * 100:.1f}%" if confidence else "N/A"
        
        # Parse recommendation for bullet points
        recommendation_notes = _parse_recommendation_notes(recommendation)
        
        # Create email body
        body = f"""
Claim Analysis Review Required

CLAIM DETAILS:
--------------
Claim ID: {claim_id}
Decision: {decision}
Estimated Amount: {formatted_amount}
Severity Level: {severity_level}
Fraud Risk: {fraud_risk_level}
Confidence: {confidence_pct}

RECOMMENDATION:
---------------
{recommendation}

{recommendation_notes}

Please review this claim and take appropriate action.

---
This is an automated notification from the Insurance Claim Automation System.
"""
        
        # Attach body as plain text
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach PDF report if provided
        if report_path and os.path.exists(report_path):
            try:
                with open(report_path, 'rb') as f:
                    pdf_attachment = MIMEApplication(f.read(), _subtype='pdf')
                    pdf_attachment.add_header(
                        'Content-Disposition',
                        'attachment',
                        filename=os.path.basename(report_path)
                    )
                    msg.attach(pdf_attachment)
            except Exception as e:
                print(f"WARNING: Could not attach PDF report: {str(e)}")
        
        # Send email
        try:
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()  # Enable TLS encryption
                server.login(sender_email, sender_password)
                server.send_message(msg)
            
            print(f"Email notification sent successfully to {adjuster_email}")
            return True
            
        except smtplib.SMTPAuthenticationError:
            print("ERROR: SMTP authentication failed. Check SENDER_EMAIL and SENDER_PASSWORD.")
            return False
        
        except smtplib.SMTPException as e:
            print(f"ERROR: SMTP error occurred: {str(e)}")
            return False
        
        except Exception as e:
            print(f"ERROR: Failed to send email: {str(e)}")
            return False
    
    except Exception as e:
        print(f"ERROR: Unexpected error in send_adjuster_email: {str(e)}")
        return False


def _parse_recommendation_notes(recommendation: str) -> str:
    """
    Parse recommendation text and format as bullet points.
    
    Args:
        recommendation: Recommendation text
    
    Returns:
        Formatted bullet points string
    """
    if not recommendation:
        return ""
    
    # Split by common delimiters
    sentences = recommendation.replace('. ', '.\n').split('\n')
    
    # Filter out empty lines and format as bullets
    notes = []
    for sentence in sentences:
        sentence = sentence.strip()
        if sentence and len(sentence) > 10:
            notes.append(f"  • {sentence}")
    
    if notes:
        return "KEY POINTS:\n" + "\n".join(notes)
    
    return ""
