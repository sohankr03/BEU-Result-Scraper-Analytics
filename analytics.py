import pandas as pd
import os
import json


class AnalyticsEngine:
    def __init__(self, csv_path):
        self.csv_path = csv_path
        self.df = None
        self.subject_map = {}
        self.load_data()
        self.load_subject_map()

    def load_subject_map(self):
        map_path = os.path.join(
            os.path.dirname(
                self.csv_path),
            "subject_map.json")
        if os.path.exists(map_path):
            try:
                with open(map_path, 'r') as f:
                    self.subject_map = json.load(f)
                # print(f"DEBUG: Loaded subject map from {map_path} with {len(self.subject_map)} entries")
            except Exception as e:
                print(f"DEBUG: Failed to load subject map: {e}")

    def load_data(self):
        """Loads data from CSV if it exists."""
        if os.path.exists(self.csv_path):
            try:
                self.df = pd.read_csv(self.csv_path)
                self.df.columns = self.df.columns.str.strip()

                # Column Normalization
                rename_map = {
                    'Registration No': 'RegNo',
                    'Result': 'Remarks',
                    'Cur. CGPA': 'CGPA'
                }
                self.df.rename(columns=rename_map, inplace=True)

                # Ensure critical columns exist
                if 'RegNo' not in self.df.columns and 'Registration No' in self.df.columns:
                    self.df['RegNo'] = self.df['Registration No']  # fallback

                # Ensure numeric columns are strictly numeric
                if 'SGPA' in self.df.columns:
                    self.df['SGPA'] = pd.to_numeric(
                        self.df['SGPA'], errors='coerce')
                if 'CGPA' in self.df.columns:
                    self.df['CGPA'] = pd.to_numeric(
                        self.df['CGPA'], errors='coerce')

                # Data Cleaning
                if 'Remarks' in self.df.columns:
                    self.df['Remarks'] = self.df['Remarks'].fillna(
                        'UNKNOWN').astype(str)
                if 'Status' not in self.df.columns:
                    self.df['Status'] = 'Found'

                if 'RegNo' in self.df.columns:
                    self.df['RegNo'] = self.df['RegNo'].astype(str)

                # Calculate Global Rank
                # Based on CGPA descending. Method='min' gives shared ranks for ties (e.g. 1, 2, 2, 4) or 'dense' (1, 2, 2, 3)
                # Let's use 'min' for standard academic ranking
                if 'CGPA' in self.df.columns:
                    self.df['Rank'] = self.df['CGPA'].rank(
                        method='min', ascending=False)
                else:
                    self.df['Rank'] = 0

            except Exception as e:
                print(f"Error loading CSV: {e}")
                self.df = pd.DataFrame()
        else:
            self.df = pd.DataFrame()

