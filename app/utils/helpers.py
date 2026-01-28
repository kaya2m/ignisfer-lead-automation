import csv
import json
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path


def export_to_csv(data: List[Dict[str, Any]], filename: str) -> str:
    """Export data to CSV file"""
    if not data:
        return ""
    
    filepath = Path(filename)
    
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        if data:
            fieldnames = data[0].keys()
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
    
    return str(filepath)


def export_to_json(data: List[Dict[str, Any]], filename: str) -> str:
    """Export data to JSON file"""
    filepath = Path(filename)
    
    with open(filepath, 'w', encoding='utf-8') as jsonfile:
        json.dump(data, jsonfile, ensure_ascii=False, indent=2, default=str)
    
    return str(filepath)


def format_timestamp(dt: datetime) -> str:
    """Format datetime for display"""
    if dt:
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    return ""


def generate_filename(prefix: str, extension: str = "csv") -> str:
    """Generate timestamped filename"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}.{extension}"