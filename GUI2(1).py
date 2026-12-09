import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pyodbc

def get_connection():
    return pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=localhost\\SQLEXPRESS;'
        'DATABASE=UNIVERSITY MANAGEMENT SYSTEM;'
        'Trusted_Connection=yes;'
    )

# Dark Navy & Cyan/Teal Theme (Matching Reference Image)
THEME = {
    "sidebar_bg":   "#061a26",   # Deep Midnight Navy
    "sidebar_head": "#04121b",   # Darker Abyss Navy
    "accent":       "#22a7f0",   # Bright Sky Cyan Active Accent
    "accent_dark":  "#0284c7",   # Deep Cyan Hover
    "secondary":    "#38bdf8",   # Soft Sky Highlight
    "bg":           "#04131c",   # Main Dark Navy Canvas
    "card":         "#0b2536",   # Elevated Slate Navy Card
    "input_bg":     "#0f2f44",   # Dark Slate Input Field
    "border":       "#163b52",   # Subtle Teal-Navy Border
    "text_main":    "#f1f5f9",   # Crisp Off-White Text
    "text_muted":   "#94a3b8",   # Muted Cool Slate Text
    "table_head":   "#061a26",   # Dark Navy Table Header
    "table_sel":    "#133e59",   # Highlighted Row Selection
}

DEPT_COLORS = {
    "CS":  ("#0e2f44", "#38bdf8"),
    "SE":  ("#1e1b4b", "#c084fc"),
    "EE":  ("#292118", "#fbbf24"),
    "AI":  ("#0b2e26", "#34d399"),
    "DS":  ("#2e1326", "#f472b6"),
    "CYS": ("#102a43", "#60a5fa"),
    "BBA": ("#2c1b12", "#fb923c"),
    "PSY": ("#0d2d2d", "#2dd4bf"),
}

SELECT_PROMPT = "-- Select Course --"

