
import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector


# ==================================================
# PURPLE THEME
# ==================================================

BG = "#F7F3FC"
HEADER = "#4A2C6F"
BUTTON = "#7B4BB7"
BUTTON_HOVER = "#623A94"
WHITE = "#FFFFFF"
TEXT = "#3B2F4A"


# ==================================================
# DATABASE CONNECTION
# ==================================================

from database import get_connection


# ==================================================
# ITEM MANAGEMENT WINDOW
# ==================================================

def open_item_management():

    window = tk.Toplevel()
    window.title("Item Management")
    window.geometry("1150x700")
    window.configure(bg=BG)

    selected_item_id = None

    # ==================================================
    # CLEAR FORM
    # ==================================================

    def clear_fields():

        nonlocal selected_item_id
        selected_item_id = None

        item_name_entry.delete(0, tk.END)
        grade_combo.set("")
        subject_combo.set("")
        category_combo.set("")

        item_table.selection_remove(
            item_table.selection()
        )

    # ==================================================
    # DISPLAY ITEMS
    # ==================================================

    def display_items(rows):

        for row in item_table.get_children():
            item_table.delete(row)

        for row in rows:
            item_table.insert(
                "",
                tk.END,
                values=row
            )

    # ==================================================
    # VIEW ALL ITEMS
    # ==================================================

    def load_items():

        connection = get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute("""
                SELECT
                    ItemID,
                    ItemName,
                    Grade,
                    SubjectCombination,
                    Category
                FROM Items
                ORDER BY Grade, ItemName
            """)

            rows = cursor.fetchall()
            display_items(rows)

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            cursor.close()
            connection.close()

    # ==================================================
    # VALIDATION
    # ==================================================

    def get_form_data():

        item_name = item_name_entry.get().strip()
        grade = grade_combo.get().strip()
        subject = subject_combo.get().strip()
        category = category_combo.get().strip()

        if (
            not item_name
            or not grade
            or not subject
            or not category
        ):
            messagebox.showwarning(
                "Missing Information",
                "Please fill all item details."
            )
            return None

        try:
            grade_number = int(grade)

        except ValueError:
            messagebox.showerror(
                "Invalid Grade",
                "Grade must be numeric."
            )
            return None

        if grade_number not in [9, 10, 11, 12]:
            messagebox.showerror(
                "Invalid Grade",
                "Grade must be 9, 10, 11 or 12."
            )
            return None

        return (
            item_name,
            grade_number,
            subject,
            category
        )

    # ==================================================
    # DUPLICATE CHECK
    # ==================================================

    def duplicate_item_exists(
        item_name,
        grade,
        subject,
        exclude_id=None
    ):

        connection = get_connection()
        cursor = connection.cursor()

        try:
            query = """
                SELECT ItemID
                FROM Items
                WHERE
                    LOWER(ItemName) = LOWER(%s)
                    AND Grade = %s
                    AND SubjectCombination = %s
            """

            values = [
                item_name,
                grade,
                subject
            ]

            if exclude_id is not None:
                query += " AND ItemID <> %s"
                values.append(exclude_id)

            cursor.execute(query, tuple(values))
            result = cursor.fetchone()

            return result is not None

        finally:
            cursor.close()
            connection.close()

    # ==================================================
    # ADD ITEM
    # ==================================================

    def add_item():

        data = get_form_data()

        if data is None:
            return

        item_name, grade, subject, category = data

        try:
            if duplicate_item_exists(
                item_name,
                grade,
                subject
            ):
                messagebox.showerror(
                    "Duplicate Item",
                    "This item already exists for the selected "
                    "grade and subject combination."
                )
                return

            connection = get_connection()
            cursor = connection.cursor()

            try:
                cursor.execute("""
                    INSERT INTO Items
                    (
                        ItemName,
                        Grade,
                        SubjectCombination,
                        Category
                    )
                    VALUES (%s, %s, %s, %s)
                """, data)

                connection.commit()

            finally:
                cursor.close()
                connection.close()

            messagebox.showinfo(
                "Success",
                "Item added successfully."
            )

            clear_fields()
            load_items()

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ==================================================
    # SELECT ITEM
    # ==================================================

    def select_item(event):

        nonlocal selected_item_id

        selected = item_table.selection()

        if not selected:
            return

        values = item_table.item(
            selected[0],
            "values"
        )

        selected_item_id = int(values[0])

        item_name_entry.delete(0, tk.END)
        item_name_entry.insert(0, values[1])

        grade_combo.set(values[2])
        subject_combo.set(values[3])
        category_combo.set(values[4])

    # ==================================================
    # EDIT ITEM
    # ==================================================

    def edit_item():

        nonlocal selected_item_id

        if selected_item_id is None:
            messagebox.showwarning(
                "No Item Selected",
                "Select an item from the table first."
            )
            return

        data = get_form_data()

        if data is None:
            return

        item_name, grade, subject, category = data

        try:
            if duplicate_item_exists(
                item_name,
                grade,
                subject,
                selected_item_id
            ):
                messagebox.showerror(
                    "Duplicate Item",
                    "Another matching item already exists."
                )
                return

            confirm = messagebox.askyesno(
                "Confirm Update",
                "Save changes to this item?"
            )

            if not confirm:
                return

            connection = get_connection()
            cursor = connection.cursor()

            try:
                cursor.execute("""
                    UPDATE Items
                    SET
                        ItemName = %s,
                        Grade = %s,
                        SubjectCombination = %s,
                        Category = %s
                    WHERE ItemID = %s
                """, data + (selected_item_id,))

                connection.commit()

            finally:
                cursor.close()
                connection.close()

            messagebox.showinfo(
                "Updated",
                "Item updated successfully."
            )

            clear_fields()
            load_items()

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ==================================================
    # DELETE ITEM
    # ==================================================

    def delete_item():

        nonlocal selected_item_id

        if selected_item_id is None:
            messagebox.showwarning(
                "No Item Selected",
                "Select an item from the table first."
            )
            return

        selected = item_table.selection()

        if not selected:
            messagebox.showwarning(
                "No Item Selected",
                "Select an item from the table first."
            )
            return

        values = item_table.item(
            selected[0],
            "values"
        )

        item_name = values[1]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Deleting '{item_name}' will also permanently "
            "delete its associated distribution records.\n\n"
            "Are you sure you want to continue?"
        )

        if not confirm:
            return

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            # Delete linked distribution records first.
            cursor.execute("""
                DELETE FROM Distribution
                WHERE ItemID = %s
            """, (selected_item_id,))

            # Then delete the item.
            cursor.execute("""
                DELETE FROM Items
                WHERE ItemID = %s
            """, (selected_item_id,))

            connection.commit()

            messagebox.showinfo(
                "Deleted",
                "Item and its associated distribution records "
                "deleted successfully."
            )

            clear_fields()
            load_items()

        except mysql.connector.Error as error:

            if connection:
                connection.rollback()

            messagebox.showerror(
                "Cannot Delete",
                "Could not delete the item.\n\n" + str(error)
            )

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()

    # ==================================================
    # SEARCH ITEMS
    # ==================================================

    def search_items():

        search_text = search_entry.get().strip()

        if not search_text:
            messagebox.showwarning(
                "Search",
                "Enter an item name or item ID."
            )
            return

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    ItemID,
                    ItemName,
                    Grade,
                    SubjectCombination,
                    Category
                FROM Items
                WHERE
                    ItemName LIKE %s
                    OR CAST(ItemID AS CHAR) = %s
                ORDER BY ItemName
            """, (
                "%" + search_text + "%",
                search_text
            ))

            rows = cursor.fetchall()
            display_items(rows)

            if not rows:
                messagebox.showinfo(
                    "Search",
                    "No matching item found."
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

    # ==================================================
    # FILTER ITEMS
    # ==================================================

    def apply_filter():

        grade = filter_grade.get()
        subject = filter_subject.get()

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            query = """
                SELECT
                    ItemID,
                    ItemName,
                    Grade,
                    SubjectCombination,
                    Category
                FROM Items
                WHERE 1=1
            """

            values = []

            if grade != "All":
                query += " AND Grade = %s"
                values.append(int(grade))

            if subject != "All":
                query += " AND SubjectCombination = %s"
                values.append(subject)

            query += " ORDER BY Grade, ItemName"

            cursor.execute(query, tuple(values))

            rows = cursor.fetchall()
            display_items(rows)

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

    # ==================================================
    # HEADER
    # ==================================================

    header = tk.Frame(
        window,
        bg=HEADER,
        height=80
    )

    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="Item Management",
        font=("Arial", 23, "bold"),
        bg=HEADER,
        fg=WHITE
    ).pack(pady=22)

    # ==================================================
    # ITEM FORM
    # ==================================================

    form_frame = tk.LabelFrame(
        window,
        text="Item Details",
        bg=BG,
        fg=HEADER,
        font=("Arial", 11, "bold"),
        padx=20,
        pady=15
    )

    form_frame.pack(
        fill="x",
        padx=25,
        pady=(15, 8)
    )

    tk.Label(
        form_frame,
        text="Item Name",
        bg=BG
    ).grid(
        row=0,
        column=0,
        padx=8,
        pady=8,
        sticky="w"
    )

    item_name_entry = tk.Entry(
        form_frame,
        width=35
    )

    item_name_entry.grid(
        row=0,
        column=1,
        padx=8
    )

    tk.Label(
        form_frame,
        text="Grade",
        bg=BG
    ).grid(
        row=0,
        column=2,
        padx=8,
        sticky="w"
    )

    grade_combo = ttk.Combobox(
        form_frame,
        values=[9, 10, 11, 12],
        width=15,
        state="readonly"
    )

    grade_combo.grid(
        row=0,
        column=3,
        padx=8
    )

    tk.Label(
        form_frame,
        text="Subject Combination",
        bg=BG
    ).grid(
        row=1,
        column=0,
        padx=8,
        pady=8,
        sticky="w"
    )

    subject_combo = ttk.Combobox(
        form_frame,
        values=[
            "ALL",
            "PCM",
            "PCB",
            "Commerce",
            "Humanities"
        ],
        width=32,
        state="readonly"
    )

    subject_combo.grid(
        row=1,
        column=1,
        padx=8
    )

    tk.Label(
        form_frame,
        text="Category",
        bg=BG
    ).grid(
        row=1,
        column=2,
        padx=8,
        sticky="w"
    )

    category_combo = ttk.Combobox(
        form_frame,
        values=[
            "Textbook",
            "Workbook",
            "Notebook",
            "Reference Book",
            "Other"
        ],
        width=18,
        state="readonly"
    )

    category_combo.grid(
        row=1,
        column=3,
        padx=8
    )

    # ==================================================
    # ACTION BUTTONS
    # ==================================================

    action_frame = tk.Frame(
        window,
        bg=BG
    )

    action_frame.pack(pady=8)

    action_buttons = [
        ("Add Item", add_item),
        ("Edit Item", edit_item),
        ("Delete Item", delete_item),
        ("Clear", clear_fields),
        ("View All", load_items)
    ]

    for index, (text, command) in enumerate(action_buttons):

        tk.Button(
            action_frame,
            text=text,
            command=command,
            bg=BUTTON,
            fg=WHITE,
            activebackground=BUTTON_HOVER,
            activeforeground=WHITE,
            width=14,
            relief="flat",
            cursor="hand2"
        ).grid(
            row=0,
            column=index,
            padx=5
        )

    # ==================================================
    # SEARCH AND FILTER
    # ==================================================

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
        pady=8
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
        command=search_items,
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
        text="Subject:",
        bg=BG
    ).grid(
        row=0,
        column=5,
        padx=5
    )

    filter_subject = ttk.Combobox(
        search_frame,
        values=[
            "All",
            "ALL",
            "PCM",
            "PCB",
            "Commerce",
            "Humanities"
        ],
        width=13,
        state="readonly"
    )

    filter_subject.set("All")

    filter_subject.grid(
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

    # ==================================================
    # ITEM TABLE
    # ==================================================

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
        "Item Name",
        "Grade",
        "Subject Combination",
        "Category"
    )

    item_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    widths = {
        "ID": 70,
        "Item Name": 300,
        "Grade": 100,
        "Subject Combination": 180,
        "Category": 180
    }

    for column in columns:

        item_table.heading(
            column,
            text=column
        )

        item_table.column(
            column,
            width=widths[column],
            anchor="center"
        )

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=item_table.yview
    )

    item_table.configure(
        yscrollcommand=scrollbar.set
    )

    item_table.pack(
        side="left",
        fill="both",
        expand=True
    )

    scrollbar.pack(
        side="right",
        fill="y"
    )

    item_table.bind(
        "<<TreeviewSelect>>",
        select_item
    )

    load_items()


# ==================================================
# RUN DIRECTLY
# ==================================================

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    open_item_management()

    root.mainloop()
