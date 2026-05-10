"""
Student Management System
--------------------------
Loads student data from a CSV file and provides:
  - Console menu to search and display student records
  - Pandas-based data analysis (summary stats)
  - Seaborn/Matplotlib visualizations saved as PNG files

 Python concepts Displayed:
  - Variables (strings, integers, floats, lists)
  - Loops (for, while)
  - Functions (with parameters and return values = Basically gives the Finished product )
  - Classes (a way to create objects, with __init__ to set them up and methods to make them do things)
  - Conditional statements (make decisions in code using if/elif/else)
  - Error handling (address the challenges using try/except)
  - File handling (opening and reading data from files, for instance using pandas to load and work with data from a CSV file: pandas CSV read)

Essential: pandas, matplotlib, seaborn
Install with: pip install pandas matplotlib seaborn
"""


import tkinter as tk # for building the GUI dashboard and widgets like frames, labels, buttons, and entry fields
from tkinter import ttk # for the Treeview widget used to display tables in the GUI, and for styling widgets with ttk.Style
import pandas as pd  # for loading the CSV data into a DataFrame, and for data manipulation and analysis (like calculating averages, grouping by major, etc.)
import matplotlib   # for creating the charts and visualizations, and for embedding them into the Tkinter GUI using FigureCanvasTkAgg
matplotlib.use('TkAgg') # set the backend to TkAgg to allow matplotlib to work with Tkinter for displaying charts in the GUI
import matplotlib.pyplot as plt # for creating the actual plots and charts (like bar charts, histograms, box plots, etc.) that visualize the student data
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg # for embedding matplotlib figures (charts) directly into the Tkinter GUI, allowing us to display the charts we create within the dashboard interface
import seaborn as sns # for creating more advanced and visually appealing statistical charts (like the age distribution histogram with KDE, or the box plot for study duration by major) that enhance the data analysis section of the dashboard
import os  # for checking if the data file exists before trying to load it, allowing us to handle errors gracefully if the file is missing


# VARIABLES declaration
# Simple variables used throughout the program


FILE_NAME  = "MOCK_DATA.csv"   # string variable — the data file that needs to be loaded
MIN_AGE    = 18                # integer variable — minimum age for students
MAX_AGE    = 30                # integer variable — maximum age for students
PASS_MARK  = 40.0              # float variable — minimum passing grade for students
REQUIRED_COLUMNS = ['student_id', 'first_name', 'last_name', 'age', 'major', 'enrollment_date', 'graduation_date'] # list variable — required columns in the CSV file for the program to work correctly

# Dashboard colour palette (Dark theme matching)
CL_DARK    = "#1a1f2e"   # darkest for main background
CL_CARD    = "#242938"   # darkest for backgrounds and cards
CL_CARD2   = "#2d3347"   # slightly lighter for cards and charts
COLOR1    = "#4f8ef7"   # blue for total students and bars in major chart
COLOR2    = "#f7c948"   # yellow for age distribution and average age card
COLOR3    = "#4fcf8e"   # green for younger students
COLOR4    = "#f76f6f"   # red for mature students
TEXT_WHITE = "#ffffff"   # white for primary text
TEXT_GREY  = "#8b92a5"   # grey for labels and secondary text
TEXT_LIGHT = "#c8cdd8"   # lighter grey for table text and less important info

# CLASS — Student object
# A Student class to show a single student record with properties and methods.


class Student:
    """
    Picture this as a single student record.

    Properties:
        student_id  (int)   : Unique Student ID number
        first_name  (str)   : First name
        last_name   (str)   : Last name
        age         (int)   : Age of the student
        major       (str)   : Degree subject/Course
        study_years (float) : How long they study (calculated)
    """

    def __init__(self, student_id, first_name, last_name, age, major, study_years):
        """Initialise a Student with their details."""
        # Each 'self.x' is an instance variable — Stores student details
        self.student_id  = student_id
        self.first_name  = first_name
        self.last_name   = last_name
        self.age         = age
        self.major       = major
        self.study_years = study_years

    def full_name(self):
        """Return the student's full name as a string."""
        return self.first_name + " " + self.last_name

    def is_mature(self):
        """Return True if the student is 21 or older."""
        return self.age >= 21

    def display(self):
        """Print a formatted summary of the student."""
        print(f"\n  Name       : {self.full_name()}")
        print(f"  ID         : {self.student_id}")
        print(f"  Age        : {self.age}  {'(mature student)' if self.is_mature() else ''}")
        print(f"  Major      : {self.major}")
        print(f"  Study time : {self.study_years:.1f} years")