class UMSCompletePortal:
    def __init__(self, root):
        self.root = root
        self.root.title("University Management System (UMS) - Academic Portal")
        self.root.geometry("1360x810")
        self.root.configure(bg=THEME["bg"])

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=THEME["card"],
            foreground=THEME["text_main"],
            rowheight=36,
            fieldbackground=THEME["card"],
            bordercolor=THEME["border"],
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading",
            background=THEME["table_head"],
            foreground="#38bdf8",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=(6, 8)
        )
        style.map(
            "Treeview",
            background=[("selected", THEME["table_sel"])],
            foreground=[("selected", "#ffffff")]
        )
        style.configure(
            "TCombobox",
            fieldbackground=THEME["input_bg"],
            background=THEME["card"],
            foreground=THEME["text_main"],
            arrowcolor="#38bdf8"
        )

        self.current_user = None
        self.current_role = None
        self.current_id = None
        self.combo_maps = {}
        self.show_login_screen()

    # ==================== 1. ROLE-BASED LOGIN SCREEN ====================
    def show_login_screen(self):
        for w in self.root.winfo_children():
            w.destroy()

        bg = tk.Frame(self.root, bg=THEME["bg"])
        bg.pack(fill="both", expand=True)

        card = tk.Frame(bg, bg=THEME["card"], width=470, highlightbackground=THEME["accent"], highlightthickness=2)
        card.place(relx=0.5, rely=0.5, anchor="center")

        top_strip = tk.Frame(card, bg=THEME["accent"], height=8)
        top_strip.pack(fill="x")

        inner = tk.Frame(card, bg=THEME["card"], padx=42, pady=32)
        inner.pack(fill="both", expand=True)

        tk.Label(inner, text="🎓 UNIVERSITY MANAGEMENT SYSTEM", font=("Segoe UI", 14, "bold"), bg=THEME["card"], fg="#ffffff").pack()
        tk.Label(inner, text="Bahria University Islamabad — Role-Based Academic Portal", font=("Segoe UI", 9), bg=THEME["card"], fg=THEME["text_muted"]).pack(pady=(2, 18))

        tk.Label(inner, text="Select Login Role:", font=("Segoe UI", 10, "bold"), bg=THEME["card"], fg=THEME["text_main"]).pack(anchor="w")
        self.role_var = tk.StringVar(value="Student")
        role_frame = tk.Frame(inner, bg=THEME["card"])
        role_frame.pack(fill="x", pady=(4, 12))
        for r in ("Admin", "Teacher", "Student"):
            tk.Radiobutton(
                role_frame, text=r, variable=self.role_var, value=r,
                font=("Segoe UI", 10, "bold"), bg=THEME["card"], fg=THEME["accent"],
                selectcolor=THEME["sidebar_head"],
                activebackground=THEME["card"], activeforeground="#ffffff",
                command=self.fill_demo_credentials
            ).pack(side="left", padx=(0, 18))

        tk.Label(inner, text="User ID / Registration No / Employee No:", font=("Segoe UI", 10, "bold"), bg=THEME["card"], fg=THEME["text_main"]).pack(anchor="w")
        self.user_entry = tk.Entry(inner, width=38, font=("Segoe UI", 11), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff", relief="solid", bd=1)
        self.user_entry.pack(fill="x", pady=(4, 12), ipady=5)

        tk.Label(inner, text="Password:", font=("Segoe UI", 10, "bold"), bg=THEME["card"], fg=THEME["text_main"]).pack(anchor="w")
        self.pass_entry = tk.Entry(inner, width=38, font=("Segoe UI", 11), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff", relief="solid", bd=1, show="•")
        self.pass_entry.pack(fill="x", pady=(4, 18), ipady=5)

        tk.Button(
            inner, text="SIGN IN TO PORTAL  →", command=self.handle_login,
            bg=THEME["accent"], fg="#04121b", activebackground=THEME["accent_dark"], activeforeground="#ffffff",
            font=("Segoe UI", 11, "bold"), pady=10, bd=0, cursor="hand2"
        ).pack(fill="x")

        hint = tk.Label(
            inner,
            text="Demo Credentials (Auto-Filled on Role Selection):\n• Admin: admin / 1234\n• Faculty: FAC-001 (FAC-001 to FAC-015) / 1234\n• Student: FA23-BCS-001 / 1234",
            font=("Segoe UI", 8), bg=THEME["sidebar_head"], fg="#7dd3fc", justify="left", padx=12, pady=8
        )
        hint.pack(fill="x", pady=(16, 0))
        self.fill_demo_credentials()

    def fill_demo_credentials(self):
        role = self.role_var.get()
        self.user_entry.delete(0, tk.END)
        self.pass_entry.delete(0, tk.END)
        if role == "Admin":
            self.user_entry.insert(0, "admin")
        elif role == "Teacher":
            try:
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("SELECT TOP 1 EmployeeNo FROM [Project3].[FACULTY] ORDER BY FacultyID")
                row = cur.fetchone()
                conn.close()
                self.user_entry.insert(0, row[0] if row else "FAC-001")
            except Exception:
                self.user_entry.insert(0, "FAC-001")
        else:
            try:
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("SELECT TOP 1 RegistrationNo FROM [Project3].[STUDENT] ORDER BY StudentID")
                row = cur.fetchone()
                conn.close()
                self.user_entry.insert(0, row[0] if row else "FA23-BCS-001")
            except Exception:
                self.user_entry.insert(0, "FA23-BCS-001")
        self.pass_entry.insert(0, "1234")

    def handle_login(self):
        role = self.role_var.get()
        uid = self.user_entry.get().strip()
        pwd = self.pass_entry.get().strip()

        if pwd != "1234":
            messagebox.showerror("Authentication Failed", "Invalid password. Please enter the demo password: 1234")
            return

        try:
            conn = get_connection()
            cur = conn.cursor()

            if role == "Admin":
                if uid.lower() != "admin":
                    messagebox.showerror("Authentication Failed", "Admin username must be 'admin'.")
                    conn.close()
                    return
                self.current_user = "System Administrator"
                self.current_role = "Admin"
                self.current_id = "admin"

            elif role == "Teacher":
                cur.execute("""
                    SELECT p.FirstName + ' ' + p.LastName, f.EmployeeNo
                    FROM [Project3].[FACULTY] f
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    WHERE f.EmployeeNo = ?
                """, (uid,))
                row = cur.fetchone()
                if not row:
                    messagebox.showerror("Authentication Failed", f"Faculty Employee ID '{uid}' was not found in the database.")
                    conn.close()
                    return
                self.current_user = f"{row[0]} ({row[1]})"
                self.current_role = "Teacher"
                self.current_id = row[1]

            elif role == "Student":
                cur.execute("""
                    SELECT p.FirstName + ' ' + p.LastName, s.RegistrationNo
                    FROM [Project3].[STUDENT] s
                    JOIN [Project3].[PERSON] p ON s.PersonID = p.PersonID
                    WHERE s.RegistrationNo = ?
                """, (uid,))
                row = cur.fetchone()
                if not row:
                    messagebox.showerror("Authentication Failed", f"Student Registration No '{uid}' was not found in the database.")
                    conn.close()
                    return
                self.current_user = f"{row[0]} ({row[1]})"
                self.current_role = "Student"
                self.current_id = row[1]

            conn.close()
            self.build_main_dashboard()
        except Exception as e:
            messagebox.showerror("Database Connection Error", str(e))

    # ==================== 2. ROLE-FILTERED MAIN DASHBOARD ====================
    def build_main_dashboard(self):
        for w in self.root.winfo_children():
            w.destroy()

        self.combo_maps = {}

        self.sidebar = tk.Frame(self.root, bg=THEME["sidebar_bg"], width=255, highlightbackground=THEME["border"], highlightthickness=1)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=THEME["sidebar_head"], pady=20)
        brand.pack(fill="x")
        tk.Label(brand, text="🎓 BUIC UMS", font=("Segoe UI", 16, "bold"), bg=THEME["sidebar_head"], fg="#ffffff").pack()
        role_badge_txt = "Faculty Portal" if self.current_role == "Teacher" else f"{self.current_role} Portal"
        tk.Label(brand, text=role_badge_txt, font=("Segoe UI", 9, "bold"), bg=THEME["sidebar_head"], fg=THEME["accent"]).pack(pady=(3, 0))

        self.nav_buttons = {}

        if self.current_role == "Admin":
            menu_items = [
                ("Dashboard",       "⊞  Dashboard Overview"),
                ("Teachers",        "👨‍🏫  Manage Faculty"),
                ("AddFaculty",      "👔  New Faculty Onboarding"),
                ("Students",        "🎓  Manage Students"),
                ("Admissions",      "📝  New Student Admission"),
                ("Courses",         "📘  Courses & Instructors"),
                ("Attendance",      "📋  Attendance Records"),
                ("Grades",          "🏆  Final Grades & GPA"),
                ("Scholarships",    "🎖️  Scholarships"),
                ("Fees",            "💳  Fee Vouchers"),
            ]
        elif self.current_role == "Teacher":
            menu_items = [
                ("Dashboard",    "⊞  Faculty Dashboard"),
                ("Teachers",     "👤  My Faculty Profile"),
                ("Courses",      "📘  My Assigned Courses"),
                ("Students",     "🎓  My Enrolled Students"),
                ("Attendance",   "📋  Course Attendance"),
                ("Assignments",  "📌  Assignments & Deadlines"),
                ("Lectures",     "📖  Lecture Notes"),
            ]
        else:  # Student
            menu_items = [
                ("Dashboard",    "⊞  Student Dashboard"),
                ("Students",     "👤  My Student Profile"),
                ("Courses",      "👨‍🏫  My Courses & Teachers"),
                ("Attendance",   "📋  My Attendance"),
                ("Assignments",  "📌  My Assignments"),
                ("Lectures",     "📖  Lecture Notes"),
                ("Midterms",     "📊  My Midterm Marks"),
                ("Grades",       "🏆  My Grades & GPA"),
                ("Scholarships", "🎖️  My Scholarships"),
                ("Fees",         "💳  My Fee Vouchers"),
            ]

        for key, label in menu_items:
            btn = tk.Button(
                self.sidebar, text=label, font=("Segoe UI", 10, "bold"),
                bg=THEME["sidebar_bg"], fg="#cbd5e1",
                activebackground=THEME["accent"], activeforeground="#04121b",
                bd=0, anchor="w", padx=18, pady=9, cursor="hand2",
                command=lambda k=key: self.show_page(k)
            )
            btn.pack(fill="x", pady=1)
            self.nav_buttons[key] = btn

        tk.Button(
            self.sidebar, text="🚪  Sign Out", font=("Segoe UI", 10, "bold"),
            bg="#e11d48", fg="#ffffff", bd=0, pady=9, cursor="hand2",
            command=self.show_login_screen
        ).pack(side="bottom", fill="x", padx=16, pady=14)

        self.right_area = tk.Frame(self.root, bg=THEME["bg"])
        self.right_area.pack(side="right", fill="both", expand=True)

        topbar = tk.Frame(self.right_area, bg=THEME["sidebar_bg"], height=64, highlightbackground=THEME["border"], highlightthickness=1)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        self.greeting_lbl = tk.Label(topbar, text=f"Welcome, {self.current_user}", font=("Segoe UI", 14, "bold"), bg=THEME["sidebar_bg"], fg="#ffffff")
        self.greeting_lbl.pack(side="left", padx=24)

        tk.Label(
            topbar,
            text=f"●  {role_badge_txt}  |  Project3 (3NF)",
            font=("Segoe UI", 9, "bold"), bg=THEME["input_bg"], fg="#38bdf8", padx=14, pady=6
        ).pack(side="right", padx=20)

        self.content = tk.Frame(self.right_area, bg=THEME["bg"])
        self.content.pack(fill="both", expand=True, padx=24, pady=18)

        self.pages = {}
        self.build_dashboard_page()
        self.build_teachers_page()
        self.build_students_page()
        if self.current_role == "Admin":
            self.build_add_faculty_page()
            self.build_admissions_page()
        self.build_courses_page()
        self.build_attendance_page()
        if self.current_role in ("Teacher", "Student"):
            self.build_assignments_page()
            self.build_lectures_page()
        if self.current_role == "Student":
            self.build_midterms_page()
        if self.current_role in ("Admin", "Student"):
            self.build_grades_page()
            self.build_scholarships_page()
            self.build_fees_page()

        self.show_page("Dashboard")

    def show_page(self, key):
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.config(bg=THEME["accent"], fg="#04121b")
            else:
                btn.config(bg=THEME["sidebar_bg"], fg="#cbd5e1")

        for frame in self.pages.values():
            frame.pack_forget()
        self.pages[key].pack(fill="both", expand=True)

        if key == "Dashboard": self.refresh_dashboard()
        elif key == "Teachers": self.load_teachers()
        elif key == "Students": self.load_students("ALL")
        elif key == "Courses": self.load_courses()
        elif key == "Attendance": self.load_attendance()
        elif key == "Assignments": self.load_assignments()
        elif key == "Lectures": self.load_lectures()
        elif key == "Midterms": self.load_midterms()
        elif key == "Grades": self.load_grades("ALL")
        elif key == "Scholarships": self.load_scholarships()
        elif key == "Fees": self.load_fees()

    def create_table(self, parent, cols, widths, height=None):
        frame = tk.Frame(parent, bg=THEME["card"], highlightbackground=THEME["border"], highlightthickness=1)
        frame.pack(fill="both", expand=True, pady=(8, 0))
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=height or 12)
        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True)
        for col, w in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")
        return tree

    # Helper: Populate Enrolled/Assigned Course Combobox with dedicated map key
    def load_offering_combo(self, combo, map_key, include_all=False, prompt_first=False):
        try:
            conn = get_connection()
            cur = conn.cursor()
            if self.current_role == "Teacher":
                cur.execute("""
                    SELECT co.OfferingID, c.CourseCode + ' - ' + c.CourseTitle + ' (' + d.DeptCode + ' / ' + co.SectionName + ')'
                    FROM [Project3].[COURSE_OFFERING] co
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    JOIN [Project3].[DEPARTMENT] d ON c.DeptID = d.DeptID
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    WHERE f.EmployeeNo = ?
                    ORDER BY co.OfferingID
                """, (self.current_id,))
            elif self.current_role == "Student":
                cur.execute("""
                    SELECT co.OfferingID, c.CourseCode + ' - ' + c.CourseTitle + ' (' + p.FirstName + ' ' + p.LastName + ')'
                    FROM [Project3].[ENROLLMENT] e
                    JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                    JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    WHERE s.RegistrationNo = ?
                    ORDER BY c.CourseCode
                """, (self.current_id,))
            else:
                cur.execute("""
                    SELECT co.OfferingID, c.CourseCode + ' - ' + c.CourseTitle + ' (' + f.EmployeeNo + ')'
                    FROM [Project3].[COURSE_OFFERING] co
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    ORDER BY co.OfferingID
                """)
            rows = cur.fetchall()
            mapping = {}
            if prompt_first:
                mapping[SELECT_PROMPT] = None
            elif include_all:
                mapping["All Courses"] = None
            for r in rows:
                mapping[r[1]] = r[0]
            self.combo_maps[map_key] = mapping
            combo["values"] = list(mapping.keys())
            if combo["values"]:
                combo.current(0)
            conn.close()
        except Exception as e:
            messagebox.showerror("Course Load Error", str(e))

    # ==================== PAGE 1: DASHBOARD ====================
    def build_dashboard_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Dashboard"] = page

        kpi_row = tk.Frame(page, bg=THEME["bg"])
        kpi_row.pack(fill="x", pady=(0, 16))

        self.stat_labels = {}
        self.stat_title_labels = {}

        if self.current_role == "Admin":
            stats = [
                ("s1", "Total Students",   "#38bdf8"),
                ("s2", "Total Faculty",    "#34d399"),
                ("s3", "Offered Courses",  "#c084fc"),
                ("s4", "Departments",      "#fb923c"),
            ]
        elif self.current_role == "Student":
            stats = [
                ("s1", "Registration No",  "#38bdf8"),
                ("s2", "My Teachers",      "#34d399"),
                ("s3", "My Courses",       "#c084fc"),
                ("s4", "Assignments",      "#f472b6"),
            ]
        else:  # Teacher
            stats = [
                ("s1", "My Students",      "#38bdf8"),
                ("s2", "Faculty ID",       "#34d399"),
                ("s3", "Assigned Courses", "#c084fc"),
                ("s4", "Assignments",      "#f472b6"),
            ]

        for idx, (k, title, col) in enumerate(stats):
            card = tk.Frame(kpi_row, bg=THEME["card"], highlightbackground=THEME["border"], highlightthickness=1)
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0))
            kpi_row.columnconfigure(idx, weight=1)

            tk.Frame(card, bg=col, height=5).pack(fill="x")

            inner = tk.Frame(card, bg=THEME["card"], padx=16, pady=14)
            inner.pack(fill="both", expand=True)

            tlbl = tk.Label(inner, text=title.upper(), font=("Segoe UI", 8, "bold"), bg=THEME["card"], fg=THEME["text_muted"])
            tlbl.pack(anchor="w")
            lbl = tk.Label(inner, text="0", font=("Segoe UI", 24, "bold"), bg=THEME["card"], fg=col)
            lbl.pack(anchor="w", pady=(4, 0))

            self.stat_labels[k] = lbl
            self.stat_title_labels[k] = tlbl

        mid = tk.Frame(page, bg=THEME["bg"])
        mid.pack(fill="both", expand=True)
        mid.columnconfigure(0, weight=3)
        mid.columnconfigure(1, weight=2)

        left_col = tk.Frame(mid, bg=THEME["bg"])
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        tk.Label(left_col, text="Administrative & Academic Quick Actions", font=("Segoe UI", 11, "bold"), bg=THEME["bg"], fg="#ffffff").pack(anchor="w", pady=(0, 8))

        tiles_grid = tk.Frame(left_col, bg=THEME["bg"])
        tiles_grid.pack(fill="both", expand=True)

        if self.current_role == "Admin":
            tiles = [
                ("👨‍🏫  Manage Faculty",         "View or remove university faculty members",   "Teachers",    "#34d399"),
                ("👔  New Faculty Onboarding", "Register a new faculty member (Admin Only)",  "AddFaculty",  "#38bdf8"),
                ("🎓  Manage Students",        "View, search, or remove enrolled students",   "Students",    "#60a5fa"),
                ("📝  New Student Admission",  "Register a new student into a program",       "Admissions",  "#c084fc"),
                ("📋  Attendance Overview",    "View read-only class attendance logs",        "Attendance",  "#2dd4bf"),
                ("🏆  Final Grades & GPA",     "Inspect semester grades and GPA transcripts",  "Grades",      "#fbbf24"),
            ]
        elif self.current_role == "Teacher":
            tiles = [
                ("👤  My Faculty Profile",   "View my personal & academic details",   "Teachers",    "#34d399"),
                ("📘  My Assigned Courses",  "View all courses I teach across depts", "Courses",     "#38bdf8"),
                ("🎓  My Enrolled Students", "View students enrolled in my courses",  "Students",    "#c084fc"),
                ("📋  Course Attendance",    "Select course & mark student attendance","Attendance", "#2dd4bf"),
                ("📌  Upload Assignments",   "Upload documents & extend deadlines",   "Assignments", "#f472b6"),
                ("📖  Lecture Notes",        "Upload lecture slides & study files",   "Lectures",    "#fbbf24"),
            ]
        else:
            tiles = [
                ("👤  My Student Profile",   "View my registration & department",     "Students",    "#38bdf8"),
                ("👨‍🏫  My Courses & Teachers","Teachers teaching my enrolled courses", "Courses",     "#34d399"),
                ("📋  My Attendance",        "Select course & view attendance graph", "Attendance",  "#2dd4bf"),
                ("📌  My Assignments",       "Select course & submit solutions",      "Assignments", "#f472b6"),
                ("📖  Lecture Notes",        "Select course & view lecture slides",   "Lectures",    "#c084fc"),
                ("📊  My Midterm Marks",     "Select course & check midterm scores",  "Midterms",    "#fbbf24"),
            ]

        for idx, (t_title, t_desc, target, accent_c) in enumerate(tiles):
            card = tk.Frame(tiles_grid, bg=THEME["card"], cursor="hand2", highlightbackground=THEME["border"], highlightthickness=1)
            card.grid(row=idx // 2, column=idx % 2, padx=6, pady=6, sticky="nsew")
            tiles_grid.columnconfigure(idx % 2, weight=1)
            tiles_grid.rowconfigure(idx // 2, weight=1)

            stripe = tk.Frame(card, bg=accent_c, width=6)
            stripe.pack(side="left", fill="y")

            body = tk.Frame(card, bg=THEME["card"], padx=14, pady=12)
            body.pack(side="left", fill="both", expand=True)

            l1 = tk.Label(body, text=t_title, font=("Segoe UI", 10, "bold"), bg=THEME["card"], fg="#ffffff", cursor="hand2")
            l1.pack(anchor="w")
            l2 = tk.Label(body, text=t_desc, font=("Segoe UI", 8), bg=THEME["card"], fg=THEME["text_muted"], cursor="hand2")
            l2.pack(anchor="w", pady=(3, 0))

            for w in (card, stripe, body, l1, l2):
                w.bind("<Button-1>", lambda e, t=target: self.show_page(t))

        if self.current_role in ("Teacher", "Student"):
            ql_box = tk.Frame(left_col, bg="#17232c", padx=12, pady=10, highlightbackground="#fb923c", highlightthickness=1)
            ql_box.pack(fill="x", pady=(8, 0))

            ql_header = tk.Frame(ql_box, bg="#17232c")
            ql_header.pack(fill="x")
            tk.Label(ql_header, text="⏰ Quick Link: Upcoming Assignment Deadlines", font=("Segoe UI", 10, "bold"), bg="#17232c", fg="#fb923c").pack(side="left")
            tk.Button(ql_header, text="Open Assignments →", command=lambda: self.show_page("Assignments"), bg="#fb923c", fg="#04121b", font=("Segoe UI", 8, "bold"), padx=8, pady=2, bd=0, cursor="hand2").pack(side="right")

            self.deadlines_lbl = tk.Label(ql_box, text="Checking upcoming deadlines...", font=("Segoe UI", 9), bg="#17232c", fg="#fed7aa", justify="left", anchor="w")
            self.deadlines_lbl.pack(fill="x", pady=(4, 0))

        right_col = tk.Frame(mid, bg=THEME["card"], padx=16, pady=14, highlightbackground=THEME["border"], highlightthickness=1)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        graph_title = (
            "Student Enrollment by Department" if self.current_role == "Admin"
            else ("Course Attendance % (Ongoing Courses)" if self.current_role == "Student" else "Course Enrollment & Academic Chart")
        )
        tk.Label(right_col, text=graph_title, font=("Segoe UI", 11, "bold"), bg=THEME["card"], fg="#ffffff").pack(anchor="w")
        tk.Label(right_col, text="Live distribution across active academic programs", font=("Segoe UI", 8), bg=THEME["card"], fg=THEME["text_muted"]).pack(anchor="w", pady=(0, 6))
        self.bar_canvas = tk.Canvas(right_col, bg=THEME["card"], height=280, highlightthickness=0)
        self.bar_canvas.pack(fill="both", expand=True, pady=(6, 0))

    def refresh_dashboard(self):
        try:
            conn = get_connection()
            cur = conn.cursor()

            if self.current_role == "Admin":
                cur.execute("SELECT COUNT(*) FROM [Project3].[STUDENT]")
                self.stat_labels["s1"].config(text=str(cur.fetchone()[0]))
                cur.execute("SELECT COUNT(*) FROM [Project3].[FACULTY]")
                self.stat_labels["s2"].config(text=str(cur.fetchone()[0]))
                cur.execute("SELECT COUNT(*) FROM [Project3].[COURSE_OFFERING]")
                self.stat_labels["s3"].config(text=str(cur.fetchone()[0]))
                cur.execute("SELECT COUNT(*) FROM [Project3].[DEPARTMENT]")
                self.stat_labels["s4"].config(text=str(cur.fetchone()[0]))

                cur.execute("""
                    SELECT d.DeptCode, COUNT(s.StudentID)
                    FROM [Project3].[DEPARTMENT] d
                    LEFT JOIN [Project3].[PROGRAM] pr ON d.DeptID = pr.DeptID
                    LEFT JOIN [Project3].[STUDENT] s ON pr.ProgramID = s.ProgramID
                    GROUP BY d.DeptID, d.DeptCode
                    ORDER BY d.DeptID
                """)
                data = cur.fetchall()

            elif self.current_role == "Teacher":
                self.stat_title_labels["s1"].config(text="MY STUDENTS")
                self.stat_title_labels["s2"].config(text="FACULTY ID")
                self.stat_title_labels["s3"].config(text="ASSIGNED COURSES")
                cur.execute("""
                    SELECT COUNT(DISTINCT e.StudentID)
                    FROM [Project3].[ENROLLMENT] e
                    JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    WHERE f.EmployeeNo = ?
                """, (self.current_id,))
                self.stat_labels["s1"].config(text=str(cur.fetchone()[0]))
                self.stat_labels["s2"].config(text=self.current_id)
                cur.execute("""
                    SELECT COUNT(*) FROM [Project3].[COURSE_OFFERING] co
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    WHERE f.EmployeeNo = ?
                """, (self.current_id,))
                self.stat_labels["s3"].config(text=str(cur.fetchone()[0]))
                cur.execute("""
                    SELECT COUNT(*) FROM [Project3].[ASSIGNMENT] a
                    JOIN [Project3].[FACULTY] f ON a.FacultyID = f.FacultyID
                    WHERE f.EmployeeNo = ?
                """, (self.current_id,))
                self.stat_labels["s4"].config(text=str(cur.fetchone()[0]))

                cur.execute("""
                    SELECT c.CourseCode, COUNT(e.StudentID)
                    FROM [Project3].[COURSE_OFFERING] co
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    LEFT JOIN [Project3].[ENROLLMENT] e ON co.OfferingID = e.OfferingID
                    WHERE f.EmployeeNo = ?
                    GROUP BY c.CourseCode
                """, (self.current_id,))
                data = cur.fetchall()

            else:
                self.stat_labels["s1"].config(text=self.current_id)
                cur.execute("""
                    SELECT COUNT(DISTINCT co.FacultyID), COUNT(DISTINCT co.OfferingID)
                    FROM [Project3].[ENROLLMENT] e
                    JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                    JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                    WHERE s.RegistrationNo = ?
                """, (self.current_id,))
                r_st = cur.fetchone()
                self.stat_labels["s2"].config(text=str(r_st[0]))
                self.stat_labels["s3"].config(text=str(r_st[1]))
                cur.execute("""
                    SELECT COUNT(DISTINCT a.AssignmentID)
                    FROM [Project3].[ASSIGNMENT] a
                    JOIN [Project3].[COURSE_OFFERING] co_a ON a.OfferingID = co_a.OfferingID
                    JOIN [Project3].[COURSE_OFFERING] co_s ON co_a.CourseID = co_s.CourseID
                    JOIN [Project3].[ENROLLMENT] e ON co_s.OfferingID = e.OfferingID
                    JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                    WHERE s.RegistrationNo = ?
                """, (self.current_id,))
                self.stat_labels["s4"].config(text=str(cur.fetchone()[0]))

                # Ongoing courses show attendance % instead of premature final grades
                cur.execute("""
                    SELECT c.CourseCode,
                           CASE WHEN COUNT(att.AttendanceID) = 0 THEN 0
                                ELSE CAST(SUM(CASE WHEN att.Status = 'Present' THEN 1 ELSE 0 END) * 100 / COUNT(att.AttendanceID) AS INT)
                           END
                    FROM [Project3].[ENROLLMENT] e
                    JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                    JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    LEFT JOIN [Project3].[ATTENDANCE] att ON e.EnrollmentID = att.EnrollmentID
                    WHERE s.RegistrationNo = ?
                    GROUP BY c.CourseCode
                    ORDER BY c.CourseCode
                """, (self.current_id,))
                data = cur.fetchall()

            if self.current_role in ("Teacher", "Student"):
                if self.current_role == "Student":
                    cur.execute("""
                        SELECT DISTINCT TOP 4 c.CourseCode, a.Title, CONVERT(VARCHAR(16), a.Deadline, 120),
                               DATEDIFF(DAY, GETDATE(), a.Deadline)
                        FROM [Project3].[ASSIGNMENT] a
                        JOIN [Project3].[COURSE_OFFERING] co_a ON a.OfferingID = co_a.OfferingID
                        JOIN [Project3].[COURSE] c ON co_a.CourseID = c.CourseID
                        JOIN [Project3].[COURSE_OFFERING] co_s ON c.CourseID = co_s.CourseID
                        JOIN [Project3].[ENROLLMENT] e ON co_s.OfferingID = e.OfferingID
                        JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                        WHERE s.RegistrationNo = ? AND a.Deadline >= DATEADD(DAY, -1, GETDATE())
                        ORDER BY CONVERT(VARCHAR(16), a.Deadline, 120) ASC
                    """, (self.current_id,))
                else:
                    cur.execute("""
                        SELECT TOP 4 c.CourseCode, a.Title, CONVERT(VARCHAR(16), a.Deadline, 120),
                               DATEDIFF(DAY, GETDATE(), a.Deadline)
                        FROM [Project3].[ASSIGNMENT] a
                        JOIN [Project3].[COURSE_OFFERING] co ON a.OfferingID = co.OfferingID
                        JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                        JOIN [Project3].[FACULTY] f ON a.FacultyID = f.FacultyID
                        WHERE f.EmployeeNo = ? AND a.Deadline >= DATEADD(DAY, -1, GETDATE())
                        ORDER BY a.Deadline ASC
                    """, (self.current_id,))
                due_rows = cur.fetchall()
                if due_rows:
                    lines = [f"• [{r[0]}] {r[1]} — Due: {r[2]} ({max(0, r[3])} day(s) remaining)" for r in due_rows]
                    self.deadlines_lbl.config(text="\n".join(lines))
                else:
                    self.deadlines_lbl.config(text="• No upcoming assignment deadlines found.")

            conn.close()
            self.draw_stats_graph(data)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def draw_stats_graph(self, data):
        c = self.bar_canvas
        c.delete("all")
        if not data: return
        max_val = max([r[1] for r in data] + [1])
        bar_w, gap, start_x, base_y = 32, 20, 22, 240

        for idx, (code, count) in enumerate(data):
            x1 = start_x + idx * (bar_w + gap)
            x2 = x1 + bar_w
            bh = int((count / max_val) * 185)
            y1 = base_y - bh
            _, col = DEPT_COLORS.get(code[:3], ("#0e2f44", THEME["accent"]))
            c.create_rectangle(x1, 35, x2, base_y, fill=THEME["input_bg"], outline="")
            c.create_rectangle(x1, y1, x2, base_y, fill=col, outline="")
            c.create_text((x1 + x2)//2, y1 - 10, text=str(count), font=("Segoe UI", 8, "bold"), fill="#ffffff")
            c.create_text((x1 + x2)//2, base_y + 15, text=code, font=("Segoe UI", 8, "bold"), fill=THEME["text_muted"])

    # ==================== PAGE 2: TEACHERS / FACULTY DIRECTORY ====================
    def build_teachers_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Teachers"] = page

        if self.current_role == "Teacher":
            tk.Label(page, text="👤 My Faculty Profile", font=("Segoe UI", 13, "bold"), bg=THEME["bg"], fg="#ffffff").pack(anchor="w", pady=(0, 10))
            self.profile_container = tk.Frame(page, bg=THEME["card"], padx=28, pady=24, highlightbackground=THEME["accent"], highlightthickness=2)
            self.profile_container.pack(fill="x", pady=(0, 14))
        else:
            top_bar = tk.Frame(page, bg=THEME["card"], padx=14, pady=10, highlightbackground=THEME["border"], highlightthickness=1)
            top_bar.pack(fill="x")
            tk.Label(top_bar, text="👨‍🏫 University Faculty Directory (Admin Management)", font=("Segoe UI", 11, "bold"), bg=THEME["card"], fg="#ffffff").pack(side="left")

            tk.Button(
                top_bar, text="🗑️ Remove Selected Faculty", command=self.remove_faculty,
                bg="#e11d48", fg="#ffffff", font=("Segoe UI", 9, "bold"), padx=12, pady=5, bd=0, cursor="hand2"
            ).pack(side="right", padx=(8, 0))

            tk.Button(
                top_bar, text="+ Add New Faculty", command=lambda: self.show_page("AddFaculty"),
                bg=THEME["accent"], fg="#04121b", font=("Segoe UI", 9, "bold"), padx=12, pady=5, bd=0, cursor="hand2"
            ).pack(side="right")

            self.tree_teachers = self.create_table(page, ("FacultyID", "EmployeeNo", "Faculty Name", "Designation", "Department", "Email", "Phone"), [75, 100, 175, 160, 175, 185, 115])

    def remove_faculty(self):
        if self.current_role != "Admin":
            return
        sel = self.tree_teachers.focus()
        if not sel:
            messagebox.showwarning("Selection Required", "Please select a faculty member from the table to remove.")
            return
        vals = self.tree_teachers.item(sel, "values")
        fac_id, emp_no, fac_name = vals[0], vals[1], vals[2]

        if not messagebox.askyesno("Confirm Faculty Removal", f"Are you sure you want to permanently remove {fac_name} ({emp_no})?"):
            return

        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT PersonID FROM [Project3].[FACULTY] WHERE FacultyID = ?", (fac_id,))
            row = cur.fetchone()
            person_id = row[0] if row else None

            cur.execute("SELECT TOP 1 FacultyID FROM [Project3].[FACULTY] WHERE FacultyID <> ? ORDER BY FacultyID", (fac_id,))
            alt = cur.fetchone()
            if alt:
                cur.execute("UPDATE [Project3].[COURSE_OFFERING] SET FacultyID = ? WHERE FacultyID = ?", (alt[0], fac_id))
            else:
                cur.execute("DELETE FROM [Project3].[COURSE_OFFERING] WHERE FacultyID = ?", (fac_id,))

            cur.execute("DELETE FROM [Project3].[ASSIGNMENT_SUBMISSION] WHERE AssignmentID IN (SELECT AssignmentID FROM [Project3].[ASSIGNMENT] WHERE FacultyID = ?)", (fac_id,))
            cur.execute("DELETE FROM [Project3].[ASSIGNMENT] WHERE FacultyID = ?", (fac_id,))
            cur.execute("DELETE FROM [Project3].[LECTURE_NOTE] WHERE FacultyID = ?", (fac_id,))
            cur.execute("DELETE FROM [Project3].[FACULTY] WHERE FacultyID = ?", (fac_id,))
            if person_id:
                cur.execute("DELETE FROM [Project3].[PERSON] WHERE PersonID = ?", (person_id,))

            conn.commit()
            conn.close()
            messagebox.showinfo("Faculty Removed", f"Faculty member {fac_name} ({emp_no}) has been removed from the database.")
            self.load_teachers()
        except Exception as e:
            messagebox.showerror("Removal Error", str(e))

    def load_teachers(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            if self.current_role == "Teacher":
                for w in self.profile_container.winfo_children():
                    w.destroy()
                cur.execute("""
                    SELECT f.EmployeeNo, p.FirstName + ' ' + p.LastName, f.Designation,
                           d.DeptName, d.Building, p.Email, p.Phone, p.CNIC, f.HireDate
                    FROM [Project3].[FACULTY] f
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    JOIN [Project3].[DEPARTMENT] d ON f.DeptID = d.DeptID
                    WHERE f.EmployeeNo = ?
                """, (self.current_id,))
                row = cur.fetchone()

                cur.execute("""
                    SELECT c.CourseCode + ' - ' + c.CourseTitle + ' [' + d.DeptName + ']'
                    FROM [Project3].[COURSE_OFFERING] co
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    JOIN [Project3].[DEPARTMENT] d ON c.DeptID = d.DeptID
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    WHERE f.EmployeeNo = ?
                """, (self.current_id,))
                assigned_list = [r[0] for r in cur.fetchall()]
                conn.close()

                if row:
                    header = tk.Frame(self.profile_container, bg=THEME["sidebar_head"], padx=20, pady=16)
                    header.pack(fill="x", pady=(0, 16))
                    tk.Label(header, text=f"🎓  {row[1]}", font=("Segoe UI", 16, "bold"), bg=THEME["sidebar_head"], fg="#ffffff").pack(anchor="w")
                    tk.Label(header, text=f"{row[2]}  •  Department of {row[3]} ({row[4]})", font=("Segoe UI", 10, "bold"), bg=THEME["sidebar_head"], fg=THEME["accent"]).pack(anchor="w", pady=(3, 0))

                    grid = tk.Frame(self.profile_container, bg=THEME["card"])
                    grid.pack(fill="x")
                    details = [
                        ("Employee ID:", row[0]),
                        ("Designation:", row[2]),
                        ("Home Department:", row[3]),
                        ("Office Building:", row[4]),
                        ("Official Email:", row[5]),
                        ("Contact Phone:", row[6]),
                        ("CNIC Number:", row[7]),
                        ("Joining Date:", str(row[8])),
                    ]
                    for idx, (k, v) in enumerate(details):
                        r_idx, c_idx = idx // 2, (idx % 2) * 2
                        tk.Label(grid, text=k, font=("Segoe UI", 10, "bold"), bg=THEME["card"], fg=THEME["text_muted"]).grid(row=r_idx, column=c_idx, sticky="w", pady=6, padx=(0, 10))
                        tk.Label(grid, text=v, font=("Segoe UI", 10), bg=THEME["card"], fg="#ffffff").grid(row=r_idx, column=c_idx + 1, sticky="w", pady=6, padx=(0, 40))

                    teach_box = tk.Frame(self.profile_container, bg=THEME["input_bg"], padx=16, pady=12, highlightbackground=THEME["accent"], highlightthickness=1)
                    teach_box.pack(fill="x", pady=(16, 0))
                    tk.Label(teach_box, text=f"📘 Current Teaching Load ({len(assigned_list)} Courses Across Departments):", font=("Segoe UI", 10, "bold"), bg=THEME["input_bg"], fg=THEME["accent"]).pack(anchor="w")
                    for item in assigned_list:
                        tk.Label(teach_box, text=f"   •  {item}", font=("Segoe UI", 9, "bold"), bg=THEME["input_bg"], fg="#ffffff").pack(anchor="w", pady=2)
            else:
                for r in self.tree_teachers.get_children(): self.tree_teachers.delete(r)
                cur.execute("""
                    SELECT f.FacultyID, f.EmployeeNo, p.FirstName + ' ' + p.LastName,
                           f.Designation, d.DeptName, p.Email, p.Phone
                    FROM [Project3].[FACULTY] f
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    JOIN [Project3].[DEPARTMENT] d ON f.DeptID = d.DeptID
                    ORDER BY f.FacultyID
                """)
                for row in cur.fetchall():
                    self.tree_teachers.insert("", "end", values=tuple(row))
                conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ==================== PAGE 2B: NEW FACULTY ONBOARDING (ADMIN ONLY) ====================
    def build_add_faculty_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["AddFaculty"] = page

        card = tk.Frame(page, bg=THEME["card"], highlightbackground=THEME["border"], highlightthickness=1)
        card.pack(fill="x", pady=(4, 0))

        banner = tk.Frame(card, bg=THEME["sidebar_head"], padx=24, pady=16)
        banner.pack(fill="x")
        tk.Label(banner, text="👔  New Faculty Onboarding Form", font=("Segoe UI", 14, "bold"), bg=THEME["sidebar_head"], fg="#ffffff").pack(anchor="w")
        tk.Label(banner, text="Administrator Access Only  •  Create official faculty profile & assign academic department", font=("Segoe UI", 9), bg=THEME["sidebar_head"], fg=THEME["accent"]).pack(anchor="w", pady=(2, 0))

        body = tk.Frame(card, bg=THEME["card"], padx=28, pady=24)
        body.pack(fill="x")
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)

        self.fac_entries = {}

        left_sec = tk.LabelFrame(body, text="  1. Personal & Identity Details  ", font=("Segoe UI", 10, "bold"), bg=THEME["card"], fg=THEME["accent"], padx=18, pady=14)
        left_sec.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        left_fields = [
            ("First Name:", "fname"),
            ("Last Name:", "lname"),
            ("CNIC (61101-1234567-9):", "cnic"),
            ("Official Email:", "email"),
            ("Contact Phone:", "phone"),
        ]
        for idx, (lbl, key) in enumerate(left_fields):
            tk.Label(left_sec, text=lbl, font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=idx, column=0, sticky="w", pady=7)
            ent = tk.Entry(left_sec, width=30, font=("Segoe UI", 10), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff", relief="solid", bd=1)
            ent.grid(row=idx, column=1, padx=(12, 0), pady=7, ipady=4)
            self.fac_entries[key] = ent

        tk.Label(left_sec, text="Gender:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=5, column=0, sticky="w", pady=7)
        self.fac_gender_combo = ttk.Combobox(left_sec, values=["Male", "Female", "Other"], width=28, font=("Segoe UI", 10), state="readonly")
        self.fac_gender_combo.current(0)
        self.fac_gender_combo.grid(row=5, column=1, padx=(12, 0), pady=7, ipady=3)

        right_sec = tk.LabelFrame(body, text="  2. Academic Appointment & Department  ", font=("Segoe UI", 10, "bold"), bg=THEME["card"], fg="#34d399", padx=18, pady=14)
        right_sec.grid(row=0, column=1, sticky="nsew", padx=(14, 0))

        tk.Label(right_sec, text="Employee ID (e.g. FAC-016):", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=0, column=0, sticky="w", pady=7)
        emp_ent = tk.Entry(right_sec, width=30, font=("Segoe UI", 10), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff", relief="solid", bd=1)
        emp_ent.grid(row=0, column=1, padx=(12, 0), pady=7, ipady=4)
        self.fac_entries["empno"] = emp_ent

        tk.Label(right_sec, text="Academic Designation:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=1, column=0, sticky="w", pady=7)
        self.fac_desig_combo = ttk.Combobox(right_sec, values=["Lecturer", "Assistant Professor", "Associate Professor", "Professor"], width=28, font=("Segoe UI", 10), state="readonly")
        self.fac_desig_combo.current(1)
        self.fac_desig_combo.grid(row=1, column=1, padx=(12, 0), pady=7, ipady=3)

        tk.Label(right_sec, text="Assigned Department:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=2, column=0, sticky="w", pady=7)
        self.fac_dept_combo = ttk.Combobox(right_sec, width=28, font=("Segoe UI", 10), state="readonly")
        self.fac_dept_combo.grid(row=2, column=1, padx=(12, 0), pady=7, ipady=3)
        self.fac_dept_map = {}
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT DeptID, DeptName + ' (' + DeptCode + ')' FROM [Project3].[DEPARTMENT] ORDER BY DeptID")
            self.fac_dept_map = {r[1]: r[0] for r in cur.fetchall()}
            self.fac_dept_combo["values"] = list(self.fac_dept_map.keys())
            if self.fac_dept_combo["values"]: self.fac_dept_combo.current(0)
            conn.close()
        except Exception: pass

        note_box = tk.Frame(right_sec, bg=THEME["input_bg"], padx=12, pady=10)
        note_box.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(18, 0))
        tk.Label(note_box, text="ℹ️  Once registered, the faculty member can immediately sign in using their Employee ID (e.g., FAC-016) and default password 1234.", font=("Segoe UI", 8), bg=THEME["input_bg"], fg="#7dd3fc", wraplength=360, justify="left").pack(anchor="w")

        footer = tk.Frame(card, bg=THEME["sidebar_head"], padx=28, pady=14, highlightbackground=THEME["border"], highlightthickness=1)
        footer.pack(fill="x")
        tk.Button(footer, text="✓ Confirm & Register Faculty", command=self.submit_new_faculty, bg=THEME["accent"], fg="#04121b", activebackground=THEME["accent_dark"], activeforeground="#ffffff", font=("Segoe UI", 10, "bold"), padx=20, pady=8, bd=0, cursor="hand2").pack(side="left")
        tk.Button(footer, text="Clear Form", command=self.clear_faculty_form, bg=THEME["input_bg"], fg="#ffffff", font=("Segoe UI", 9, "bold"), padx=14, pady=8, bd=0, cursor="hand2").pack(side="left", padx=10)

    def clear_faculty_form(self):
        for e in self.fac_entries.values():
            e.delete(0, tk.END)

    def submit_new_faculty(self):
        if self.current_role != "Admin":
            messagebox.showerror("Access Denied", "Only administrators are authorized to register new faculty members.")
            return
        fname = self.fac_entries["fname"].get().strip()
        lname = self.fac_entries["lname"].get().strip()
        cnic = self.fac_entries["cnic"].get().strip()
        empno = self.fac_entries["empno"].get().strip()
        email = self.fac_entries["email"].get().strip()
        phone = self.fac_entries["phone"].get().strip()

        if not fname or not lname or not cnic or not empno or not email:
            messagebox.showwarning("Missing Information", "Please fill in all required fields (Name, CNIC, Employee ID, and Email).")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO [Project3].[PERSON] (CNIC, FirstName, LastName, Gender, Email, Phone, PersonType)
                OUTPUT INSERTED.PersonID
                VALUES (?, ?, ?, ?, ?, ?, 'Faculty')
            """, (cnic, fname, lname, self.fac_gender_combo.get(), email, phone))
            pid = cur.fetchone()[0]
            cur.execute("""
                INSERT INTO [Project3].[FACULTY] (PersonID, DeptID, EmployeeNo, Designation, HireDate)
                VALUES (?, ?, ?, ?, CAST(GETDATE() AS DATE))
            """, (pid, self.fac_dept_map.get(self.fac_dept_combo.get(), 1), empno, self.fac_desig_combo.get()))
            conn.commit()
            conn.close()
            messagebox.showinfo("Faculty Registered", f"Faculty member {fname} {lname} ({empno}) has been successfully registered.")
            self.clear_faculty_form()
        except Exception as e:
            messagebox.showerror("Registration Error", str(e))

    # ==================== PAGE 3: STUDENTS / STUDENT PROFILE ====================
    def build_students_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Students"] = page

        self.cur_dept = "ALL"
        self.stu_search = tk.StringVar()

        if self.current_role == "Student":
            tk.Label(page, text="👤 My Student Academic Profile", font=("Segoe UI", 13, "bold"), bg=THEME["bg"], fg="#ffffff").pack(anchor="w", pady=(0, 10))
            self.stu_profile_container = tk.Frame(page, bg=THEME["card"], padx=28, pady=24, highlightbackground=THEME["accent"], highlightthickness=2)
            self.stu_profile_container.pack(fill="x", pady=(0, 14))
        else:
            bar = tk.Frame(page, bg=THEME["card"], padx=12, pady=9, highlightbackground=THEME["border"], highlightthickness=1)
            bar.pack(fill="x")
            tk.Label(bar, text="Department:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").pack(side="left", padx=4)
            tk.Button(bar, text="ALL", font=("Segoe UI", 8, "bold"), bg=THEME["accent"], fg="#04121b", bd=0, padx=9, pady=4, command=lambda: self.load_students("ALL")).pack(side="left", padx=2)
            for code, (bg_c, fg_c) in DEPT_COLORS.items():
                tk.Button(bar, text=code, font=("Segoe UI", 8, "bold"), bg=bg_c, fg=fg_c, bd=0, padx=8, pady=4, command=lambda c=code: self.load_students(c)).pack(side="left", padx=2)

            if self.current_role == "Admin":
                tk.Button(
                    bar, text="🗑️ Remove Student", command=self.remove_student,
                    bg="#e11d48", fg="#ffffff", font=("Segoe UI", 8, "bold"), padx=10, pady=4, bd=0, cursor="hand2"
                ).pack(side="right", padx=(6, 2))

            tk.Button(bar, text="Search", command=lambda: self.load_students(self.cur_dept), bg=THEME["accent"], fg="#04121b", font=("Segoe UI", 8, "bold"), padx=10, pady=4, bd=0).pack(side="right", padx=3)
            tk.Entry(bar, textvariable=self.stu_search, width=16, bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff").pack(side="right", padx=3, ipady=2)

            self.tree_students = self.create_table(page, ("ID", "RegNo", "Student Name", "Department", "Program", "CNIC", "Status"), [50, 115, 165, 185, 85, 135, 90])
            for code, (bg_c, fg_c) in DEPT_COLORS.items():
                self.tree_students.tag_configure(code, background=bg_c, foreground=fg_c)

    def remove_student(self):
        if self.current_role != "Admin":
            return
        sel = self.tree_students.focus()
        if not sel:
            messagebox.showwarning("Selection Required", "Please select a student row from the table to remove.")
            return
        vals = self.tree_students.item(sel, "values")
        stu_id, reg_no, stu_name = vals[0], vals[1], vals[2]

        if not messagebox.askyesno("Confirm Student Removal", f"Are you sure you want to permanently remove student {stu_name} ({reg_no})?"):
            return

        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT PersonID FROM [Project3].[STUDENT] WHERE StudentID = ?", (stu_id,))
            row = cur.fetchone()
            person_id = row[0] if row else None

            cur.execute("DELETE FROM [Project3].[ATTENDANCE] WHERE EnrollmentID IN (SELECT EnrollmentID FROM [Project3].[ENROLLMENT] WHERE StudentID = ?)", (stu_id,))
            cur.execute("DELETE FROM [Project3].[ASSESSMENT_RESULT] WHERE EnrollmentID IN (SELECT EnrollmentID FROM [Project3].[ENROLLMENT] WHERE StudentID = ?)", (stu_id,))
            cur.execute("DELETE FROM [Project3].[FINAL_GRADE] WHERE EnrollmentID IN (SELECT EnrollmentID FROM [Project3].[ENROLLMENT] WHERE StudentID = ?)", (stu_id,))
            cur.execute("DELETE FROM [Project3].[ENROLLMENT] WHERE StudentID = ?", (stu_id,))
            cur.execute("DELETE FROM [Project3].[ASSIGNMENT_SUBMISSION] WHERE StudentID = ?", (stu_id,))
            cur.execute("DELETE FROM [Project3].[STUDENT_SCHOLARSHIP] WHERE StudentID = ?", (stu_id,))
            cur.execute("DELETE FROM [Project3].[FEE_PAYMENT] WHERE VoucherID IN (SELECT VoucherID FROM [Project3].[FEE_VOUCHER] WHERE StudentID = ?)", (stu_id,))
            cur.execute("DELETE FROM [Project3].[FEE_VOUCHER] WHERE StudentID = ?", (stu_id,))
            cur.execute("DELETE FROM [Project3].[STUDENT] WHERE StudentID = ?", (stu_id,))
            if person_id:
                cur.execute("DELETE FROM [Project3].[BOOK_ISSUE] WHERE PersonID = ?", (person_id,))
                cur.execute("DELETE FROM [Project3].[PERSON] WHERE PersonID = ?", (person_id,))

            conn.commit()
            conn.close()
            messagebox.showinfo("Student Removed", f"Student {stu_name} ({reg_no}) has been removed from the database.")
            self.load_students(self.cur_dept)
        except Exception as e:
            messagebox.showerror("Removal Error", str(e))

    def load_students(self, dept_code="ALL"):
        self.cur_dept = dept_code
        try:
            conn = get_connection()
            cur = conn.cursor()

            if self.current_role == "Student":
                for w in self.stu_profile_container.winfo_children():
                    w.destroy()
                cur.execute("""
                    SELECT s.RegistrationNo, p.FirstName + ' ' + p.LastName, d.DeptName,
                           pr.ProgramName, pr.ProgramCode, p.CNIC, p.Email, p.Phone,
                           s.BatchYear, s.AdmissionDate, s.AcademicStatus
                    FROM [Project3].[STUDENT] s
                    JOIN [Project3].[PERSON] p ON s.PersonID = p.PersonID
                    JOIN [Project3].[PROGRAM] pr ON s.ProgramID = pr.ProgramID
                    JOIN [Project3].[DEPARTMENT] d ON pr.DeptID = d.DeptID
                    WHERE s.RegistrationNo = ?
                """, (self.current_id,))
                row = cur.fetchone()

                cur.execute("""
                    SELECT c.CourseCode + ' - ' + c.CourseTitle + ' (Instructor: ' + p.FirstName + ' ' + p.LastName + ')'
                    FROM [Project3].[ENROLLMENT] e
                    JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                    JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    WHERE s.RegistrationNo = ?
                    ORDER BY c.CourseCode
                """, (self.current_id,))
                enrolled_list = [r[0] for r in cur.fetchall()]
                conn.close()

                if row:
                    header = tk.Frame(self.stu_profile_container, bg=THEME["sidebar_head"], padx=20, pady=16)
                    header.pack(fill="x", pady=(0, 16))
                    tk.Label(header, text=f"🎓  {row[1]}", font=("Segoe UI", 16, "bold"), bg=THEME["sidebar_head"], fg="#ffffff").pack(anchor="w")
                    tk.Label(header, text=f"{row[3]} ({row[4]})  •  Department of {row[2]}  •  Status: {row[10]}", font=("Segoe UI", 10, "bold"), bg=THEME["sidebar_head"], fg=THEME["accent"]).pack(anchor="w", pady=(3, 0))

                    grid = tk.Frame(self.stu_profile_container, bg=THEME["card"])
                    grid.pack(fill="x")
                    details = [
                        ("Registration No:", row[0]),
                        ("Degree Program:", f"{row[3]} ({row[4]})"),
                        ("Department:", row[2]),
                        ("Academic Batch:", f"Fall {row[8]}"),
                        ("CNIC Number:", row[5]),
                        ("University Email:", row[6]),
                        ("Contact Phone:", row[7]),
                        ("Admission Date:", str(row[9])),
                    ]
                    for idx, (k, v) in enumerate(details):
                        r_idx, c_idx = idx // 2, (idx % 2) * 2
                        tk.Label(grid, text=k, font=("Segoe UI", 10, "bold"), bg=THEME["card"], fg=THEME["text_muted"]).grid(row=r_idx, column=c_idx, sticky="w", pady=6, padx=(0, 10))
                        tk.Label(grid, text=v, font=("Segoe UI", 10), bg=THEME["card"], fg="#ffffff").grid(row=r_idx, column=c_idx + 1, sticky="w", pady=6, padx=(0, 40))

                    enr_box = tk.Frame(self.stu_profile_container, bg=THEME["input_bg"], padx=16, pady=12, highlightbackground=THEME["accent"], highlightthickness=1)
                    enr_box.pack(fill="x", pady=(16, 0))
                    tk.Label(enr_box, text=f"📘 Currently Enrolled Courses ({len(enrolled_list)} Active Subjects):", font=("Segoe UI", 10, "bold"), bg=THEME["input_bg"], fg=THEME["accent"]).pack(anchor="w")
                    for item in enrolled_list:
                        tk.Label(enr_box, text=f"   •  {item}", font=("Segoe UI", 9, "bold"), bg=THEME["input_bg"], fg="#ffffff").pack(anchor="w", pady=2)
                return

            for r in self.tree_students.get_children(): self.tree_students.delete(r)
            q = f"%{self.stu_search.get().strip()}%"

            if self.current_role == "Admin":
                sql = """
                    SELECT s.StudentID, s.RegistrationNo, p.FirstName + ' ' + p.LastName,
                           d.DeptName, pr.ProgramCode, p.CNIC, s.AcademicStatus, d.DeptCode
                    FROM [Project3].[STUDENT] s
                    JOIN [Project3].[PERSON] p ON s.PersonID = p.PersonID
                    JOIN [Project3].[PROGRAM] pr ON s.ProgramID = pr.ProgramID
                    JOIN [Project3].[DEPARTMENT] d ON pr.DeptID = d.DeptID
                    WHERE (s.RegistrationNo LIKE ? OR (p.FirstName + ' ' + p.LastName) LIKE ?)
                """
                params = [q, q]
                if dept_code != "ALL":
                    sql += " AND d.DeptCode = ?"
                    params.append(dept_code)
                sql += " ORDER BY d.DeptID, s.StudentID"

            else:  # Teacher
                sql = """
                    SELECT DISTINCT s.StudentID, s.RegistrationNo, p.FirstName + ' ' + p.LastName,
                           d.DeptName, pr.ProgramCode, p.CNIC, s.AcademicStatus, d.DeptCode
                    FROM [Project3].[STUDENT] s
                    JOIN [Project3].[PERSON] p ON s.PersonID = p.PersonID
                    JOIN [Project3].[PROGRAM] pr ON s.ProgramID = pr.ProgramID
                    JOIN [Project3].[DEPARTMENT] d ON pr.DeptID = d.DeptID
                    JOIN [Project3].[ENROLLMENT] e ON s.StudentID = e.StudentID
                    JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    WHERE f.EmployeeNo = ? AND (s.RegistrationNo LIKE ? OR (p.FirstName + ' ' + p.LastName) LIKE ?)
                """
                params = [self.current_id, q, q]
                if dept_code != "ALL":
                    sql += " AND d.DeptCode = ?"
                    params.append(dept_code)
                sql += " ORDER BY s.StudentID"

            cur.execute(sql, tuple(params))
            for row in cur.fetchall():
                self.tree_students.insert("", "end", values=tuple(row[:7]), tags=(row[7],))
            conn.close()
        except Exception as e: messagebox.showerror("Error", str(e))

    # ==================== PAGE 4: NEW ADMISSION (ADMIN ONLY) ====================
    def build_admissions_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Admissions"] = page

        card = tk.Frame(page, bg=THEME["card"], highlightbackground=THEME["border"], highlightthickness=1)
        card.pack(fill="x", pady=(4, 0))

        banner = tk.Frame(card, bg=THEME["sidebar_head"], padx=24, pady=16)
        banner.pack(fill="x")
        tk.Label(banner, text="📝  New Student Admission Form", font=("Segoe UI", 14, "bold"), bg=THEME["sidebar_head"], fg="#ffffff").pack(anchor="w")
        tk.Label(banner, text="Administrator Access Only  •  Enroll a new student into an undergraduate degree program", font=("Segoe UI", 9), bg=THEME["sidebar_head"], fg=THEME["accent"]).pack(anchor="w", pady=(2, 0))

        body = tk.Frame(card, bg=THEME["card"], padx=28, pady=24)
        body.pack(fill="x")
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)

        self.adm_entries = {}

        left_sec = tk.LabelFrame(body, text="  1. Student Personal Information  ", font=("Segoe UI", 10, "bold"), bg=THEME["card"], fg=THEME["accent"], padx=18, pady=14)
        left_sec.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        left_fields = [
            ("First Name:", "fname"),
            ("Last Name:", "lname"),
            ("CNIC (61101-1234567-9):", "cnic"),
            ("Email Address:", "email"),
            ("Phone Number:", "phone"),
        ]
        for idx, (lbl, key) in enumerate(left_fields):
            tk.Label(left_sec, text=lbl, font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=idx, column=0, sticky="w", pady=7)
            ent = tk.Entry(left_sec, width=30, font=("Segoe UI", 10), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff", relief="solid", bd=1)
            ent.grid(row=idx, column=1, padx=(12, 0), pady=7, ipady=4)
            self.adm_entries[key] = ent

        tk.Label(left_sec, text="Gender:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=5, column=0, sticky="w", pady=7)
        self.adm_gender_combo = ttk.Combobox(left_sec, values=["Male", "Female", "Other"], width=28, font=("Segoe UI", 10), state="readonly")
        self.adm_gender_combo.current(0)
        self.adm_gender_combo.grid(row=5, column=1, padx=(12, 0), pady=7, ipady=3)

        right_sec = tk.LabelFrame(body, text="  2. Academic Enrollment Details  ", font=("Segoe UI", 10, "bold"), bg=THEME["card"], fg="#c084fc", padx=18, pady=14)
        right_sec.grid(row=0, column=1, sticky="nsew", padx=(14, 0))

        tk.Label(right_sec, text="Registration No:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=0, column=0, sticky="w", pady=7)
        reg_ent = tk.Entry(right_sec, width=30, font=("Segoe UI", 10), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff", relief="solid", bd=1)
        reg_ent.grid(row=0, column=1, padx=(12, 0), pady=7, ipady=4)
        self.adm_entries["regno"] = reg_ent

        tk.Label(right_sec, text="Department & Program:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=1, column=0, sticky="w", pady=7)
        self.prog_combo = ttk.Combobox(right_sec, width=28, font=("Segoe UI", 10), state="readonly")
        self.prog_combo.grid(row=1, column=1, padx=(12, 0), pady=7, ipady=3)
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT pr.ProgramID, d.DeptName + ' (' + pr.ProgramCode + ')' FROM [Project3].[PROGRAM] pr JOIN [Project3].[DEPARTMENT] d ON pr.DeptID = d.DeptID")
            self.prog_map = {r[1]: r[0] for r in cur.fetchall()}
            self.prog_combo["values"] = list(self.prog_map.keys())
            if self.prog_combo["values"]: self.prog_combo.current(0)
            conn.close()
        except Exception: pass

        note_box = tk.Frame(right_sec, bg=THEME["input_bg"], padx=12, pady=10)
        note_box.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(18, 0))
        tk.Label(note_box, text="ℹ️  Student status will be set to 'Active' for Batch 2026 upon confirmation. Student can sign in with their Registration No and password 1234.", font=("Segoe UI", 8), bg=THEME["input_bg"], fg="#7dd3fc", wraplength=360, justify="left").pack(anchor="w")

        footer = tk.Frame(card, bg=THEME["sidebar_head"], padx=28, pady=14, highlightbackground=THEME["border"], highlightthickness=1)
        footer.pack(fill="x")
        tk.Button(footer, text="✓ Confirm Admission", command=self.submit_admission, bg=THEME["accent"], fg="#04121b", activebackground=THEME["accent_dark"], activeforeground="#ffffff", font=("Segoe UI", 10, "bold"), padx=20, pady=8, bd=0, cursor="hand2").pack(side="left")
        tk.Button(footer, text="Clear Form", command=self.clear_admission_form, bg=THEME["input_bg"], fg="#ffffff", font=("Segoe UI", 9, "bold"), padx=14, pady=8, bd=0, cursor="hand2").pack(side="left", padx=10)

    def clear_admission_form(self):
        for e in self.adm_entries.values():
            e.delete(0, tk.END)

    def submit_admission(self):
        if self.current_role != "Admin":
            messagebox.showerror("Access Denied", "Only administrators are authorized to register new admissions.")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO [Project3].[PERSON] (CNIC, FirstName, LastName, Gender, Email, Phone, PersonType) OUTPUT INSERTED.PersonID VALUES (?, ?, ?, ?, ?, ?, 'Student')",
                        (self.adm_entries["cnic"].get().strip(), self.adm_entries["fname"].get().strip(), self.adm_entries["lname"].get().strip(),
                         self.adm_gender_combo.get(), self.adm_entries["email"].get().strip(), self.adm_entries["phone"].get().strip()))
            pid = cur.fetchone()[0]
            cur.execute("INSERT INTO [Project3].[STUDENT] (PersonID, ProgramID, RegistrationNo, BatchYear, AdmissionDate, AcademicStatus) VALUES (?, ?, ?, 2026, CAST(GETDATE() AS DATE), 'Active')",
                        (pid, self.prog_map.get(self.prog_combo.get(), 1), self.adm_entries["regno"].get().strip()))
            conn.commit()
            conn.close()
            messagebox.showinfo("Admission Confirmed", "New student record has been successfully added to the database.")
            self.clear_admission_form()
        except Exception as e: messagebox.showerror("Error", str(e))

    # ==================== PAGE 5: COURSES & INSTRUCTORS ====================
    def build_courses_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Courses"] = page

        header_card = tk.Frame(page, bg=THEME["card"], padx=18, pady=14, highlightbackground=THEME["border"], highlightthickness=1)
        header_card.pack(fill="x", pady=(0, 6))

        if self.current_role == "Student":
            heading = "👨‍🏫 My Enrolled Courses & Assigned Instructors"
            sub_txt = "Active semester courses, credit hours, section allocations, and assigned faculty members"
        elif self.current_role == "Teacher":
            heading = "📘 My Assigned Courses (Across Departments)"
            sub_txt = "Official teaching schedule and course offerings assigned to your faculty profile"
        else:
            heading = "📘 All Offered Courses & Assigned Instructors"
            sub_txt = "University-wide active course offerings across all academic departments"

        tk.Label(header_card, text=heading, font=("Segoe UI", 13, "bold"), bg=THEME["card"], fg="#ffffff").pack(anchor="w")
        tk.Label(header_card, text=sub_txt, font=("Segoe UI", 9), bg=THEME["card"], fg=THEME["text_muted"]).pack(anchor="w", pady=(2, 0))

        self.tree_courses = self.create_table(page, ("OfferingID", "CourseCode", "CourseTitle", "Credits", "Department", "EmpNo", "InstructorName", "Section"), [75, 95, 220, 65, 175, 85, 165, 80])
        for code, (bg_c, fg_c) in DEPT_COLORS.items():
            self.tree_courses.tag_configure(code, background=bg_c, foreground=fg_c)

    def load_courses(self):
        for r in self.tree_courses.get_children(): self.tree_courses.delete(r)
        try:
            conn = get_connection()
            cur = conn.cursor()
            if self.current_role == "Teacher":
                cur.execute("""
                    SELECT co.OfferingID, c.CourseCode, c.CourseTitle, c.CreditHours,
                           d.DeptName, f.EmployeeNo, p.FirstName + ' ' + p.LastName, co.SectionName, d.DeptCode
                    FROM [Project3].[COURSE_OFFERING] co
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    JOIN [Project3].[DEPARTMENT] d ON c.DeptID = d.DeptID
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    WHERE f.EmployeeNo = ?
                    ORDER BY co.OfferingID
                """, (self.current_id,))
            elif self.current_role == "Student":
                cur.execute("""
                    SELECT co.OfferingID, c.CourseCode, c.CourseTitle, c.CreditHours,
                           d.DeptName, f.EmployeeNo, p.FirstName + ' ' + p.LastName, co.SectionName, d.DeptCode
                    FROM [Project3].[ENROLLMENT] e
                    JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                    JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    JOIN [Project3].[DEPARTMENT] d ON c.DeptID = d.DeptID
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    WHERE s.RegistrationNo = ?
                    ORDER BY c.CourseCode
                """, (self.current_id,))
            else:
                cur.execute("""
                    SELECT co.OfferingID, c.CourseCode, c.CourseTitle, c.CreditHours,
                           d.DeptName, f.EmployeeNo, p.FirstName + ' ' + p.LastName, co.SectionName, d.DeptCode
                    FROM [Project3].[COURSE_OFFERING] co
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    JOIN [Project3].[DEPARTMENT] d ON c.DeptID = d.DeptID
                    JOIN [Project3].[FACULTY] f ON co.FacultyID = f.FacultyID
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    ORDER BY co.OfferingID
                """)
            for row in cur.fetchall():
                self.tree_courses.insert("", "end", values=tuple(row[:8]), tags=(row[8],))
            conn.close()
        except Exception as e: messagebox.showerror("Error", str(e))

    # ==================== PAGE 6: ATTENDANCE (STUDENT COURSE SELECTOR + LIVE GRAPH) ====================
    def build_attendance_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Attendance"] = page

        header_card = tk.Frame(page, bg=THEME["card"], padx=16, pady=12, highlightbackground=THEME["border"], highlightthickness=1)
        header_card.pack(fill="x", pady=(0, 6))

        if self.current_role == "Admin":
            tk.Label(header_card, text="📋 Class Attendance Records (Read-Only View)", font=("Segoe UI", 13, "bold"), bg=THEME["card"], fg="#ffffff").pack(anchor="w")
            view_bar = tk.Frame(header_card, bg=THEME["card"])
            view_bar.pack(fill="x", pady=(8, 0))
            tk.Label(view_bar, text="Filter by Course:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg=THEME["accent"]).pack(side="left")
            self.att_course_combo = ttk.Combobox(view_bar, width=38, state="readonly", font=("Segoe UI", 9))
            self.att_course_combo.pack(side="left", padx=8)
            self.att_course_combo.bind("<<ComboboxSelected>>", lambda e: self.load_attendance())
            tk.Label(view_bar, text="🔒 View-Only Mode (Attendance is marked by Course Instructors)", font=("Segoe UI", 8, "bold"), bg=THEME["input_bg"], fg="#7dd3fc", padx=10, pady=4).pack(side="right")
            self.load_offering_combo(self.att_course_combo, "att_admin", include_all=True)

            self.tree_att = self.create_table(
                page,
                ("EnrollmentID", "RegNo", "Student Name", "Course", "Course Title", "Class Date", "Status"),
                [95, 115, 175, 90, 220, 115, 100]
            )

        elif self.current_role == "Teacher":
            tk.Label(header_card, text="📋 Class Attendance Management", font=("Segoe UI", 13, "bold"), bg=THEME["card"], fg="#ffffff").pack(anchor="w")
            att_bar = tk.Frame(header_card, bg=THEME["card"])
            att_bar.pack(fill="x", pady=(8, 0))

            tk.Label(att_bar, text="1. Select Course:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg=THEME["accent"]).pack(side="left")
            self.att_course_combo = ttk.Combobox(att_bar, width=32, state="readonly", font=("Segoe UI", 9))
            self.att_course_combo.pack(side="left", padx=6)
            self.att_course_combo.bind("<<ComboboxSelected>>", lambda e: self.load_attendance())

            tk.Label(att_bar, text="2. Class Date:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").pack(side="left", padx=(8, 2))
            self.att_date_entry = tk.Entry(att_bar, width=12, font=("Segoe UI", 9), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff")
            self.att_date_entry.insert(0, "2026-12-07")
            self.att_date_entry.pack(side="left", padx=4, ipady=2)

            tk.Label(att_bar, text="3. Status:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").pack(side="left", padx=(8, 2))
            self.att_status_combo = ttk.Combobox(att_bar, values=["Present", "Absent", "Late", "Leave"], width=10, state="readonly", font=("Segoe UI", 9))
            self.att_status_combo.current(0)
            self.att_status_combo.pack(side="left", padx=4)

            tk.Button(att_bar, text="✓ Mark Selected Student", command=self.mark_attendance, bg=THEME["accent"], fg="#04121b", font=("Segoe UI", 9, "bold"), padx=12, pady=4, bd=0, cursor="hand2").pack(side="left", padx=8)
            self.load_offering_combo(self.att_course_combo, "att_teacher", include_all=False)

            self.tree_att = self.create_table(
                page,
                ("EnrollmentID", "RegNo", "Student Name", "Course", "Course Title", "Class Date", "Status"),
                [95, 115, 175, 90, 220, 115, 100]
            )

        else:  # Student: Select Course First + Attendance Graph
            title_row = tk.Frame(header_card, bg=THEME["card"])
            title_row.pack(fill="x")
            tk.Label(title_row, text="📋 My Course-Wise Class Attendance & Analytics", font=("Segoe UI", 13, "bold"), bg=THEME["card"], fg="#ffffff").pack(side="left")

            legend = tk.Frame(title_row, bg=THEME["card"])
            legend.pack(side="right")
            tk.Label(legend, text=" Present ", font=("Segoe UI", 8, "bold"), bg="#064e3b", fg="#6ee7b7", padx=6, pady=2).pack(side="left", padx=2)
            tk.Label(legend, text=" Absent ", font=("Segoe UI", 8, "bold"), bg="#4c0519", fg="#fda4af", padx=6, pady=2).pack(side="left", padx=2)
            tk.Label(legend, text=" Late ", font=("Segoe UI", 8, "bold"), bg="#451a03", fg="#fcd34d", padx=6, pady=2).pack(side="left", padx=2)

            filter_bar = tk.Frame(header_card, bg=THEME["card"])
            filter_bar.pack(fill="x", pady=(10, 0))
            tk.Label(filter_bar, text="Semester: Fall-2026    |    Course:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg=THEME["accent"]).pack(side="left")
            self.stu_att_combo = ttk.Combobox(filter_bar, width=44, state="readonly", font=("Segoe UI", 9))
            self.stu_att_combo.pack(side="left", padx=8)
            self.stu_att_combo.bind("<<ComboboxSelected>>", lambda e: self.load_attendance())
            self.load_offering_combo(self.stu_att_combo, "att_student", prompt_first=True)

            body_split = tk.Frame(page, bg=THEME["bg"])
            body_split.pack(fill="both", expand=True)
            body_split.columnconfigure(0, weight=3)
            body_split.columnconfigure(1, weight=2)
            body_split.rowconfigure(0, weight=1)

            left_tbl = tk.Frame(body_split, bg=THEME["bg"])
            left_tbl.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
            self.tree_att = self.create_table(
                left_tbl,
                ("EnrollmentID", "Course", "Course Title", "Class Date", "Status"),
                [85, 85, 205, 105, 95]
            )

            right_graph = tk.Frame(body_split, bg=THEME["card"], padx=16, pady=14, highlightbackground=THEME["border"], highlightthickness=1)
            right_graph.grid(row=0, column=1, sticky="nsew", pady=(8, 0))
            tk.Label(right_graph, text="📊 Course Attendance Graph", font=("Segoe UI", 11, "bold"), bg=THEME["card"], fg="#ffffff").pack(anchor="w")
            self.att_pct_lbl = tk.Label(right_graph, text="Select a course to view attendance breakdown", font=("Segoe UI", 9), bg=THEME["card"], fg=THEME["text_muted"])
            self.att_pct_lbl.pack(anchor="w", pady=(2, 8))
            self.stu_att_canvas = tk.Canvas(right_graph, bg=THEME["card"], height=260, highlightthickness=0)
            self.stu_att_canvas.pack(fill="both", expand=True)

        self.tree_att.tag_configure("Present", background="#064e3b", foreground="#6ee7b7")
        self.tree_att.tag_configure("Absent", background="#4c0519", foreground="#fda4af")
        self.tree_att.tag_configure("Late", background="#451a03", foreground="#fcd34d")
        self.tree_att.tag_configure("Leave", background="#1e1b4b", foreground="#a5b4fc")

    def draw_student_attendance_graph(self, present_cnt, absent_cnt, late_cnt):
        c = self.stu_att_canvas
        c.delete("all")
        total = present_cnt + absent_cnt + late_cnt
        if total == 0:
            self.att_pct_lbl.config(text="Select an enrolled course above to visualize attendance.")
            c.create_text(170, 120, text="Please select a course\nto display the attendance graph.", font=("Segoe UI", 10), fill=THEME["text_muted"], justify="center")
            return

        pct = (present_cnt / total) * 100.0
        self.att_pct_lbl.config(text=f"Overall Attendance: {pct:.1f}%  ({present_cnt}/{total} Classes Present)")

        bars = [
            ("Present", present_cnt, "#34d399"),
            ("Absent",  absent_cnt,  "#fb7185"),
            ("Late",    late_cnt,    "#fbbf24"),
        ]
        max_v = max([b[1] for b in bars] + [1])
        bar_w, gap, start_x, base_y = 52, 34, 42, 210

        for idx, (lbl, val, col) in enumerate(bars):
            x1 = start_x + idx * (bar_w + gap)
            x2 = x1 + bar_w
            bh = int((val / max_v) * 150)
            y1 = base_y - bh
            c.create_rectangle(x1, 35, x2, base_y, fill=THEME["input_bg"], outline="")
            c.create_rectangle(x1, y1, x2, base_y, fill=col, outline="")
            c.create_text((x1 + x2)//2, y1 - 10, text=str(val), font=("Segoe UI", 10, "bold"), fill="#ffffff")
            c.create_text((x1 + x2)//2, base_y + 16, text=lbl, font=("Segoe UI", 9, "bold"), fill=THEME["text_muted"])

    def load_attendance(self):
        for r in self.tree_att.get_children(): self.tree_att.delete(r)
        try:
            conn = get_connection()
            cur = conn.cursor()
            if self.current_role in ("Teacher", "Admin"):
                m_key = "att_teacher" if self.current_role == "Teacher" else "att_admin"
                off_id = self.combo_maps.get(m_key, {}).get(self.att_course_combo.get())
                if off_id:
                    cur.execute("""
                        SELECT e.EnrollmentID, s.RegistrationNo, p.FirstName + ' ' + p.LastName,
                               c.CourseCode, c.CourseTitle,
                               ISNULL(CONVERT(VARCHAR(10), att.ClassDate, 120), 'Not Marked'),
                               ISNULL(att.Status, 'Pending')
                        FROM [Project3].[ENROLLMENT] e
                        JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                        JOIN [Project3].[PERSON] p ON s.PersonID = p.PersonID
                        JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                        JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                        LEFT JOIN [Project3].[ATTENDANCE] att ON e.EnrollmentID = att.EnrollmentID
                        WHERE co.OfferingID = ?
                        ORDER BY s.RegistrationNo, att.ClassDate DESC
                    """, (off_id,))
                else:
                    cur.execute("""
                        SELECT att.EnrollmentID, s.RegistrationNo, p.FirstName + ' ' + p.LastName,
                               c.CourseCode, c.CourseTitle,
                               CONVERT(VARCHAR(10), att.ClassDate, 120), att.Status
                        FROM [Project3].[ATTENDANCE] att
                        JOIN [Project3].[ENROLLMENT] e ON att.EnrollmentID = e.EnrollmentID
                        JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                        JOIN [Project3].[PERSON] p ON s.PersonID = p.PersonID
                        JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                        JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                        ORDER BY att.ClassDate DESC, s.RegistrationNo
                    """)
                for row in cur.fetchall():
                    self.tree_att.insert("", "end", values=tuple(row), tags=(row[6],))
            else:
                off_id = self.combo_maps.get("att_student", {}).get(self.stu_att_combo.get())
                if not off_id:
                    self.tree_att.insert("", "end", values=("", "", "Please select a course to display the respective attendance.", "", ""))
                    self.draw_student_attendance_graph(0, 0, 0)
                    conn.close()
                    return

                cur.execute("""
                    SELECT e.EnrollmentID, c.CourseCode, c.CourseTitle,
                           ISNULL(CONVERT(VARCHAR(10), att.ClassDate, 120), 'Not Marked'),
                           ISNULL(att.Status, 'Pending')
                    FROM [Project3].[ENROLLMENT] e
                    JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                    JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    LEFT JOIN [Project3].[ATTENDANCE] att ON e.EnrollmentID = att.EnrollmentID
                    WHERE s.RegistrationNo = ? AND co.OfferingID = ?
                    ORDER BY att.ClassDate DESC
                """, (self.current_id, off_id))

                p_cnt = a_cnt = l_cnt = 0
                for row in cur.fetchall():
                    st = row[4]
                    if st == "Present": p_cnt += 1
                    elif st == "Absent": a_cnt += 1
                    elif st == "Late": l_cnt += 1
                    self.tree_att.insert("", "end", values=tuple(row), tags=(st,))
                self.draw_student_attendance_graph(p_cnt, a_cnt, l_cnt)
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def mark_attendance(self):
        if self.current_role != "Teacher":
            return
        sel = self.tree_att.focus()
        if not sel:
            messagebox.showwarning("Selection Required", "Please select a student row from the table first.")
            return
        enr_id = self.tree_att.item(sel, "values")[0]
        c_date = self.att_date_entry.get().strip()
        status = self.att_status_combo.get()
        if not c_date:
            messagebox.showwarning("Date Required", "Please enter a valid class date (YYYY-MM-DD).")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                IF EXISTS (SELECT 1 FROM [Project3].[ATTENDANCE] WHERE EnrollmentID = ? AND ClassDate = ?)
                    UPDATE [Project3].[ATTENDANCE] SET Status = ? WHERE EnrollmentID = ? AND ClassDate = ?
                ELSE
                    INSERT INTO [Project3].[ATTENDANCE] (EnrollmentID, ClassDate, Status) VALUES (?, ?, ?)
            """, (enr_id, c_date, status, enr_id, c_date, enr_id, c_date, status))
            conn.commit()
            conn.close()
            messagebox.showinfo("Attendance Saved", f"Student attendance marked as '{status}' for {c_date}.")
            self.load_attendance()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ==================== PAGE 7: ASSIGNMENTS ====================
    def build_assignments_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Assignments"] = page

        if self.current_role == "Teacher":
            tk.Label(page, text="📌 Course Assignments (Upload Documents & Extend Deadlines)", font=("Segoe UI", 12, "bold"), bg=THEME["bg"], fg="#ffffff").pack(anchor="w")
            t_panel = tk.Frame(page, bg=THEME["card"], padx=12, pady=10, highlightbackground=THEME["border"], highlightthickness=1)
            t_panel.pack(fill="x", pady=(6, 6))

            tk.Label(t_panel, text="Course Offering:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=0, column=0, sticky="w")
            self.asg_off_combo = ttk.Combobox(t_panel, width=28, state="readonly", font=("Segoe UI", 9))
            self.asg_off_combo.grid(row=0, column=1, padx=6)

            tk.Label(t_panel, text="Assignment Title:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=0, column=2, sticky="w")
            self.asg_title_entry = tk.Entry(t_panel, width=24, font=("Segoe UI", 9), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff")
            self.asg_title_entry.grid(row=0, column=3, padx=6)

            tk.Label(t_panel, text="Total Marks:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=0, column=4, sticky="w")
            self.asg_marks_entry = tk.Entry(t_panel, width=7, font=("Segoe UI", 9), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff")
            self.asg_marks_entry.insert(0, "15")
            self.asg_marks_entry.grid(row=0, column=5, padx=6)

            tk.Label(t_panel, text="Deadline (YYYY-MM-DD HH:MM):", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=1, column=0, sticky="w", pady=(6, 0))
            self.asg_due_entry = tk.Entry(t_panel, width=28, font=("Segoe UI", 9), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff")
            self.asg_due_entry.insert(0, "2026-12-14 23:59")
            self.asg_due_entry.grid(row=1, column=1, padx=6, pady=(6, 0))

            tk.Label(t_panel, text="Document File:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=1, column=2, sticky="w", pady=(6, 0))
            self.asg_file_entry = tk.Entry(t_panel, width=24, font=("Segoe UI", 9), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff")
            self.asg_file_entry.grid(row=1, column=3, padx=6, pady=(6, 0))

            tk.Button(t_panel, text="📂 Browse Doc...", command=self.browse_assignment_doc, bg="#1e3a52", fg="#ffffff", font=("Segoe UI", 8, "bold"), padx=8, pady=3, bd=0, cursor="hand2").grid(row=1, column=4, padx=4, pady=(6, 0))
            tk.Button(t_panel, text="+ Upload Assignment", command=self.upload_assignment, bg=THEME["accent"], fg="#04121b", font=("Segoe UI", 9, "bold"), padx=10, pady=4, bd=0, cursor="hand2").grid(row=1, column=5, padx=4, pady=(6, 0))

            tk.Label(t_panel, text="Extend Selected Deadline (+Days):", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#fb923c").grid(row=2, column=0, sticky="w", pady=(8, 0))
            self.ext_days_entry = tk.Entry(t_panel, width=8, font=("Segoe UI", 9), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff")
            self.ext_days_entry.insert(0, "3")
            self.ext_days_entry.grid(row=2, column=1, sticky="w", padx=6, pady=(8, 0))
            tk.Button(t_panel, text="⏳ Extend Deadline", command=self.extend_deadline, bg="#fb923c", fg="#04121b", font=("Segoe UI", 9, "bold"), padx=12, pady=4, bd=0, cursor="hand2").grid(row=2, column=2, columnspan=2, sticky="w", padx=6, pady=(8, 0))

            self.load_offering_combo(self.asg_off_combo, "asg_teacher")
        else:
            header_card = tk.Frame(page, bg=THEME["card"], padx=16, pady=12, highlightbackground=THEME["border"], highlightthickness=1)
            header_card.pack(fill="x", pady=(0, 6))
            tk.Label(header_card, text="📌 My Course Assignments & Submissions", font=("Segoe UI", 13, "bold"), bg=THEME["card"], fg="#ffffff").pack(anchor="w")

            filter_bar = tk.Frame(header_card, bg=THEME["card"])
            filter_bar.pack(fill="x", pady=(8, 0))
            tk.Label(filter_bar, text="Semester: Fall-2026    |    Course:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg=THEME["accent"]).pack(side="left")
            self.stu_asg_combo = ttk.Combobox(filter_bar, width=44, state="readonly", font=("Segoe UI", 9))
            self.stu_asg_combo.pack(side="left", padx=8)
            self.stu_asg_combo.bind("<<ComboboxSelected>>", lambda e: self.load_assignments())
            self.load_offering_combo(self.stu_asg_combo, "asg_student", prompt_first=True)

        self.tree_asg = self.create_table(
            page,
            ("ID", "Course", "Assignment Title", "Instructor", "Marks", "Deadline", "Uploaded Document"),
            [55, 90, 230, 145, 70, 145, 195],
            height=7
        )

        if self.current_role == "Student":
            s_panel = tk.Frame(page, bg=THEME["card"], padx=12, pady=10, highlightbackground=THEME["border"], highlightthickness=1)
            s_panel.pack(fill="x", pady=(8, 0))

            tk.Label(s_panel, text="Select an Assignment above & upload your solution document:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg=THEME["accent"]).pack(anchor="w")
            row_f = tk.Frame(s_panel, bg=THEME["card"])
            row_f.pack(fill="x", pady=(4, 0))

            self.sol_text_entry = tk.Entry(row_f, width=48, font=("Segoe UI", 9), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff")
            self.sol_text_entry.insert(0, "Solution completed and attached.")
            self.sol_text_entry.pack(side="left", padx=(0, 8), ipady=3)

            self.sol_file_entry = tk.Entry(row_f, width=26, font=("Segoe UI", 9), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff")
            self.sol_file_entry.pack(side="left", padx=(0, 6), ipady=3)

            tk.Button(row_f, text="📂 Browse File...", command=self.browse_student_doc, bg="#1e3a52", fg="#ffffff", font=("Segoe UI", 8, "bold"), padx=8, pady=4, bd=0, cursor="hand2").pack(side="left", padx=(0, 6))
            tk.Button(row_f, text="📤 Submit Solution", command=self.submit_assignment, bg=THEME["accent"], fg="#04121b", font=("Segoe UI", 9, "bold"), padx=12, pady=4, bd=0, cursor="hand2").pack(side="left")

        tk.Label(page, text="Submitted Assignment Solutions:", font=("Segoe UI", 10, "bold"), bg=THEME["bg"], fg="#ffffff").pack(anchor="w", pady=(8, 0))
        self.tree_subs = self.create_table(
            page,
            ("SubID", "AssignID", "RegNo", "Student Name", "Solution & Attached Document", "Submitted At"),
            [65, 75, 115, 165, 290, 150],
            height=5
        )

    def browse_assignment_doc(self):
        filepath = filedialog.askopenfilename(
            title="Select Assignment Document",
            filetypes=[("Documents", "*.pdf *.docx *.doc *.pptx *.txt *.zip"), ("All Files", "*.*")]
        )
        if filepath:
            self.asg_file_entry.delete(0, tk.END)
            self.asg_file_entry.insert(0, os.path.basename(filepath))

    def browse_student_doc(self):
        filepath = filedialog.askopenfilename(
            title="Select Solution Document",
            filetypes=[("Documents", "*.pdf *.docx *.doc *.zip *.py *.sql *.txt"), ("All Files", "*.*")]
        )
        if filepath:
            self.sol_file_entry.delete(0, tk.END)
            self.sol_file_entry.insert(0, os.path.basename(filepath))

    def browse_lecture_doc(self):
        filepath = filedialog.askopenfilename(
            title="Select Lecture Notes Document",
            filetypes=[("Lecture Files", "*.pdf *.pptx *.ppt *.docx *.txt"), ("All Files", "*.*")]
        )
        if filepath:
            self.lec_file_entry.delete(0, tk.END)
            self.lec_file_entry.insert(0, os.path.basename(filepath))

    def load_assignments(self):
        for r in self.tree_asg.get_children(): self.tree_asg.delete(r)
        for r in self.tree_subs.get_children(): self.tree_subs.delete(r)
        try:
            conn = get_connection()
            cur = conn.cursor()
            if self.current_role == "Student":
                off_id = self.combo_maps.get("asg_student", {}).get(self.stu_asg_combo.get())
                if not off_id:
                    self.tree_asg.insert("", "end", values=("", "", "Please select a course to display the respective assignments.", "", "", "", ""))
                    conn.close()
                    return

                cur.execute("""
                    SELECT DISTINCT a.AssignmentID, c.CourseCode, a.Title, p.FirstName + ' ' + p.LastName,
                           a.TotalMarks, CONVERT(VARCHAR(16), a.Deadline, 120), ISNULL(a.AttachmentRef, '-')
                    FROM [Project3].[ASSIGNMENT] a
                    JOIN [Project3].[COURSE_OFFERING] co_a ON a.OfferingID = co_a.OfferingID
                    JOIN [Project3].[COURSE] c ON co_a.CourseID = c.CourseID
                    JOIN [Project3].[FACULTY] f ON a.FacultyID = f.FacultyID
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    WHERE co_a.CourseID = (SELECT CourseID FROM [Project3].[COURSE_OFFERING] WHERE OfferingID = ?)
                    ORDER BY CONVERT(VARCHAR(16), a.Deadline, 120) ASC
                """, (off_id,))
            else:
                cur.execute("""
                    SELECT a.AssignmentID, c.CourseCode, a.Title, p.FirstName + ' ' + p.LastName,
                           a.TotalMarks, CONVERT(VARCHAR(16), a.Deadline, 120), ISNULL(a.AttachmentRef, '-')
                    FROM [Project3].[ASSIGNMENT] a
                    JOIN [Project3].[COURSE_OFFERING] co ON a.OfferingID = co.OfferingID
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    JOIN [Project3].[FACULTY] f ON a.FacultyID = f.FacultyID
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    WHERE f.EmployeeNo = ?
                    ORDER BY a.Deadline ASC
                """, (self.current_id,))

            rows = cur.fetchall()
            if not rows and self.current_role == "Student":
                self.tree_asg.insert("", "end", values=("", "", "No assignments uploaded for this course yet.", "", "", "", ""))
            else:
                for idx, row in enumerate(rows):
                    iid = self.tree_asg.insert("", "end", values=(row[0], row[1], row[2], row[3], float(row[4]), row[5], row[6]))
                    if idx == 0:
                        self.tree_asg.selection_set(iid)
                        self.tree_asg.focus(iid)

            sub_sql = """
                SELECT sub.SubmissionID, sub.AssignmentID, s.RegistrationNo, p.FirstName + ' ' + p.LastName,
                       sub.SolutionText + ' [' + ISNULL(sub.FileRef, 'No File') + ']',
                       CONVERT(VARCHAR(16), sub.SubmittedAt, 120)
                FROM [Project3].[ASSIGNMENT_SUBMISSION] sub
                JOIN [Project3].[STUDENT] s ON sub.StudentID = s.StudentID
                JOIN [Project3].[PERSON] p ON s.PersonID = p.PersonID
                JOIN [Project3].[ASSIGNMENT] a ON sub.AssignmentID = a.AssignmentID
                JOIN [Project3].[COURSE_OFFERING] co_a ON a.OfferingID = co_a.OfferingID
                JOIN [Project3].[FACULTY] f ON a.FacultyID = f.FacultyID
            """
            params = []
            if self.current_role == "Student":
                sub_sql += " WHERE s.RegistrationNo = ? AND co_a.CourseID = (SELECT CourseID FROM [Project3].[COURSE_OFFERING] WHERE OfferingID = ?)"
                params.extend([self.current_id, off_id])
            else:
                sub_sql += " WHERE f.EmployeeNo = ?"
                params.append(self.current_id)
            sub_sql += " ORDER BY sub.SubmissionID DESC"
            cur.execute(sub_sql, tuple(params))
            for row in cur.fetchall():
                self.tree_subs.insert("", "end", values=tuple(row))
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def upload_assignment(self):
        if self.current_role != "Teacher":
            return
        title = self.asg_title_entry.get().strip()
        due = self.asg_due_entry.get().strip()
        doc_file = self.asg_file_entry.get().strip()
        if not title or not due or not doc_file:
            messagebox.showwarning("Missing Information", "Please provide Assignment Title, Deadline, and browse/select a Document file.")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            off_id = self.combo_maps.get("asg_teacher", {}).get(self.asg_off_combo.get())
            cur.execute("SELECT FacultyID FROM [Project3].[FACULTY] WHERE EmployeeNo = ?", (self.current_id,))
            fac_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO [Project3].[ASSIGNMENT] (OfferingID, FacultyID, Title, AttachmentRef, TotalMarks, Deadline)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (off_id, fac_id, title, doc_file, float(self.asg_marks_entry.get().strip() or 15), due))
            conn.commit()
            conn.close()
            messagebox.showinfo("Assignment Uploaded", f"Assignment '{title}' with document '{doc_file}' has been uploaded.")
            self.asg_title_entry.delete(0, tk.END)
            self.asg_file_entry.delete(0, tk.END)
            self.load_assignments()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def extend_deadline(self):
        if self.current_role != "Teacher":
            return
        sel = self.tree_asg.focus()
        if not sel:
            messagebox.showwarning("Selection Required", "Please select an assignment from the table to extend its deadline.")
            return
        asg_id = self.tree_asg.item(sel, "values")[0]
        days = int(self.ext_days_entry.get().strip() or 1)
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("UPDATE [Project3].[ASSIGNMENT] SET Deadline = DATEADD(DAY, ?, Deadline) WHERE AssignmentID = ?", (days, asg_id))
            conn.commit()
            conn.close()
            messagebox.showinfo("Deadline Extended", f"Deadline for Assignment #{asg_id} has been extended by {days} day(s).")
            self.load_assignments()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def submit_assignment(self):
        if self.current_role != "Student":
            return
        sel = self.tree_asg.focus() or (self.tree_asg.selection()[0] if self.tree_asg.selection() else "")
        if not sel or not self.tree_asg.item(sel, "values")[0]:
            messagebox.showwarning("Selection Required", "Please select a valid assignment from the list above before submitting.")
            return
        doc_file = self.sol_file_entry.get().strip()
        if not doc_file:
            messagebox.showwarning("Document Required", "Please browse and select your solution document before submitting.")
            return
        asg_id = self.tree_asg.item(sel, "values")[0]
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT StudentID FROM [Project3].[STUDENT] WHERE RegistrationNo = ?", (self.current_id,))
            stu_id = cur.fetchone()[0]
            cur.execute("""
                IF EXISTS (SELECT 1 FROM [Project3].[ASSIGNMENT_SUBMISSION] WHERE AssignmentID = ? AND StudentID = ?)
                    UPDATE [Project3].[ASSIGNMENT_SUBMISSION]
                    SET SolutionText = ?, FileRef = ?, SubmittedAt = GETDATE()
                    WHERE AssignmentID = ? AND StudentID = ?
                ELSE
                    INSERT INTO [Project3].[ASSIGNMENT_SUBMISSION] (AssignmentID, StudentID, SolutionText, FileRef)
                    VALUES (?, ?, ?, ?)
            """, (asg_id, stu_id, self.sol_text_entry.get().strip(), doc_file, asg_id, stu_id,
                  asg_id, stu_id, self.sol_text_entry.get().strip(), doc_file))
            conn.commit()
            conn.close()
            messagebox.showinfo("Submission Successful", "Your assignment solution has been submitted successfully.")
            self.load_assignments()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ==================== PAGE 8: LECTURE NOTES ====================
    def build_lectures_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Lectures"] = page

        if self.current_role == "Teacher":
            tk.Label(page, text="📖 Lecture Notes & Course Material", font=("Segoe UI", 12, "bold"), bg=THEME["bg"], fg="#ffffff").pack(anchor="w")
            l_panel = tk.Frame(page, bg=THEME["card"], padx=12, pady=10, highlightbackground=THEME["border"], highlightthickness=1)
            l_panel.pack(fill="x", pady=(6, 6))

            tk.Label(l_panel, text="Course:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=0, column=0, sticky="w")
            self.lec_off_combo = ttk.Combobox(l_panel, width=26, state="readonly", font=("Segoe UI", 9))
            self.lec_off_combo.grid(row=0, column=1, padx=6)

            tk.Label(l_panel, text="Lecture Title:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=0, column=2, sticky="w")
            self.lec_title_entry = tk.Entry(l_panel, width=23, font=("Segoe UI", 9), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff")
            self.lec_title_entry.grid(row=0, column=3, padx=6)

            tk.Label(l_panel, text="Document:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg="#ffffff").grid(row=0, column=4, sticky="w")
            self.lec_file_entry = tk.Entry(l_panel, width=18, font=("Segoe UI", 9), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff")
            self.lec_file_entry.grid(row=0, column=5, padx=6)

            tk.Button(l_panel, text="📂 Browse...", command=self.browse_lecture_doc, bg="#1e3a52", fg="#ffffff", font=("Segoe UI", 8, "bold"), padx=8, pady=3, bd=0, cursor="hand2").grid(row=0, column=6, padx=4)
            tk.Button(l_panel, text="+ Upload Notes", command=self.upload_lecture, bg=THEME["accent"], fg="#04121b", font=("Segoe UI", 9, "bold"), padx=10, pady=4, bd=0, cursor="hand2").grid(row=0, column=7, padx=4)
            self.load_offering_combo(self.lec_off_combo, "lec_teacher")
        else:
            header_card = tk.Frame(page, bg=THEME["card"], padx=16, pady=12, highlightbackground=THEME["border"], highlightthickness=1)
            header_card.pack(fill="x", pady=(0, 6))
            tk.Label(header_card, text="📖 Course Lecture Notes & Study Material", font=("Segoe UI", 13, "bold"), bg=THEME["card"], fg="#ffffff").pack(anchor="w")

            filter_bar = tk.Frame(header_card, bg=THEME["card"])
            filter_bar.pack(fill="x", pady=(8, 0))
            tk.Label(filter_bar, text="Semester: Fall-2026    |    Course:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg=THEME["accent"]).pack(side="left")
            self.stu_lec_combo = ttk.Combobox(filter_bar, width=44, state="readonly", font=("Segoe UI", 9))
            self.stu_lec_combo.pack(side="left", padx=8)
            self.stu_lec_combo.bind("<<ComboboxSelected>>", lambda e: self.load_lectures())
            self.load_offering_combo(self.stu_lec_combo, "lec_student", prompt_first=True)

        self.tree_lec = self.create_table(
            page,
            ("LecID", "Course", "Lecture Title", "Topic Summary", "Uploaded By", "Document File", "Uploaded At"),
            [60, 85, 220, 220, 140, 160, 130]
        )

    def load_lectures(self):
        for r in self.tree_lec.get_children(): self.tree_lec.delete(r)
        try:
            conn = get_connection()
            cur = conn.cursor()
            if self.current_role == "Student":
                off_id = self.combo_maps.get("lec_student", {}).get(self.stu_lec_combo.get())
                if not off_id:
                    self.tree_lec.insert("", "end", values=("", "", "Please select a course to display the respective lecture notes.", "", "", "", ""))
                    conn.close()
                    return

                cur.execute("""
                    SELECT DISTINCT ln.LectureID, c.CourseCode, ln.LectureTitle, ISNULL(ln.TopicSummary, 'Course Lecture Notes'),
                           p.FirstName + ' ' + p.LastName, ln.FileRef, CONVERT(VARCHAR(16), ln.UploadedAt, 120)
                    FROM [Project3].[LECTURE_NOTE] ln
                    JOIN [Project3].[COURSE_OFFERING] co_l ON ln.OfferingID = co_l.OfferingID
                    JOIN [Project3].[COURSE] c ON co_l.CourseID = c.CourseID
                    JOIN [Project3].[FACULTY] f ON ln.FacultyID = f.FacultyID
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    WHERE co_l.CourseID = (SELECT CourseID FROM [Project3].[COURSE_OFFERING] WHERE OfferingID = ?)
                    ORDER BY ln.LectureID DESC
                """, (off_id,))
            else:
                cur.execute("""
                    SELECT ln.LectureID, c.CourseCode, ln.LectureTitle, ISNULL(ln.TopicSummary, 'Course Lecture Notes'),
                           p.FirstName + ' ' + p.LastName, ln.FileRef, CONVERT(VARCHAR(16), ln.UploadedAt, 120)
                    FROM [Project3].[LECTURE_NOTE] ln
                    JOIN [Project3].[COURSE_OFFERING] co ON ln.OfferingID = co.OfferingID
                    JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                    JOIN [Project3].[FACULTY] f ON ln.FacultyID = f.FacultyID
                    JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
                    WHERE f.EmployeeNo = ?
                    ORDER BY ln.LectureID DESC
                """, (self.current_id,))
            rows = cur.fetchall()
            if not rows and self.current_role == "Student":
                self.tree_lec.insert("", "end", values=("", "", "No lecture notes uploaded for this course yet.", "", "", "", ""))
            else:
                for row in rows:
                    self.tree_lec.insert("", "end", values=tuple(row))
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def upload_lecture(self):
        if self.current_role != "Teacher":
            return
        title = self.lec_title_entry.get().strip()
        fref = self.lec_file_entry.get().strip()
        if not title or not fref:
            messagebox.showwarning("Missing Information", "Please enter a Lecture Title and browse/select a Document file.")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            off_id = self.combo_maps.get("lec_teacher", {}).get(self.lec_off_combo.get())
            cur.execute("SELECT FacultyID FROM [Project3].[FACULTY] WHERE EmployeeNo = ?", (self.current_id,))
            fac_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO [Project3].[LECTURE_NOTE] (OfferingID, FacultyID, LectureTitle, TopicSummary, FileRef)
                VALUES (?, ?, ?, 'Uploaded via Faculty Portal', ?)
            """, (off_id, fac_id, title, fref))
            conn.commit()
            conn.close()
            messagebox.showinfo("Lecture Uploaded", f"Lecture notes '{title}' ({fref}) uploaded successfully.")
            self.lec_title_entry.delete(0, tk.END)
            self.lec_file_entry.delete(0, tk.END)
            self.load_lectures()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ==================== PAGE 9: MIDTERM MARKS ====================
    def build_midterms_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Midterms"] = page

        header_card = tk.Frame(page, bg=THEME["card"], padx=16, pady=12, highlightbackground=THEME["border"], highlightthickness=1)
        header_card.pack(fill="x", pady=(0, 6))

        title_row = tk.Frame(header_card, bg=THEME["card"])
        title_row.pack(fill="x")
        tk.Label(title_row, text="📊 My Subject-Wise Midterm Examination Results", font=("Segoe UI", 13, "bold"), bg=THEME["card"], fg="#ffffff").pack(side="left")

        legend = tk.Frame(title_row, bg=THEME["card"])
        legend.pack(side="right")
        tk.Label(legend, text=" ≥ 80% Excellent ", font=("Segoe UI", 8, "bold"), bg="#064e3b", fg="#6ee7b7", padx=6, pady=2).pack(side="left", padx=2)
        tk.Label(legend, text=" 65–79% Good ", font=("Segoe UI", 8, "bold"), bg="#0c4a6e", fg="#7dd3fc", padx=6, pady=2).pack(side="left", padx=2)
        tk.Label(legend, text=" < 65% Needs Focus ", font=("Segoe UI", 8, "bold"), bg="#451a03", fg="#fcd34d", padx=6, pady=2).pack(side="left", padx=2)

        filter_bar = tk.Frame(header_card, bg=THEME["card"])
        filter_bar.pack(fill="x", pady=(10, 0))
        tk.Label(filter_bar, text="Semester: Fall-2026    |    Course:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg=THEME["accent"]).pack(side="left")
        self.stu_mid_combo = ttk.Combobox(filter_bar, width=44, state="readonly", font=("Segoe UI", 9))
        self.stu_mid_combo.pack(side="left", padx=8)
        self.stu_mid_combo.bind("<<ComboboxSelected>>", lambda e: self.load_midterms())
        self.load_offering_combo(self.stu_mid_combo, "mid_student", prompt_first=True)

        self.tree_mid = self.create_table(page, ("RegNo", "Student Name", "Dept", "Course", "Subject Title", "Obtained", "Total", "Percentage"), [105, 150, 65, 85, 200, 85, 75, 85])
        self.tree_mid.tag_configure("HIGH", background="#064e3b", foreground="#6ee7b7")
        self.tree_mid.tag_configure("MED", background="#0c4a6e", foreground="#7dd3fc")
        self.tree_mid.tag_configure("LOW", background="#451a03", foreground="#fcd34d")

    def load_midterms(self):
        for r in self.tree_mid.get_children(): self.tree_mid.delete(r)
        try:
            conn = get_connection()
            cur = conn.cursor()
            off_id = self.combo_maps.get("mid_student", {}).get(self.stu_mid_combo.get())
            if not off_id:
                self.tree_mid.insert("", "end", values=("", "", "", "", "Please select a course to display the respective midterm marks.", "", "", ""))
                conn.close()
                return

            cur.execute("""
                SELECT s.RegistrationNo, p.FirstName + ' ' + p.LastName, d.DeptCode, c.CourseCode, c.CourseTitle,
                       ar.ObtainedMarks, a.TotalMarks, CAST((ar.ObtainedMarks * 100.0 / a.TotalMarks) AS DECIMAL(5,1))
                FROM [Project3].[ASSESSMENT_RESULT] ar
                JOIN [Project3].[ASSESSMENT] a ON ar.AssessmentID = a.AssessmentID
                JOIN [Project3].[ENROLLMENT] e ON ar.EnrollmentID = e.EnrollmentID
                JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                JOIN [Project3].[PERSON] p ON s.PersonID = p.PersonID
                JOIN [Project3].[PROGRAM] pr ON s.ProgramID = pr.ProgramID
                JOIN [Project3].[DEPARTMENT] d ON pr.DeptID = d.DeptID
                JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                WHERE a.AssessmentType = 'Midterm' AND s.RegistrationNo = ? AND co.OfferingID = ?
                ORDER BY c.CourseCode
            """, (self.current_id, off_id))
            rows = cur.fetchall()
            if not rows:
                self.tree_mid.insert("", "end", values=("", "", "", "", "No midterm marks uploaded for this course yet.", "", "", ""))
            else:
                for row in rows:
                    pct = float(row[7])
                    tag = "HIGH" if pct >= 80 else ("MED" if pct >= 65 else "LOW")
                    self.tree_mid.insert("", "end", values=(row[0], row[1], row[2], row[3], row[4], float(row[5]), float(row[6]), f"{row[7]}%"), tags=(tag,))
            conn.close()
        except Exception as e: messagebox.showerror("Error", str(e))

    # ==================== PAGE 10: FINAL GRADES & GPA (ONLY SHOW GRADES WHEN COURSE COMPLETED) ====================
    def build_grades_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Grades"] = page

        self.grade_dept = "ALL"
        self.grade_search = tk.StringVar()

        header_card = tk.Frame(page, bg=THEME["card"], padx=16, pady=12, highlightbackground=THEME["border"], highlightthickness=1)
        header_card.pack(fill="x")

        title_row = tk.Frame(header_card, bg=THEME["card"])
        title_row.pack(fill="x")
        tk.Label(title_row, text="🏆 Semester Grades & Course Completion Status", font=("Segoe UI", 13, "bold"), bg=THEME["card"], fg="#ffffff").pack(side="left")

        legend = tk.Frame(title_row, bg=THEME["card"])
        legend.pack(side="right")
        tk.Label(legend, text=" In Progress (Ongoing) ", font=("Segoe UI", 8, "bold"), bg="#1e293b", fg="#38bdf8", padx=6, pady=2).pack(side="left", padx=2)
        tk.Label(legend, text=" A / A- ", font=("Segoe UI", 8, "bold"), bg="#064e3b", fg="#6ee7b7", padx=6, pady=2).pack(side="left", padx=2)
        tk.Label(legend, text=" B+ / B ", font=("Segoe UI", 8, "bold"), bg="#0c4a6e", fg="#7dd3fc", padx=6, pady=2).pack(side="left", padx=2)

        if self.current_role == "Admin":
            filter_row = tk.Frame(header_card, bg=THEME["card"])
            filter_row.pack(fill="x", pady=(10, 0))
            tk.Label(filter_row, text="Department:", font=("Segoe UI", 9, "bold"), bg=THEME["card"], fg=THEME["text_muted"]).pack(side="left", padx=(0, 6))
            tk.Button(filter_row, text="ALL", font=("Segoe UI", 8, "bold"), bg=THEME["accent"], fg="#04121b", bd=0, padx=10, pady=4, cursor="hand2", command=lambda: self.load_grades("ALL")).pack(side="left", padx=2)
            for code, (bg_c, fg_c) in DEPT_COLORS.items():
                tk.Button(filter_row, text=code, font=("Segoe UI", 8, "bold"), bg=bg_c, fg=fg_c, bd=0, padx=9, pady=4, cursor="hand2", command=lambda c=code: self.load_grades(c)).pack(side="left", padx=2)

            tk.Button(filter_row, text="Search", command=lambda: self.load_grades(self.grade_dept), bg=THEME["accent"], fg="#04121b", font=("Segoe UI", 8, "bold"), padx=12, pady=4, bd=0, cursor="hand2").pack(side="right", padx=(4, 0))
            tk.Entry(filter_row, textvariable=self.grade_search, width=20, font=("Segoe UI", 9), bg=THEME["input_bg"], fg="#ffffff", insertbackground="#ffffff", relief="solid", bd=1).pack(side="right", padx=4, ipady=2)

        self.tree_grades = self.create_table(
            page,
            ("Registration No", "Student Name", "Dept", "Course Code", "Course Title", "Course Status", "Grade", "GPA Points"),
            [125, 175, 70, 100, 245, 110, 90, 95]
        )
        self.tree_grades.tag_configure("ONGOING", background="#0f2f44", foreground="#38bdf8")
        self.tree_grades.tag_configure("GRADE_A", background="#064e3b", foreground="#6ee7b7")
        self.tree_grades.tag_configure("GRADE_B", background="#0c4a6e", foreground="#7dd3fc")
        self.tree_grades.tag_configure("GRADE_C", background="#451a03", foreground="#fcd34d")

    def load_grades(self, dept_code="ALL"):
        self.grade_dept = dept_code
        for r in self.tree_grades.get_children(): self.tree_grades.delete(r)
        q = f"%{self.grade_search.get().strip()}%"
        try:
            conn = get_connection()
            cur = conn.cursor()
            # Column name in [Project3].[ENROLLMENT] is 'Status'
            sql = """
                SELECT s.RegistrationNo, p.FirstName + ' ' + p.LastName, d.DeptCode,
                       c.CourseCode, c.CourseTitle, e.Status,
                       CASE WHEN e.Status = 'Completed' AND fg.LetterGrade IS NOT NULL THEN fg.LetterGrade ELSE 'In Progress' END,
                       CASE WHEN e.Status = 'Completed' AND fg.GradePoints IS NOT NULL THEN CAST(fg.GradePoints AS VARCHAR(10)) ELSE 'Pending' END
                FROM [Project3].[ENROLLMENT] e
                JOIN [Project3].[STUDENT] s ON e.StudentID = s.StudentID
                JOIN [Project3].[PERSON] p ON s.PersonID = p.PersonID
                JOIN [Project3].[PROGRAM] pr ON s.ProgramID = pr.ProgramID
                JOIN [Project3].[DEPARTMENT] d ON pr.DeptID = d.DeptID
                JOIN [Project3].[COURSE_OFFERING] co ON e.OfferingID = co.OfferingID
                JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
                LEFT JOIN [Project3].[FINAL_GRADE] fg ON fg.EnrollmentID = e.EnrollmentID
                WHERE (s.RegistrationNo LIKE ? OR (p.FirstName + ' ' + p.LastName) LIKE ? OR c.CourseCode LIKE ?)
            """
            params = [q, q, q]
            if self.current_role == "Student":
                sql += " AND s.RegistrationNo = ?"
                params.append(self.current_id)
            elif dept_code != "ALL":
                sql += " AND d.DeptCode = ?"
                params.append(dept_code)
            sql += " ORDER BY d.DeptID, s.RegistrationNo, c.CourseCode"
            cur.execute(sql, tuple(params))
            for row in cur.fetchall():
                c_status = str(row[5])
                lg = str(row[6])
                gpa_val = str(row[7])
                if lg == "In Progress":
                    tag = "ONGOING"
                    display_grade = "In Progress"
                    display_gpa = "Pending"
                else:
                    tag = "GRADE_A" if lg.startswith("A") else ("GRADE_B" if lg.startswith("B") else "GRADE_C")
                    display_grade = f"  {lg}  "
                    display_gpa = f"{float(gpa_val):.2f}"
                self.tree_grades.insert(
                    "", "end",
                    values=(row[0], row[1], row[2], row[3], row[4], c_status, display_grade, display_gpa),
                    tags=(tag,)
                )
            conn.close()
        except Exception as e: messagebox.showerror("Error", str(e))

    # ==================== PAGE 11: SCHOLARSHIPS ====================
    def build_scholarships_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Scholarships"] = page
        tk.Label(page, text="🎖️ Student Scholarships & Financial Aid Awards", font=("Segoe UI", 12, "bold"), bg=THEME["bg"], fg="#ffffff").pack(anchor="w")
        self.tree_schol = self.create_table(page, ("AwardID", "RegNo", "Student Name", "Dept", "Scholarship Name", "Type", "Fee Waiver %", "Status"), [75, 115, 165, 70, 220, 105, 100, 90])
        self.tree_schol.tag_configure("Active", background="#0c4a6e", foreground="#7dd3fc")

    def load_scholarships(self):
        for r in self.tree_schol.get_children(): self.tree_schol.delete(r)
        try:
            conn = get_connection()
            cur = conn.cursor()
            sql = """
                SELECT ss.AwardID, s.RegistrationNo, p.FirstName + ' ' + p.LastName, d.DeptCode,
                       sc.ScholarshipName, sc.ScholarshipType, sc.DiscountPercent, ss.Status
                FROM [Project3].[STUDENT_SCHOLARSHIP] ss
                JOIN [Project3].[STUDENT] s ON ss.StudentID = s.StudentID
                JOIN [Project3].[PERSON] p ON s.PersonID = p.PersonID
                JOIN [Project3].[PROGRAM] pr ON s.ProgramID = pr.ProgramID
                JOIN [Project3].[DEPARTMENT] d ON pr.DeptID = d.DeptID
                JOIN [Project3].[SCHOLARSHIP] sc ON ss.ScholarshipID = sc.ScholarshipID
            """
            params = []
            if self.current_role == "Student":
                sql += " WHERE s.RegistrationNo = ?"
                params.append(self.current_id)
            sql += " ORDER BY ss.AwardID"
            cur.execute(sql, tuple(params))
            for row in cur.fetchall():
                self.tree_schol.insert("", "end", values=(row[0], row[1], row[2], row[3], row[4], row[5], f"{row[6]}%", row[7]), tags=(row[7],))
            conn.close()
        except Exception as e: messagebox.showerror("Error", str(e))

    # ==================== PAGE 12: FEE VOUCHERS ====================
    def build_fees_page(self):
        page = tk.Frame(self.content, bg=THEME["bg"])
        self.pages["Fees"] = page
        bar = tk.Frame(page, bg=THEME["bg"])
        bar.pack(fill="x")
        tk.Button(bar, text="✓ Mark Selected Voucher as PAID", command=self.pay_voucher, bg=THEME["accent"], fg="#04121b", font=("Segoe UI", 10, "bold"), padx=14, pady=5, bd=0, cursor="hand2").pack(side="left")
        self.tree_fees = self.create_table(page, ("VoucherNo", "RegNo", "Student Name", "Due Date", "Amount (PKR)", "Status"), [130, 120, 180, 120, 120, 100])
        self.tree_fees.tag_configure("Paid", background="#064e3b", foreground="#6ee7b7")
        self.tree_fees.tag_configure("Unpaid", background="#4c0519", foreground="#fda4af")

    def load_fees(self):
        for r in self.tree_fees.get_children(): self.tree_fees.delete(r)
        try:
            conn = get_connection()
            cur = conn.cursor()
            sql = "SELECT fv.VoucherNo, s.RegistrationNo, p.FirstName + ' ' + p.LastName, fv.DueDate, fv.TotalAmount, fv.Status FROM [Project3].[FEE_VOUCHER] fv JOIN [Project3].[STUDENT] s ON fv.StudentID = s.StudentID JOIN [Project3].[PERSON] p ON s.PersonID = p.PersonID"
            params = []
            if self.current_role == "Student":
                sql += " WHERE s.RegistrationNo = ?"
                params.append(self.current_id)
            cur.execute(sql, tuple(params))
            for row in cur.fetchall(): self.tree_fees.insert("", "end", values=tuple(row), tags=(row[5],))
            conn.close()
        except Exception as e: messagebox.showerror("Error", str(e))

    def pay_voucher(self):
        sel = self.tree_fees.focus()
        if not sel:
            messagebox.showwarning("Selection Required", "Please select a fee voucher from the table first.")
            return
        vals = self.tree_fees.item(sel, "values")
        if vals[5] == "Paid":
            messagebox.showinfo("Already Paid", "This fee voucher has already been marked as Paid.")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                DECLARE @VID INT = (SELECT VoucherID FROM [Project3].[FEE_VOUCHER] WHERE VoucherNo = ?);
                INSERT INTO [Project3].[FEE_PAYMENT] (VoucherID, PaymentDate, PaidAmount, PaymentMethod, TransactionRef) VALUES (@VID, CAST(GETDATE() AS DATE), ?, 'Portal', 'TXN-' + ?);
                UPDATE [Project3].[FEE_VOUCHER] SET Status = 'Paid' WHERE VoucherID = @VID;
            """, (vals[0], vals[4], vals[0]))
            conn.commit()
            conn.close()
            messagebox.showinfo("Payment Recorded", f"Voucher {vals[0]} has been successfully marked as PAID.")
            self.load_fees()
        except Exception as e: messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = UMSCompletePortal(root)
    root.mainloop()
