# CPI Scrape - Inflation Data Scraper

A Python-based web scraping project that collects inflation data from various sources to track how inflation has changed over time.

## Overview

This repository contains tools to scrape and analyze inflation data from multiple sources including:
- **FRED (Federal Reserve Economic Data)** - US Consumer Price Index
- **BLS (Bureau of Labor Statistics)** - US inflation statistics
- **World Bank** - Global inflation data

## Features

- Scrapes inflation data from multiple authoritative sources
- Saves data in both JSON and CSV formats
- Extensible architecture for adding new data sources
- Respectful web scraping with proper headers and rate limiting

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd CPI_Scrape
```

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the scraper:
```bash
python scraper.py
```

The script will:
1. Scrape data from available sources
2. Save individual source data to `data/` directory
3. Create a combined dataset with all collected data

Output files will be saved in the `data/` directory:
- `fred_cpi.json` / `fred_cpi.csv`
- `bls_cpi.json` / `bls_cpi.csv`
- `world_bank_inflation.json` / `world_bank_inflation.csv`
- `combined_inflation_data.json` / `combined_inflation_data.csv`

## Project Structure

```
CPI_Scrape/
├── scraper.py          # Main scraping script
├── requirements.txt    # Python dependencies
├── README.md          # This file
├── .gitignore         # Git ignore rules
└── data/              # Output directory for scraped data
```

## API Keys

Some data sources (like FRED) may require API keys for production use. The current implementation uses demo keys where possible. For production use:

1. Register for API keys at the respective data source websites
2. Store keys in environment variables or a `.env` file (not committed to git)
3. Update the scraper to use your API keys

## Data Sources

### FRED (Federal Reserve Economic Data)
- **API**: https://api.stlouisfed.org/
- **Documentation**: https://fred.stlouisfed.org/docs/api/
- **Free API key**: Available after registration

### Bureau of Labor Statistics
- **Website**: https://www.bls.gov/cpi/
- **API**: https://www.bls.gov/developers/api_signature_v2.htm

### World Bank
- **API**: https://datahelpdesk.worldbank.org/
- **Documentation**: https://data.worldbank.org/developers

## Contributing

Feel free to add new data sources or improve existing scrapers. When adding new sources:

1. Create a new method in the `InflationScraper` class
2. Follow the existing pattern for error handling and data formatting
3. Update this README with the new source information

## License

This project is open source and available for educational and research purposes.

## Notes

- Always respect website terms of service and robots.txt
- Implement rate limiting to avoid overwhelming servers
- Some sources may require API keys for production use
- Data formats may change over time, requiring scraper updates
