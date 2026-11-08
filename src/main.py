import tkinter as tk

from student_management import open_student_management
from item_management import open_item_management
from student_distribution import open_student_distribution
from item_distribution import open_item_distribution
from pending_collections import open_pending_collections
from search_student import open_search_student
from reports import open_reports, open_ai_insights


BG = "#F7F3FC"
HEADER = "#4A2C6F"
BUTTON = "#7B4BB7"
BUTTON_HOVER = "#623A94"
TEXT = "#3B2F4A"
WHITE = "#FFFFFF"


def exit_app():
    root.destroy()


root = tk.Tk()
root.title("Digital Book Distribution Tracker")
root.geometry("850x650")
root.configure(bg=BG)
root.minsize(750, 600)


header = tk.Frame(root, bg=HEADER, height=120)
header.pack(fill="x")

tk.Label(
    header,
    text="Digital Book Distribution Tracker",
    font=("Arial", 24, "bold"),
    bg=HEADER,
    fg=WHITE
).pack(pady=(25, 5))

tk.Label(
    header,
    text="Grades 9–12  |  School Book Distribution Management",
    font=("Arial", 11),
    bg=HEADER,
    fg=WHITE
).pack()


tk.Label(
    root,
    text="Main Dashboard",
    font=("Arial", 18, "bold"),
    bg=BG,
    fg=TEXT
).pack(pady=(25, 5))

tk.Label(
    root,
    text="Select a module to continue",
    font=("Arial", 10),
    bg=BG,
    fg=TEXT
).pack(pady=(0, 15))


button_frame = tk.Frame(root, bg=BG)
button_frame.pack(
    padx=40,
    pady=10,
    fill="both",
    expand=True
)


buttons = [
    ("Student Management", open_student_management),
    ("Item Management", open_item_management),
    ("Student Distribution", open_student_distribution),
    ("Bulk Distribution", open_item_distribution),
    ("Pending Collections", open_pending_collections),
    ("Search Student and Collection History", open_search_student),
    ("AI Distribution Insights", open_ai_insights),
    ("Reports and Charts", open_reports)
]


for i, (text, command) in enumerate(buttons):

    row = i // 2
    column = i % 2

    button = tk.Button(
        button_frame,
        text=text,
        command=command,
        font=("Arial", 11, "bold"),
        bg=BUTTON,
        fg=WHITE,
        activebackground=BUTTON_HOVER,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        width=32,
        height=2
    )

    button.grid(
        row=row,
        column=column,
        padx=15,
        pady=10,
        sticky="nsew"
    )


button_frame.columnconfigure(0, weight=1)
button_frame.columnconfigure(1, weight=1)


exit_button = tk.Button(
    root,
    text="Exit",
    command=exit_app,
    font=("Arial", 10, "bold"),
    bg=BUTTON,
    fg=WHITE,
    activebackground=BUTTON_HOVER,
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    padx=25,
    pady=7
)

exit_button.pack(pady=(5, 20))


root.mainloop()