# FUNCTIONS
# Every function has a one specific task which can be called from anywhere in the code and can be reused multiple times.

def validate_csv(df):
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        return False, f"Missing required columns: {', '.join(missing)}"
    if df.empty:
        return False, "The CSV file is empty."
    if df['student_id'].isnull().any():
        return False, "Some rows are missing a student_id."
    if df['age'].isnull().any():
        return False, "Some rows are missing an age value."
    invalid_ages = df[(df['age'] < MIN_AGE) | (df['age'] > MAX_AGE)]
    if not invalid_ages.empty:
        return False, f"{len(invalid_ages)} student(s) have ages outside {MIN_AGE}–{MAX_AGE}."
    return True, ""

def load_data(filename=FILE_NAME):
    """
    Load the student CSV into a pandas DataFrame.
    Parses dates and calculates study duration in years.

    Args:
        filename (str): Path to the CSV file.

    Returns:
        DataFrame or None if file is missing.
    """
    # Error handling — handle missing file without crashing
    if not os.path.exists(filename):
        print(f"  Error: '{filename}' not found.")
        return None

    try:
        df = pd.read_csv(filename)
    except Exception as e:
        print(f"  Error reading file: {e}")
        return None
 
    is_valid, error_msg = validate_csv(df)
    if not is_valid:
        print(f"  CSV Validation Error: {error_msg}")
        return None
    
    # Convert date strings to proper datetime objects for easier calculations
    
    df['enrollment_date'] = pd.to_datetime(df['enrollment_date'])
    df['graduation_date']  = pd.to_datetime(df['graduation_date'])

    # Calculate study duration using a pandas operation on the date columns, and store in a new column
    df['study_years'] = (df['graduation_date'] - df['enrollment_date']).dt.days / 365

    # Extract just the year from enrollment date for the enrollment trend chart and store in a new column
    df['enrollment_year'] = df['enrollment_date'].dt.year

    print(f"  Loaded {len(df)} student records from '{filename}'.")
    return df


def build_student_objects(df):
    """
    Convert DataFrame rows into a list of Student objects.
    Demonstrates: class instantiation, for loop, list building.

    Args:
        df (DataFrame): The loaded student data.

    Returns:
        list: A list of Student objects.
    """
    students = []  # empty list variable to store objects Demonstrates: list variable, empty list to start with

    # Convert each row into a Student object
    for _, row in df.iterrows():
        s = Student(
            student_id  = row['student_id'],
            first_name  = row['first_name'],
            last_name   = row['last_name'],
            age         = row['age'],
            major       = row['major'],
            study_years = row['study_years']
        )
        students.append(s)  # add to the list 

    return students


def show_summary(df):
    """
    Print a summary of the dataset using pandas.
    Demonstrates: variables, f-strings, for loop, pandas aggregation.
    """
    total   = len(df)
    avg_age = df['age'].mean()
    min_age = df['age'].min()
    max_age = df['age'].max()

    print("\n     Dataset Summary    ")
    print(f"  Total students : {total}")
    print(f"  Average age    : {avg_age:.1f}")
    print(f"  Age range      : {min_age} - {max_age}")
    print(f"  Majors offered : {', '.join(df['major'].unique())}")

    # FOR LOOP — print count for each major
    print("\n  Students per major:")
    for major, count in df['major'].value_counts().items():
        print(f"    {major:<20} {count} students")


def search_student(df, students):
    """
    Search for students by name.
    Demonstrates: input, conditionals, for loop, string methods.
    """
    name = input("  Enter name to search: ").strip().lower()

    # CONDITIONAL — check that the user typed something in the search box
    if not name:
        print("  Please enter a name.")
        return

    found = []  # list to collect matches of student objects that match the search query

    # FOR LOOP — check every Student object to see if the search query is in their first or last name (case-insensitive)
    for student in students:
        if name in student.first_name.lower() or name in student.last_name.lower():
            found.append(student)

    # CONDITIONAL — handle results that match the search query, or if no matches were found
    if not found:
        print("  No students found.")
    else:
        print(f"  Found {len(found)} result(s):")
        for student in found:
            student.display()


