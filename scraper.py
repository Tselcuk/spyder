#!/usr/bin/env python3
"""
Inflation Data Scraper

This script scrapes inflation data from various sources to track
how inflation has changed over time.
"""

import requests
from bs4 import BeautifulSoup
import json
import csv
from datetime import datetime
import time
import os
from typing import Dict, List, Optional


class InflationScraper:
    """Scraper for collecting inflation data from various sources."""
    
    def __init__(self, output_dir: str = "data"):
        """Initialize the scraper with output directory."""
        self.output_dir = output_dir
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
    
    def scrape_fred_cpi(self) -> Optional[List[Dict]]:
        """
        Scrape CPI data from FRED (Federal Reserve Economic Data).
        Note: FRED has an API, but this demonstrates web scraping.
        """
        print("Scraping FRED CPI data...")
        # FRED API endpoint (free, no key required for basic data)
        # Using API is more reliable than scraping, but we'll include both approaches
        url = "https://api.stlouisfed.org/fred/series/observations"
        params = {
            'series_id': 'CPIAUCSL',  # Consumer Price Index for All Urban Consumers
            'api_key': 'demo_key',  # Replace with actual API key for production
            'file_type': 'json',
            'limit': 1000
        }
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                observations = data.get('observations', [])
                
                results = []
                for obs in observations:
                    if obs.get('value') != '.':
                        results.append({
                            'date': obs.get('date'),
                            'value': float(obs.get('value', 0)),
                            'source': 'FRED'
                        })
                
                print(f"Retrieved {len(results)} data points from FRED")
                return results
        except Exception as e:
            print(f"Error scraping FRED: {e}")
            return None
    
    def scrape_bls_cpi(self) -> Optional[List[Dict]]:
        """
        Scrape CPI data from Bureau of Labor Statistics.
        This is a placeholder - BLS website structure may vary.
        """
        print("Scraping BLS CPI data...")
        # BLS has a public API at https://www.bls.gov/developers/api_signature_v2.htm
        # For web scraping, we'd need to parse their HTML tables
        url = "https://www.bls.gov/cpi/"
        
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                # BLS website structure would need to be analyzed for actual scraping
                # This is a template structure
                print("BLS scraping would require specific page analysis")
                return []
        except Exception as e:
            print(f"Error scraping BLS: {e}")
            return None
    
    def scrape_world_bank_inflation(self) -> Optional[List[Dict]]:
        """
        Scrape inflation data from World Bank.
        World Bank has an API at https://datahelpdesk.worldbank.org/
        """
        print("Scraping World Bank inflation data...")
        # World Bank API endpoint
        url = "https://api.worldbank.org/v2/country/all/indicator/FP.CPI.TOTL.ZG"
        params = {
            'format': 'json',
            'per_page': 1000,
            'date': '2010:2024'
        }
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if len(data) > 1:
                    results = []
                    for entry in data[1]:
                        results.append({
                            'date': entry.get('date'),
                            'value': entry.get('value'),
                            'country': entry.get('country', {}).get('value', 'Unknown'),
                            'source': 'World Bank'
                        })
                    
                    print(f"Retrieved {len(results)} data points from World Bank")
                    return results
        except Exception as e:
            print(f"Error scraping World Bank: {e}")
            return None
    
    def save_data(self, data: List[Dict], filename: str):
        """Save scraped data to JSON and CSV files."""
        if not data:
            print(f"No data to save for {filename}")
            return
        
        # Save as JSON
        json_path = os.path.join(self.output_dir, f"{filename}.json")
        with open(json_path, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Saved JSON data to {json_path}")
        
        # Save as CSV
        csv_path = os.path.join(self.output_dir, f"{filename}.csv")
        if data:
            fieldnames = data[0].keys()
            with open(csv_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            print(f"Saved CSV data to {csv_path}")
    
    def run_all_scrapers(self):
        """Run all available scrapers and save the data."""
        print("=" * 50)
        print("Starting Inflation Data Scraping")
        print("=" * 50)
        
        all_data = []
        
        # Scrape from different sources
        fred_data = self.scrape_fred_cpi()
        if fred_data:
            self.save_data(fred_data, "fred_cpi")
            all_data.extend(fred_data)
        
        bls_data = self.scrape_bls_cpi()
        if bls_data:
            self.save_data(bls_data, "bls_cpi")
            all_data.extend(bls_data)
        
        wb_data = self.scrape_world_bank_inflation()
        if wb_data:
            self.save_data(wb_data, "world_bank_inflation")
            all_data.extend(wb_data)
        
        # Save combined data
        if all_data:
            self.save_data(all_data, "combined_inflation_data")
        
        print("=" * 50)
        print(f"Scraping complete! Total data points: {len(all_data)}")
        print("=" * 50)
        
        return all_data


def main():
    """Main entry point for the scraper."""
    scraper = InflationScraper()
    scraper.run_all_scrapers()


if __name__ == "__main__":
    main()
