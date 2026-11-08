import tkinter as tk
from tkinter import ttk, messagebox

import mysql.connector
import numpy as np
import matplotlib.pyplot as plt

from google import genai
from gemini_config import GEMINI_API_KEY, GEMINI_MODEL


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


# ============================================================
# AI DISTRIBUTION INSIGHTS
# ============================================================

def open_ai_insights():

    try:

        connection = get_connection()
        cursor = connection.cursor()

        # Overall statistics
        cursor.execute("""
            SELECT
                COUNT(*),
                SUM(CASE WHEN Status = 'Collected' THEN 1 ELSE 0 END),
                SUM(CASE WHEN Status = 'Pending' THEN 1 ELSE 0 END)
            FROM Distribution
        """)

        result = cursor.fetchone()

        total = result[0] or 0
        collected = result[1] or 0
        pending = result[2] or 0

        # Grade-wise statistics
        cursor.execute("""
            SELECT
                s.Grade,
                COUNT(*),
                SUM(CASE WHEN d.Status = 'Collected' THEN 1 ELSE 0 END),
                SUM(CASE WHEN d.Status = 'Pending' THEN 1 ELSE 0 END)
            FROM Distribution d
            INNER JOIN Students s
                ON d.StudentID = s.StudentID
            GROUP BY s.Grade
            ORDER BY s.Grade
        """)

        grade_rows = cursor.fetchall()

        cursor.close()
        connection.close()

        if total == 0:

            messagebox.showinfo(
                "AI Insights",
                "There is no distribution data to analyse."
            )

            return

        collection_rate = (
            collected / total
        ) * 100

        # Prepare grade information
        grade_data = ""

        for row in grade_rows:

            grade = row[0]
            grade_total = row[1]
            grade_collected = row[2] or 0
            grade_pending = row[3] or 0

            if grade_total > 0:
                rate = (
                    grade_collected /
                    grade_total
                ) * 100
            else:
                rate = 0

            grade_data += (
                f"Grade {grade}: "
                f"{grade_total} records, "
                f"{grade_collected} collected, "
                f"{grade_pending} pending, "
                f"{rate:.1f}% collection rate.\n"
            )

        # -----------------------------
        # Gemini Prompt
        # -----------------------------

        prompt = f"""
You are analysing data from a school book distribution tracker.

Use ONLY the statistics provided below.
Do NOT invent numbers or facts.

OVERALL STATISTICS

Total distribution records: {total}
Collected: {collected}
Pending: {pending}
Collection rate: {collection_rate:.1f}%

GRADE-WISE STATISTICS

{grade_data}

Write a concise report for school administration.

FORMAT THE RESPONSE EXACTLY LIKE THIS:

OVERALL STATUS

Write one short paragraph summarising the overall distribution.

GRADE-WISE OBSERVATIONS

Grade 9: ...
Grade 10: ...
Grade 11: ...
Grade 12: ...

AREAS REQUIRING ATTENTION

Write one short paragraph identifying grades with more pending books or lower collection rates.

FORMATTING RULES:

- Do NOT use Markdown.
- Do NOT use ** symbols.
- Do NOT use * symbols.
- Do NOT use bullet points.
- Use plain text headings in CAPITAL LETTERS.
- Leave one blank line between sections.
- Keep each grade on its own line.
- Keep the response under 180 words.
- Only discuss patterns directly supported by the data.
- Do not invent reasons for pending books.
"""

        # -----------------------------
        # Connect to Gemini
        # -----------------------------

        if not GEMINI_API_KEY:
            messagebox.showinfo("AI Insights", "Set GEMINI_API_KEY in your local .env file to enable AI insights.")
            return

        client = genai.Client(
            api_key=GEMINI_API_KEY
        )

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        # -----------------------------
        # AI Results Window
        # -----------------------------

        ai_window = tk.Toplevel()
        ai_window.title("AI Distribution Insights")
        ai_window.geometry("800x550")
        ai_window.configure(bg=BG)

        # Header
        ai_header = tk.Frame(
            ai_window,
            bg=HEADER,
            height=75
        )

        ai_header.pack(
            fill="x"
        )

        tk.Label(
            ai_header,
            text="AI Distribution Insights",
            font=("Arial", 20, "bold"),
            bg=HEADER,
            fg=WHITE
        ).pack(
            pady=(18, 3)
        )

        tk.Label(
            ai_header,
            text="Gemini-generated analysis of current distribution data",
            font=("Arial", 10),
            bg=HEADER,
            fg=WHITE
        ).pack()

        # Text area
        text_frame = tk.Frame(
            ai_window,
            bg=BG
        )

        text_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        text_box = tk.Text(
            text_frame,
            font=("Arial", 11),
            bg=WHITE,
            fg=TEXT,
            wrap="word",
            padx=20,
            pady=20,
            spacing1=3,
            spacing3=7,
            relief="solid",
            borderwidth=1
        )

        text_box.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            text_frame,
            orient="vertical",
            command=text_box.yview
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        text_box.configure(
            yscrollcommand=scrollbar.set
        )

        # Insert AI response
        text_box.insert(
            "1.0",
            response.text.strip()
        )

        # Format headings
        heading_names = [
            "OVERALL STATUS",
            "GRADE-WISE OBSERVATIONS",
            "AREAS REQUIRING ATTENTION"
        ]

        for heading in heading_names:

            start = "1.0"

            while True:

                position = text_box.search(
                    heading,
                    start,
                    stopindex="end"
                )

                if not position:
                    break

                end = f"{position}+{len(heading)}c"

                text_box.tag_add(
                    "heading",
                    position,
                    end
                )

                start = end

        text_box.tag_configure(
            "heading",
            font=("Arial", 12, "bold"),
            foreground=HEADER,
            spacing1=8,
            spacing3=5
        )

        text_box.config(
            state="disabled"
        )

        # Close button
        tk.Button(
            ai_window,
            text="Close",
            command=ai_window.destroy,
            font=("Arial", 10, "bold"),
            bg=BUTTON,
            fg=WHITE,
            activebackground=BUTTON_HOVER,
            activeforeground=WHITE,
            relief="flat",
            cursor="hand2",
            padx=25,
            pady=8
        ).pack(
            pady=(0, 18)
        )

    except mysql.connector.Error as error:

        messagebox.showerror(
            "Database Error",
            f"Could not read distribution data.\n\n{error}"
        )

    except Exception as error:

        messagebox.showerror(
            "Gemini Error",
            f"Could not generate AI insights.\n\n{error}"
        )


