#!/usr/bin/env python3
"""
Hyper-Personalized Wealth Report Agent
Main entry point for the wealth management system
"""

import os
import sys
from pathlib import Path
from app.graph import wealth_management_app

def load_csv_data(file_path: str) -> str:
    """Load CSV data from file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        print(f"Error: CSV file not found at {file_path}")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading CSV file: {e}")
        sys.exit(1)

def save_report(report: str, output_path: str = "output/wealth_report.md"):
    """Save the generated report to a file"""
    try:
        # Create output directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as file:
            file.write(report)
        
        print(f"Report saved to: {output_path}")
    except Exception as e:
        print(f"Error saving report: {e}")

def main():
    """Main function to run the wealth management agent"""
    
    # Check if API key is set
    if not os.getenv("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY environment variable not set.")
        print("Please create a .env file with your Google API key.")
        print("See .env.template for the required format.")
        sys.exit(1)
    
    # Default CSV file path - using user's actual data file
    default_csv_path = "Agent1_fixed (1).csv"
    
    # Get CSV file path from command line argument or use default
    if len(sys.argv) > 1:
        csv_path = sys.argv[1]
    else:
        csv_path = default_csv_path
        print(f"Using default CSV file: {csv_path}")
    
    # Load CSV data
    print("Loading client data...")
    csv_data = load_csv_data(csv_path)
    
    # Initialize the agent state
    initial_state = {
        "user_data": csv_data,
        "profile": {},
        "analysis": "",
        "risks": [],
        "tax_opportunities": [],
        "compliance_notes": [],
        "synthesis": "",
        "final_report": "",
        "messages": []
    }
    
    print("Starting wealth management analysis...")
    print("=" * 50)
    
    try:
        # Run the wealth management graph
        final_state = wealth_management_app.invoke(initial_state)
        
        print("=" * 50)
        print("Analysis complete!")
        
        # Save the final report
        if final_state.get("final_report"):
            save_report(final_state["final_report"])
            
            # Also print a summary
            print("\n" + "=" * 50)
            print("WEALTH MANAGEMENT REPORT SUMMARY")
            print("=" * 50)
            print(final_state["final_report"][:500] + "...")
            print("\nFull report saved to output/wealth_report.md")
        else:
            print("Error: No final report generated")
            
    except Exception as e:
        print(f"Error running wealth management analysis: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
