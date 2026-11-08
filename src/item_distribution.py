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
# BULK / ITEM DISTRIBUTION WINDOW
# =========================================================

def open_item_distribution():

    window = tk.Toplevel()
    window.title("Bulk Distribution")
    window.geometry("1050x650")
    window.configure(bg=BG)

    selected_item_id = None
    student_vars = {}

    # -----------------------------------------------------
    # HELPERS
    # -----------------------------------------------------

    def clear_student_list():

        for widget in student_list_frame.winfo_children():
            widget.destroy()

        student_vars.clear()

        count_label.config(
            text="Selected: 0   |   Unselected: 0"
        )

    def update_counts():

        selected = sum(
            var.get()
            for var in student_vars.values()
        )

        total = len(student_vars)
        unselected = total - selected

        count_label.config(
            text=f"Selected: {selected}   |   Unselected: {unselected}"
        )

    def select_all():

        for var in student_vars.values():
            var.set(1)

        update_counts()

    def clear_selection():

        for var in student_vars.values():
            var.set(0)

        update_counts()

    # -----------------------------------------------------
    # LOAD ITEMS
    # -----------------------------------------------------

    def load_items():

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                ItemID,
                ItemName,
                Grade,
                SubjectCombination
            FROM Items
            ORDER BY Grade, ItemName
        """)

        rows = cursor.fetchall()

        cursor.close()
        connection.close()

        item_options.clear()
        item_lookup.clear()

        for item_id, item_name, grade, subject in rows:

            display_text = (
                f"{item_id} - {item_name} "
                f"(Grade {grade}, {subject})"
            )

            item_options.append(display_text)

            item_lookup[display_text] = {
                "id": item_id,
                "name": item_name,
                "grade": grade,
                "subject": subject
            }

        item_combo["values"] = item_options

    # -----------------------------------------------------
    # LOAD APPLICABLE STUDENTS
    # -----------------------------------------------------

    def load_students():

        nonlocal selected_item_id

        selected_text = item_combo.get()

        if not selected_text:

            messagebox.showwarning(
                "Select Item",
                "Select an item first."
            )

            return

        item = item_lookup[selected_text]

        selected_item_id = item["id"]
        grade = item["grade"]
        subject = item["subject"]

        item_name_value.config(text=item["name"])
        grade_value.config(text=grade)
        subject_value.config(text=subject)

        clear_student_list()

        connection = get_connection()
        cursor = connection.cursor()

        if subject == "ALL":

            cursor.execute("""
                SELECT
                    StudentID,
                    AdmissionNumber,
                    StudentName,
                    Section,
                    RollNumber
                FROM Students
                WHERE Grade = %s
                ORDER BY Section, RollNumber
            """, (
                grade,
            ))

        else:

            cursor.execute("""
                SELECT
                    StudentID,
                    AdmissionNumber,
                    StudentName,
                    Section,
                    RollNumber
                FROM Students
                WHERE
                    Grade = %s
                    AND SubjectCombination = %s
                ORDER BY Section, RollNumber
            """, (
                grade,
                subject
            ))

        rows = cursor.fetchall()

        cursor.close()
        connection.close()

        if not rows:

            tk.Label(
                student_list_frame,
                text="No applicable students found.",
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

        for student in rows:

            student_id = student[0]
            admission = student[1]
            name = student[2]
            section = student[3]
            roll = student[4]

            var = tk.IntVar(value=1)

            student_vars[student_id] = var

            label_text = (
                f"{name}   |   "
                f"Admission: {admission}   |   "
                f"Section: {section}   |   "
                f"Roll: {roll}"
            )

            check = tk.Checkbutton(
                student_list_frame,
                text=label_text,
                variable=var,
                command=update_counts,
                bg=BG,
                fg=TEXT,
                activebackground=BG,
                selectcolor=WHITE,
                font=("Arial", 10),
                anchor="w"
            )

            check.pack(
                fill="x",
                anchor="w",
                padx=15,
                pady=5
            )

        load_existing_status()

    # -----------------------------------------------------
    # LOAD EXISTING DISTRIBUTION STATUS
    # -----------------------------------------------------

    def load_existing_status():

        if selected_item_id is None:
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                StudentID,
                Status
            FROM Distribution
            WHERE ItemID = %s
        """, (
            selected_item_id,
        ))

        rows = cursor.fetchall()

        cursor.close()
        connection.close()

        for student_id, status in rows:

            if student_id in student_vars:

                if status == "Collected":
                    student_vars[student_id].set(1)
                else:
                    student_vars[student_id].set(0)

        update_counts()

    # -----------------------------------------------------
    # SAVE DISTRIBUTION
    # -----------------------------------------------------

    def save_distribution():

        if selected_item_id is None:

            messagebox.showwarning(
                "No Item Selected",
                "Select an item and load students first."
            )

            return

        if not student_vars:

            messagebox.showwarning(
                "No Students",
                "There are no applicable students for this item."
            )

            return

        selected_count = sum(
            var.get()
            for var in student_vars.values()
        )

        total = len(student_vars)
        pending_count = total - selected_count

        confirm = messagebox.askyesno(
            "Confirm Bulk Distribution",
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

            for student_id, var in student_vars.items():

                cursor.execute("""
                    SELECT DistributionID
                    FROM Distribution
                    WHERE
                        StudentID = %s
                        AND ItemID = %s
                """, (
                    student_id,
                    selected_item_id
                ))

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

                cursor.execute("""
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
                """, (
                    student_id,
                    selected_item_id,
                    status,
                    collected_date,
                    collected_by
                ))

                new_records += 1

            connection.commit()

            messagebox.showinfo(
                "Bulk Distribution Saved",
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
        text="Bulk Distribution",
        font=("Arial", 22, "bold"),
        bg=HEADER,
        fg=WHITE
    ).pack(
        pady=20
    )

    # =====================================================
    # ITEM SELECTION
    # =====================================================

    selection_frame = tk.LabelFrame(
        window,
        text="Select Item",
        bg=BG,
        fg=HEADER,
        font=("Arial", 11, "bold"),
        padx=15,
        pady=10
    )

    selection_frame.pack(
        fill="x",
        padx=20,
        pady=(10, 5)
    )

    tk.Label(
        selection_frame,
        text="Item:",
        bg=BG,
        fg=TEXT
    ).grid(
        row=0,
        column=0,
        padx=8
    )

    item_options = []
    item_lookup = {}

    item_combo = ttk.Combobox(
        selection_frame,
        width=50,
        state="readonly"
    )

    item_combo.grid(
        row=0,
        column=1,
        padx=8
    )

    tk.Button(
        selection_frame,
        text="Load Students",
        command=load_students,
        bg=BUTTON,
        fg=WHITE,
        width=14,
        relief="flat",
        cursor="hand2"
    ).grid(
        row=0,
        column=2,
        padx=8
    )

    # =====================================================
    # ITEM DETAILS
    # =====================================================

    details_frame = tk.LabelFrame(
        window,
        text="Item Details",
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
        text="Item Name:",
        bg=BG,
        font=("Arial", 10, "bold")
    ).grid(
        row=0,
        column=0,
        padx=8,
        sticky="w"
    )

    item_name_value = tk.Label(
        details_frame,
        text="-",
        bg=BG
    )

    item_name_value.grid(
        row=0,
        column=1,
        sticky="w"
    )

    tk.Label(
        details_frame,
        text="Grade:",
        bg=BG,
        font=("Arial", 10, "bold")
    ).grid(
        row=0,
        column=2,
        padx=(30, 8),
        sticky="w"
    )

    grade_value = tk.Label(
        details_frame,
        text="-",
        bg=BG
    )

    grade_value.grid(
        row=0,
        column=3,
        sticky="w"
    )

    tk.Label(
        details_frame,
        text="Subject Combination:",
        bg=BG,
        font=("Arial", 10, "bold")
    ).grid(
        row=0,
        column=4,
        padx=(30, 8),
        sticky="w"
    )

    subject_value = tk.Label(
        details_frame,
        text="-",
        bg=BG
    )

    subject_value.grid(
        row=0,
        column=5,
        sticky="w"
    )

    # =====================================================
    # STUDENT LIST
    # =====================================================

    list_frame = tk.LabelFrame(
        window,
        text="Applicable Students",
        bg=BG,
        fg=HEADER,
        font=("Arial", 11, "bold"),
        padx=10,
        pady=8
    )

    list_frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=(5, 10)
    )

    control_frame = tk.Frame(
        list_frame,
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
        relief="flat"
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
        relief="flat"
    ).pack(
        side="left",
        padx=5
    )

    tk.Button(
        control_frame,
        text="Save Distribution",
        command=save_distribution,
        bg=HEADER,
        fg=WHITE,
        width=16,
        relief="flat",
        cursor="hand2"
    ).pack(
        side="left",
        padx=12
    )

    count_label = tk.Label(
        control_frame,
        text="Selected: 0   |   Unselected: 0",
        bg=BG,
        fg=HEADER,
        font=("Arial", 10, "bold")
    )

    count_label.pack(
        side="right",
        padx=10
    )

    # =====================================================
    # SCROLLABLE STUDENT AREA
    # =====================================================

    canvas_frame = tk.Frame(
        list_frame,
        bg=BG
    )

    canvas_frame.pack(
        fill="both",
        expand=True
    )

    canvas = tk.Canvas(
        canvas_frame,
        bg=BG,
        highlightthickness=0
    )

    scrollbar = ttk.Scrollbar(
        canvas_frame,
        orient="vertical",
        command=canvas.yview
    )

    student_list_frame = tk.Frame(
        canvas,
        bg=BG
    )

    canvas_window = canvas.create_window(
        (0, 0),
        window=student_list_frame,
        anchor="nw"
    )

    def update_scroll_region(event):
        canvas.configure(
            scrollregion=canvas.bbox("all")
        )

    def resize_width(event):
        canvas.itemconfig(
            canvas_window,
            width=event.width
        )

    student_list_frame.bind(
        "<Configure>",
        update_scroll_region
    )

    canvas.bind(
        "<Configure>",
        resize_width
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

    load_items()


# =========================================================
# RUN DIRECTLY
# =========================================================

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    open_item_distribution()

    root.mainloop()