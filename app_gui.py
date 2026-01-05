import customtkinter as ctk
import threading
import time
import os
import math
import pandas as pd
from result_scraper import ResultScraper
from analytics import AnalyticsEngine
import webbrowser

# Matplotlib Integration
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class ScraperApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("BEU Result Scraper Pro")
        self.geometry("1100x700")

        # Config
        self.csv_path = "beu_results.csv"
        self.analytics = AnalyticsEngine(self.csv_path)

        # Main Layout: TabView
        self.tab_view = ctk.CTkTabview(self)

        # Footer
        self.build_footer()

        self.tab_view.pack(fill="both", expand=True, padx=10, pady=10)

        # Create Tabs
        self.tab_scraper = self.tab_view.add("Scraper")
        self.tab_analytics = self.tab_view.add("Insights & Analytics")

        # Build Tabs
        self.build_scraper_tab()
        self.build_analytics_tab()

    def build_footer(self):
        footer_frame = ctk.CTkFrame(self, height=40, fg_color="transparent")
        footer_frame.pack(side="bottom", fill="x", padx=10, pady=10)

        # Container to center content
        content_frame = ctk.CTkFrame(footer_frame, fg_color="transparent")
        content_frame.pack(expand=True, anchor="center")

        # Unified Footer Chip
        unified_chip = ctk.CTkFrame(
            content_frame,
            corner_radius=20,
            border_width=1,
            border_color="white",
            fg_color="transparent")
        unified_chip.pack(padx=10, pady=5)

        # Built by Label
        lbl_prefix = ctk.CTkLabel(
            unified_chip, text="Built by", font=(
                "Arial", 12), text_color="#A0A0A0")
        lbl_prefix.pack(side="left", padx=(15, 4), pady=5)

        # Author Name
        lbl_name = ctk.CTkLabel(
            unified_chip, text="Sohan Kr Das", font=(
                "Arial", 12, "bold"), text_color="#FFFFFF")
        lbl_name.pack(side="left", padx=(0, 10), pady=5)

        # LinkedIn Button
        def open_linkedin():
            webbrowser.open("https://www.linkedin.com/in/sohankr03/")

        btn = ctk.CTkButton(
            unified_chip,
            text="LinkedIn ↗",
            width=80,
            height=24,
            font=(
                "Arial",
                11,
                "bold"),
            fg_color="transparent",
            text_color="#00A0DC",
            border_width=1,
            border_color="#00A0DC",
            hover_color="#102030",
            corner_radius=10,
            command=open_linkedin)
        btn.pack(side="left", padx=(0, 10), pady=4)

    # Scraper Tab

    def build_scraper_tab(self):
        frame = self.tab_scraper
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(3, weight=1)

        # 1. Header is implied by Tab, but let's add a sub-title
        ctk.CTkLabel(
            frame,
            text="Scrape New Results",
            font=ctk.CTkFont(
                size=18,
                weight="bold")).grid(
            row=0,
            column=0,
            pady=10)

        # 2. Config Area
        config_frame = ctk.CTkFrame(frame)
        config_frame.grid(row=1, column=0, padx=20, pady=5, sticky="ew")
        config_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            config_frame,
            text="Result URL:").grid(
            row=0,
            column=0,
            padx=10,
            pady=10,
            sticky="w")
        self.url_entry = ctk.CTkEntry(
            config_frame, placeholder_text="Paste link...")
        self.url_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        # Options
        self.headless_var = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(
            config_frame,
            text="Headless Mode",
            variable=self.headless_var).grid(
            row=0,
            column=2,
            padx=10)

        # Branches Configuration
        ctk.CTkLabel(
            config_frame,
            text="Branches Configuration:",
            font=(
                "Arial",
                12,
                "bold")).grid(
            row=1,
            column=0,
            padx=10,
            pady=(
                10,
                5),
            sticky="w")

        # Container for dynamic branch rows
        self.branches_frame = ctk.CTkScrollableFrame(
            config_frame, height=200, fg_color="transparent")
        self.branches_frame.grid(
            row=2,
            column=0,
            columnspan=3,
            padx=10,
            pady=5,
            sticky="nsew")

        self.branch_rows = []  # Store references to row widgets

        # Add Branch Button
        ctk.CTkButton(
            config_frame,
            text="+ Add Branch",
            command=self.add_branch_row,
            width=120,
            fg_color="#607D8B").grid(
            row=3,
            column=0,
            padx=10,
            pady=10,
            sticky="w")

        # Initial Branch Row
        self.add_branch_row()

        # 3. Actions
        action_frame = ctk.CTkFrame(frame, fg_color="transparent")
        action_frame.grid(row=2, column=0, pady=10)

        self.start_btn = ctk.CTkButton(
            action_frame,
            text="START SCRAPING",
            command=self.start_scraping,
            fg_color="green",
            width=160)
        self.start_btn.pack(side="left", padx=20)

        self.stop_btn = ctk.CTkButton(
            action_frame,
            text="STOP",
            command=self.stop_scraping,
            fg_color="red",
            width=160,
            state="disabled")
        self.stop_btn.pack(side="left", padx=20)

        # 4. Logs
        self.log_box = ctk.CTkTextbox(frame, font=("Consolas", 12))
        self.log_box.grid(
            row=3, column=0, padx=20, pady=(
                0, 20), sticky="nsew")
        self.log_box.configure(state="disabled")

        # Threading
        self.stop_event = threading.Event()
        self.scraper_thread = None
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def add_branch_row(self):
        row_frame = ctk.CTkFrame(
            self.branches_frame,
            fg_color="#f0f0f0" if len(
                self.branch_rows) %
            2 == 0 else "#e0e0e0")
        row_frame.pack(fill="x", pady=2)

        # Branch Name
        ctk.CTkLabel(
            row_frame,
            text="Branch:",
            text_color="black").pack(
            side="left",
            padx=5)
        name_entry = ctk.CTkEntry(
            row_frame, width=80, placeholder_text="e.g. CSE")
        name_entry.pack(side="left", padx=5, pady=5)

        # Regular Batch
        ctk.CTkLabel(
            row_frame,
            text="Reg:",
            text_color="black").pack(
            side="left",
            padx=5)
        reg_start = ctk.CTkEntry(
            row_frame,
            width=120,
            placeholder_text="Start RegNo")
        reg_start.pack(side="left", padx=5)
        reg_end = ctk.CTkEntry(
            row_frame,
            width=120,
            placeholder_text="End RegNo")
        reg_end.pack(side="left", padx=5)

        # Lateral Entry Toggle & Inputs
        lat_frame = ctk.CTkFrame(row_frame, fg_color="transparent")

        lat_start = ctk.CTkEntry(
            lat_frame,
            width=120,
            placeholder_text="Lat Start")
        lat_end = ctk.CTkEntry(
            lat_frame,
            width=120,
            placeholder_text="Lat End")

        def toggle_lat():
            if lat_var.get():
                lat_frame.pack(side="left", padx=5)
                lat_start.pack(side="left", padx=5)
                lat_end.pack(side="left", padx=5)
            else:
                lat_frame.pack_forget()

        lat_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            row_frame,
            text="Lateral?",
            variable=lat_var,
            command=toggle_lat,
            width=60,
            text_color="black").pack(
            side="left",
            padx=10)

        # Delete Button
        def delete_row():
            row_frame.destroy()
            if row_dict in self.branch_rows:
                self.branch_rows.remove(row_dict)

        ctk.CTkButton(
            row_frame,
            text="X",
            width=30,
            fg_color="#F44336",
            command=delete_row).pack(
            side="right",
            padx=5)

        # Store references
        row_dict = {
            "name": name_entry,
            "rs": reg_start,
            "re": reg_end,
            "lat_var": lat_var,
            "ls": lat_start,
            "le": lat_end,
            "frame": row_frame
        }
        self.branch_rows.append(row_dict)

    def toggle_lateral(self):
        if self.lat_check_var.get():
            self.lat_start.pack(side="left", padx=(0, 10))
            self.lat_end.pack(side="left")
        else:
            self.lat_start.pack_forget()
            self.lat_end.pack_forget()

    def on_close(self):
        self.safe_log("Closing application...")
        self.stop_event.set()
        if hasattr(
                self,
                'scraper') and self.scraper and hasattr(
                self.scraper,
                'driver') and self.scraper.driver:
            try:
                self.scraper.driver.quit()
            except Exception:
                pass  # Driver might already be closed or not initialized
        self.quit()

    # Analytics Tab
    def build_analytics_tab(self):
        frame = self.tab_analytics
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)
        frame.grid_rowconfigure(1, weight=1)  # Charts
        frame.grid_rowconfigure(3, weight=1)  # Results Table (Expanded)

        # 1. Top Bar (Header)
        top_frame = ctk.CTkFrame(frame)
        top_frame.grid(
            row=0,
            column=0,
            columnspan=2,
            padx=10,
            pady=5,
            sticky="ew")

        ctk.CTkButton(
            top_frame,
            text="\u21bb Refresh",
            command=self.refresh_analytics,
            width=100).pack(
            side="right",
            padx=10,
            pady=10)
        # ctk.CTkButton(top_frame, text="\u2399 Print List",
        # command=self.print_results_table, width=120,
        # fg_color="#607D8B").pack(side="right", padx=5, pady=10)

        self.metric_label = ctk.CTkLabel(
            top_frame,
            text="Total: 0 | Pass: 0 | Fail: 0 | Pass %: 0.0%",
            font=ctk.CTkFont(
                size=14,
                weight="bold"))
        self.metric_label.pack(side="left", padx=20, pady=10)

        # Charts
        self.chart_frame_left = ctk.CTkFrame(frame)
        self.chart_frame_left.grid(
            row=1, column=0, padx=5, pady=5, sticky="nsew")

        self.chart_frame_mid = ctk.CTkFrame(frame)
        self.chart_frame_mid.grid(
            row=1, column=1, padx=5, pady=5, sticky="nsew")

        # Controls
        control_frame = ctk.CTkFrame(frame)
        control_frame.grid(
            row=2,
            column=0,
            columnspan=2,
            padx=10,
            pady=(
                5,
                0),
            sticky="ew")

        ctk.CTkLabel(control_frame, text="Search:").pack(side="left", padx=5)
        self.search_entry = ctk.CTkEntry(
            control_frame, width=120, placeholder_text="Name / RegNo")
        self.search_entry.pack(side="left", padx=5)

        ctk.CTkLabel(control_frame, text="Filter:").pack(side="left", padx=5)
        self.status_filter = ctk.CTkOptionMenu(
            control_frame, values=[
                "All", "PASS", "FAIL"], width=80)
        self.status_filter.pack(side="left", padx=5)

        ctk.CTkLabel(control_frame, text="Min CGPA:").pack(side="left", padx=5)
        self.cgpa_entry = ctk.CTkEntry(
            control_frame, width=50, placeholder_text="0.0")
        self.cgpa_entry.pack(side="left", padx=5)

        ctk.CTkLabel(control_frame, text="Sort By:").pack(side="left", padx=5)
        self.sort_option = ctk.CTkOptionMenu(
            control_frame,
            values=[
                "Rank (Top-Down)",
                "Rank (Down-Top)",
                "Branch",
                "Registration No"],
            width=120)
        self.sort_option.pack(side="left", padx=5)

        ctk.CTkButton(
            control_frame,
            text="Apply Filters",
            command=self.filter_action,
            width=100,
            fg_color="#2196F3").pack(
            side="left",
            padx=10)

        ctk.CTkButton(
            control_frame,
            text="\u2399 Print List",
            command=self.print_results_table,
            width=100,
            fg_color="#607D8B").pack(
            side="left",
            padx=5)

        # 4. Full Results Table (Row 3)
        self.results_frame = ctk.CTkScrollableFrame(
            frame, label_text="Student Results (Full List)")
        self.results_frame.grid(
            row=3, column=0, columnspan=2, padx=10, pady=(
                5, 5), sticky="nsew")

        # 5. Pagination Footer (Row 4 - New)
        self.pagination_frame = ctk.CTkFrame(frame, height=40)
        self.pagination_frame.grid(
            row=4, column=0, columnspan=2, padx=10, pady=(
                0, 10), sticky="ew")

        # Pagination Controls
        self.btn_prev = ctk.CTkButton(self.pagination_frame,
                                      text="< Previous",
                                      width=100,
                                      command=lambda: self.change_page(-1))
        self.btn_prev.pack(side="left", padx=20, pady=5)

        self.lbl_page_info = ctk.CTkLabel(
            self.pagination_frame, text="Page 1 of 1", font=(
                "Arial", 12, "bold"))
        self.lbl_page_info.pack(side="left", expand=True, pady=5)

        self.btn_next = ctk.CTkButton(
            self.pagination_frame,
            text="Next >",
            width=100,
            command=lambda: self.change_page(1))
        self.btn_next.pack(side="right", padx=20, pady=5)

        # Pagination State
        self.current_page = 1
        self.rows_per_page = 50
        self.total_pages = 1
        self.current_filtered_data = None  # Store current dataset for pagination

        self.refresh_analytics()

    def change_page(self, direction):
        """Changes current page and updates list."""
        new_page = self.current_page + direction
        if 1 <= new_page <= self.total_pages:
            self.current_page = new_page
            # Refresh list with *existing* filtered data (don't re-query analytics if possible, or just call update_results_list)
            # We need to call update_results_list but it usually re-fetches.
            # Ideally we store the filtered df.
            self.render_current_page()

    def refresh_analytics(self):
        if not self.winfo_exists():
            return
        self.analytics.refresh()

        total, passed, failed, p_percent = self.analytics.get_summary_metrics()
        self.metric_label.configure(
            text=f"Total: {total}  |  Pass: {passed}  |  Fail: {failed}  |  Pass %: {p_percent}%")

        self.draw_pass_fail_chart(passed, failed)
        self.draw_grade_dist_chart()
        # self.draw_subject_chart()

        # Reset to page 1 on refresh
        self.update_results_list()  # This now handles fetching and resetting page

    def print_results_table(self):
        """Generates a printable HTML version of the filtered results table."""
        search = self.search_entry.get()
        status = self.status_filter.get()
        sort_mode = self.sort_option.get()
        try:
            min_cgpa = float(
                self.cgpa_entry.get()) if self.cgpa_entry.get() else 0.0
        except ValueError:
            min_cgpa = 0.0

        data = self.analytics.get_filtered_data(
            search, status, min_cgpa, sort_mode)
        if data.empty:
            return

        # Extract dynamic details from the first record (assuming homogeneous
        # list)
        first_row = data.iloc[0]
        semester = first_row.get('Semester', 'N/A')
        exam_month_year = first_row.get('Exam Month/Year', '')

        # Format Semester
        sem_text = self.get_ordinal(semester) if semester != 'N/A' else ''
        exam_header = f"B.Tech. {sem_text} Semester Examination, {exam_month_year}" if semester != 'N/A' else "B.Tech. Examination Result List"

        html_content = f"""
        <html>
        <head>
            <title>Result List Print View</title>
            <style>
                body {{ font-family: Arial, sans-serif; padding: 20px; }}
                .header {{ text-align: center; margin-bottom: 20px; }}
                .university {{ font-size: 24px; font-weight: bold; }}
                .exam {{ font-size: 18px; color: #b71c1c; margin-top: 5px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: center; }}
                th {{ background-color: #f2f2f2; font-weight: bold; }}
                tr:nth-child(even) {{ background-color: #f9f9f9; }}
                .summary {{ margin-bottom: 20px; font-weight: bold; text-align: center;}}
            </style>
        </head>
        <body>
            <div class="header">
                <div class="university">BIHAR ENGINEERING UNIVERSITY, PATNA</div>
                <div class="exam">{exam_header}</div>
            </div>
            <div class="summary">
                Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}<br>
                Filter: Status={status}, Search="{search}", Min CGPA={min_cgpa}
            </div>
            <table>
                <thead>
                    <tr>
                        <th>S.No.</th>
                        <th>Rank</th>
                        <th>Branch</th>
                        <th>Name</th>
                        <th>RegNo</th>
                        <th>CGPA</th>
                        <th>SGPA</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
        """

        for idx, row in data.iterrows():
            branch_val = row['Branch'] if 'Branch' in row and pd.notna(
                row['Branch']) else '-'
            rank_val = int(row['Rank']) if pd.notna(row['Rank']) else 0

            html_content += f"""
                <tr>
                    <td>{row.get('SNo', idx+1)}</td>
                    <td>#{rank_val}</td>
                    <td>{branch_val}</td>
                    <td style="text-align: left;">{row['Name']}</td>
                    <td>{row['RegNo']}</td>
                    <td>{row.get('CGPA', '-')}</td>
                    <td>{row['SGPA']}</td>
                    <td>{row['Remarks']}</td>
                </tr>
            """

        html_content += """
                </tbody>
            </table>
            <script>window.print();</script>
        </body>
        </html>
        """

        # Save and Open
        try:
            temp_path = os.path.abspath("temp_print_list.html")
            with open(temp_path, "w", encoding="utf-8") as f:
                f.write(html_content)

            import webbrowser
            webbrowser.open(f"file:///{temp_path}")
        except Exception as e:
            self.safe_log(f"Error printing list: {e}")

    def draw_pass_fail_chart(self, passed, failed):
        if not self.chart_frame_left.winfo_exists():
            return
        for w in self.chart_frame_left.winfo_children():
            w.destroy()
        if passed == 0 and failed == 0:
            return

        try:
            fig, ax = plt.subplots(figsize=(3, 3), dpi=100)
            fig.patch.set_facecolor('#2b2b2b')
            ax.set_facecolor('#2b2b2b')

            ax.pie([passed, failed], labels=['Pass', 'Fail'], autopct='%1.1f%%', colors=[
                   '#4CAF50', '#F44336'], startangle=90)
            for t in ax.texts:
                t.set_color('white')

            canvas = FigureCanvasTkAgg(fig, master=self.chart_frame_left)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            plt.close(fig)
        except Exception:
            pass

    def draw_grade_dist_chart(self):
        if not self.chart_frame_mid.winfo_exists():
            return
        for w in self.chart_frame_mid.winfo_children():
            w.destroy()
        dist = self.analytics.get_sgpa_distribution()
        if not dist:
            return

        try:
            fig, ax = plt.subplots(figsize=(3, 3), dpi=100)
            fig.patch.set_facecolor('#2b2b2b')
            ax.set_facecolor('#2b2b2b')

            ax.bar(dist.keys(), dist.values(), color='#2196F3')
            ax.set_title('SGPA Dist', color='white', fontsize=10)
            ax.tick_params(colors='white', labelsize=8)
            ax.spines['bottom'].set_color('white')
            ax.spines['left'].set_color('white')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

            canvas = FigureCanvasTkAgg(fig, master=self.chart_frame_mid)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            plt.close(fig)
        except Exception:
            pass

    def draw_subject_chart(self):
        if not self.chart_frame_bottom.winfo_exists():
            return
        for w in self.chart_frame_bottom.winfo_children():
            w.destroy()
        avgs = self.analytics.get_subject_averages()
        if not avgs:
            return

        try:
            fig, ax = plt.subplots(figsize=(8, 2), dpi=100)  # Wide and short
            fig.patch.set_facecolor('#2b2b2b')
            ax.set_facecolor('#2b2b2b')

            subs = list(avgs.keys())
            marks = list(avgs.values())

            # Limiting labels length if too long
            subs_short = [s[:10] + '..' if len(s) > 12 else s for s in subs]

            ax.bar(subs_short, marks, color='#FF9800')
            ax.set_title(
                'Average Marks per Subject',
                color='white',
                fontsize=10)
            ax.tick_params(axis='x', colors='white', labelsize=8, rotation=15)
            ax.tick_params(axis='y', colors='white', labelsize=8)
            ax.spines['bottom'].set_color('white')
            ax.spines['left'].set_color('white')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

            fig.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=self.chart_frame_bottom)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            plt.close(fig)
        except Exception:
            pass

    def filter_action(self):
        search = self.search_entry.get()
        status = self.status_filter.get()
        sort_mode = self.sort_option.get()
        try:
            min_cgpa = float(
                self.cgpa_entry.get()) if self.cgpa_entry.get() else 0.0
        except ValueError:
            min_cgpa = 0.0

        self.update_results_list(search, status, min_cgpa, sort_mode)

    def update_results_list(
            self,
            search="",
            status="All",
            min_cgpa=0.0,
            sort_mode="Rank (Top-Down)"):
        # 1. Fetch Full Data
        self.current_filtered_data = self.analytics.get_filtered_data(
            search, status, min_cgpa, sort_mode)

        # 2. Reset Pagination
        self.current_page = 1
        total_records = len(self.current_filtered_data)
        self.total_pages = math.ceil(
            total_records /
            self.rows_per_page) if total_records > 0 else 1

        # 3. Render Page 1
        self.render_current_page()

    def render_current_page(self):
        # Clear existing
        for widget in self.results_frame.winfo_children():
            widget.destroy()

        if self.current_filtered_data is None or self.current_filtered_data.empty:
            ctk.CTkLabel(
                self.results_frame,
                text="No records found.").pack(
                pady=20)
            self.lbl_page_info.configure(text="Page 0 of 0")
            self.btn_prev.configure(state="disabled")
            self.btn_next.configure(state="disabled")
            return

        # Slicing
        start_idx = (self.current_page - 1) * self.rows_per_page
        end_idx = start_idx + self.rows_per_page
        page_data = self.current_filtered_data.iloc[start_idx:end_idx]

        # Update Info Label
        self.lbl_page_info.configure(
            text=f"Page {self.current_page} of {self.total_pages}")

        # Update Button States
        self.btn_prev.configure(
            state="normal" if self.current_page > 1 else "disabled")
        self.btn_next.configure(
            state="normal" if self.current_page < self.total_pages else "disabled")

        # --- Main Table Container (For Border Effect) ---
        table_container = ctk.CTkFrame(
            self.results_frame,
            fg_color="#404040")  # Border Color
        table_container.pack(fill="x", pady=0, padx=2)

        # Headers - Fixed height for alignment
        headers = [
            "S.No.",
            "Rank",
            "Branch",
            "Name",
            "RegNo",
            "CGPA",
            "SGPA",
            "Status",
            "Marksheet"]
        weights = [1, 1, 2, 4, 3, 2, 2, 2, 2]

        for col, h in enumerate(headers):
            lbl = ctk.CTkLabel(
                table_container,
                text=h,
                font=(
                    "Arial",
                    13,
                    "bold"),
                fg_color="#2b2b2b",
                corner_radius=0,
                height=28)
            lbl.grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
            table_container.grid_columnconfigure(col, weight=weights[col])

        # Rows - Fixed height for perfect alignment
        for i, (idx, row) in enumerate(page_data.iterrows()):
            branch_val = row['Branch'] if 'Branch' in row and pd.notna(
                row['Branch']) else '-'
            rank_val = int(row['Rank']) if pd.notna(row['Rank']) else 0

            vals = [str(row.get('SNo',
                                idx + 1)),
                    f"#{rank_val}",
                    str(branch_val),
                    row['Name'],
                    str(row['RegNo']),
                    str(row.get('CGPA',
                                '-')),
                    str(row['SGPA']),
                    row['Remarks']]

            # Row Color (Striped)
            bg = "#1f1f1f" if i % 2 == 0 else "#262626"

            for col, val in enumerate(vals):
                align = "w" if (col == 3) else "center"  # Name Left Aligned
                lbl = ctk.CTkLabel(
                    table_container,
                    text=val,
                    font=(
                        "Arial",
                        12),
                    fg_color=bg,
                    corner_radius=0,
                    anchor=align,
                    height=26)
                if col == 3:
                    lbl.configure(padx=5)

                lbl.grid(row=i + 1, column=col, sticky="nsew", padx=1, pady=1)

            # Action Button Cell
            btn_frame = ctk.CTkFrame(
                table_container,
                fg_color=bg,
                corner_radius=0,
                height=26)
            btn_frame.grid(row=i + 1, column=8, sticky="nsew", padx=1, pady=1)

            btn = ctk.CTkButton(
                btn_frame,
                text="View",
                font=(
                    "Arial",
                    11),
                width=50,
                height=22,
                command=lambda r=row['RegNo']: self.open_marksheet(r))
            btn.place(relx=0.5, rely=0.5, anchor="center")

    # Helper to convert number to ordinal
    def get_ordinal(self, n):
        try:
            n = int(n)
            suffix = ['th', 'st', 'nd', 'rd'] + ['th'] * 10
            if 10 <= n % 100 <= 20:
                return f"{n}th"
            else:
                return f"{n}{suffix[min(n % 10, 4)]}"
        except BaseException:
            return str(n)

    def open_marksheet(self, reg_no):
        """Opens a detailed Marksheet Popup mimicking the BEU format."""
        marks_data = self.analytics.get_student_marks(reg_no)
        if not marks_data:
            return

        student = self.analytics.get_filtered_data(
            search_text=str(reg_no)).iloc[0]

        # --- Popup Setup ---
        top = ctk.CTkToplevel(self)
        top.title(f"Marksheet: {student['Name']}")
        top.geometry("900x700")

        # Scrollable Main Canvas
        main_scroll = ctk.CTkScrollableFrame(top, fg_color="white")
        main_scroll.pack(fill="both", expand=True)

        TEXT_COLOR = "black"

        # --- 1. Header ---
        header_frame = ctk.CTkFrame(main_scroll, fg_color="transparent")
        header_frame.pack(fill="x", pady=10)

        # Get semester and exam info for dynamic header
        semester = student.get('Semester', 'N/A')
        exam_month_year = student.get('Exam Month/Year', '2024')

        semester_text = self.get_ordinal(semester) if semester != 'N/A' else ''

        ctk.CTkLabel(header_frame, text="BIHAR ENGINEERING UNIVERSITY, PATNA",
                     text_color="#000000", font=("Arial", 20, "bold")).pack()

        # Dynamic semester in header (e.g., "B.Tech. 5th Semester Examination,
        # 2024")
        exam_header = f"B.Tech. {semester_text} Semester Examination, {exam_month_year.split('/')[-1]}" if semester != 'N/A' else "B.Tech. Examination Results"
        ctk.CTkLabel(header_frame, text=exam_header,
                     text_color="#b71c1c", font=("Arial", 14, "bold")).pack()

        # --- 2. Info Grid (Two side-by-side tables) ---
        # Using same approach as subjects table for consistency

        # Get data
        father = student.get('Father Name', 'N/A')
        mother = student.get('Mother Name', 'N/A')
        college = student.get('College Name', 'N/A')
        course = student.get('Course Name', 'B.Tech')

        # Main container with black background for borders
        info_container = ctk.CTkFrame(
            main_scroll, fg_color="black", corner_radius=0)
        info_container.pack(fill="x", padx=20, pady=10)

        # Grid container - 50:50 split with separator
        info_container.grid_columnconfigure(0, weight=0)  # Left label
        info_container.grid_columnconfigure(
            1, weight=1)  # Left value (expands)
        info_container.grid_columnconfigure(2, weight=0)  # Vertical separator
        info_container.grid_columnconfigure(3, weight=0)  # Right label
        info_container.grid_columnconfigure(
            4, weight=1)  # Right value (expands)

        # LEFT TABLE
        for i, (label, value) in enumerate([
            ("Semester:", self.get_ordinal(semester) if semester != 'N/A' else 'N/A'),
            ("Registration No:", str(student['RegNo'])),
            ("Student Name:", student['Name']),
            ("Father's Name:", str(father))
        ]):
            # Label cell
            lbl = ctk.CTkLabel(
                info_container,
                text=label,
                text_color="black",
                fg_color="white",
                font=(
                    "Arial",
                    11,
                    "bold"),
                corner_radius=0,
                anchor="w")
            lbl.grid(row=i, column=0, sticky="nsew", padx=1, pady=1)

            # Value cell
            val = ctk.CTkLabel(
                info_container,
                text=value,
                text_color="black",
                fg_color="white",
                font=(
                    "Arial",
                    11),
                corner_radius=0,
                anchor="w")
            val.grid(row=i, column=1, sticky="nsew", padx=1, pady=1)

        # Vertical separator column not needed as padx creates the gap showing black background
        # (Removed explicit separator frames to prevent default frame height from expanding rows)

        # RIGHT TABLE
        for i, (label, value) in enumerate([
            ("Examination (Month/Year):", exam_month_year),
            ("Mother's Name:", str(mother)),
            ("College Name:", str(college)),
            ("Course Name:", str(course))
        ]):
            # Label cell
            lbl = ctk.CTkLabel(
                info_container,
                text=label,
                text_color="black",
                fg_color="white",
                font=(
                    "Arial",
                    11,
                    "bold"),
                corner_radius=0,
                anchor="w")
            lbl.grid(row=i, column=3, sticky="nsew", padx=1, pady=1)

            # Value cell
            val = ctk.CTkLabel(
                info_container,
                text=value,
                text_color="black",
                fg_color="white",
                font=(
                    "Arial",
                    11),
                corner_radius=0,
                anchor="w")
            val.grid(row=i, column=4, sticky="nsew", padx=1, pady=1)

        # --- 3. Marks Tables (THEORY and PRACTICAL separated) ---

        # Separate theory and practical subjects
        theory_subjects = {}
        practical_subjects = {}

        for sub_code, details in marks_data.items():
            # Subject codes ending with 'P' are practical
            if sub_code.endswith('P'):
                practical_subjects[sub_code] = details
            else:
                theory_subjects[sub_code] = details

        # Helper function to create a marks table
        def create_marks_table(title, subjects_dict, bg_color="#555"):
            if not subjects_dict:
                return  # Don't create empty tables

            ctk.CTkLabel(
                main_scroll,
                text=title,
                text_color="white",
                fg_color=bg_color,
                anchor="w",
                corner_radius=0).pack(
                fill="x",
                padx=20,
                pady=(
                    10,
                    0))

            table_frame = ctk.CTkFrame(
                main_scroll, fg_color="black", corner_radius=0)
            table_frame.pack(fill="x", padx=20, pady=0)

            cols = [
                "Subject Code",
                "Subject Name",
                "ESE",
                "IA",
                "Total",
                "Grade",
                "Credit"]
            weights = [2, 4, 1, 1, 1, 1, 1]

            for i, c in enumerate(cols):
                lbl = ctk.CTkLabel(
                    table_frame,
                    text=c,
                    text_color="black",
                    fg_color="white",
                    font=(
                        "Arial",
                        10,
                        "bold"),
                    corner_radius=0)
                lbl.grid(row=0, column=i, sticky="nsew", padx=1, pady=1)
                table_frame.grid_columnconfigure(i, weight=weights[i])

            r = 1
            for sub_code, details in subjects_dict.items():
                # Support both old (just marks) and new (dict) format
                if isinstance(details, dict):
                    marks = details.get('total', details.get('marks', '-'))
                    sub_name = details.get('name', 'Subject Name')
                    ese = details.get('ese', '-')
                    ia = details.get('ia', '-')
                    grade = details.get('grade', '-')
                    credit = details.get('credit', '-')
                else:
                    marks = details
                    sub_name = "Subject Name"
                    ese, ia, grade, credit = "-", "-", "-", "-"

                row_vals = [
                    sub_code,
                    sub_name,
                    str(ese),
                    str(ia),
                    str(marks),
                    str(grade),
                    str(credit)]

                for i, val in enumerate(row_vals):
                    lbl = ctk.CTkLabel(
                        table_frame,
                        text=val,
                        text_color="black",
                        fg_color="white",
                        font=(
                            "Arial",
                            10),
                        corner_radius=0)
                    lbl.grid(row=r, column=i, sticky="nsew", padx=1, pady=1)
                r += 1

        # Create both tables
        create_marks_table("THEORY", theory_subjects)
        create_marks_table("PRACTICAL", practical_subjects)

        # --- 4. Footer SGPA (Bordered) ---
        ctk.CTkLabel(
            main_scroll,
            text="SGPA / CGPA",
            text_color="white",
            fg_color="#555",
            anchor="w",
            corner_radius=0).pack(
            fill="x",
            padx=20,
            pady=(
                10,
                0))

        footer_frame = ctk.CTkFrame(
            main_scroll,
            fg_color="white",
            border_width=1,
            border_color="black",
            corner_radius=0)
        footer_frame.pack(fill="x", padx=20, pady=(0, 20))

        try:
            # Grid Setup
            sgpa_hist = self.analytics.get_sgpa_history(student['RegNo'])

            sems = [
                "I",
                "II",
                "III",
                "IV",
                "V",
                "VI",
                "VII",
                "VIII",
                "Cur. CGPA"]
            # Header
            for i, s in enumerate(sems):
                bg = "#f0f0f0" if i < 8 else "#e0e0e0"
                l = ctk.CTkLabel(
                    footer_frame,
                    text=s,
                    fg_color=bg,
                    text_color="black",
                    font=(
                        "Arial",
                        9,
                        "bold"))
                l.grid(row=0, column=i, sticky="nsew", padx=1, pady=1)
                footer_frame.grid_columnconfigure(i, weight=1)

            # Values
            for i, s in enumerate(sems):
                if s == "Cur. CGPA":
                    val = str(student.get('CGPA', '-'))
                else:
                    val = str(sgpa_hist.get(s, '-'))

                l = ctk.CTkLabel(
                    footer_frame,
                    text=val,
                    fg_color="white",
                    text_color="black",
                    font=(
                        "Arial",
                        9))
                l.grid(row=1, column=i, sticky="nsew", padx=1, pady=1)
        except Exception as e:
            print(f"Footer Error: {e}")

        # --- 5. Remarks Section ---
        remarks_frame = ctk.CTkFrame(
            main_scroll,
            fg_color="white",
            border_width=1,
            border_color="black",
            corner_radius=0)
        remarks_frame.pack(fill="x", padx=20, pady=(10, 20))

        remarks_text = student.get('Remarks', student.get('Result', 'N/A'))
        remarks_color = "#4CAF50" if "PASS" in str(
            remarks_text).upper() else "#F44336"

        ctk.CTkLabel(
            remarks_frame,
            text=f"Remarks:  {remarks_text}",
            text_color=remarks_color,
            font=(
                "Arial",
                12,
                "bold"),
            fg_color="white",
            anchor="w").pack(
            padx=10,
            pady=8,
            fill="x")

        # --- Buttons Frame ---
        btn_frame = ctk.CTkFrame(main_scroll, fg_color="white")
        btn_frame.pack(pady=20, fill="x")

        ctk.CTkButton(
            btn_frame,
            text="Close",
            command=top.destroy,
            fg_color="#b71c1c",
            width=100).pack(
            side="right",
            padx=10)

        ctk.CTkButton(
            btn_frame,
            text="Print / Download",
            command=lambda: self.download_marksheet(
                student,
                marks_data,
                semester),
            fg_color="#1976D2",
            width=150).pack(
            side="right",
            padx=10)

    def download_marksheet(self, student, marks_data, semester):
        import webbrowser

        # Prepare Data
        html_content = f"""
        <html>
        <head>
            <title>Marksheet - {student['Name']}</title>
            <style>
                body {{ font-family: Arial, sans-serif; padding: 20px; }}
                .header {{ text-align: center; margin-bottom: 20px; }}
                .university {{ font-size: 24px; font-weight: bold; }}
                .exam {{ font-size: 18px; color: #b71c1c; margin-top: 5px; }}
                .info-table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
                .info-table td {{ border: 1px solid black; padding: 8px; font-size: 14px; }}
                .label {{ font-weight: bold; width: 15%; }}
                .marks-table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
                .marks-table th, .marks-table td {{ border: 1px solid black; padding: 8px; text-align: center; font-size: 14px; }}
                .marks-table th {{ background-color: #f2f2f2; }}
                .footer {{ margin-top: 20px; font-weight: bold; border: 1px solid black; padding: 10px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <div class="university">BIHAR ENGINEERING UNIVERSITY, PATNA</div>
                <div class="exam">B.Tech. {self.get_ordinal(semester)} Semester Examination</div>
            </div>

            <table class="info-table">
                <tr>
                    <td class="label">Semester:</td><td>{self.get_ordinal(semester)}</td>
                    <td class="label">Examination:</td><td>{student.get('Exam Month/Year', 'N/A')}</td>
                </tr>
                <tr>
                    <td class="label">Registration No:</td><td>{student['RegNo']}</td>
                    <td class="label">Mother's Name:</td><td>{student.get('Mother Name', 'N/A')}</td>
                </tr>
                <tr>
                    <td class="label">Student Name:</td><td>{student['Name']}</td>
                    <td class="label">College Name:</td><td>{student.get('College Name', 'N/A')}</td>
                </tr>
                <tr>
                    <td class="label">Father's Name:</td><td>{student.get('Father Name', 'N/A')}</td>
                    <td class="label">Course Name:</td><td>{student.get('Course Name', 'N/A')}</td>
                </tr>
            </table>

            <h3>THEORY</h3>
            <table class="marks-table">
                <tr>
                    <th>Subject Code</th><th>Subject Name</th><th>ESE</th><th>IA</th><th>Total</th><th>Grade</th><th>Credit</th>
                </tr>
                {"".join([f"<tr><td>{k}</td><td style='text-align:left'>{v.get('name','')}</td><td>{v.get('ese','')}</td><td>{v.get('ia','')}</td><td>{v.get('total','')}</td><td>{v.get('grade','')}</td><td>{v.get('credit','')}</td></tr>" for k,v in marks_data.items() if not k.endswith('P')])}
            </table>

            <h3>PRACTICAL</h3>
            <table class="marks-table">
                <tr>
                    <th>Subject Code</th><th>Subject Name</th><th>ESE</th><th>IA</th><th>Total</th><th>Grade</th><th>Credit</th>
                </tr>
                 {"".join([f"<tr><td>{k}</td><td style='text-align:left'>{v.get('name','')}</td><td>{v.get('ese','')}</td><td>{v.get('ia','')}</td><td>{v.get('total','')}</td><td>{v.get('grade','')}</td><td>{v.get('credit','')}</td></tr>" for k,v in marks_data.items() if k.endswith('P')])}
            </table>

             <div class="footer">
                SGPA: {student.get('SGPA', '-')} | CGPA: {student.get('CGPA', '-')} | Result: {student.get('Remarks', student.get('Result', '-'))}
            </div>

            <script>window.print();</script>
        </body>
        </html>
        """

        filename = f"Marksheet_{student['RegNo']}.html"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(html_content)

        webbrowser.open(f"file://{os.path.abspath(filename)}")

    # ==========================
    # LOGIC (Non-GUI)
    # ==========================
    def log(self, message):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def safe_log(self, message):
        self.after(0, lambda: self.log(message))

    def start_scraping(self):
        # ... (Same validation logic as before) ...
        url = self.url_entry.get().strip()
        if not url:
            self.log("[ERROR] Enter URL")
            return

        batches = []

        for i, row in enumerate(self.branch_rows):
            b_name = row["name"].get().strip()
            if not b_name:
                self.log(f"[WARN] Row {i+1}: Branch Name missing, skipping...")
                continue

            # Regular
            rs = row["rs"].get().strip()
            re = row["re"].get().strip()
            if rs and re:
                batches.append({"Name": f"{b_name} (Reg)",
                               "Start": rs, "End": re, "Branch": b_name})

            # Lateral
            if row["lat_var"].get():
                ls = row["ls"].get().strip()
                le = row["le"].get().strip()
                if ls and le:
                    batches.append({"Name": f"{b_name} (Lat)",
                                   "Start": ls, "End": le, "Branch": b_name})

        if not batches:
            self.log(
                "[ERROR] No valid batches configured. Add a branch with Reg No.")
            return

        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.stop_event.clear()

        self.scraper = ResultScraper(
            log_callback=self.safe_log,
            stop_event=self.stop_event)
        self.scraper_thread = threading.Thread(
            target=self.run_process, args=(
                url, batches, self.headless_var.get()))
        self.scraper_thread.daemon = True
        self.scraper_thread.start()

    def run_process(self, url, batches, headless):
        try:
            self.scraper.run(url, batches, headless)
        finally:
            self.safe_log("--- Finished ---")
            self.after(0, self.reset_ui)
            # Auto-Refresh Analytics when done
            self.after(500, self.refresh_analytics)

    def stop_scraping(self):
        if self.scraper_thread:
            self.stop_event.set()
            self.safe_log("Stopping...")

    def reset_ui(self):
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")


if __name__ == "__main__":
    app = ScraperApp()
    app.mainloop()
