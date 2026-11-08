import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector


# --------------------------------------------------
# PURPLE THEME
# --------------------------------------------------

BG = "#F7F3FC"
HEADER = "#4A2C6F"
BUTTON = "#7B4BB7"
BUTTON_HOVER = "#623A94"
WHITE = "#FFFFFF"
TEXT = "#3B2F4A"


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

from database import get_connection


# --------------------------------------------------
# STUDENT MANAGEMENT WINDOW
# --------------------------------------------------

def open_student_management():

    window = tk.Toplevel()
    window.title("Student Management")
    window.geometry("1200x720")
    window.configure(bg=BG)

    selected_student_id = None

    # --------------------------------------------------
    # GENERAL FUNCTIONS
    # --------------------------------------------------

    def clear_fields():

        nonlocal selected_student_id

        selected_student_id = None

        admission_entry.delete(0, tk.END)
        name_entry.delete(0, tk.END)

        grade_combo.set("")
        section_entry.delete(0, tk.END)
        roll_entry.delete(0, tk.END)
        subject_combo.set("")

        student_table.selection_remove(
            student_table.selection()
        )

    # --------------------------------------------------
    # DISPLAY STUDENTS
    # --------------------------------------------------

    def display_students(rows):

        for row in student_table.get_children():
            student_table.delete(row)

        for row in rows:
            student_table.insert(
                "",
                tk.END,
                values=row
            )

    # --------------------------------------------------
    # VIEW ALL
    # --------------------------------------------------

    def load_students():

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    StudentID,
                    AdmissionNumber,
                    StudentName,
                    Grade,
                    Section,
                    RollNumber,
                    SubjectCombination
                FROM Students
                ORDER BY Grade, Section, RollNumber
            """)

            rows = cursor.fetchall()
            display_students(rows)

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # --------------------------------------------------
    # VALIDATION
    # --------------------------------------------------

    def get_form_data():

        admission = admission_entry.get().strip()
        name = name_entry.get().strip()
        grade = grade_combo.get().strip()
        section = section_entry.get().strip()
        roll = roll_entry.get().strip()
        subject = subject_combo.get().strip()

        if (
            not admission
            or not name
            or not grade
            or not section
            or not roll
            or not subject
        ):
            messagebox.showwarning(
                "Missing Information",
                "Please fill all student details."
            )
            return None

        try:
            grade_number = int(grade)
            roll_number = int(roll)

        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Grade and Roll Number must be numeric."
            )
            return None

        if grade_number not in [9, 10, 11, 12]:
            messagebox.showerror(
                "Invalid Grade",
                "Grade must be 9, 10, 11 or 12."
            )
            return None

        return (
            admission,
            name,
            grade_number,
            section,
            roll_number,
            subject
        )

    # --------------------------------------------------
    # ADD STUDENT
    # --------------------------------------------------

    def add_student():

        data = get_form_data()

        if data is None:
            return

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO Students
                (
                    AdmissionNumber,
                    StudentName,
                    Grade,
                    Section,
                    RollNumber,
                    SubjectCombination
                )
                VALUES (%s, %s, %s, %s, %s, %s)
            """, data)

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Student added successfully."
            )

            clear_fields()
            load_students()

        except mysql.connector.IntegrityError:
            if connection:
                connection.rollback()

            messagebox.showerror(
                "Duplicate Admission Number",
                "This admission number already exists."
            )

        except mysql.connector.Error as error:
            if connection:
                connection.rollback()

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # --------------------------------------------------
    # SELECT STUDENT FROM TABLE
    # --------------------------------------------------

    def select_student(event):

        nonlocal selected_student_id

        selected = student_table.selection()

        if not selected:
            return

        values = student_table.item(
            selected[0],
            "values"
        )

        selected_student_id = values[0]

        admission_entry.delete(0, tk.END)
        admission_entry.insert(0, values[1])

        name_entry.delete(0, tk.END)
        name_entry.insert(0, values[2])

        grade_combo.set(values[3])

        section_entry.delete(0, tk.END)
        section_entry.insert(0, values[4])

        roll_entry.delete(0, tk.END)
        roll_entry.insert(0, values[5])

        subject_combo.set(values[6])

    # --------------------------------------------------
    # EDIT STUDENT
    # --------------------------------------------------

    def edit_student():

        nonlocal selected_student_id

        if selected_student_id is None:
            messagebox.showwarning(
                "No Student Selected",
                "Select a student from the table first."
            )
            return

        data = get_form_data()

        if data is None:
            return

        confirm = messagebox.askyesno(
            "Confirm Update",
            "Save the changes to this student?"
        )

        if not confirm:
            return

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE Students
                SET
                    AdmissionNumber = %s,
                    StudentName = %s,
                    Grade = %s,
                    Section = %s,
                    RollNumber = %s,
                    SubjectCombination = %s
                WHERE StudentID = %s
            """, data + (selected_student_id,))

            connection.commit()

            messagebox.showinfo(
                "Updated",
                "Student details updated successfully."
            )

            clear_fields()
            load_students()

        except mysql.connector.IntegrityError:
            if connection:
                connection.rollback()

            messagebox.showerror(
                "Duplicate Admission Number",
                "Another student already uses this admission number."
            )

        except mysql.connector.Error as error:
            if connection:
                connection.rollback()

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # --------------------------------------------------
    # DELETE STUDENT - CORRECTED
    # --------------------------------------------------

    def delete_student():

        nonlocal selected_student_id

        if selected_student_id is None:
            messagebox.showwarning(
                "No Student Selected",
                "Select a student from the table first."
            )
            return

        selected = student_table.selection()

        if not selected:
            messagebox.showwarning(
                "No Student Selected",
                "Select a student from the table first."
            )
            return

        values = student_table.item(
            selected[0],
            "values"
        )

        student_name = values[2]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            (
                f"Are you sure you want to delete {student_name}?\n\n"
                "This will also delete the student's distribution "
                "records and collection history."
            )
        )

        if not confirm:
            return

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            # Delete related distribution records first.
            # This prevents the foreign-key constraint error.
            cursor.execute("""
                DELETE FROM Distribution
                WHERE StudentID = %s
            """, (selected_student_id,))

            # Delete the student after removing dependent records.
            cursor.execute("""
                DELETE FROM Students
                WHERE StudentID = %s
            """, (selected_student_id,))

            connection.commit()

            messagebox.showinfo(
                "Deleted",
                "Student and related distribution records deleted successfully."
            )

            clear_fields()
            load_students()

        except mysql.connector.Error as error:

            if connection:
                connection.rollback()

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # --------------------------------------------------
    # SEARCH
    # --------------------------------------------------

    def search_students():

        search_text = search_entry.get().strip()

        if not search_text:
            messagebox.showwarning(
                "Search",
                "Enter an admission number, student name or ID."
            )
            return

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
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
                    AdmissionNumber LIKE %s
                    OR StudentName LIKE %s
                    OR CAST(StudentID AS CHAR) = %s
                ORDER BY StudentName
            """, (
                "%" + search_text + "%",
                "%" + search_text + "%",
                search_text
            ))

            rows = cursor.fetchall()
            display_students(rows)

            if not rows:
                messagebox.showinfo(
                    "Search",
                    "No matching student found."
                )

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # --------------------------------------------------
    # FILTER
    # --------------------------------------------------

    def apply_filter():

        grade = filter_grade.get()
        section = filter_section.get().strip()

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            query = """
                SELECT
                    StudentID,
                    AdmissionNumber,
                    StudentName,
                    Grade,
                    Section,
                    RollNumber,
                    SubjectCombination
                FROM Students
                WHERE 1=1
            """

            values = []

            if grade != "All":
                query += " AND Grade = %s"
                values.append(int(grade))

            if section:
                query += " AND Section = %s"
                values.append(section)

            query += " ORDER BY Grade, Section, RollNumber"

            cursor.execute(query, tuple(values))

            rows = cursor.fetchall()
            display_students(rows)

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # --------------------------------------------------
    # HEADER
    # --------------------------------------------------

    header = tk.Frame(
        window,
        bg=HEADER,
        height=80
    )

    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="Student Management",
        font=("Arial", 23, "bold"),
        bg=HEADER,
        fg=WHITE
    ).pack(pady=22)

    # --------------------------------------------------
    # STUDENT FORM
    # --------------------------------------------------

    form_frame = tk.LabelFrame(
        window,
        text="Student Details",
        bg=BG,
        fg=HEADER,
        font=("Arial", 11, "bold"),
        padx=20,
        pady=12
    )

    form_frame.pack(
        fill="x",
        padx=25,
        pady=(15, 8)
    )

    tk.Label(
        form_frame,
        text="Admission Number",
        bg=BG
    ).grid(
        row=0,
        column=0,
        padx=8,
        pady=6,
        sticky="w"
    )

    admission_entry = tk.Entry(
        form_frame,
        width=24
    )

    admission_entry.grid(
        row=0,
        column=1,
        padx=8
    )

    tk.Label(
        form_frame,
        text="Student Name",
        bg=BG
    ).grid(
        row=0,
        column=2,
        padx=8,
        sticky="w"
    )

    name_entry = tk.Entry(
        form_frame,
        width=28
    )

    name_entry.grid(
        row=0,
        column=3,
        padx=8
    )

    tk.Label(
        form_frame,
        text="Grade",
        bg=BG
    ).grid(
        row=1,
        column=0,
        padx=8,
        pady=6,
        sticky="w"
    )

    grade_combo = ttk.Combobox(
        form_frame,
        values=[9, 10, 11, 12],
        state="readonly",
        width=21
    )

    grade_combo.grid(
        row=1,
        column=1,
        padx=8
    )

    tk.Label(
        form_frame,
        text="Section",
        bg=BG
    ).grid(
        row=1,
        column=2,
        padx=8,
        sticky="w"
    )

    section_entry = tk.Entry(
        form_frame,
        width=28
    )

    section_entry.grid(
        row=1,
        column=3,
        padx=8
    )

    tk.Label(
        form_frame,
        text="Roll Number",
        bg=BG
    ).grid(
        row=2,
        column=0,
        padx=8,
        pady=6,
        sticky="w"
    )

    roll_entry = tk.Entry(
        form_frame,
        width=24
    )

    roll_entry.grid(
        row=2,
        column=1,
        padx=8
    )

    tk.Label(
        form_frame,
        text="Subject Combination",
        bg=BG
    ).grid(
        row=2,
        column=2,
        padx=8,
        sticky="w"
    )

    subject_combo = ttk.Combobox(
        form_frame,
        values=[
            "PCM",
            "PCB",
            "Commerce",
            "Humanities"
        ],
        width=25,
        state="readonly"
    )

    subject_combo.grid(
        row=2,
        column=3,
        padx=8
    )

    # --------------------------------------------------
    # ACTION BUTTONS
    # --------------------------------------------------

    action_frame = tk.Frame(
        window,
        bg=BG
    )

    action_frame.pack(pady=7)

    action_buttons = [
        ("Add Student", add_student),
        ("Edit Student", edit_student),
        ("Delete Student", delete_student),
        ("Clear", clear_fields),
        ("View All", load_students)
    ]

    for index, (button_text, command) in enumerate(action_buttons):

        tk.Button(
            action_frame,
            text=button_text,
            command=command,
            bg=BUTTON,
            fg=WHITE,
            activebackground=BUTTON_HOVER,
            activeforeground=WHITE,
            width=15,
            relief="flat",
            cursor="hand2"
        ).grid(
            row=0,
            column=index,
            padx=5
        )

    # --------------------------------------------------
    # SEARCH + FILTER AREA
    # --------------------------------------------------

    search_frame = tk.LabelFrame(
        window,
        text="Search and Filter",
        bg=BG,
        fg=HEADER,
        font=("Arial", 10, "bold"),
        padx=15,
        pady=10
    )

    search_frame.pack(
        fill="x",
        padx=25,
        pady=7
    )

    tk.Label(
        search_frame,
        text="Search:",
        bg=BG
    ).grid(
        row=0,
        column=0,
        padx=5
    )

    search_entry = tk.Entry(
        search_frame,
        width=25
    )

    search_entry.grid(
        row=0,
        column=1,
        padx=5
    )

    tk.Button(
        search_frame,
        text="Search",
        command=search_students,
        bg=BUTTON,
        fg=WHITE,
        width=10
    ).grid(
        row=0,
        column=2,
        padx=5
    )

    tk.Label(
        search_frame,
        text="Grade:",
        bg=BG
    ).grid(
        row=0,
        column=3,
        padx=(25, 5)
    )

    filter_grade = ttk.Combobox(
        search_frame,
        values=[
            "All",
            "9",
            "10",
            "11",
            "12"
        ],
        width=8,
        state="readonly"
    )

    filter_grade.set("All")

    filter_grade.grid(
        row=0,
        column=4,
        padx=5
    )

    tk.Label(
        search_frame,
        text="Section:",
        bg=BG
    ).grid(
        row=0,
        column=5,
        padx=5
    )

    filter_section = tk.Entry(
        search_frame,
        width=10
    )

    filter_section.grid(
        row=0,
        column=6,
        padx=5
    )

    tk.Button(
        search_frame,
        text="Apply Filter",
        command=apply_filter,
        bg=BUTTON,
        fg=WHITE,
        width=12
    ).grid(
        row=0,
        column=7,
        padx=5
    )

    # --------------------------------------------------
    # STUDENT TABLE
    # --------------------------------------------------

    table_frame = tk.Frame(
        window,
        bg=BG
    )

    table_frame.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=10
    )

    columns = (
        "ID",
        "Admission No",
        "Name",
        "Grade",
        "Section",
        "Roll No",
        "Subject Combination"
    )

    student_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    widths = {
        "ID": 60,
        "Admission No": 130,
        "Name": 200,
        "Grade": 80,
        "Section": 80,
        "Roll No": 90,
        "Subject Combination": 160
    }

    for column in columns:

        student_table.heading(
            column,
            text=column
        )

        student_table.column(
            column,
            width=widths[column],
            anchor="center"
        )

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=student_table.yview
    )

    student_table.configure(
        yscrollcommand=scrollbar.set
    )

    student_table.pack(
        side="left",
        fill="both",
        expand=True
    )

    scrollbar.pack(
        side="right",
        fill="y"
    )

    student_table.bind(
        "<<TreeviewSelect>>",
        select_student
    )

    load_students()


# --------------------------------------------------
# RUN DIRECTLY FOR TESTING
# --------------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    open_student_management()

    root.mainloop()