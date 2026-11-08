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
# AI Query Assistant
# -----------------------------

def open_ai_assistant():

    window = tk.Toplevel()
    window.title("AI Query Assistant")
    window.geometry("900x650")
    window.configure(bg=BG)
    window.minsize(750, 550)

    # -----------------------------
    # Header
    # -----------------------------

    header = tk.Frame(
        window,
        bg=HEADER,
        height=90
    )
    header.pack(fill="x")

    tk.Label(
        header,
        text="AI Query Assistant",
        font=("Arial", 22, "bold"),
        bg=HEADER,
        fg=WHITE
    ).pack(pady=(18, 2))

    tk.Label(
        header,
        text="Ask questions about students and book distribution",
        font=("Arial", 10),
        bg=HEADER,
        fg=WHITE
    ).pack()


    # -----------------------------
    # Information
    # -----------------------------

    info_frame = tk.Frame(
        window,
        bg=BG
    )
    info_frame.pack(
        fill="x",
        padx=25,
        pady=(20, 5)
    )

    tk.Label(
        info_frame,
        text="Example queries:",
        font=("Arial", 10, "bold"),
        bg=BG,
        fg=TEXT
    ).pack(anchor="w")

    tk.Label(
        info_frame,
        text=(
            "• How many books are pending?\n"
            "• How many books are collected?\n"
            "• How many students are there?\n"
            "• Show pending books for Grade 10\n"
            "• How many books has [student name] collected?"
        ),
        font=("Arial", 9),
        bg=BG,
        fg=TEXT,
        justify="left"
    ).pack(anchor="w", pady=(5, 0))


    # -----------------------------
    # Query Frame
    # -----------------------------

    query_frame = tk.Frame(
        window,
        bg=BG
    )
    query_frame.pack(
        fill="x",
        padx=25,
        pady=20
    )

    tk.Label(
        query_frame,
        text="Your Question:",
        font=("Arial", 11, "bold"),
        bg=BG,
        fg=TEXT
    ).pack(
        side="left",
        padx=(0, 10)
    )

    query_var = tk.StringVar()

    query_entry = tk.Entry(
        query_frame,
        textvariable=query_var,
        font=("Arial", 11),
        width=55
    )

    query_entry.pack(
        side="left",
        ipady=6,
        padx=(0, 10)
    )


    # -----------------------------
    # Result Area
    # -----------------------------

    result_frame = tk.LabelFrame(
        window,
        text="Assistant Response",
        font=("Arial", 11, "bold"),
        bg=BG,
        fg=HEADER,
        padx=15,
        pady=15
    )

    result_frame.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=5
    )


    result_text = tk.Text(
        result_frame,
        font=("Arial", 11),
        bg=WHITE,
        fg=TEXT,
        wrap="word",
        relief="solid",
        borderwidth=1,
        padx=12,
        pady=12
    )

    result_text.pack(
        fill="both",
        expand=True
    )

    result_text.config(
        state="disabled"
    )


    # -----------------------------
    # Display Result
    # -----------------------------

    def display_result(text):

        result_text.config(
            state="normal"
        )

        result_text.delete(
            "1.0",
            tk.END
        )

        result_text.insert(
            tk.END,
            text
        )

        result_text.config(
            state="disabled"
        )


    # -----------------------------
    # Execute Query
    # -----------------------------

    def process_query():

        question = query_var.get().strip()

        if not question:

            messagebox.showwarning(
                "AI Query Assistant",
                "Please enter a question."
            )

            return


        question_lower = question.lower()


        try:

            connection = get_connection()
            cursor = connection.cursor()


            # --------------------------------
            # Total students
            # --------------------------------

            if (
                "how many students" in question_lower
                or "number of students" in question_lower
                or "total students" in question_lower
            ):

                cursor.execute(
                    "SELECT COUNT(*) FROM Students"
                )

                count = cursor.fetchone()[0]

                display_result(
                    f"There are currently {count} students "
                    f"in the database."
                )


            # --------------------------------
            # Pending books
            # --------------------------------

            elif (
                "pending" in question_lower
                and "book" in question_lower
                and "grade" not in question_lower
            ):

                cursor.execute(
                    """
                    SELECT COUNT(*)
                    FROM Distribution
                    WHERE Status = 'Pending'
                    """
                )

                count = cursor.fetchone()[0]

                display_result(
                    f"There are {count} pending book "
                    f"collections."
                )


            # --------------------------------
            # Collected books
            # --------------------------------

            elif (
                "collected" in question_lower
                and "book" in question_lower
                and "student" not in question_lower
            ):

                cursor.execute(
                    """
                    SELECT COUNT(*)
                    FROM Distribution
                    WHERE Status = 'Collected'
                    """
                )

                count = cursor.fetchone()[0]

                display_result(
                    f"{count} books have been marked "
                    f"as collected."
                )


            # --------------------------------
            # Grade-specific pending books
            # --------------------------------

            elif (
                "pending" in question_lower
                and "grade" in question_lower
            ):

                grade = None

                for possible_grade in ["9", "10", "11", "12"]:

                    if (
                        f"grade {possible_grade}"
                        in question_lower
                    ):
                        grade = possible_grade
                        break


                if grade is None:

                    display_result(
                        "Please specify a grade from 9 to 12."
                    )

                else:

                    query = """
                        SELECT COUNT(*)
                        FROM Distribution d
                        INNER JOIN Students s
                            ON d.StudentID = s.StudentID
                        WHERE
                            d.Status = 'Pending'
                            AND s.Grade = %s
                    """

                    cursor.execute(
                        query,
                        (grade,)
                    )

                    count = cursor.fetchone()[0]

                    display_result(
                        f"There are {count} pending "
                        f"book collections for Grade {grade}."
                    )


            # --------------------------------
            # Student-specific collected books
            # --------------------------------

            elif (
                "collected" in question_lower
                and (
                    "student" in question_lower
                    or "has" in question_lower
                )
            ):

                words = question.split()

                possible_name = []

                collecting_name = False

                for word in words:

                    clean_word = word.strip(
                        "?,."
                    )

                    if clean_word.lower() in [
                        "has",
                        "student",
                        "student's"
                    ]:
                        collecting_name = True
                        continue

                    if collecting_name:

                        if clean_word.lower() in [
                            "collected",
                            "collect",
                            "received",
                            "receive",
                            "got",
                            "gotten",
                            "books",
                            "book"
                        ]:
                            break

                        possible_name.append(
                            clean_word
                        )


                student_name = " ".join(
                    possible_name
                ).strip()


                if not student_name:

                    display_result(
                        "Please include the student's "
                        "name in the question."
                    )

                else:

                    query = """
                        SELECT
                            s.StudentName,
                            COUNT(d.DistributionID)
                        FROM Students s
                        INNER JOIN Distribution d
                            ON s.StudentID = d.StudentID
                        WHERE
                            LOWER(s.StudentName)
                            LIKE %s
                            AND d.Status = 'Collected'
                        GROUP BY
                            s.StudentID,
                            s.StudentName
                        LIMIT 1
                    """

                    cursor.execute(
                        query,
                        (
                            "%" +
                            student_name.lower() +
                            "%"
                        ,)
                    )

                    result = cursor.fetchone()


                    if result:

                        display_result(
                            f"{result[0]} has collected "
                            f"{result[1]} book(s)."
                        )

                    else:

                        display_result(
                            f"No collected books were found "
                            f"for a student matching "
                            f"'{student_name}'."
                        )


            # --------------------------------
            # Books pending today / collection
            # --------------------------------

            elif (
                "today" in question_lower
                and "collected" in question_lower
            ):

                cursor.execute(
                    """
                    SELECT COUNT(*)
                    FROM Distribution
                    WHERE
                        Status = 'Collected'
                        AND DateCollected = CURDATE()
                    """
                )

                count = cursor.fetchone()[0]

                display_result(
                    f"{count} book(s) were marked as "
                    f"collected today."
                )


            # --------------------------------
            # Total distribution records
            # --------------------------------

            elif (
                "total" in question_lower
                and (
                    "distribution" in question_lower
                    or "records" in question_lower
                )
            ):

                cursor.execute(
                    """
                    SELECT COUNT(*)
                    FROM Distribution
                    """
                )

                count = cursor.fetchone()[0]

                display_result(
                    f"There are {count} distribution "
                    f"records in the database."
                )


            # --------------------------------
            # Unknown question
            # --------------------------------

            else:

                display_result(
                    "I could not understand that question.\n\n"
                    "Try one of these examples:\n\n"
                    "• How many books are pending?\n"
                    "• How many books are collected?\n"
                    "• How many students are there?\n"
                    "• Show pending books for Grade 10\n"
                    "• How many books has Akshara collected?\n"
                    "• How many books were collected today?"
                )


            cursor.close()
            connection.close()


        except mysql.connector.Error as error:

            messagebox.showerror(
                "Database Error",
                f"Could not process the question.\n\n{error}"
            )


    # -----------------------------
    # Ask Button
    # -----------------------------

    ask_button = tk.Button(
        query_frame,
        text="Ask",
        command=process_query,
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

    ask_button.pack(
        side="left"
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
        command=lambda: (
            query_var.set(""),
            display_result("")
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
    )

    clear_button.pack(
        side="left"
    )


    close_button = tk.Button(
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
    )

    close_button.pack(
        side="right"
    )


    # -----------------------------
    # Enter Key
    # -----------------------------

    query_entry.bind(
        "<Return>",
        lambda event: process_query()
    )

    query_entry.focus()


# -----------------------------
# Test the Module Directly
# -----------------------------

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    open_ai_assistant()

    root.mainloop()
