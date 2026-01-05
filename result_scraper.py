import csv
import time
import os
import threading
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import json

# --- CONFIGURATION ---
CSV_FILE = "beu_results.csv"
SUBJECT_MAP_FILE = "subject_map.json"


def get_user_config():
    """Interactively gets scraping configuration from the user."""
    print("\n--- BEU Result Scraper Configuration ---")
    target_url = input("Enter Result Page Link: ").strip()

    batches = []

    # 1. Regular Batch
    print("\n[Regular Batch]")
    start_reg = input("Enter Starting Registration No: ").strip()
    end_reg = input("Enter Ending Registration No: ").strip()
    batches.append({"Name": "Regular", "Start": start_reg, "End": end_reg})

    # 2. Lateral Entry
    has_lateral = input(
        "\nDo you have Lateral Entry students? (y/n): ").strip().lower()
    if has_lateral == 'y':
        print("\n[Lateral Entry]")
        lat_start = input("Enter Starting Registration No (Lateral): ").strip()
        lat_end = input("Enter Ending Registration No (Lateral): ").strip()
        batches.append(
            {"Name": "Lateral Entry", "Start": lat_start, "End": lat_end})

    return target_url, batches


def setup_driver(headless=True):
    """Sets up the Chrome WebDriver."""
    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36")
    chrome_options.add_argument("--log-level=3")

    print("Initializing Browser...")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

# --- RESULT SCRAPER CLASS (For GUI and CLI) ---