def show_major_stats(df):
    """
    Show average age and study duration grouped by major.
    Demonstrates: pandas groupby, for loop, formatted output.
    """
    print("\n  === Stats by Major ===")

    # pandas groupby — aggregate multiple columns at once and round the results to 2 decimal places
    stats = df.groupby('major').agg(
        students        = ('student_id', 'count'),
        avg_age         = ('age', 'mean'),
        avg_study_years = ('study_years', 'mean')
    ).round(2)

    # FOR LOOP — print each row of the stats DataFrame in a formatted way
    for major, row in stats.iterrows():
        print(f"\n  {major}")
        print(f"    Students        : {int(row['students'])}")
        print(f"    Average age     : {row['avg_age']}")
        print(f"    Avg study years : {row['avg_study_years']}")


def count_mature_students(students):
    """Return number of students aged 21+."""
    count = 0  # integer variable — starts at zero and will be incremented for each mature student found

    # FOR LOOP with CONDITIONAL
    for student in students:
        if student.is_mature():   # calls the Student class method to check if the student is mature
            count += 1            # increment counter by 1 for each mature student found

    return count


def plot_all(df):
    """
    Generate and save a 2x2 chart figure as 'analysis.png'.

    Charts:
        1. Bar chart  - students per major
        2. Histogram  - age distribution with KDE curve
        3. Box plot   - study duration spread by major
        4. Line chart - enrollments per year trend
    """
    sns.set_theme(style="whitegrid")
    palette = sns.color_palette("Set2", 4)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Student Management System — Data Analysis", fontsize=16, fontweight='bold')

    # Chart 1: Students per major (horizontal bar)
    major_counts = df['major'].value_counts()
    axes[0, 0].barh(major_counts.index, major_counts.values, color=palette)
    axes[0, 0].set_title("Students per Major")
    axes[0, 0].set_xlabel("Number of Students")
    for i, v in enumerate(major_counts.values):
        axes[0, 0].text(v + 1, i, str(v), va='center')

    # Chart 2: Age distribution (histogram + KDE)
    sns.histplot(df['age'], bins=8, kde=True, color=palette[1], ax=axes[0, 1])
    axes[0, 1].set_title("Age Distribution of Students")
    axes[0, 1].set_xlabel("Age")
    axes[0, 1].set_ylabel("Count")

    # Chart 3: Study duration by major (box plot)
    majors = df['major'].unique()
    data_by_major = [df[df['major'] == m]['study_years'].values for m in majors]
    axes[1, 0].boxplot(data_by_major, labels=majors, patch_artist=True,
                       boxprops=dict(facecolor=palette[2], color='grey'))
    axes[1, 0].set_title("Study Duration by Major (Years)")
    axes[1, 0].set_ylabel("Years")
    axes[1, 0].tick_params(axis='x', rotation=15)

    # Chart 4: Enrollments per year (line chart)
    enroll_by_year = df['enrollment_year'].value_counts().sort_index()
    axes[1, 1].plot(enroll_by_year.index, enroll_by_year.values, marker='o', color=palette[3])
    axes[1, 1].set_title("Enrollments Per Year")
    axes[1, 1].set_xlabel("Year")
    axes[1, 1].set_ylabel("Number of Students")

    plt.tight_layout()
    plt.savefig("analysis.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("  Charts saved as 'analysis.png'")


# This section contains Python helper functions for building GUI widgetswith a slightly awkward or self-aware tone added at the end.
# GUI — Helper widget builders
# These functions create styled Tkinter widgets for the dashboard, like cards and stat summaries. They help keep the main Dashboard class cleaner and more focused on layout and logic.
# Each function takes parameters to customize the content and appearance of the widgets, and returns the created widget for further use.
# The make_card function creates a dark rounded card frame and places it in the grid. The stat_card function builds a stat card (like the top summary cards in the reference dashboard) that shows an icon, large value, and label underneath.


def make_card(parent, row, col, rowspan=1, colspan=1, padx=6, pady=6):
    """Create a dark rounded card frame and place it in the grid."""
    card = tk.Frame(parent, bg=CL_CARD, bd=0, highlightthickness=0)
    card.grid(row=row, column=col, rowspan=rowspan, columnspan=colspan,
              padx=padx, pady=pady, sticky="nsew")
    return card


def stat_card(parent, row, col, label, value, accent, icon=""):
    """
    Build a stat card (like the top summary cards in the reference dashboard).
    Shows an icon, large value, and label underneath.
    """
    card = make_card(parent, row, col)
    card.columnconfigure(0, weight=1)

    # Coloured top bar
    bar = tk.Frame(card, bg=accent, height=4)
    bar.pack(fill="x")

    # Icon + value row
    tk.Label(card, text=icon, font=("Helvetica", 20),
             bg=CL_CARD, fg=accent).pack(pady=(10, 0))
    tk.Label(card, text=str(value), font=("Helvetica", 28, "bold"),
             bg=CL_CARD, fg=TEXT_WHITE).pack()
    tk.Label(card, text=label, font=("Helvetica", 10),
             bg=CL_CARD, fg=TEXT_GREY).pack(pady=(0, 12))

    return card



# GUI CLASS — Dashboard Application
# The main GUI class that builds the dashboard layout using Tkinter. It has methods to build each section of the dashboard: header, stat cards, charts, search/table, and major stats table. The __init__ method sets up the main window and calls the build methods to create the interface. Each build method creates and arranges widgets for its respective section.
# The dashboard is styled with a dark theme and uses the defined color palette for consistency. It also embeds a matplotlib figure with seaborn charts directly into the Tkinter interface.


class Dashboard:
    """
    Tkinter dashboard styled after the reference images.
    Layout:
      Row 0 — Header bar
      Row 1 — 4 stat cards
      Row 2 — Charts panel (left) | Search/Table panel (right)
      Row 3 — Major stats table (full width)
    """

    def __init__(self, root, df, students):
        self.root     = root
        self.df       = df
        self.students = students

        self.root.title("Student Management System")
        self.root.configure(bg=CL_DARK)
        self.root.geometry("1100x750")
        self.root.resizable(True, True)

        self._build_header()
        self._build_stat_cards()
        self._build_charts()
        self._build_search()
        self._build_major_table()

        # Make rows/cols expand when window is resized — the charts and table should grow, while the header and stat cards stay fixed height
        self.root.columnconfigure(0, weight=3)
        self.root.columnconfigure(1, weight=2)
        self.root.rowconfigure(2, weight=1)
    # Header With Title : Student Management System and total student count.
    # Top bar with title and total student count. Styled with the dark theme colours and a graduation cap.



    def _build_header(self):
        """Top bar with title and total student count."""
        bar = tk.Frame(self.root, bg=CL_CARD2, height=52)
        bar.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        bar.columnconfigure(1, weight=1)

        tk.Label(bar, text="🎓", font=("Helvetica", 20),
                 bg=CL_CARD2, fg=COLOR1).grid(row=0, column=0, padx=(16, 6), pady=10)
        tk.Label(bar, text="Student Management System",
                 font=("Helvetica", 15, "bold"), bg=CL_CARD2, fg=TEXT_WHITE).grid(
                 row=0, column=1, sticky="w")
        tk.Label(bar, text=f"Total Records: {len(self.df)}",
                 font=("Helvetica", 11), bg=CL_CARD2, fg=TEXT_GREY).grid(
                 row=0, column=2, padx=20)

    # ── Stat Cards ──────────────────────────────
    def _build_stat_cards(self):
        """Row of 4 summary stat cards below the header."""
        frame = tk.Frame(self.root, bg=CL_DARK)
        frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(10, 0))
        for i in range(4):
            frame.columnconfigure(i, weight=1)

        total   = len(self.df)
        avg_age = round(self.df['age'].mean(), 1)
        majors  = self.df['major'].nunique()
        mature  = count_mature_students(self.students)

        # FOR LOOP — build each card from a list of tuples
        cards = [
            ("Total Students",  total,    COLOR1, "👥"),
            ("Average Age",     avg_age,  COLOR2, "📅"),
            ("Majors Offered",  majors,   COLOR3, "📚"),
            ("Mature (21+)",    mature,   COLOR4, "🎓"),
        ]
        for i, (label, value, accent, icon) in enumerate(cards):
            stat_card(frame, 0, i, label, value, accent, icon)

    # ── Charts ──────────────────────────────────
    def _build_charts(self):
        """Embed 2x2 seaborn charts in a dark card on the left."""
        card = tk.Frame(self.root, bg=CL_CARD)
        card.grid(row=2, column=0, sticky="nsew", padx=(10, 4), pady=8)        
        self.root.rowconfigure(2, weight=1)

        tk.Label(card, text="Data Analysis", font=("Helvetica", 12, "bold"),
                 bg=CL_CARD, fg=TEXT_WHITE).pack(anchor="w", padx=14, pady=(10, 4))

        # Build the matplotlib figure with seaborn charts
        sns.set_theme(style="dark")
        plt.rcParams.update({
            'figure.facecolor':  CL_CARD,
            'axes.facecolor':    CL_CARD,
            'axes.labelcolor':   TEXT_GREY,
            'xtick.color':       TEXT_GREY,
            'ytick.color':       TEXT_GREY,
            'text.color':        TEXT_WHITE,
            'grid.color':        '#3a3f52',
        })

        palette = [COLOR1, COLOR2, COLOR3, COLOR4]
        fig, axes = plt.subplots(2, 2, figsize=(7, 4.5))
        fig.patch.set_facecolor(CL_CARD)
        fig.subplots_adjust(hspace=0.45, wspace=0.35)

        # Chart 1 — Students per major (bar)
        major_counts = self.df['major'].value_counts()
        axes[0, 0].barh(major_counts.index, major_counts.values, color=palette)
        axes[0, 0].set_title("Students per Major", fontsize=8, color=TEXT_WHITE)
        axes[0, 0].set_xlabel("Count", fontsize=7)
        for i, v in enumerate(major_counts.values):
            axes[0, 0].text(v + 0.5, i, str(v), va='center', fontsize=7, color=TEXT_WHITE)

        # Chart 2 — Age distribution (seaborn histplot)
        sns.histplot(self.df['age'], bins=8, kde=True, color=COLOR2, ax=axes[0, 1])
        axes[0, 1].set_title("Age Distribution", fontsize=8, color=TEXT_WHITE)
        axes[0, 1].set_xlabel("Age", fontsize=7)
        axes[0, 1].set_ylabel("Count", fontsize=7)

        # Chart 3 — Study duration box plot
        majors = self.df['major'].unique()
        data_by_major = [self.df[self.df['major'] == m]['study_years'].values for m in majors]
        bp = axes[1, 0].boxplot(data_by_major, labels=majors, patch_artist=True)
        for patch, color in zip(bp['boxes'], palette):
            patch.set_facecolor(color)
        axes[1, 0].set_title("Study Duration (Yrs)", fontsize=8, color=TEXT_WHITE)
        axes[1, 0].tick_params(axis='x', rotation=12, labelsize=7)

        # Chart 4 — Enrollments per year (line)
        enroll = self.df['enrollment_year'].value_counts().sort_index()
        axes[1, 1].plot(enroll.index, enroll.values, marker='o', color=COLOR3, linewidth=2)
        axes[1, 1].fill_between(enroll.index, enroll.values, alpha=0.15, color=COLOR3)
        axes[1, 1].set_title("Enrollments / Year", fontsize=8, color=TEXT_WHITE)
        axes[1, 1].set_xlabel("Year", fontsize=7)

        # Embed chart figure into Tkinter card
        canvas = FigureCanvasTkAgg(fig, master=card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=(0, 10))

    # ── Search / Student Table ───────────────────
    def _build_search(self):
        """Search box and scrollable student table on the right side."""
        card = tk.Frame(self.root, bg=CL_CARD)
        card.grid(row=2, column=1, sticky="nsew", padx=(0, 10), pady=8)
        card.configure(width=370)

        tk.Label(card, text="🔍  Search Students", font=("Helvetica", 12, "bold"),
                 bg=CL_CARD, fg=TEXT_WHITE).pack(anchor="w", padx=14, pady=(10, 6))

        # Search bar
        search_row = tk.Frame(card, bg=CL_CARD)
        search_row.pack(fill="x", padx=10, pady=(0, 8))

        self.search_var = tk.StringVar()
        entry = tk.Entry(search_row, textvariable=self.search_var,
                         font=("Helvetica", 10), bg=CL_CARD2, fg=TEXT_WHITE,
                         insertbackground=TEXT_WHITE, relief="flat", bd=6)
        entry.pack(side="left", fill="x", expand=True)

        tk.Button(search_row, text="Go", command=self.do_search,
                  bg=COLOR1, fg=TEXT_WHITE, font=("Helvetica", 10, "bold"),
                  relief="flat", padx=10, cursor="hand2").pack(side="left", padx=(6, 0))

        tk.Button(search_row, text="All", command=self.show_all,
                  bg=CL_CARD2, fg=TEXT_GREY, font=("Helvetica", 10),
                  relief="flat", padx=10, cursor="hand2").pack(side="left", padx=4)

        # Style the treeview table
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview",
                         background=CL_CARD2, foreground=TEXT_LIGHT,
                         fieldbackground=CL_CARD2, rowheight=24,
                         font=("Helvetica", 9))
        style.configure("Dark.Treeview.Heading",
                         background=CL_DARK, foreground=TEXT_GREY,
                         font=("Helvetica", 9, "bold"), relief="flat")
        style.map("Dark.Treeview", background=[("selected", COLOR1)])

        cols = ("ID", "Name", "Age", "Major", "Yrs")
        self.table = ttk.Treeview(card, columns=cols, show="headings",
                                  height=12, style="Dark.Treeview")

        widths = [35, 130, 35, 110, 40]
        for col, w in zip(cols, widths):
            self.table.heading(col, text=col)
            self.table.column(col, width=w, anchor="center")

        self.table.pack(fill="both", expand=True, padx=8, pady=(0, 10))
        self.show_all()

    def do_search(self):
        """Filter the table by the search box content."""
        query = self.search_var.get().strip().lower()
        self.table.delete(*self.table.get_children())

        # FOR LOOP + CONDITIONAL
        for student in self.students:
            if query in student.first_name.lower() or query in student.last_name.lower():
                self.table.insert("", "end", values=(
                    student.student_id,
                    student.full_name(),
                    student.age,
                    student.major,
                    f"{student.study_years:.1f}"
                ))

    def show_all(self):
        """Populate the table with all students."""
        self.table.delete(*self.table.get_children())

        # FOR LOOP — insert every students into the table with their details formatted as a tuple of values for each column
        for student in self.students:
            self.table.insert("", "end", values=(
                student.student_id,
                student.full_name(),
                student.age,
                student.major,
                f"{student.study_years:.1f}"
            ))

    # ── Major Stats Table ────────────────────────
    def _build_major_table(self):
        """Full-width pandas groupby stats table at the bottom."""
        card = tk.Frame(self.root, bg=CL_CARD)
        card.grid(row=3, column=0, sticky="ew", padx=10, pady=(0, 10))

        tk.Label(card, text="📋  Stats by Major", font=("Helvetica", 12, "bold"),
                 bg=CL_CARD, fg=TEXT_WHITE).pack(anchor="w", padx=14, pady=(10, 6))

        # pandas groupby aggregation to calculate the number of students, average age, and average study years for each major, and round the results to 2 decimal places. The reset_index() at the end turns the major from an index back into a regular column for easier use in the table.
        stats = self.df.groupby('major').agg(
            Students        = ('student_id', 'count'),
            Avg_Age         = ('age', 'mean'),
            Avg_Study_Years = ('study_years', 'mean')
        ).round(2).reset_index()

        style = ttk.Style()
        style.configure("Stats.Treeview",
                         background=CL_CARD2, foreground=TEXT_LIGHT,
                         fieldbackground=CL_CARD2, rowheight=26,
                         font=("Helvetica", 10))
        style.configure("Stats.Treeview.Heading",
                         background=CL_DARK, foreground=TEXT_GREY,
                         font=("Helvetica", 10, "bold"), relief="flat")
        style.map("Stats.Treeview", background=[("selected", COLOR1)])

        cols = list(stats.columns)
        tbl  = ttk.Treeview(card, columns=cols, show="headings",
                             height=4, style="Stats.Treeview")
        for col in cols:
            tbl.heading(col, text=col.replace("_", " "))
            tbl.column(col, width=200, anchor="center")
        tbl.pack(fill="x", padx=10, pady=(0, 12))

        # FOR LOOP — insert each major row into the table with the major name and its corresponding stats formatted as a list of values for each column
        for _, row in stats.iterrows():
            tbl.insert("", "end", values=list(row))



# ENTRY POINT
# Only runs when this file is loaded directly
# Loads the data, builds Student objects, and launches the dashboard GUI. This is where all the pieces come together. It also demonstrates error handling for missing files and uses the functions and classes defined above to create the final application.


def main():
    """
    Entry point. Loads data, builds Student objects, launches dashboard.
    Demonstrates: while loop, conditionals, error handling, function calls.
    """
    print("\n  Welcome to the Student Management System")

    # Load data into a DataFrame
    df = load_data()
    if df is None:
        return  # Exit if file not found to prevent further errors

    # Build a list of Student objects from the DataFrame using the function that demonstrates class instantiation and a for loop to iterate over the DataFrame rows
    students = build_student_objects(df)

    # Count mature students using the function that demonstrates a for loop, conditionals, and class methods
    mature_count = count_mature_students(students)
    print(f"  Mature students (21+): {mature_count} of {len(students)}")

    # Launch Tkinter dashboard with the loaded data and student objects
    root = tk.Tk()
    app  = Dashboard(root, df, students)
    root.mainloop()


if __name__ == "__main__":
    main()