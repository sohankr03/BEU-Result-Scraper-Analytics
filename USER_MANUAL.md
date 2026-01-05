# BEU Scrapper - User Manual

## Introduction

**BEU Scrapper Pro** is a desktop application designed to help colleges and students scrape, analyze, and manage result data from Bihar Engineering University (BEU). It negates the need for checking results one by one, allowing for bulk data extraction and analytics.

---

## 1. Installation

### Prerequisites

- **Windows OS** (Recommended)
- **Python 3.10+** [Download Here](https://www.python.org/downloads/)
- **Google Chrome** (Latest Version)

### Setup Steps

1.  **Download/Clone the Project**:
    Extract the folder to any location on your computer.

2.  **Run the App**:
    Double-click **`run_app.bat`**.
    _This script will automatically install all necessary libraries and open the application._

    _(Advanced Users: You can still run `pip install -r requirements.txt` manually if you prefer.)_

---

## 2. Using the Application

Run the application by double-clicking `app_gui.py` or running this command:

```bash
python app_gui.py
```

### Tab 1: Scraper

This is where you fetch the results.

1.  **Result URL**:

    - Go to the [BEU Results Site](http://beu-bih.ac.in).
    - Open the specific result page for your semester.
    - Copy the `Result Page Link` (the URL in the browser bar) and paste it into the **Result URL** box in the app.

2.  **Headless Mode**:

    - **OFF** (Default): You will see the Chrome window open and load pages. Good for verifying it's working.
    - **ON**: Runs in the background (faster).

3.  **Branches Configuration**:

    - Click **+ Add Branch**.
    - **Branch**: Enter branch name (e.g., `CSE`, `ECE`).
    - **Start RegNo**: The first registration number of the batch (e.g., `221001`).
    - **End RegNo**: The last registration number (e.g., `221060`).
    - **Lateral Entry**: If you have lateral students (LE), check the box and enter their range.
      _You can add multiple branches to scrape them all in one go._

4.  **Start Scraping**:
    - Click the green **START SCRAPING** button.
    - The **Logs** box will show progress (e.g., "Processing 221001... Found").
    - **Stop**: Click STOP at any time to pause/cancel.

> **Data Storage**: Results are automatically saved to `beu_results.csv` and `subject_map.json` in the project folder.

---

### Tab 2: Insights & Analytics

This is where you view and analyze the scraped data.

1.  **Refresh**:

    - Click **Refresh** to load the latest data from the CSV file.
    - The top dashboard updates with **Total**, **Passed**, **Failed**, and **Pass %**.

2.  **Search & Filter**:

    - **Search**: Type a name or registration number.
    - **Filter**: Select "PASS" or "FAIL" from the dropdown.
    - **Min CGPA**: Enter a number (e.g., `8.0`) to see students above that CGPA.
    - Click **Apply Filters** to update the list.

3.  **Charts**:

    - **Pass/Fail (Pie)**: Visual breakdown of performance.
    - **SGPA Dist (Bar)**: Histogram of grade ranges (<6, 6-7, 7-8, etc.).

4.  **Student List**:

    - The table shows Rank, Name, RegNo, CGPA, SGPA, and Status.
    - **View Marksheet**: Click the **View** button next to any student to open their detailed marksheet.

5.  **Marksheet View**:

    - Shows personal details, Theory/Practical marks tables, and SGPA history.
    - **Print / Download**: Click to generate a printable HTML/PDF version of the marksheet.

6.  **Print List**:
    - Click **Print List** (top right) to generate a printable summary list of the currently filtered students (useful for notice boards).

---

## 3. Troubleshooting

### "Chrome version mismatch"

If scraping fails immediately, your Chrome browser might have updated.

- **Fix**: Run `pip install --upgrade webdriver-manager`. The app tries to handle this automatically, but a manual upgrade ensures compatibility.

### "Permission Denied: beu_results.csv"

- This happens if you have the CSV file open in Excel while scraping.
- **Fix**: Close the CSV file and try again.

### "No Data Found"

- Check if the **Registration Number Range** is correct.
- Ensure the **Result URL** is the direct link to the exam page (where you enter the RegNo).

---

## Technical Support

For bugs or feature requests, please contact the developer or open an issue on the GitHub repository.

---

## Disclaimer

**This tool is developed for educational purposes only.**  
The developer is not responsible for any misuse of this tool. Users must strictly adhere to the guidelines and terms of service of Bihar Engineering University (BEU). This software is intended to automate legitimate data retrieval for personal use and should not be used to overload university servers or violate any IT policies.
