
import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
import json
import os
import shutil

BG = "#0b100d"
PANEL = "#151e17"
GREEN = "#a3e635"
TEXT = "#e5e7eb"

DB_FILE = "backrooms_database.json"
IMAGE_DIR = "images"

os.makedirs(IMAGE_DIR, exist_ok=True)

DEFAULT_DATA = [
    {
        "id": "L-000",
        "name": "Level 0",
        "type": "LEVEL",
        "danger": "Class 1",
        "description": "The Lobby. Endless yellow rooms.",
        "image": ""
    },
    {
        "id": "L-001",
        "name": "Level 1",
        "type": "LEVEL",
        "danger": "Class 1",
        "description": "Concrete rooms and industrial spaces.",
        "image": ""
    },
    {
        "id": "L-002",
        "name": "Level 2",
        "type": "LEVEL",
        "danger": "Class 3",
        "description": "Pipe Dreams. Long industrial corridors.",
        "image": ""
    },
    {
        "id": "E-001",
        "name": "Smiler",
        "type": "ENTITY",
        "danger": "High",
        "description": "A mysterious entity with a glowing smile.",
        "image": ""
    },
    {
        "id": "E-002",
        "name": "Hound",
        "type": "ENTITY",
        "danger": "High",
        "description": "A hostile dog-like humanoid entity.",
        "image": ""
    }
]


def save_database():
    temp = DB_FILE + ".tmp"
    with open(temp, "w", encoding="utf-8") as file:
        json.dump(database, file, indent=4, ensure_ascii=False)
    os.replace(temp, DB_FILE)


def load_database():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w", encoding="utf-8") as file:
            json.dump(DEFAULT_DATA, file, indent=4, ensure_ascii=False)
        return [item.copy() for item in DEFAULT_DATA]

    try:
        with open(DB_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("Invalid database format")

        for item in data:
            item.setdefault("image", "")

        return data

    except (OSError, ValueError, json.JSONDecodeError):
        messagebox.showwarning(
            "Database warning",
            "Database could not be loaded. Defaults restored."
        )
        return [item.copy() for item in DEFAULT_DATA]


database = load_database()

root = tk.Tk()
root.title("BACKROOMSSEARCH V2.3")
root.geometry("950x700")
root.minsize(600, 450)
root.configure(bg=BG)

photo_references = []


def show_record(item):
    window = tk.Toplevel(root)
    window.title(item["name"])
    window.geometry("500x570")
    window.configure(bg=PANEL)

    tk.Label(
        window,
        text=item["name"],
        bg=PANEL,
        fg=GREEN,
        font=("Arial", 22, "bold")
    ).pack(pady=15)

    image_path = item.get("image", "")

    if image_path and os.path.isfile(image_path):
        try:
            img = Image.open(image_path)
            img.thumbnail((350, 250))
            photo = ImageTk.PhotoImage(img)
            photo_references.append(photo)

            image_label = tk.Label(
                window,
                image=photo,
                bg=PANEL
            )
            image_label.pack(pady=10)

            window.protocol(
                "WM_DELETE_WINDOW",
                lambda: close_record(window, photo)
            )

        except Exception:
            tk.Label(
                window,
                text="IMAGE COULD NOT BE LOADED",
                bg=PANEL,
                fg="#ff7777"
            ).pack(pady=10)

    else:
        tk.Label(
            window,
            text="[ NO IMAGE AVAILABLE ]",
            bg=PANEL,
            fg="#87958a"
        ).pack(pady=20)

    details = (
        f"ID: {item['id']}\n\n"
        f"TYPE: {item['type']}\n\n"
        f"DANGER: {item['danger']}\n\n"
        f"DESCRIPTION:\n{item['description']}"
    )

    tk.Label(
        window,
        text=details,
        bg=PANEL,
        fg=TEXT,
        font=("Arial", 11),
        justify="left",
        wraplength=440
    ).pack(padx=20, anchor="w", pady=10)


def close_record(window, photo):
    if photo in photo_references:
        photo_references.remove(photo)
    window.destroy()


def add_record():
    window = tk.Toplevel(root)
    window.title("ADD DATABASE RECORD")
    window.geometry("450x520")
    window.configure(bg=PANEL)

    fields = {}
    selected_image = tk.StringVar(value="")

    for label in ["ID", "NAME", "DANGER", "DESCRIPTION"]:
        tk.Label(
            window,
            text=label,
            bg=PANEL,
            fg=GREEN
        ).pack(anchor="w", padx=25, pady=(12, 2))

        entry = tk.Entry(
            window,
            bg=BG,
            fg=TEXT,
            insertbackground=GREEN,
            width=42
        )
        entry.pack(padx=25, ipady=5)
        fields[label] = entry

    tk.Label(
        window,
        text="TYPE",
        bg=PANEL,
        fg=GREEN
    ).pack(anchor="w", padx=25, pady=(12, 2))

    record_type = tk.StringVar(value="ENTITY")

    tk.OptionMenu(
        window,
        record_type,
        "LEVEL",
        "ENTITY"
    ).pack(anchor="w", padx=25)

    image_label = tk.Label(
        window,
        text="No image selected",
        bg=PANEL,
        fg="#87958a"
    )
    image_label.pack(pady=10)

    def choose_image():
        path = filedialog.askopenfilename(
            title="Select an image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("All files", "*.*")
            ]
        )

        if path:
            selected_image.set(path)
            image_label.config(
                text=os.path.basename(path),
                fg=GREEN
            )

    tk.Button(
        window,
        text="SELECT IMAGE",
        bg="#263b2b",
        fg=GREEN,
        command=choose_image
    ).pack()

    def save_record():
        item = {
            "id": fields["ID"].get().strip(),
            "name": fields["NAME"].get().strip(),
            "type": record_type.get(),
            "danger": fields["DANGER"].get().strip(),
            "description": fields["DESCRIPTION"].get().strip(),
            "image": ""
        }

        if not all(item[key] for key in [
            "id", "name", "danger", "description"
        ]):
            messagebox.showwarning(
                "Missing information",
                "Please fill in every field.",
                parent=window
            )
            return

        if any(
            x["id"].lower() == item["id"].lower()
            for x in database
        ):
            messagebox.showerror(
                "Duplicate ID",
                "This ID already exists.",
                parent=window
            )
            return

        source = selected_image.get()
        destination = ""

        if source:
            try:
                with Image.open(source) as img:
                    img.verify()

                extension = os.path.splitext(source)[1].lower()
                filename = item["id"].replace("/", "_").replace("\\", "_")
                destination = os.path.join(
                    IMAGE_DIR,
                    filename + extension
                )
                shutil.copy2(source, destination)

            except Exception as error:
                messagebox.showerror(
                    "Image error",
                    f"Could not use this image:\n{error}",
                    parent=window
                )
                return

        item["image"] = destination
        database.append(item)

        try:
            save_database()
        except OSError as error:
            database.pop()
            messagebox.showerror(
                "Save error",
                str(error),
                parent=window
            )
            return

        search_records()
        messagebox.showinfo(
            "Success",
            "Record saved successfully!",
            parent=window
        )
        window.destroy()


    tk.Button(
        window,
        text="SAVE RECORD",
        bg="#263b2b",
        fg=GREEN,
        command=save_record
    ).pack(pady=18)


