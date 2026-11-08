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
# Pending Collections Window
# -----------------------------

def open_pending_collections():

    window = tk.Toplevel()
    window.title("Pending Collections")
    window.geometry("1100x650")
    window.configure(bg=BG)
    window.minsize(950, 550)

    # -----------------------------
    # Header
    # -----------------------------

    header = tk.Frame(window, bg=HEADER, height=75)
    header.pack(fill="x")

    tk.Label(
        header,
        text="Pending Collections",
        font=("Arial", 22, "bold"),
        bg=HEADER,
        fg=WHITE
    ).pack(pady=(14, 2))

    tk.Label(
        header,
        text="View books that have not yet been collected",
        font=("Arial", 10),
        bg=HEADER,
        fg=WHITE
    ).pack()


    # -----------------------------
    # Filter Frame
    # -----------------------------

    filter_frame = tk.Frame(window, bg=BG)
    filter_frame.pack(fill="x", padx=25, pady=(20, 10))


    # Grade
    tk.Label(
        filter_frame,
        text="Grade:",
        font=("Arial", 11, "bold"),
        bg=BG,
        fg=TEXT
    ).grid(row=0, column=0, padx=(0, 8), pady=5)

    grade_var = tk.StringVar(value="All")

    grade_combo = ttk.Combobox(
        filter_frame,
        textvariable=grade_var,
        values=["All", "9", "10", "11", "12"],
        state="readonly",
        width=12
    )
    grade_combo.grid(row=0, column=1, padx=(0, 25), pady=5)


    # Section
    tk.Label(
        filter_frame,
        text="Section:",
        font=("Arial", 11, "bold"),
        bg=BG,
        fg=TEXT
    ).grid(row=0, column=2, padx=(0, 8), pady=5)

    section_var = tk.StringVar(value="All")

    section_combo = ttk.Combobox(
        filter_frame,
        textvariable=section_var,
        values=["All", "A", "B", "C", "D"],
        state="readonly",
        width=12
    )
    section_combo.grid(row=0, column=3, padx=(0, 25), pady=5)


    # Refresh Button
    refresh_button = tk.Button(
        filter_frame,
        text="Refresh",
        font=("Arial", 10, "bold"),
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        relief="flat",
        padx=18,
        pady=7,
        cursor="hand2"
    )
    refresh_button.grid(row=0, column=4, padx=5)


    # -----------------------------
    # Summary
    # -----------------------------

    summary_label = tk.Label(
        window,
        text="Pending collections: 0",
        font=("Arial", 11, "bold"),
        bg=BG,
        fg=TEXT
    )
    summary_label.pack(anchor="w", padx=25, pady=(5, 10))


    # -----------------------------
    # Table Frame
    # -----------------------------

    table_frame = tk.Frame(window, bg=BG)
    table_frame.pack(fill="both", expand=True, padx=25, pady=5)


    # Scrollbars
    vertical_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical"
    )

    horizontal_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="horizontal"
    )


    # Treeview
    columns = (
        "StudentName",
        "AdmissionNumber",
        "Grade",
        "Section",
        "ItemName",
        "Status",
        "DateCollected"
    )

    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        yscrollcommand=vertical_scrollbar.set,
        xscrollcommand=horizontal_scrollbar.set
    )


    # Column headings
    tree.heading("StudentName", text="Student Name")
    tree.heading("AdmissionNumber", text="Admission No.")
    tree.heading("Grade", text="Grade")
    tree.heading("Section", text="Section")
    tree.heading("ItemName", text="Item")
    tree.heading("Status", text="Status")
    tree.heading("DateCollected", text="Date Collected")


    # Column widths
    tree.column("StudentName", width=190, anchor="w")
    tree.column("AdmissionNumber", width=130, anchor="center")
    tree.column("Grade", width=70, anchor="center")
    tree.column("Section", width=80, anchor="center")
    tree.column("ItemName", width=250, anchor="w")
    tree.column("Status", width=100, anchor="center")
    tree.column("DateCollected", width=120, anchor="center")


    # Scrollbar configuration
    vertical_scrollbar.config(command=tree.yview)
    horizontal_scrollbar.config(command=tree.xview)


    vertical_scrollbar.pack(side="right", fill="y")
    horizontal_scrollbar.pack(side="bottom", fill="x")
    tree.pack(fill="both", expand=True)


    # -----------------------------
    # Load Pending Collections
    # -----------------------------

    def load_pending_collections():

        # Clear existing rows
        for row in tree.get_children():
            tree.delete(row)

        grade = grade_var.get()
        section = section_var.get()

        try:
            connection = get_connection()
            cursor = connection.cursor()

            query = """
                SELECT
                    s.StudentName,
                    s.AdmissionNumber,
                    s.Grade,
                    s.Section,
                    i.ItemName,
                    d.Status,
                    d.DateCollected
                FROM Distribution d
                INNER JOIN Students s
                    ON d.StudentID = s.StudentID
                INNER JOIN Items i
                    ON d.ItemID = i.ItemID
                WHERE d.Status = 'Pending'
            """

            parameters = []

            # Grade filter
            if grade != "All":
                query += " AND s.Grade = %s"
                parameters.append(grade)

            # Section filter
            if section != "All":
                query += " AND s.Section = %s"
                parameters.append(section)

            query += """
                ORDER BY
                    s.Grade,
                    s.Section,
                    s.StudentName,
                    i.ItemName
            """

            cursor.execute(query, tuple(parameters))

            rows = cursor.fetchall()

            for row in rows:
                tree.insert("", "end", values=row)

            summary_label.config(
                text=f"Pending collections: {len(rows)}"
            )

            cursor.close()
            connection.close()

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not load pending collections.\n\n{error}"
            )


    # -----------------------------
    # Button / Filter Actions
    # -----------------------------

    refresh_button.config(command=load_pending_collections)

    grade_combo.bind(
        "<<ComboboxSelected>>",
        lambda event: load_pending_collections()
    )

    section_combo.bind(
        "<<ComboboxSelected>>",
        lambda event: load_pending_collections()
    )


    # -----------------------------
    # Bottom Buttons
    # -----------------------------

    bottom_frame = tk.Frame(window, bg=BG)
    bottom_frame.pack(fill="x", padx=25, pady=15)


    close_button = tk.Button(
        bottom_frame,
        text="Close",
        font=("Arial", 10, "bold"),
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        relief="flat",
        padx=20,
        pady=7,
        cursor="hand2",
        command=window.destroy
    )
    close_button.pack(side="right")


    # -----------------------------
    # Initial Load
    # -----------------------------

    load_pending_collections()


# -----------------------------
# Test the module directly
# -----------------------------

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    open_pending_collections()

    root.mainloop()