# BEU Scrapper Pro

**BEU Scrapper Pro** is a comprehensive desktop application designed to scrape, analyze, and manage student results from [Bihar Engineering University (BEU)](https://beu-bih.ac.in). It provides an intuitive GUI for fetching results in bulk and generating detailed analytics.

## Features

- **Bulk Scraping**: Scrape results for entire batches/branches by specifying registration number ranges.
- **Smart Sorting**:
  - Sort by **Registration No** (handles mixed Regular/Lateral batches correctly).
  - Sort by Rank or Branch.
- **Professional UI**:
  - Modern dark-themed interface with footer attribution.
  - Headless mode enabled by default for seamless scraping.
- **Data Analytics**:
  - **SGPA/CGPA Distribution**: Visual charts for performance analysis.
  - **Pass/Fail Statistics**: Real-time summary of batch performance.
  - **Subject-wise Analysis**: Average marks and performance metrics per subject.
- **Report Generation**:
  - **PDF Reports**: Export summary reports with charts.
  - **Marksheet Printing**: specific formats used by the university.
- **Search & Filter**: Advanced filtering by name, registration number, status (Pass/Fail), and CGPA.

## Installation

1.  **Clone the repository**:

    ```bash
    git clone https://github.com/yourusername/beu-scrapper-pro.git
    cd beu-scrapper-pro
    ```

2.  **Install Dependencies**:
    Ensure you have Python installed. Then run:
    ```bash
    pip install -r requirements.txt
    ```

## Documentation

**[> Read the Full User Manual Here <](USER_MANUAL.md)**

Please check `USER_MANUAL.md` for detailed step-by-step instructions, troubleshooting, and configuration guides.

- `app_gui.py`: Main application entry point (GUI).
- `result_scraper.py`: Core logic for Selenium-based scraping.
- `analytics.py`: Data processing engine using Pandas.
- `subject_map.json`: Stores mappings of Subject Codes to Subject Names.

## Requirements

- Python 3.x
- Google Chrome (installed system-wide for Selenium)

## Disclaimer

**This tool is developed for educational purposes only.**  
The developer is not responsible for any misuse of this tool. Users must strictly adhere to the guidelines and terms of service of Bihar Engineering University (BEU). This project generates traffic to university servers; use responsibly and ethically.
