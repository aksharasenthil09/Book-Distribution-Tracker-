import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import date


# =========================================================
# PURPLE THEME
# =========================================================

BG = "#F7F3FC"
HEADER = "#4A2C6F"
BUTTON = "#7B4BB7"
BUTTON_HOVER = "#623A94"
WHITE = "#FFFFFF"
TEXT = "#3B2F4A"


# =========================================================
# DATABASE CONNECTION
# =========================================================

from database import get_connection


# =========================================================
# STUDENT DISTRIBUTION WINDOW
# =========================================================

def open_student_distribution():

    window = tk.Toplevel()
    window.title("Student Distribution")
    window.geometry("1000x600")
    window.configure(bg=BG)
    window.minsize(900, 550)

    selected_student_id = None
    selected_grade = None
    selected_subject = None

    item_vars = {}

    # =====================================================
    # HELPER FUNCTIONS
    # =====================================================

    def update_counts():

        selected = sum(var.get() for var in item_vars.values())
        total = len(item_vars)
        pending = total - selected

        count_label.config(
            text=f"Selected: {selected}   |   Pending: {pending}"
        )

    def select_all():

        for var in item_vars.values():
            var.set(1)

        update_counts()

    def clear_selection():

        for var in item_vars.values():
            var.set(0)

        update_counts()

    def clear_item_list():

        for widget in item_list_frame.winfo_children():
            widget.destroy()

        item_vars.clear()

        update_counts()

    def clear_student_details():

        name_value.config(text="-")
        admission_value.config(text="-")
        grade_value.config(text="-")
        section_value.config(text="-")
        roll_value.config(text="-")
        subject_value.config(text="-")

    # =====================================================
    # SEARCH STUDENT
    # =====================================================

    def search_student():

        nonlocal selected_student_id
        nonlocal selected_grade
        nonlocal selected_subject

        search_text = search_entry.get().strip()

        if not search_text:

            messagebox.showwarning(
                "Search Student",
                "Enter an admission number, student ID or student name."
            )

            return

        try:

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(
                """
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
                """,
                (
                    search_text,
                    search_text,
                    "%" + search_text + "%"
                )
            )

            student = cursor.fetchone()

        except mysql.connector.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

            return

        finally:

            if "cursor" in locals():
                cursor.close()

            if "connection" in locals():
                connection.close()

        if student is None:

            selected_student_id = None
            selected_grade = None
            selected_subject = None

            clear_student_details()
            clear_item_list()

            messagebox.showinfo(
                "Student Not Found",
                "No matching student was found."
            )

            return

        selected_student_id = student[0]
        selected_grade = student[3]
        selected_subject = student[6]

        name_value.config(text=student[2])
        admission_value.config(text=student[1])
        grade_value.config(text=student[3])
        section_value.config(text=student[4])
        roll_value.config(text=student[5])
        subject_value.config(text=student[6])

        load_applicable_items()

    # =====================================================
    # LOAD APPLICABLE ITEMS
    # =====================================================

    def load_applicable_items():

        clear_item_list()

        if selected_student_id is None:
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                ItemID,
                ItemName,
                Category
            FROM Items
            WHERE
                Grade = %s
                AND
                (
                    SubjectCombination = %s
                    OR SubjectCombination = 'ALL'
                )
            ORDER BY ItemName
            """,
            (
                selected_grade,
                selected_subject
            )
        )

        items = cursor.fetchall()

        cursor.close()
        connection.close()

        if not items:

            tk.Label(
                item_list_frame,
                text="No applicable items found for this student.",
                bg=BG,
                fg=TEXT,
                font=("Arial", 11)
            ).pack(
                anchor="w",
                padx=15,
                pady=15
            )

            update_counts()
            return

        for item_id, item_name, category in items:

            var = tk.IntVar(value=0)

            item_vars[item_id] = var

            check = tk.Checkbutton(
                item_list_frame,
                text=f"{item_name}   ({category})",
                variable=var,
                command=update_counts,
                bg=BG,
                fg=TEXT,
                activebackground=BG,
                selectcolor=WHITE,
                font=("Arial", 11),
                anchor="w"
            )

            check.pack(
                fill="x",
                anchor="w",
                padx=15,
                pady=5
            )

        load_existing_status()

    # =====================================================
    # LOAD PREVIOUS DISTRIBUTION STATUS
    # =====================================================

    def load_existing_status():

        if selected_student_id is None:
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                ItemID,
                Status
            FROM Distribution
            WHERE StudentID = %s
            """,
            (selected_student_id,)
        )

        rows = cursor.fetchall()

        cursor.close()
        connection.close()

        for item_id, status in rows:

            if item_id in item_vars:

                if status == "Collected":
                    item_vars[item_id].set(1)
                else:
                    item_vars[item_id].set(0)

        update_counts()

    # =====================================================
    # SAVE DISTRIBUTION
    # =====================================================

    def save_distribution():

        if selected_student_id is None:

            messagebox.showwarning(
                "No Student",
                "Search for a student first."
            )

            return

        if not item_vars:

            messagebox.showwarning(
                "No Items",
                "There are no applicable items for this student."
            )

            return

        selected_count = sum(
            var.get()
            for var in item_vars.values()
        )

        total_count = len(item_vars)
        pending_count = total_count - selected_count

        confirm = messagebox.askyesno(
            "Confirm Distribution",
            f"Collected: {selected_count}\n"
            f"Pending: {pending_count}\n\n"
            f"Save this distribution?"
        )

        if not confirm:
            return

        connection = get_connection()
        cursor = connection.cursor()

        new_records = 0
        skipped_records = 0

        try:

            for item_id, var in item_vars.items():

                cursor.execute(
                    """
                    SELECT DistributionID
                    FROM Distribution
                    WHERE StudentID = %s
                    AND ItemID = %s
                    """,
                    (
                        selected_student_id,
                        item_id
                    )
                )

                existing = cursor.fetchone()

                if existing:
                    skipped_records += 1
                    continue

                if var.get() == 1:

                    status = "Collected"
                    collected_date = date.today()
                    collected_by = "Student"

                else:

                    status = "Pending"
                    collected_date = None
                    collected_by = None

                cursor.execute(
                    """
                    INSERT INTO Distribution
                    (
                        StudentID,
                        ItemID,
                        Status,
                        DateCollected,
                        CollectedBy,
                        ReceiverName,
                        CorrectionReason
                    )
                    VALUES
                    (
                        %s,
                        %s,
                        %s,
                        %s,
                        %s,
                        NULL,
                        NULL
                    )
                    """,
                    (
                        selected_student_id,
                        item_id,
                        status,
                        collected_date,
                        collected_by
                    )
                )

                new_records += 1

            connection.commit()

            messagebox.showinfo(
                "Distribution Saved",
                f"New records saved: {new_records}\n"
                f"Existing records skipped: {skipped_records}"
            )

            load_existing_status()

        except mysql.connector.Error as error:

            connection.rollback()

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:

            cursor.close()
            connection.close()

    # =====================================================
    # HEADER
    # =====================================================

    header = tk.Frame(
        window,
        bg=HEADER,
        height=75
    )

    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="Student Distribution",
        font=("Arial", 22, "bold"),
        bg=HEADER,
        fg=WHITE
    ).pack(
        pady=20
    )

    # =====================================================
    # SEARCH FRAME
    # =====================================================

    search_frame = tk.LabelFrame(
        window,
        text="Find Student",
        bg=BG,
        fg=HEADER,
        font=("Arial", 11, "bold"),
        padx=15,
        pady=8
    )

    search_frame.pack(
        fill="x",
        padx=20,
        pady=(10, 5)
    )

    tk.Label(
        search_frame,
        text="Admission No / Student ID / Name:",
        bg=BG,
        fg=TEXT
    ).grid(
        row=0,
        column=0,
        padx=8
    )

    search_entry = tk.Entry(
        search_frame,
        width=30
    )

    search_entry.grid(
        row=0,
        column=1,
        padx=8
    )

    tk.Button(
        search_frame,
        text="Search Student",
        command=search_student,
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        width=15,
        relief="flat",
        cursor="hand2"
    ).grid(
        row=0,
        column=2,
        padx=8
    )

    # =====================================================
    # STUDENT DETAILS
    # =====================================================

    details_frame = tk.LabelFrame(
        window,
        text="Student Details",
        bg=BG,
        fg=HEADER,
        font=("Arial", 11, "bold"),
        padx=15,
        pady=8
    )

    details_frame.pack(
        fill="x",
        padx=20,
        pady=5
    )

    tk.Label(
        details_frame,
        text="Student Name:",
        bg=BG,
        font=("Arial", 10, "bold")
    ).grid(row=0, column=0, sticky="w", padx=8, pady=4)

    name_value = tk.Label(
        details_frame,
        text="-",
        bg=BG
    )

    name_value.grid(row=0, column=1, sticky="w")

    tk.Label(
        details_frame,
        text="Admission Number:",
        bg=BG,
        font=("Arial", 10, "bold")
    ).grid(row=0, column=2, sticky="w", padx=(25, 8))

    admission_value = tk.Label(
        details_frame,
        text="-",
        bg=BG
    )

    admission_value.grid(row=0, column=3, sticky="w")

    tk.Label(
        details_frame,
        text="Grade:",
        bg=BG,
        font=("Arial", 10, "bold")
    ).grid(row=1, column=0, sticky="w", padx=8, pady=4)

    grade_value = tk.Label(
        details_frame,
        text="-",
        bg=BG
    )

    grade_value.grid(row=1, column=1, sticky="w")

    tk.Label(
        details_frame,
        text="Section:",
        bg=BG,
        font=("Arial", 10, "bold")
    ).grid(row=1, column=2, sticky="w", padx=(25, 8))

    section_value = tk.Label(
        details_frame,
        text="-",
        bg=BG
    )

    section_value.grid(row=1, column=3, sticky="w")

    tk.Label(
        details_frame,
        text="Roll Number:",
        bg=BG,
        font=("Arial", 10, "bold")
    ).grid(row=2, column=0, sticky="w", padx=8, pady=4)

    roll_value = tk.Label(
        details_frame,
        text="-",
        bg=BG
    )

    roll_value.grid(row=2, column=1, sticky="w")

    tk.Label(
        details_frame,
        text="Subject Combination:",
        bg=BG,
        font=("Arial", 10, "bold")
    ).grid(row=2, column=2, sticky="w", padx=(25, 8))

    subject_value = tk.Label(
        details_frame,
        text="-",
        bg=BG
    )

    subject_value.grid(row=2, column=3, sticky="w")

    # =====================================================
    # APPLICABLE ITEMS
    # =====================================================

    item_frame = tk.LabelFrame(
        window,
        text="Applicable Items",
        bg=BG,
        fg=HEADER,
        font=("Arial", 11, "bold"),
        padx=10,
        pady=8
    )

    item_frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=(5, 10)
    )

    # =====================================================
    # CONTROL ROW
    # =====================================================

    control_frame = tk.Frame(
        item_frame,
        bg=BG
    )

    control_frame.pack(
        fill="x",
        pady=(0, 5)
    )

    tk.Button(
        control_frame,
        text="Select All",
        command=select_all,
        bg=BUTTON,
        fg=WHITE,
        width=12,
        relief="flat",
        cursor="hand2"
    ).pack(
        side="left",
        padx=5
    )

    tk.Button(
        control_frame,
        text="Clear Selection",
        command=clear_selection,
        bg=BUTTON,
        fg=WHITE,
        width=14,
        relief="flat",
        cursor="hand2"
    ).pack(
        side="left",
        padx=5
    )

    # Smaller Save Distribution button
    tk.Button(
        control_frame,
        text="Save Distribution",
        command=save_distribution,
        bg=HEADER,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        font=("Arial", 10, "bold"),
        width=16,
        height=1,
        relief="flat",
        cursor="hand2"
    ).pack(
        side="left",
        padx=12
    )

    count_label = tk.Label(
        control_frame,
        text="Selected: 0   |   Pending: 0",
        bg=BG,
        fg=HEADER,
        font=("Arial", 10, "bold")
    )

    count_label.pack(
        side="right",
        padx=10
    )

    # =====================================================
    # SCROLLABLE ITEM LIST
    # =====================================================

    list_container = tk.Frame(
        item_frame,
        bg=BG
    )

    list_container.pack(
        fill="both",
        expand=True
    )

    canvas = tk.Canvas(
        list_container,
        bg=BG,
        highlightthickness=0
    )

    scrollbar = ttk.Scrollbar(
        list_container,
        orient="vertical",
        command=canvas.yview
    )

    item_list_frame = tk.Frame(
        canvas,
        bg=BG
    )

    canvas_window = canvas.create_window(
        (0, 0),
        window=item_list_frame,
        anchor="nw"
    )

    def update_scroll_region(event):
        canvas.configure(
            scrollregion=canvas.bbox("all")
        )

    def resize_item_width(event):
        canvas.itemconfig(
            canvas_window,
            width=event.width
        )

    item_list_frame.bind(
        "<Configure>",
        update_scroll_region
    )

    canvas.bind(
        "<Configure>",
        resize_item_width
    )

    canvas.configure(
        yscrollcommand=scrollbar.set
    )

    canvas.pack(
        side="left",
        fill="both",
        expand=True
    )

    scrollbar.pack(
        side="right",
        fill="y"
    )


# =========================================================
# RUN DIRECTLY FOR TESTING
# =========================================================

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    open_student_distribution()

    root.mainloop()