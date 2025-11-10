#!/usr/bin/env python3

import os
import json
import sys
import argparse
import requests
from dotenv import load_dotenv

def create_rubric_from_file(json_file_path):
    """
    Create a rubric in a Canvas course using data from a JSON file.
    Uses requests library to make direct API calls for better JSON format control.
    Configuration loaded from .env file.
    
    Args:
        json_file_path (str): Path to the JSON file containing rubric data
    """
    
    # Load environment variables from .env file
    load_dotenv()
    
    # Get configuration from environment variables
    canvas_url = os.getenv('CANVAS_URL')
    canvas_token = os.getenv('CANVAS_API_TOKEN')
    course_id = os.getenv('CANVAS_COURSE_ID')
    
    # Validate required environment variables
    if not canvas_url:
        raise ValueError("CANVAS_URL environment variable is not set in .env file")
    if not canvas_token:
        raise ValueError("CANVAS_API_TOKEN environment variable is not set in .env file")
    if not course_id:
        raise ValueError("CANVAS_COURSE_ID environment variable is not set in .env file")
    
    # Convert course_id to integer
    try:
        course_id = int(course_id)
    except ValueError:
        raise ValueError("CANVAS_COURSE_ID must be a valid integer")
    
    # Construct API endpoint URL
    # Remove trailing slash from canvas_url if present
    canvas_url = canvas_url.rstrip('/')
    api_url = f"{canvas_url}/api/v1/courses/{course_id}/rubrics"
    
    # Set up headers
    headers = {
        'Authorization': f'Bearer {canvas_token}',
        'Content-Type': 'application/json'
    }
    
    try:
        # Read the JSON file
        with open(json_file_path, 'r', encoding='utf-8') as file:
            rubric_data = json.load(file)
        
        print(f"Loaded rubric data from: {json_file_path}")
        print(f"Making API request to: {api_url}")
        
        # Make the API request using requests (same as your curl command)
        response = requests.post(
            api_url,
            headers=headers,
            json=rubric_data,  # This sends the JSON data exactly as it is in the file
            timeout=30
        )
        
        # Check if request was successful
        if response.status_code == 200 or response.status_code == 201:
            result = response.json()
            
            # Extract rubric information from response
            if 'rubric' in result:
                rubric_info = result['rubric']
                print(f"✅ Successfully created rubric!")
                print(f"   Rubric ID: {rubric_info.get('id', 'N/A')}")
                print(f"   Rubric URL: {canvas_url}/courses/{course_id}/rubrics/{rubric_info.get('id', 'N/A')}")                
                print(f"   Title: {rubric_info.get('title', 'N/A')}")
                print(f"   Points Possible: {rubric_info.get('points_possible', 'N/A')}")
            else:
                print(f"✅ Successfully created rubric!")
                print(f"   Response: {json.dumps(result, indent=2)}")
            
            return result
            
        else:
            print(f"❌ Error creating rubric:")
            print(f"   Status Code: {response.status_code}")
            print(f"   Response: {response.text}")
            
            # Try to parse error message if it's JSON
            try:
                error_data = response.json()
                if 'errors' in error_data:
                    for error in error_data['errors']:
                        print(f"   Error: {error}")
            except json.JSONDecodeError:
                pass  # Response wasn't JSON, already printed the raw text
            
            return None
        
    except FileNotFoundError:
        print(f"❌ Error: Could not find file '{json_file_path}'")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON in file '{json_file_path}': {e}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Error making API request: {e}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None

def main():
    # Set up command line argument parsing
    parser = argparse.ArgumentParser(
        description="Create a rubric in Canvas from a JSON file using direct API calls",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python canvas_rubric_script.py rubric.json
  python canvas_rubric_script.py /path/to/my_rubric.json
  python canvas_rubric_script.py ./rubrics/assignment1_rubric.json

Notes:
  - This script uses the requests library to make direct API calls to Canvas
  - Your JSON file should contain the rubric data in the exact format expected by Canvas
  - Make sure your .env file contains CANVAS_URL, CANVAS_API_TOKEN, and CANVAS_COURSE_ID
        """
    )
    parser.add_argument(
        'json_file',
        help='Path to the JSON file containing rubric data'
    )
    
    # Parse command line arguments
    args = parser.parse_args()
    
    # Validate that the file exists
    if not os.path.isfile(args.json_file):
        print(f"❌ Error: File '{args.json_file}' does not exist.")
        sys.exit(1)
    
    print(f"🚀 Creating rubric from file: {args.json_file}")
    
    # Create the rubric
    result = create_rubric_from_file(args.json_file)
    
    if result:
        print("\n🎉 Rubric creation completed successfully!")
    else:
        print("\n💥 Rubric creation failed.")
        sys.exit(1)

if __name__ == "__main__":
    main()