# ============================================================
# REPORTS AND CHARTS
# ============================================================

def open_reports():

    window = tk.Toplevel()
    window.title("Reports and Charts")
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

    header.pack(
        fill="x"
    )

    tk.Label(
        header,
        text="Reports and Charts",
        font=("Arial", 22, "bold"),
        bg=HEADER,
        fg=WHITE
    ).pack(
        pady=(17, 2)
    )

    tk.Label(
        header,
        text="Statistical summary and visual analysis of book distribution",
        font=("Arial", 10),
        bg=HEADER,
        fg=WHITE
    ).pack()


    # -----------------------------
    # Summary Frame
    # -----------------------------

    summary_frame = tk.Frame(
        window,
        bg=BG
    )

    summary_frame.pack(
        fill="x",
        padx=25,
        pady=20
    )


    total_students_var = tk.StringVar(
        value="0"
    )

    total_items_var = tk.StringVar(
        value="0"
    )

    collected_var = tk.StringVar(
        value="0"
    )

    pending_var = tk.StringVar(
        value="0"
    )

    percentage_var = tk.StringVar(
        value="0%"
    )


    # -----------------------------
    # Summary Cards
    # -----------------------------

    cards = [
        ("Total Students", total_students_var),
        ("Total Distribution Records", total_items_var),
        ("Collected", collected_var),
        ("Pending", pending_var),
        ("Collection Rate", percentage_var)
    ]


    for i, (title, variable) in enumerate(cards):

        card = tk.Frame(
            summary_frame,
            bg=WHITE,
            relief="solid",
            borderwidth=1
        )

        card.grid(
            row=0,
            column=i,
            padx=6,
            sticky="nsew"
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 9, "bold"),
            bg=WHITE,
            fg=TEXT
        ).pack(
            padx=18,
            pady=(12, 4)
        )

        tk.Label(
            card,
            textvariable=variable,
            font=("Arial", 20, "bold"),
            bg=WHITE,
            fg=HEADER
        ).pack(
            padx=18,
            pady=(0, 12)
        )

        summary_frame.columnconfigure(
            i,
            weight=1
        )


    # -----------------------------
    # Chart Frame
    # -----------------------------

    chart_frame = tk.LabelFrame(
        window,
        text="Charts",
        font=("Arial", 11, "bold"),
        bg=BG,
        fg=HEADER,
        padx=15,
        pady=15
    )

    chart_frame.pack(
        fill="x",
        padx=25,
        pady=(0, 15)
    )


    # -----------------------------
    # Database Statistics
    # -----------------------------

    def load_statistics():

        try:

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(
                "SELECT COUNT(*) FROM Students"
            )

            total_students = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM Distribution"
            )

            total_records = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM Distribution
                WHERE Status = 'Collected'
            """)

            collected = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM Distribution
                WHERE Status = 'Pending'
            """)

            pending = cursor.fetchone()[0]

            total_status_records = np.array(
                [collected, pending]
            )

            total_status = np.sum(
                total_status_records
            )

            if total_status > 0:

                collection_rate = (
                    collected / total_status
                ) * 100

            else:

                collection_rate = 0

            total_students_var.set(
                str(total_students)
            )

            total_items_var.set(
                str(total_records)
            )

            collected_var.set(
                str(collected)
            )

            pending_var.set(
                str(pending)
            )

            percentage_var.set(
                f"{collection_rate:.1f}%"
            )

            cursor.close()
            connection.close()

        except mysql.connector.Error as error:

            messagebox.showerror(
                "Database Error",
                f"Could not load statistics.\n\n{error}"
            )


    # -----------------------------
    # Grade-wise Chart
    # -----------------------------

    def grade_chart():

        try:

            connection = get_connection()
            cursor = connection.cursor()

            query = """
                SELECT
                    s.Grade,
                    SUM(
                        CASE
                            WHEN d.Status = 'Collected'
                            THEN 1
                            ELSE 0
                        END
                    ),
                    SUM(
                        CASE
                            WHEN d.Status = 'Pending'
                            THEN 1
                            ELSE 0
                        END
                    )
                FROM Distribution d
                INNER JOIN Students s
                    ON d.StudentID = s.StudentID
                GROUP BY s.Grade
                ORDER BY s.Grade
            """

            cursor.execute(query)

            rows = cursor.fetchall()

            cursor.close()
            connection.close()

            if not rows:

                messagebox.showinfo(
                    "Grade-wise Chart",
                    "There is no distribution data available."
                )

                return

            grades = [
                str(row[0])
                for row in rows
            ]

            collected = np.array(
                [row[1] for row in rows]
            )

            pending = np.array(
                [row[2] for row in rows]
            )

            x = np.arange(
                len(grades)
            )

            width = 0.35

            plt.figure(
                figsize=(8, 5)
            )

            plt.bar(
                x - width / 2,
                collected,
                width,
                label="Collected"
            )

            plt.bar(
                x + width / 2,
                pending,
                width,
                label="Pending"
            )

            plt.xlabel(
                "Grade"
            )

            plt.ylabel(
                "Number of Books"
            )

            plt.title(
                "Book Distribution by Grade"
            )

            plt.xticks(
                x,
                grades
            )

            plt.legend()

            plt.tight_layout()

            plt.show()

        except mysql.connector.Error as error:

            messagebox.showerror(
                "Database Error",
                f"Could not generate the chart.\n\n{error}"
            )


    # -----------------------------
    # Collected vs Pending Chart
    # -----------------------------

    def status_chart():

        try:

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    Status,
                    COUNT(*)
                FROM Distribution
                GROUP BY Status
            """)

            rows = cursor.fetchall()

            cursor.close()
            connection.close()

            if not rows:

                messagebox.showinfo(
                    "Status Chart",
                    "There is no distribution data available."
                )

                return

            labels = [
                row[0]
                for row in rows
            ]

            values = np.array(
                [row[1] for row in rows]
            )

            plt.figure(
                figsize=(7, 5)
            )

            plt.pie(
                values,
                labels=labels,
                autopct="%1.1f%%",
                startangle=90
            )

            plt.title(
                "Collected vs Pending Books"
            )

            plt.tight_layout()

            plt.show()

        except mysql.connector.Error as error:

            messagebox.showerror(
                "Database Error",
                f"Could not generate the chart.\n\n{error}"
            )


    # -----------------------------
    # Category-wise Chart
    # -----------------------------

    def category_chart():

        try:

            connection = get_connection()
            cursor = connection.cursor()

            query = """
                SELECT
                    i.Category,
                    COUNT(*)
                FROM Distribution d
                INNER JOIN Items i
                    ON d.ItemID = i.ItemID
                GROUP BY i.Category
                ORDER BY COUNT(*) DESC
            """

            cursor.execute(query)

            rows = cursor.fetchall()

            cursor.close()
            connection.close()

            if not rows:

                messagebox.showinfo(
                    "Category-wise Chart",
                    "There is no distribution data available."
                )

                return

            categories = [
                str(row[0])
                for row in rows
            ]

            values = np.array(
                [row[1] for row in rows]
            )

            plt.figure(
                figsize=(8, 5)
            )

            plt.bar(
                categories,
                values
            )

            plt.xlabel(
                "Category"
            )

            plt.ylabel(
                "Number of Distribution Records"
            )

            plt.title(
                "Distribution by Item Category"
            )

            plt.xticks(
                rotation=30,
                ha="right"
            )

            plt.tight_layout()

            plt.show()

        except mysql.connector.Error as error:

            messagebox.showerror(
                "Database Error",
                f"Could not generate the chart.\n\n{error}"
            )


    # -----------------------------
    # Chart Buttons
    # -----------------------------

    tk.Button(
        chart_frame,
        text="Grade-wise Distribution",
        command=grade_chart,
        font=("Arial", 10, "bold"),
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=15,
        pady=8
    ).pack(
        side="left",
        padx=8
    )


    tk.Button(
        chart_frame,
        text="Collected vs Pending",
        command=status_chart,
        font=("Arial", 10, "bold"),
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=15,
        pady=8
    ).pack(
        side="left",
        padx=8
    )


    tk.Button(
        chart_frame,
        text="Category-wise Distribution",
        command=category_chart,
        font=("Arial", 10, "bold"),
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=15,
        pady=8
    ).pack(
        side="left",
        padx=8
    )


    # -----------------------------
    # Report Table
    # -----------------------------

    table_frame = tk.LabelFrame(
        window,
        text="Grade-wise Summary",
        font=("Arial", 11, "bold"),
        bg=BG,
        fg=HEADER,
        padx=10,
        pady=10
    )

    table_frame.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=(0, 15)
    )


    columns = (
        "Grade",
        "Total",
        "Collected",
        "Pending",
        "CollectionRate"
    )


    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )


    tree.heading(
        "Grade",
        text="Grade"
    )

    tree.heading(
        "Total",
        text="Total Records"
    )

    tree.heading(
        "Collected",
        text="Collected"
    )

    tree.heading(
        "Pending",
        text="Pending"
    )

    tree.heading(
        "CollectionRate",
        text="Collection Rate"
    )


    tree.column(
        "Grade",
        width=100,
        anchor="center"
    )

    tree.column(
        "Total",
        width=150,
        anchor="center"
    )

    tree.column(
        "Collected",
        width=150,
        anchor="center"
    )

    tree.column(
        "Pending",
        width=150,
        anchor="center"
    )

    tree.column(
        "CollectionRate",
        width=180,
        anchor="center"
    )


    tree.pack(
        fill="both",
        expand=True
    )


    # -----------------------------
    # Grade Summary
    # -----------------------------

    def load_grade_summary():

        try:

            connection = get_connection()
            cursor = connection.cursor()

            query = """
                SELECT
                    s.Grade,
                    COUNT(*),
                    SUM(
                        CASE
                            WHEN d.Status = 'Collected'
                            THEN 1
                            ELSE 0
                        END
                    ),
                    SUM(
                        CASE
                            WHEN d.Status = 'Pending'
                            THEN 1
                            ELSE 0
                        END
                    )
                FROM Distribution d
                INNER JOIN Students s
                    ON d.StudentID = s.StudentID
                GROUP BY s.Grade
                ORDER BY s.Grade
            """

            cursor.execute(query)

            rows = cursor.fetchall()

            cursor.close()
            connection.close()

            for row in tree.get_children():

                tree.delete(row)


            for row in rows:

                grade = row[0]
                total = row[1]
                collected = row[2] or 0
                pending = row[3] or 0

                if total > 0:

                    rate = (
                        collected /
                        total
                    ) * 100

                else:

                    rate = 0


                tree.insert(
                    "",
                    "end",
                    values=(
                        grade,
                        total,
                        collected,
                        pending,
                        f"{rate:.1f}%"
                    )
                )


        except mysql.connector.Error as error:

            messagebox.showerror(
                "Database Error",
                f"Could not load the grade summary.\n\n{error}"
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
        pady=10
    )


    tk.Button(
        bottom_frame,
        text="Refresh Report",
        command=lambda: (
            load_statistics(),
            load_grade_summary()
        ),
        font=("Arial", 10, "bold"),
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=20,
        pady=7
    ).pack(
        side="left"
    )


    tk.Button(
        bottom_frame,
        text="Close",
        command=window.destroy,
        font=("Arial", 10, "bold"),
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=20,
        pady=7
    ).pack(
        side="right"
    )


    # -----------------------------
    # Initial Load
    # -----------------------------

    load_statistics()
    load_grade_summary()


# -----------------------------
# Direct Testing
# -----------------------------

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    open_reports()

    root.mainloop()