class ResultScraper:
    def __init__(self, log_callback=None, stop_event=None):
        self.log_callback = log_callback
        self.stop_event = stop_event
        self.driver = None
        self.subject_map = self.load_subject_map()  # Load map on init

    def log(self, message, end="\n"):
        msg = f"{message}{end}" if end != "\n" else message
        if self.log_callback:
            self.log_callback(msg.strip())
        else:
            print(message, end=end, flush=True)

    def load_subject_map(self):
        if os.path.exists(SUBJECT_MAP_FILE):
            try:
                with open(SUBJECT_MAP_FILE, 'r') as f:
                    return json.load(f)
            except BaseException:
                return {}
        return {}

    def save_subject_map(self):
        try:
            with open(SUBJECT_MAP_FILE, 'w') as f:
                json.dump(self.subject_map, f, indent=4)
        except Exception as e:
            self.log(f"[WARN] Could not save subject map: {e}")

    def scrape_result(self, driver, reg_no, target_url, branch_name=""):
        """Scrapes data for a single registration number."""
        try:
            driver.get(target_url)

            # 1. Enter Registration Number
            try:
                input_field = WebDriverWait(driver, 20).until(
                    EC.element_to_be_clickable((By.ID, "reg"))
                )
                input_field.clear()
                input_field.send_keys(reg_no)
            except BaseException:
                return {"Registration No": reg_no, "Status": "Input Error"}

            # 2. Click Submit
            try:
                submit_btn = driver.find_element(
                    By.CLASS_NAME, "btn-outline-dark")
                submit_btn.click()
            except BaseException:
                try:
                    submit_btn = driver.find_element(
                        By.XPATH, "//button[@type='submit']")
                    submit_btn.click()
                except BaseException:
                    return {
                        "Registration No": reg_no,
                        "Status": "Button Error"}

            # 3. Wait for content
            found = False
            start_time = time.time()
            timeout = 10

            while time.time() - start_time < timeout:
                try:
                    table_els = driver.find_elements(
                        By.CLASS_NAME, "cutumtableBasicDetails")
                    if table_els:
                        if reg_no in table_els[0].text:
                            found = True
                            break
                except BaseException:
                    pass

                try:
                    body_text = driver.find_element(By.TAG_NAME, "body").text
                    if "Record not found" in body_text:
                        return {
                            "Registration No": reg_no,
                            "Status": "Not Found"}
                except BaseException:
                    pass

                time.sleep(0.5)

            if not found:
                return {"Registration No": reg_no, "Status": "Error/Timeout"}

            if found:
                # 4. Extract Data
                try:
                    # Basic Details
                    basic_table = driver.find_element(
                        By.CLASS_NAME, "cutumtableBasicDetails")
                    rows = basic_table.find_elements(By.TAG_NAME, "tr")

                    name = "N/A"
                    father_name = "N/A"
                    mother_name = "N/A"
                    college_name = "N/A"
                    course_name = "B.Tech"
                    semester = "N/A"
                    exam_month_year = "N/A"

                    for row in rows:
                        text = row.text
                        cells = row.find_elements(By.TAG_NAME, "td")

                        if "Student Name" in text and len(cells) > 1:
                            name = cells[1].text.strip()

                        if "Father's Name" in text:
                            for i, cell in enumerate(cells):
                                if "Father's Name" in cell.text and i + \
                                        1 < len(cells):
                                    father_name = cells[i + 1].text.strip()
                                    break

                        if "Mother's Name" in text:
                            for i, cell in enumerate(cells):
                                if "Mother's Name" in cell.text and i + \
                                        1 < len(cells):
                                    mother_name = cells[i + 1].text.strip()
                                    break

                        if "College Name" in text and len(cells) > 1:
                            for i, cell in enumerate(cells):
                                if "College Name" in cell.text and i + \
                                        1 < len(cells):
                                    college_name = cells[i + 1].text.strip()
                                    break

                        if "Course Name" in text and len(cells) > 1:
                            for i, cell in enumerate(cells):
                                if "Course Name" in cell.text and i + \
                                        1 < len(cells):
                                    course_name = cells[i + 1].text.strip()
                                    break

                    # Try to extract Semester and Exam details from page
                    # header/title
                    try:
                        # Look for semester info in page elements
                        page_text = driver.find_element(
                            By.TAG_NAME, "body").text

                        # Try to find semester pattern (e.g., "5th Semester",
                        # "V Semester", etc.)
                        import re
                        sem_match = re.search(
                            r'(\d+)(?:st|nd|rd|th)?\s*Semester', page_text, re.IGNORECASE)
                        if sem_match:
                            semester = sem_match.group(1)

                        # Try to find exam month/year (e.g., "July/2025",
                        # "Examination, 2024")
                        exam_match = re.search(
                            r'Examination[,\s]+(\d{4})', page_text)
                        if exam_match:
                            exam_month_year = exam_match.group(1)
                            # Try to find month too
                            month_match = re.search(
                                r'(January|February|March|April|May|June|July|August|September|October|November|December)[/\s]*(\d{4})',
                                page_text)
                            if month_match:
                                exam_month_year = f"{month_match.group(1)}/{month_match.group(2)}"
                    except BaseException:
                        pass

                    remarks = "N/A"
                    try:
                        remarks_els = driver.find_elements(
                            By.XPATH, "//p[contains(@class, 'border-dark')]")
                        for el in remarks_els:
                            if "PASS" in el.text or "FAIL" in el.text:
                                remarks = el.text.strip()
                                break
                    except BaseException:
                        pass

                    if "Remarks:" in remarks:
                        remarks = remarks.replace("Remarks:", "").strip()

                    result_data = {
                        "Registration No": reg_no,
                        "Branch": branch_name,
                        "Name": name,
                        "Father Name": father_name,
                        "Mother Name": mother_name,
                        "College Name": college_name,
                        "Course Name": course_name,
                        "Semester": semester,
                        "Exam Month/Year": exam_month_year,
                        "Result": remarks,
                        "Status": "Found"
                    }

                    # --- 1. Extract SGPA and Cur. CGPA ---
                    try:
                        tables = driver.find_elements(By.TAG_NAME, "table")
                        for table in tables:
                            txt = table.text
                            if "SGPA" in txt and "Cur. CGPA" in txt:
                                rows = table.find_elements(By.TAG_NAME, "tr")
                                if len(rows) >= 2:
                                    header_cells = rows[0].find_elements(
                                        By.XPATH, "./*")
                                    value_cells = rows[1].find_elements(
                                        By.XPATH, "./*")

                                    if value_cells:
                                        result_data["Cur. CGPA"] = value_cells[-1].text.strip()

                                    valid_headers = [
                                        "I",
                                        "II",
                                        "III",
                                        "IV",
                                        "V",
                                        "VI",
                                        "VII",
                                        "VIII",
                                        "1",
                                        "2",
                                        "3",
                                        "4",
                                        "5",
                                        "6",
                                        "7",
                                        "8"]

                                    # Collect ALL SGPAs
                                    found_sgpa = False
                                    for idx, cell in enumerate(header_cells):
                                        h_txt = cell.text.strip().upper()
                                        if h_txt in valid_headers and idx < len(
                                                value_cells):
                                            val = value_cells[idx].text.strip()
                                            if val and val != "-" and val.upper() != "N/A":
                                                result_data[f"SGPA_{h_txt}"] = val
                                                # Keep latest as main SGPA
                                                result_data["SGPA"] = val
                                                found_sgpa = True

                                    if not found_sgpa and len(
                                            value_cells) >= 2:
                                        # Fallback
                                        val = value_cells[-2].text.strip()
                                        if val and val != "-":
                                            result_data["SGPA"] = val

                                break
                    except Exception as e:
                        print(f"SGPA Extract Error: {e}")

                    # --- 2. Extract Theory/Practical Subject Marks ---
                    try:
                        tables = driver.find_elements(By.TAG_NAME, "table")
                        for table in tables:
                            # Loose match to catch both theory and practical or
                            # combined tables
                            if ("Subject Name" in table.text or "Subject Code" in table.text) and "Total" in table.text:
                                rows = table.find_elements(By.TAG_NAME, "tr")
                                for row in rows:
                                    cells = row.find_elements(
                                        By.TAG_NAME, "td")
                                    if len(cells) >= 5:
                                        sub_code = cells[0].text.strip()
                                        sub_name = cells[1].text.strip()

                                        # Skip Headers
                                        if "Subject Code" in sub_code or "Subject Name" in sub_name:
                                            continue

                                        # Extract Details
                                        # Standard: Code(0), Name(1), ESE(2),
                                        # IA(3), Total(4), Grade(5), Credit(6)
                                        ese = cells[2].text.strip() if len(
                                            cells) > 2 else "-"
                                        ia = cells[3].text.strip() if len(
                                            cells) > 3 else "-"
                                        total = cells[4].text.strip()
                                        grade = cells[5].text.strip() if len(
                                            cells) > 5 else "-"
                                        credit = cells[6].text.strip() if len(
                                            cells) > 6 else "-"

                                        if sub_code:
                                            # Store Total in main key for
                                            # existing analytics compatibility
                                            result_data[sub_code] = total

                                            # Store Details
                                            result_data[f"{sub_code}_ESE"] = ese
                                            result_data[f"{sub_code}_IA"] = ia
                                            result_data[f"{sub_code}_Grade"] = grade
                                            result_data[f"{sub_code}_Credit"] = credit

                                            # Dynamic Map Update
                                            # Filter out generic place holders
                                            # if scraper reads them
                                            if sub_name and sub_code not in self.subject_map:
                                                if "Subject Name" not in sub_name:
                                                    self.subject_map[sub_code] = sub_name
                    except Exception as e:
                        print(f"Subject Marks Extract Error: {e}")

                    self.save_subject_map()
                    return result_data

                except Exception as e:
                    return {
                        "Registration No": reg_no,
                        "Status": f"Parse Error: {e}"}

        except Exception as e:
            return {"Registration No": reg_no, "Status": f"Error: {e}"}

    def run(self, target_url, batches, headless=True):
        if not target_url:
            self.log("[ERROR] No URL provided.")
            return

        driver = setup_driver(headless)

        self.log(f"Starting scrape for {len(batches)} batches...")
        self.log(f"Saving results to: {CSV_FILE}")
        if not headless:
            self.log("Browser window should open. DO NOT CLOSE IT.")

        headers = None

        try:
            for batch in batches:
                if self.stop_event and self.stop_event.is_set():
                    self.log("[STOPPED] Scraping stopped by user.")
                    break

                try:
                    start_id = int(batch["Start"])
                    end_id = int(batch["End"])
                except ValueError:
                    self.log(
                        f"[ERROR] Invalid range for batch {batch['Name']}")
                    continue

                batch_name = batch["Name"]
                self.log(
                    f"\n--- Processing Batch: {batch_name} ({start_id} to {end_id}) ---")

                for i in range(start_id, end_id + 1):
                    if self.stop_event and self.stop_event.is_set():
                        self.log("[STOPPED] Scraping stopped by user.")
                        return

                    reg_no = str(i)
                    self.log(f"Processing {reg_no}...", end=" ")

                    branch_name = batch.get('Branch', '')
                    data = self.scrape_result(
                        driver, reg_no, target_url, branch_name)

                    if data['Status'] == 'Found':
                        self.log(f"[Found] {data.get('Name', '')}")

                        csv_data = data.copy()
                        if 'Status' in csv_data:
                            del csv_data['Status']

                        current_keys = list(csv_data.keys())

                        if headers is None:
                            headers = current_keys
                            attempts = 0
                            while attempts < 3:
                                try:
                                    with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
                                        writer = csv.DictWriter(
                                            f, fieldnames=headers)
                                        writer.writeheader()
                                        writer.writerow(csv_data)
                                    break
                                except PermissionError:
                                    self.log(
                                        f"\n[ERROR] Permission denied: '{CSV_FILE}' is open. Retrying...")
                                    time.sleep(2)
                                    attempts += 1
                        else:
                            new_cols = [
                                k for k in current_keys if k not in headers]
                            if new_cols:
                                self.log(
                                    f" [New Subjects: {new_cols}]", end="")
                                headers.extend(new_cols)
                                existing_rows = []
                                if os.path.exists(CSV_FILE):
                                    attempts = 0
                                    while attempts < 3:
                                        try:
                                            with open(CSV_FILE, 'r', newline='', encoding='utf-8') as f:
                                                reader = csv.DictReader(f)
                                                existing_rows = list(reader)
                                            break
                                        except PermissionError:
                                            time.sleep(1)
                                            attempts += 1

                                attempts = 0
                                while attempts < 3:
                                    try:
                                        with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
                                            writer = csv.DictWriter(
                                                f, fieldnames=headers)
                                            writer.writeheader()
                                            writer.writerows(existing_rows)
                                            writer.writerow(csv_data)
                                        break
                                    except PermissionError:
                                        self.log(
                                            f"\n[ERROR] Permission denied. Retrying...")
                                        time.sleep(2)
                                        attempts += 1
                            else:
                                attempts = 0
                                while attempts < 3:
                                    try:
                                        with open(CSV_FILE, 'a', newline='', encoding='utf-8') as f:
                                            writer = csv.DictWriter(
                                                f, fieldnames=headers, extrasaction='ignore')
                                            writer.writerow(csv_data)
                                        break
                                    except PermissionError:
                                        self.log(
                                            f"\n[ERROR] Permission denied. Retrying...")
                                        time.sleep(2)
                                        attempts += 1
                    else:
                        self.log(f"[{data['Status']}]")

                    time.sleep(0.5)

        finally:
            self.log("Closing browser...")
            driver.quit()
            self.log(f"\nScraping complete. Data saved to {CSV_FILE}")


def main():
    target_url, batches = get_user_config()
    scraper = ResultScraper()
    scraper.run(target_url, batches, headless=True)


if __name__ == "__main__":
    main()