def search_records():
    query = search_entry.get().lower().strip()

    for widget in result_frame.winfo_children():
        widget.destroy()

    matches = [
        item for item in database
        if query in item["name"].lower()
        or query in item["id"].lower()
        or query in item["type"].lower()
    ]

    if not matches:
        tk.Label(
            result_frame,
            text="NO RECORDS FOUND",
            bg=BG,
            fg="#ff7777"
        ).pack(pady=20)
        update_scroll()
        return

    for item in matches:
        card = tk.Frame(
            result_frame,
            bg=PANEL,
            padx=15,
            pady=12
        )
        card.pack(fill="x", padx=10, pady=6)

        tk.Label(
            card,
            text=f"{item['type']} | {item['id']}",
            bg=PANEL,
            fg=GREEN
        ).pack(anchor="w")

        tk.Label(
            card,
            text=item["name"],
            bg=PANEL,
            fg=TEXT,
            font=("Arial", 15, "bold")
        ).pack(anchor="w")

        tk.Button(
            card,
            text="OPEN RECORD",
            bg="#263b2b",
            fg=GREEN,
            command=lambda x=item: show_record(x)
        ).pack(anchor="e")

    update_scroll()


def update_scroll(event=None):
    canvas.configure(scrollregion=canvas.bbox("all"))


def resize_canvas(event):
    canvas.itemconfigure(canvas_window, width=event.width)


def mouse_scroll(event):
    if event.delta:
        canvas.yview_scroll(-int(event.delta / 120), "units")


def bind_scroll(widget):
    widget.bind("<MouseWheel>", mouse_scroll)
    for child in widget.winfo_children():
        bind_scroll(child)


# HEADER
header = tk.Frame(root, bg="#111a14", pady=20)
header.pack(fill="x")

tk.Label(
    header,
    text="◈ BACKROOMSSEARCH",
    bg="#111a14",
    fg=GREEN,
    font=("Arial", 22, "bold")
).pack(side="left", padx=25)

tk.Label(
    header,
    text="● DATABASE ONLINE",
    bg="#111a14",
    fg=GREEN
).pack(side="right", padx=25)

tk.Label(
    root,
    text="SEARCH THE UNKNOWN.",
    bg=BG,
    fg=TEXT,
    font=("Arial", 23, "bold")
).pack(pady=(25, 5))

tk.Label(
    root,
    text="BACKROOMS LEVEL & ENTITY DATABASE",
    bg=BG,
    fg="#87958a"
).pack()

search_entry = tk.Entry(
    root,
    bg=PANEL,
    fg=TEXT,
    insertbackground=GREEN,
    font=("Arial", 14),
    width=55
)
search_entry.pack(pady=15, ipady=9)
search_entry.bind("<KeyRelease>", lambda event: search_records())

tk.Button(
    root,
    text="+ ADD NEW RECORD",
    bg="#263b2b",
    fg=GREEN,
    command=add_record
).pack(pady=5)

# SCROLLABLE DATABASE
scroll_container = tk.Frame(root, bg=BG)
scroll_container.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=10
)

canvas = tk.Canvas(
    scroll_container,
    bg=BG,
    highlightthickness=0
)

scrollbar = tk.Scrollbar(
    scroll_container,
    orient="vertical",
    command=canvas.yview
)

canvas.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

result_frame = tk.Frame(canvas, bg=BG)

canvas_window = canvas.create_window(
    (0, 0),
    window=result_frame,
    anchor="nw"
)

result_frame.bind("<Configure>", update_scroll)
canvas.bind("<Configure>", resize_canvas)

def on_mouse_enter(event):
    canvas.bind_all("<MouseWheel>", mouse_scroll)

def on_mouse_leave(event):
    canvas.unbind_all("<MouseWheel>")

scroll_container.bind("<Enter>", on_mouse_enter)
scroll_container.bind("<Leave>", on_mouse_leave)

search_records()
root.mainloop()