# ... (rest of methods until get_student_marks) ...

    def get_student_marks(self, reg_no):
        """Returns subject marks with full details for a specific student."""
        if self.is_empty():
            return {}

        # Find row
        row = self.df[self.df['RegNo'].astype(str) == str(reg_no)]
        if row.empty:
            return {}

        row = row.iloc[0]

        # Identify subject columns
        # Filter out metadata AND suffix columns (_ESE, _IA etc) to find base
        # codes
        exclude_cols = [
            'RegNo',
            'Name',
            'Result',
            'Status',
            'Cur. CGPA',
            'SGPA',
            'Remarks',
            'Registration No',
            'CGPA',
            'Father Name',
            'College Name',
            'Mother Name',
            'Course Name',
            'Semester',
            'Exam Month/Year',
            'Branch',
            'Rank',
            'SNo']

        base_subject_cols = []
        for c in self.df.columns:
            if c not in exclude_cols:
                # If key has a suffix like _ESE, _IA, don't treat as base code
                if not any(
                    c.endswith(s) for s in [
                        '_ESE',
                        '_IA',
                        '_Grade',
                        '_Credit']) and not c.startswith('SGPA_'):
                    base_subject_cols.append(c)

        marks_data = {}
        for sub_code in base_subject_cols:
            total_val = row.get(sub_code, '-')

            # Filter condition: If total is NaN/null/- or if the key doesn't
            # exist meaningfully
            if pd.isna(total_val) or str(
                    total_val).lower() == 'nan' or str(total_val) == '-':
                continue

            marks_data[sub_code] = {
                'name': self.subject_map.get(sub_code, "Subject Name"),
                'total': total_val,
                'ese': row.get(f"{sub_code}_ESE", '-'),
                'ia': row.get(f"{sub_code}_IA", '-'),
                'grade': row.get(f"{sub_code}_Grade", '-'),
                'credit': row.get(f"{sub_code}_Credit", '-')
            }

        return marks_data

    def get_sgpa_history(self, reg_no):
        """Returns dictionary of SGPsem -> Value."""
        if self.is_empty():
            return {}
        row = self.df[self.df['RegNo'].astype(str) == str(reg_no)]
        if row.empty:
            return {}
        row = row.iloc[0]

        history = {}
        # Semesters I to VIII
        sems = [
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
        for s in sems:
            key = f"SGPA_{s}"
            if key in row and pd.notna(row[key]) and str(row[key]) != '-':
                history[s] = row[key]
        return history

    def refresh(self):
        self.load_data()
        self.load_subject_map()

    def load_subject_map(self):
        # Try finding map in csv directory
        paths_to_try = [
            os.path.join(os.path.dirname(self.csv_path), "subject_map.json"),
            "subject_map.json"  # Fallback to CWD
        ]

        for map_path in paths_to_try:
            if os.path.exists(map_path):
                try:
                    with open(map_path, 'r') as f:
                        # Update existing map instead of replacing to preserve
                        # any loaded keys
                        new_map = json.load(f)
                        self.subject_map.update(new_map)
                    # print(f"DEBUG: Loaded subject map from {map_path}")
                    break
                except Exception as e:
                    print(
                        f"DEBUG: Failed to load subject map from {map_path}: {e}")

    def is_empty(self):
        return self.df is None or self.df.empty

    def get_summary_metrics(self):
        """Returns Total Students, Pass Count, Fail Count, Pass Percentage."""
        if self.is_empty():
            return 0, 0, 0, 0.0

        total = len(self.df)

        # Robust filtering for Pass/Fail
        if 'Remarks' in self.df.columns:
            pass_count = self.df[self.df['Remarks'].str.contains(
                'PASS', case=False, na=False)].shape[0]
            fail_count = total - pass_count
        else:
            pass_count = 0
            fail_count = total

        pass_percent = (pass_count / total * 100) if total > 0 else 0.0

        return total, pass_count, fail_count, round(pass_percent, 2)

    def get_top_performers(self, n=5):
        """Returns top n students based on SGPA."""
        if self.is_empty() or 'SGPA' not in self.df.columns:
            return pd.DataFrame()

        # Sort by CGPA descending (User Request)
        if 'CGPA' in self.df.columns:
            sorted_df = self.df.sort_values(by='CGPA', ascending=False)
        else:
            sorted_df = self.df  # Fallback if CGPA missing

        return sorted_df.head(n)[['Name', 'RegNo', 'CGPA', 'SGPA', 'Remarks']]

    def get_sgpa_distribution(self):
        """Returns counts for SGPA ranges: <6, 6-7, 7-8, 8-9, 9+"""
        if self.is_empty() or 'SGPA' not in self.df.columns:
            return {}

        bins = [0, 6, 7, 8, 9, 10]
        labels = ['<6', '6-7', '7-8', '8-9', '9+']

        # Drop NaNs for calculation
        valid_sgpa = self.df['SGPA'].dropna()

        counts = pd.cut(valid_sgpa, bins=bins, labels=labels,
                        right=False).value_counts().sort_index()
        # Handle 10 explicitly if needed, but <10 usually covers it.
        # Actually right=False means [8, 9). 10 would be excluded.
        # Let's adjust bins to 10.1 or include_lowest

        # Better manual binning to be safe
        dist = {
            '< 6': len(valid_sgpa[valid_sgpa < 6]),
            '6 - 7': len(valid_sgpa[(valid_sgpa >= 6) & (valid_sgpa < 7)]),
            '7 - 8': len(valid_sgpa[(valid_sgpa >= 7) & (valid_sgpa < 8)]),
            '8 - 9': len(valid_sgpa[(valid_sgpa >= 8) & (valid_sgpa < 9)]),
            '9 +': len(valid_sgpa[valid_sgpa >= 9])
        }
        return dist

    def get_subject_averages(self):
        """Calculates average marks for each subject column."""
        if self.is_empty():
            return {}

        # Identify subject columns (exclude metadata and details)
        exclude_cols = [
            'RegNo',
            'Name',
            'Result',
            'Status',
            'Cur. CGPA',
            'SGPA',
            'Remarks',
            'Registration No',
            'CGPA',
            'Father Name',
            'College Name',
            'Mother Name',
            'Course Name',
            'Semester',
            'Exam Month/Year',
            'Branch']

        subject_cols = []
        for c in self.df.columns:
            if c not in exclude_cols:
                if not any(
                    c.endswith(s) for s in [
                        '_ESE',
                        '_IA',
                        '_Grade',
                        '_Credit']) and not c.startswith('SGPA_'):
                    subject_cols.append(c)

        avgs = {}
        for sub in subject_cols:
            # Convert to numeric, forcing errors to NaN, then drop NaNs
            vals = pd.to_numeric(self.df[sub], errors='coerce').dropna()
            if not vals.empty:
                avgs[sub] = round(vals.mean(), 2)

        # Sort by average descending
        return dict(
            sorted(
                avgs.items(),
                key=lambda item: item[1],
                reverse=True))

    def get_scatter_data(self):
        """Returns x (CGPA) and y (SGPA) lists for scatter plot."""
        if self.is_empty() or 'CGPA' not in self.df.columns or 'SGPA' not in self.df.columns:
            return [], []

        data = self.df[['CGPA', 'SGPA']].dropna()
        return data['CGPA'].tolist(), data['SGPA'].tolist()

    def export_pdf_report(self, filename):
        """Exports a PDF summary report with Graphs and Tables (Single Landscape Page)."""
        if self.is_empty():
            return "No data to export."

        try:
            from fpdf import FPDF
            import matplotlib.pyplot as plt
            import tempfile
            import os

            # --- Helper: Generate Charts ---
            def create_chart_images():
                chart_paths = {}
                temp_dir = tempfile.gettempdir()

                # 1. Pass/Fail Pie
                total, passed, failed, _ = self.get_summary_metrics()
                if total > 0:
                    fig, ax = plt.subplots(figsize=(4, 3))
                    ax.pie([passed, failed], labels=['Pass', 'Fail'],
                           autopct='%1.1f%%', colors=['#4CAF50', '#F44336'])
                    ax.set_title('Pass vs Fail', fontsize=10)
                    path = os.path.join(temp_dir, 'beu_temp_pie.png')
                    fig.savefig(path, dpi=100, bbox_inches='tight')
                    plt.close(fig)
                    chart_paths['pie'] = path

                # 2. SGPA Dist
                dist = self.get_sgpa_distribution()
                if dist:
                    fig, ax = plt.subplots(figsize=(4, 3))
                    ax.bar(
                        dist.keys(),
                        dist.values(),
                        color='#2196F3',
                        zorder=3)
                    ax.set_title('SGPA Distribution', fontsize=10)
                    ax.grid(axis='y', linestyle='--', alpha=0.6, zorder=0)
                    path = os.path.join(temp_dir, 'beu_temp_dist.png')
                    fig.savefig(path, dpi=100, bbox_inches='tight')
                    plt.close(fig)
                    chart_paths['dist'] = path

                # 3. Subject Avg
                avgs = self.get_subject_averages()
                if avgs:
                    fig, ax = plt.subplots(figsize=(9, 3))
                    subs = [s[:15] for s in avgs.keys()]
                    ax.bar(subs, avgs.values(), color='#FF9800', zorder=3)
                    ax.set_title('Subject Averages', fontsize=10)
                    plt.xticks(rotation=15, ha='right', fontsize=8)
                    ax.grid(axis='y', linestyle='--', alpha=0.6, zorder=0)
                    path = os.path.join(temp_dir, 'beu_temp_sub.png')
                    fig.savefig(path, dpi=100, bbox_inches='tight')
                    plt.close(fig)
                    chart_paths['sub'] = path

                return chart_paths

            charts = create_chart_images()

            # --- Create PDF (Landscape A4: 297mm x 210mm) ---
            class PDF(FPDF):
                def header(self):
                    self.set_font('Arial', 'B', 16)
                    self.cell(0, 10, 'BEU Result Analysis Report', 0, 1, 'C')
                    self.ln(5)

                def footer(self):
                    self.set_y(-10)
                    self.set_font('Arial', 'I', 8)
                    self.cell(
                        0,
                        5,
                        f'Generated by Result Scraper - Page {self.page_no()}',
                        0,
                        0,
                        'C')

            pdf = PDF(orientation='L', unit='mm', format='A4')
            pdf.add_page()

            # === LEFT COLUMN (Summary & Charts) ===
            pdf.set_xy(10, 25)

            # 1. Summary
            total, passed, failed, p_percent = self.get_summary_metrics()
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(90, 8, "Summary Overview", 0, 1)
            pdf.set_font("Arial", size=10)
            pdf.cell(90, 6, f"Total Students: {total}", 0, 1)
            pdf.cell(90, 6, f"Passed: {passed}   |   Failed: {failed}", 0, 1)
            pdf.cell(90, 6, f"Pass Percentage: {p_percent}%", 0, 1)

            # 2. Charts (Stacked vertically on Left)
            # Use explicit Y placement to prevent overlap with text
            y_curr = 75

            if 'pie' in charts:
                pdf.image(charts['pie'], x=10, y=y_curr, w=80)
                y_curr += 75

            if 'dist' in charts:
                pdf.image(charts['dist'], x=10, y=y_curr, w=80)

            # === RIGHT COLUMN (Table & Subject Chart) ===
            # Start Table at X=105
            pdf.set_xy(105, 25)
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(0, 8, "Top 10 Performers", 0, 1)

            # Table Header
            pdf.set_font("Arial", 'B', 9)
            col_widths = [12, 55, 30, 20, 20, 20]  # Total ~157mm
            headers = ["Rank", "Name", "RegNo", "CGPA", "SGPA", "Rem"]

            # Draw Header
            x_start = 105
            for i, h in enumerate(headers):
                pdf.set_xy(x_start + sum(col_widths[:i]), 33)
                pdf.cell(col_widths[i], 8, h, 1, 0, 'C')

            # Draw Rows
            pdf.set_font("Arial", size=8)
            y_table = 41
            top = self.get_top_performers(10)
            for i, (idx, row) in enumerate(top.iterrows()):
                vals = [f"#{i+1}",
                        row['Name'][:28],
                        str(row['RegNo']),
                        str(row.get('CGPA',
                                    '-')),
                        str(row['SGPA']),
                        row['Remarks']]
                for j, v in enumerate(vals):
                    pdf.set_xy(x_start + sum(col_widths[:j]), y_table)
                    pdf.cell(col_widths[j], 6, str(v), 1,
                             0, 'C' if j != 1 else 'L')
                y_table += 6

            # Subject Chart (Below Table)
            if 'sub' in charts:
                y_chart = y_table + 10
                # Ensure it fits
                if y_chart < 130:
                    y_chart = 130
                pdf.image(charts['sub'], x=105, y=y_chart, w=180, h=60)

            # Cleanup
            for p in charts.values():
                if os.path.exists(p):
                    os.remove(p)

            pdf.output(filename)
            return f"Saved: {filename}"

        except ImportError:
            return "Error: fpdf or matplotlib not installed."
        except Exception as e:
            return f"Export Error: {e}"

    def get_filtered_data(
            self,
            search_text="",
            status_filter="All",
            min_cgpa=0.0,
            sort_mode="Rank (Top-Down)"):
        """
        Returns a filtered and sorted DataFrame for the full results table.
        Args:
            search_text (str): Substring to match in Name or RegNo.
            status_filter (str): 'All', 'PASS', or 'FAIL'.
            min_cgpa (float): Minimum CGPA cutoff.
        Returns:
            pd.DataFrame: Filtered data with a 'Rank' column.
        """
        if self.is_empty():
            return pd.DataFrame()

        # 1. Start with copy
        filtered = self.df.copy()

        # 2. Status Filter
        if status_filter == "PASS":
            filtered = filtered[filtered['Remarks'].str.contains(
                'PASS', case=False, na=False)]
        elif status_filter == "FAIL":
            # Assuming anything NOT Pass is Fail/Promoted/Pending
            filtered = filtered[~filtered['Remarks'].str.contains(
                'PASS', case=False, na=False)]

        # 3. CGPA Filter
        if min_cgpa > 0 and 'CGPA' in filtered.columns:
            # Handle non-numeric gracefully just in case
            filtered = filtered[pd.to_numeric(
                filtered['CGPA'], errors='coerce').fillna(0) >= min_cgpa]

        # 4. Search Filter
        if search_text:
            search_text = search_text.lower()
            # Convert to string to ensure matching works
            mask = (
                filtered['Name'].astype(str).str.lower().str.contains(search_text) |
                filtered['RegNo'].astype(str).str.contains(search_text)
            )
            filtered = filtered[mask]

        # 5. Sorting
        if 'CGPA' in filtered.columns:
            if sort_mode == "Rank (Down-Top)":
                filtered = filtered.sort_values(by='CGPA', ascending=True)
            elif sort_mode == "Branch" and 'Branch' in filtered.columns:
                # Sort by Branch (Asc) then CGPA (Desc)
                filtered = filtered.sort_values(
                    by=['Branch', 'CGPA'], ascending=[True, False])
            elif sort_mode == "Registration No" and 'RegNo' in filtered.columns:
                # Sort by Registration Number (Ascending)
                # Ensure RegNo is treated as string for consistent sorting
                filtered['RegNo'] = filtered['RegNo'].astype(str)
                filtered = filtered.sort_values(by='RegNo', ascending=True)
            else:
                # Default: Rank (Top-Down) -> CGPA Descending
                filtered = filtered.sort_values(by='CGPA', ascending=False)

        # 6. Serial Number (Index based)
        filtered.reset_index(drop=True, inplace=True)
        # We don't overwrite 'Rank' anymore. It persists from load_data.
        # But for display, we might want a simple Serial Number?
        # The GUI asks for "Serial Number separate column".
        # We can add 'SNo' here.
        filtered['SNo'] = filtered.index + 1

        return filtered
