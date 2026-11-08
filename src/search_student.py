import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector


# -----------------------------
# Theme
# -----------------------------

BG = "#F7F3FC"
HEADER = "#4A2C6F"
BUTTON = "#7B4BB7"
BUTTON_HOVER = "#623A94"
WHITE = "#FFFFFF"
TEXT = "#3B2F4A"


# -----------------------------
# Database Connection
# -----------------------------

from database import get_connection


# -----------------------------
# Search Student Window
# -----------------------------

def open_search_student():

    window = tk.Toplevel()
    window.title("Search Student and Collection History")
    window.geometry("1100x700")
    window.configure(bg=BG)
    window.minsize(950, 600)

    # -----------------------------
    # Header
    # -----------------------------

    header = tk.Frame(
        window,
        bg=HEADER,
        height=80
    )
    header.pack(fill="x")

    tk.Label(
        header,
        text="Search Student and Collection History",
        font=("Arial", 21, "bold"),
        bg=HEADER,
        fg=WHITE
    ).pack(pady=(17, 2))

    tk.Label(
        header,
        text="Search for a student and view their complete book collection history",
        font=("Arial", 10),
        bg=HEADER,
        fg=WHITE
    ).pack()


    # -----------------------------
    # Search Frame
    # -----------------------------

    search_frame = tk.Frame(
        window,
        bg=BG
    )
    search_frame.pack(
        fill="x",
        padx=25,
        pady=20
    )

    tk.Label(
        search_frame,
        text="Search Student:",
        font=("Arial", 11, "bold"),
        bg=BG,
        fg=TEXT
    ).pack(side="left", padx=(0, 10))

    search_var = tk.StringVar()

    search_entry = tk.Entry(
        search_frame,
        textvariable=search_var,
        font=("Arial", 11),
        width=40
    )
    search_entry.pack(
        side="left",
        padx=(0, 10),
        ipady=5
    )


    # -----------------------------
    # Search Button
    # -----------------------------

    search_button = tk.Button(
        search_frame,
        text="Search",
        font=("Arial", 10, "bold"),
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=20,
        pady=7
    )
    search_button.pack(side="left")


    # -----------------------------
    # Student Details Frame
    # -----------------------------

    details_frame = tk.LabelFrame(
        window,
        text="Student Details",
        font=("Arial", 11, "bold"),
        bg=BG,
        fg=HEADER,
        padx=15,
        pady=10
    )
    details_frame.pack(
        fill="x",
        padx=25,
        pady=(0, 15)
    )


    # Variables
    name_var = tk.StringVar()
    admission_var = tk.StringVar()
    grade_var = tk.StringVar()
    section_var = tk.StringVar()
    roll_var = tk.StringVar()
    combination_var = tk.StringVar()


    # Student Name
    tk.Label(
        details_frame,
        text="Student Name:",
        font=("Arial", 10, "bold"),
        bg=BG,
        fg=TEXT
    ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

    tk.Label(
        details_frame,
        textvariable=name_var,
        font=("Arial", 10),
        bg=BG,
        fg=TEXT
    ).grid(row=0, column=1, sticky="w", padx=5, pady=5)


    # Admission Number
    tk.Label(
        details_frame,
        text="Admission No.:",
        font=("Arial", 10, "bold"),
        bg=BG,
        fg=TEXT
    ).grid(row=0, column=2, sticky="w", padx=(40, 5), pady=5)

    tk.Label(
        details_frame,
        textvariable=admission_var,
        font=("Arial", 10),
        bg=BG,
        fg=TEXT
    ).grid(row=0, column=3, sticky="w", padx=5, pady=5)


    # Grade
    tk.Label(
        details_frame,
        text="Grade:",
        font=("Arial", 10, "bold"),
        bg=BG,
        fg=TEXT
    ).grid(row=1, column=0, sticky="w", padx=5, pady=5)

    tk.Label(
        details_frame,
        textvariable=grade_var,
        font=("Arial", 10),
        bg=BG,
        fg=TEXT
    ).grid(row=1, column=1, sticky="w", padx=5, pady=5)


    # Section
    tk.Label(
        details_frame,
        text="Section:",
        font=("Arial", 10, "bold"),
        bg=BG,
        fg=TEXT
    ).grid(row=1, column=2, sticky="w", padx=(40, 5), pady=5)

    tk.Label(
        details_frame,
        textvariable=section_var,
        font=("Arial", 10),
        bg=BG,
        fg=TEXT
    ).grid(row=1, column=3, sticky="w", padx=5, pady=5)


    # Roll Number
    tk.Label(
        details_frame,
        text="Roll Number:",
        font=("Arial", 10, "bold"),
        bg=BG,
        fg=TEXT
    ).grid(row=2, column=0, sticky="w", padx=5, pady=5)

    tk.Label(
        details_frame,
        textvariable=roll_var,
        font=("Arial", 10),
        bg=BG,
        fg=TEXT
    ).grid(row=2, column=1, sticky="w", padx=5, pady=5)


    # Subject Combination
    tk.Label(
        details_frame,
        text="Subject Combination:",
        font=("Arial", 10, "bold"),
        bg=BG,
        fg=TEXT
    ).grid(row=2, column=2, sticky="w", padx=(40, 5), pady=5)

    tk.Label(
        details_frame,
        textvariable=combination_var,
        font=("Arial", 10),
        bg=BG,
        fg=TEXT
    ).grid(row=2, column=3, sticky="w", padx=5, pady=5)


    # -----------------------------
    # Summary
    # -----------------------------

    summary_label = tk.Label(
        window,
        text="Collection History",
        font=("Arial", 12, "bold"),
        bg=BG,
        fg=TEXT
    )
    summary_label.pack(
        anchor="w",
        padx=25,
        pady=(0, 10)
    )


    # -----------------------------
    # History Table
    # -----------------------------

    table_frame = tk.Frame(
        window,
        bg=BG
    )
    table_frame.pack(
        fill="both",
        expand=True,
        padx=25
    )


    columns = (
        "ItemName",
        "Category",
        "Status",
        "DateCollected",
        "CollectedBy",
        "ReceiverName"
    )


    vertical_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical"
    )

    horizontal_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="horizontal"
    )


    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        yscrollcommand=vertical_scrollbar.set,
        xscrollcommand=horizontal_scrollbar.set
    )


    # Headings
    tree.heading("ItemName", text="Item")
    tree.heading("Category", text="Category")
    tree.heading("Status", text="Status")
    tree.heading("DateCollected", text="Date Collected")
    tree.heading("CollectedBy", text="Collected By")
    tree.heading("ReceiverName", text="Receiver Name")


    # Column widths
    tree.column("ItemName", width=250, anchor="w")
    tree.column("Category", width=130, anchor="center")
    tree.column("Status", width=100, anchor="center")
    tree.column("DateCollected", width=130, anchor="center")
    tree.column("CollectedBy", width=120, anchor="center")
    tree.column("ReceiverName", width=150, anchor="center")


    vertical_scrollbar.config(
        command=tree.yview
    )

    horizontal_scrollbar.config(
        command=tree.xview
    )


    vertical_scrollbar.pack(
        side="right",
        fill="y"
    )

    horizontal_scrollbar.pack(
        side="bottom",
        fill="x"
    )

    tree.pack(
        fill="both",
        expand=True
    )


    # -----------------------------
    # Search Function
    # -----------------------------

    def search_student():

        search_text = search_var.get().strip()

        if not search_text:
            messagebox.showwarning(
                "Search Student",
                "Please enter a Student Name, Admission Number, or Student ID."
            )
            return


        # Clear old data
        name_var.set("")
        admission_var.set("")
        grade_var.set("")
        section_var.set("")
        roll_var.set("")
        combination_var.set("")

        for row in tree.get_children():
            tree.delete(row)


        try:

            connection = get_connection()
            cursor = connection.cursor()


            # Search student
            student_query = """
                SELECT
                    StudentID,
                    AdmissionNumber,
                    StudentName,
                    Grade,
                    Section,
                    RollNumber,
                    SubjectCombination
                FROM Students
                WHERE
                    AdmissionNumber = %s
                    OR CAST(StudentID AS CHAR) = %s
                    OR StudentName LIKE %s
                ORDER BY StudentName
                LIMIT 1
            """


            search_pattern = "%" + search_text + "%"


            cursor.execute(
                student_query,
                (
                    search_text,
                    search_text,
                    search_pattern
                )
            )


            student = cursor.fetchone()


            if not student:

                cursor.close()
                connection.close()

                messagebox.showinfo(
                    "Student Not Found",
                    "No student was found matching your search."
                )

                return


            (
                student_id,
                admission_number,
                student_name,
                grade,
                section,
                roll_number,
                subject_combination
            ) = student


            # Display student details
            name_var.set(student_name)
            admission_var.set(admission_number)
            grade_var.set(grade)
            section_var.set(section)
            roll_var.set(roll_number)
            combination_var.set(subject_combination)


            # -----------------------------
            # Collection History Query
            # -----------------------------

            history_query = """
                SELECT
                    i.ItemName,
                    i.Category,
                    d.Status,
                    d.DateCollected,
                    d.CollectedBy,
                    d.ReceiverName
                FROM Distribution d
                INNER JOIN Items i
                    ON d.ItemID = i.ItemID
                WHERE d.StudentID = %s
                ORDER BY i.ItemName
            """


            cursor.execute(
                history_query,
                (student_id,)
            )


            history = cursor.fetchall()


            # Display collection history
            for row in history:
                tree.insert(
                    "",
                    "end",
                    values=row
                )


            collected_count = sum(
                1 for row in history
                if row[2] == "Collected"
            )

            pending_count = sum(
                1 for row in history
                if row[2] == "Pending"
            )


            summary_label.config(
                text=(
                    f"Collection History    |    "
                    f"Total Items: {len(history)}    |    "
                    f"Collected: {collected_count}    |    "
                    f"Pending: {pending_count}"
                )
            )


            cursor.close()
            connection.close()


        except mysql.connector.Error as error:

            messagebox.showerror(
                "Database Error",
                f"Could not search for the student.\n\n{error}"
            )


    # -----------------------------
    # Search Button
    # -----------------------------

    search_button.config(
        command=search_student
    )


    # Press Enter to Search
    search_entry.bind(
        "<Return>",
        lambda event: search_student()
    )


    # -----------------------------
    # Bottom Buttons
    # -----------------------------

    bottom_frame = tk.Frame(
        window,
        bg=BG
    )
    bottom_frame.pack(
        fill="x",
        padx=25,
        pady=15
    )


    clear_button = tk.Button(
        bottom_frame,
        text="Clear",
        font=("Arial", 10, "bold"),
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=20,
        pady=7
    )
    clear_button.pack(
        side="left"
    )


    close_button = tk.Button(
        bottom_frame,
        text="Close",
        font=("Arial", 10, "bold"),
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=20,
        pady=7,
        command=window.destroy
    )
    close_button.pack(
        side="right"
    )


    # -----------------------------
    # Clear Function
    # -----------------------------

    def clear_search():

        search_var.set("")

        name_var.set("")
        admission_var.set("")
        grade_var.set("")
        section_var.set("")
        roll_var.set("")
        combination_var.set("")

        summary_label.config(
            text="Collection History"
        )

        for row in tree.get_children():
            tree.delete(row)

        search_entry.focus()


    clear_button.config(
        command=clear_search
    )


    # Put cursor in search box
    search_entry.focus()


# -----------------------------
# Test the Module Directly
# -----------------------------

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    open_search_student()

    root.mainloop()
