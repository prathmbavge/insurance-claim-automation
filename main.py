"""
Insurance Claim Automation System - CLI Interface
Command-line interface for processing insurance claims.
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime
from typing import Dict, Any, List

from agents.orchestrator import ClaimOrchestrator


# ANSI Color Codes
class Colors:
    """ANSI color codes for terminal output."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'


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


def print_progress(current: int, total: int, message: str = "") -> None:
    """Print progress indicator."""
    percentage = (current / total) * 100 if total > 0 else 0
    bar_length = 40
    filled = int(bar_length * current / total) if total > 0 else 0
    bar = '█' * filled + '░' * (bar_length - filled)
    print(f"\r{Colors.CYAN}[{bar}] {percentage:.0f}% ({current}/{total}) {message}{Colors.RESET}", end='', flush=True)
    if current == total:
        print()  # New line when complete


def load_claim_from_file(filepath: str) -> Dict[str, Any]:
    """
    Load and parse claim data from JSON file.
    
    Args:
        filepath: Path to JSON file containing claim data
    
    Returns:
        Dictionary with claim data
    
    Raises:
        FileNotFoundError: If file doesn't exist
        json.JSONDecodeError: If file contains invalid JSON
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            claim_data = json.load(f)
        print_success(f"Loaded claim from: {filepath}")
        return claim_data
    
    except FileNotFoundError:
        print_error(f"File not found: {filepath}")
        print_info("Please check the file path and try again.")
        raise
    
    except json.JSONDecodeError as e:
        print_error(f"Invalid JSON in file {filepath}")
        print_info(f"JSON Error: {str(e)}")
        print_info("Please ensure the file contains valid JSON format.")
        raise
    
    except Exception as e:
        print_error(f"Failed to load claim file: {str(e)}")
        raise


def save_results(results: Dict[str, Any], output_dir: str = "data/processed") -> str:
    """
    Save processing results to JSON file.
    
    Args:
        results: Processing results dictionary
        output_dir: Directory to save results (default: data/processed)
    
    Returns:
        Filename of saved results
    """
    try:
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate filename
        claim_id = results.get('claim_id', 'UNKNOWN')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{claim_id}_{timestamp}.json"
        filepath = os.path.join(output_dir, filename)
        
        # Save results
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print_success(f"Results saved to: {filepath}")
        return filename
    
    except Exception as e:
        print_warning(f"Failed to save results: {str(e)}")
        return ""


async def process_single_claim(filepath: str, save_output: bool = True) -> Dict[str, Any]:
    """
    Process a single claim from file.
    
    Args:
        filepath: Path to claim JSON file
        save_output: Whether to save results to file
    
    Returns:
        Processing results dictionary
    """
    try:
        # Load claim data
        claim_data = load_claim_from_file(filepath)
        
        # Create orchestrator and process claim
        orchestrator = ClaimOrchestrator()
        results = await orchestrator.process_claim(claim_data)
        
        # Print summary
        print_results_summary(results)
        
        # Save results
        if save_output:
            save_results(results)
        
        return results
    
    except Exception as e:
        print_error(f"Failed to process claim: {str(e)}")
        print_info("Please check the claim data format and try again.")
        return {}


async def process_batch(directory: str, save_output: bool = True) -> List[Dict[str, Any]]:
    """
    Process all claims in a directory.
    
    Args:
        directory: Directory containing claim JSON files
        save_output: Whether to save results to files
    
    Returns:
        List of processing results
    """
    try:
        # Find all JSON files
        json_files = [
            f for f in os.listdir(directory)
            if f.endswith('.json')
        ]
        
        if not json_files:
            print_warning(f"No JSON files found in: {directory}")
            print_info("Please add .json claim files to the directory and try again.")
            return []
        
        print_info(f"\nFound {len(json_files)} claim file(s) to process")
        print(f"{Colors.BOLD}{'='*80}{Colors.RESET}")
        
        # Process each claim
        orchestrator = ClaimOrchestrator()
        all_results = []
        successful = 0
        failed = 0
        
        for i, filename in enumerate(json_files, 1):
            filepath = os.path.join(directory, filename)
            
            # Show progress
            print_progress(i - 1, len(json_files), f"Processing {filename}...")
            
            print(f"\n{Colors.BOLD}[{i}/{len(json_files)}] Processing: {filename}{Colors.RESET}")
            print("-" * 80)
            
            try:
                claim_data = load_claim_from_file(filepath)
                results = await orchestrator.process_claim(claim_data)
                all_results.append(results)
                successful += 1
                
                # Save results
                if save_output:
                    save_results(results)
                
            except Exception as e:
                print_error(f"Failed to process {filename}: {str(e)}")
                failed += 1
                continue
        
        # Complete progress bar
        print_progress(len(json_files), len(json_files), "Complete!")
        
        # Print batch statistics
        print(f"\n{Colors.BOLD}{'='*80}")
        print("BATCH PROCESSING STATISTICS")
        print(f"{'='*80}{Colors.RESET}")
        
        stats = orchestrator.get_processing_stats()
        
        print(f"\n{Colors.CYAN}Processing Summary:{Colors.RESET}")
        print(f"  Total Claims:          {len(json_files)}")
        print(f"  {Colors.GREEN}Successful:{Colors.RESET}            {successful}")
        print(f"  {Colors.RED}Failed:{Colors.RESET}                {failed}")
        print(f"  Average Time:          {stats['average_processing_time_seconds']}s")
        print(f"  Total Estimated Value: ₹{stats['total_estimated_value']:,}")
        
        print(f"\n{Colors.CYAN}Decisions Breakdown:{Colors.RESET}")
        for decision, count in stats['decisions_breakdown'].items():
            if decision == 'APPROVE':
                color = Colors.GREEN
            elif decision == 'REJECT':
                color = Colors.RED
            else:
                color = Colors.YELLOW
            print(f"  {color}{decision}:{Colors.RESET} {count}")
        
        # Print summary table
        if all_results:
            print(f"\n{Colors.CYAN}Claims Summary Table:{Colors.RESET}")
            print(f"{Colors.BOLD}{'─'*80}{Colors.RESET}")
            print(f"{'Claim ID':<20} {'Decision':<15} {'Amount':<15} {'Time':<10}")
            print(f"{Colors.BOLD}{'─'*80}{Colors.RESET}")
            
            for result in all_results:
                claim_id = result.get('claim_id', 'N/A')
                decision = result.get('decision', 'N/A')
                amount = result.get('estimated_amount', 0)
                proc_time = result.get('processing_time', 0)
                
                # Color code decision
                if decision == 'APPROVE':
                    decision_colored = f"{Colors.GREEN}{decision}{Colors.RESET}"
                elif decision == 'REJECT':
                    decision_colored = f"{Colors.RED}{decision}{Colors.RESET}"
                else:
                    decision_colored = f"{Colors.YELLOW}{decision}{Colors.RESET}"
                
                amount_str = f"₹{amount:,}" if amount else "N/A"
                print(f"{claim_id:<20} {decision_colored:<24} {amount_str:<15} {proc_time}s")
            
            print(f"{Colors.BOLD}{'─'*80}{Colors.RESET}")
        
        return all_results
    
    except FileNotFoundError:
        print_error(f"Directory not found: {directory}")
        print_info("Please check the directory path and try again.")
        return []
    except Exception as e:
        print_error(f"Batch processing failed: {str(e)}")
        return []


async def run_demo(save_output: bool = True) -> None:
    """
    Run demo with sample claims.
    
    Args:
        save_output: Whether to save results to files
    """
    print(f"\n{Colors.BOLD}{'='*80}")
    print("INSURANCE CLAIM AUTOMATION SYSTEM - DEMO MODE")
    print(f"{'='*80}{Colors.RESET}")
    
    # Sample claims
    sample_claims = [
        {
            'claim_id': 'CLM-2024-00101',
            'policy_number': 'POL-54321',
            'policyholder_name': 'Priya Sharma',
            'incident_date': '2024-12-01',
            'incident_type': 'Auto Accident',
            'description': 'Vehicle was rear-ended at traffic signal causing major damage to rear bumper, trunk, and tail lights. The impact was severe and airbags deployed. Driver sustained minor injuries and was taken to hospital for evaluation. Police report filed at scene.',
            'location': 'MG Road, Bangalore',
            'email': 'priya.sharma@example.com',
            'phone': '+91-9876543210',
            'estimated_amount': 180000,
            'supporting_documents': {
                'photos': ['photo1.jpg', 'photo2.jpg', 'photo3.jpg'],
                'police_report': 'report_101.pdf',
                'witnesses': ['witness1@example.com']
            }
        },
        {
            'claim_id': 'CLM-2024-00102',
            'policy_number': 'POL-98765',
            'policyholder_name': 'Amit Patel',
            'incident_date': '2024-11-28',
            'incident_type': 'Theft',
            'description': 'Vehicle stolen from parking lot overnight. Total loss. Immediate payment required urgently.',
            'location': 'Andheri, Mumbai',
            'email': 'amit.patel@example.com',
            'estimated_amount': 500000,
            'supporting_documents': {
                'police_report': 'report_102.pdf'
            }
        },
        {
            'claim_id': 'CLM-2024-00103',
            'policy_number': 'POL-11223',
            'policyholder_name': 'Sunita Reddy',
            'incident_date': '2024-12-03',
            'incident_type': 'Property Damage',
            'description': 'Minor water leak from ceiling caused slight damage to living room carpet and one wall. Damage is cosmetic and superficial.',
            'location': 'Jubilee Hills, Hyderabad',
            'email': 'sunita.reddy@example.com',
            'phone': '+91-9123456789',
            'estimated_amount': 25000,
            'supporting_documents': {
                'photos': ['photo1.jpg', 'photo2.jpg']
            }
        }
    ]
    
    # Process each sample claim
    orchestrator = ClaimOrchestrator()
    
    for i, claim_data in enumerate(sample_claims, 1):
        print(f"\n{Colors.BOLD}{'='*80}")
        print(f"DEMO CLAIM {i}/{len(sample_claims)}")
        print(f"{'='*80}{Colors.RESET}")
        
        results = await orchestrator.process_claim(claim_data)
        print_results_summary(results)
        
        if save_output:
            save_results(results)
    
    # Print final statistics
    print(f"\n{Colors.BOLD}{'='*80}")
    print("DEMO STATISTICS")
    print(f"{'='*80}{Colors.RESET}")
    
    stats = orchestrator.get_processing_stats()
    print(f"\n{Colors.CYAN}Processing Summary:{Colors.RESET}")
    print(f"  Total Claims Processed:  {stats['total_claims_processed']}")
    print(f"  Average Processing Time: {stats['average_processing_time_seconds']}s")
    print(f"  Total Estimated Value:   ₹{stats['total_estimated_value']:,}")
    
    print(f"\n{Colors.CYAN}Decisions Breakdown:{Colors.RESET}")
    for decision, count in stats['decisions_breakdown'].items():
        if decision == 'APPROVE':
            color = Colors.GREEN
        elif decision == 'REJECT':
            color = Colors.RED
        else:
            color = Colors.YELLOW
        print(f"  {color}{decision}:{Colors.RESET} {count}")
    
    print(f"\n{Colors.BOLD}{'='*80}")
    print_success("Demo completed successfully!")
    print(f"{'='*80}{Colors.RESET}")


def print_results_summary(results: Dict[str, Any]) -> None:
    """
    Print formatted summary of processing results.
    
    Args:
        results: Processing results dictionary
    """
    print(f"\n{Colors.BOLD}{'='*80}")
    print("CLAIM PROCESSING SUMMARY")
    print(f"{'='*80}{Colors.RESET}")
    
    # Basic information
    claim_id = results.get('claim_id', 'UNKNOWN')
    status = results.get('status', 'UNKNOWN')
    processing_time = results.get('processing_time', 0)
    
    print(f"Claim ID:         {claim_id}")
    print(f"Status:           {status}")
    print(f"Processing Time:  {processing_time}s")
    print()
    
    # Decision and confidence
    decision = results.get('decision', 'UNKNOWN')
    confidence = results.get('confidence', 0.0)
    
    # Color code decision
    if decision == 'APPROVE':
        print(f"Decision:         {Colors.GREEN}{decision}{Colors.RESET}")
    elif decision == 'REJECT':
        print(f"Decision:         {Colors.RED}{decision}{Colors.RESET}")
    else:
        print(f"Decision:         {Colors.YELLOW}{decision}{Colors.RESET}")
    
    print(f"Confidence:       {confidence * 100:.1f}%")
    print()
    
    # Estimated amount
    estimated_amount = results.get('estimated_amount', 0)
    if estimated_amount:
        print(f"Estimated Amount: ₹{estimated_amount:,}")
        print()
    
    # Severity and fraud risk
    severity_level = results.get('severity_level', 'N/A')
    fraud_risk_level = results.get('fraud_risk_level', 'N/A')
    
    print(f"Severity Level:   {severity_level}")
    print(f"Fraud Risk:       {fraud_risk_level}")
    print()
    
    # Notes
    notes = results.get('notes', [])
    if notes:
        print("Notes:")
        for note in notes:
            print(f"  • {note}")
        print()
    
    # Next steps (top 3)
    next_steps = results.get('next_steps', [])
    if next_steps:
        print("Next Steps:")
        for step in next_steps[:3]:
            print(f"  1. {step}")
        if len(next_steps) > 3:
            print(f"  ... and {len(next_steps) - 3} more")
        print()
    
    print("=" * 80)


def main():
    """
    Main CLI function with argument parsing.
    """
    parser = argparse.ArgumentParser(
        description='Insurance Claim Automation System - Process insurance claims automatically',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Process a single claim:
    python main.py --claim data/sample_claims/claim1.json
  
  Process all claims in a directory:
    python main.py --batch data/sample_claims/
  
  Run demo with sample claims:
    python main.py --demo
  
  Process without saving results:
    python main.py --demo --no-save
        """
    )
    
    # Add arguments
    parser.add_argument(
        '--claim',
        type=str,
        help='Path to single claim JSON file to process'
    )
    
    parser.add_argument(
        '--batch',
        type=str,
        help='Directory containing multiple claim JSON files to process'
    )
    
    parser.add_argument(
        '--demo',
        action='store_true',
        help='Run demo mode with sample claims'
    )
    
    parser.add_argument(
        '--no-save',
        action='store_true',
        help='Do not save results to files'
    )
    
    args = parser.parse_args()
    
    # Validate that at least one action is specified
    if not any([args.claim, args.batch, args.demo]):
        parser.print_help()
        print(f"\n{Colors.RED}✗ ERROR: Please specify one of: --claim, --batch, or --demo{Colors.RESET}")
        print_info("Example: python main.py --demo")
        return
    
    # Determine save output flag
    save_output = not args.no_save
    
    try:
        # Process based on arguments
        if args.demo:
            asyncio.run(run_demo(save_output))
        
        elif args.claim:
            # Validate file exists
            if not os.path.exists(args.claim):
                print_error(f"File not found: {args.claim}")
                print_info("Please check the file path and try again.")
                print_info("Example: python main.py --claim data/sample_claims/claim1.json")
                return
            
            # Validate file extension
            if not args.claim.endswith('.json'):
                print_error(f"Invalid file type: {args.claim}")
                print_info("Please provide a JSON file (.json extension)")
                return
            
            asyncio.run(process_single_claim(args.claim, save_output))
        
        elif args.batch:
            # Validate directory exists
            if not os.path.exists(args.batch):
                print_error(f"Directory not found: {args.batch}")
                print_info("Please check the directory path and try again.")
                print_info("Example: python main.py --batch data/sample_claims/")
                return
            
            # Validate it's a directory
            if not os.path.isdir(args.batch):
                print_error(f"Not a directory: {args.batch}")
                print_info("Please provide a directory path, not a file.")
                return
            
            asyncio.run(process_batch(args.batch, save_output))
    
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}⚠ Processing interrupted by user{Colors.RESET}")
        print_info("Partial results may have been saved.")
    
    except Exception as e:
        print(f"\n{Colors.RED}✗ FATAL ERROR: {str(e)}{Colors.RESET}")
        print_info("Please check the error details below:")
        import traceback
        traceback.print_exc()
        print_info("\nIf the problem persists, please check:")
        print("  1. All required files are present")
        print("  2. JSON files are properly formatted")
        print("  3. Python dependencies are installed (pip install -r requirements.txt)")


if __name__ == "__main__":
    main()
