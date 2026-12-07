import tkinter as tk
from tkinter import ttk

from engine.pdf_preview import SampleDocument
from PIL import ImageTk


def open_page_preview(parent, settings, count=None, *, single=False):
    document = SampleDocument(settings, count)
    title = "Sample Slip Preview" if single else "Print Preview"
    dpi = 203 if document.layout.thermal else 300
    image = document.render_page(0, dpi=dpi, single=single)
    win = tk.Toplevel(parent)
    win.title(title)
    win.transient(parent)

    panel = ttk.Frame(win, padding=14)
    panel.pack(fill="both", expand=True)
    picture = ttk.Label(panel)
    picture.pack()
    controls = ttk.Frame(panel)
    controls.pack(fill="x", pady=(12, 0))
    status = ttk.Label(controls, anchor="center")
    status.pack(side="left", expand=True, fill="x")
    page = 0

    def show(rendered):
        rendered.thumbnail((min(560, win.winfo_screenwidth() - 80),
                            min(640, win.winfo_screenheight() - 190)))
        picture.image = ImageTk.PhotoImage(rendered, master=win)
        picture.configure(image=picture.image)
        if single:
            status.configure(text=f"{settings.page_type} · Synthetic slip")
        else:
            status.configure(text=f"{settings.page_type} · Page {page + 1} of {document.page_count}")
            back.state(["disabled"] if page == 0 else ["!disabled"])
            forward.state(["disabled"] if page == document.page_count - 1 else ["!disabled"])

    def move(delta):
        nonlocal page
        requested = page + delta
        if 0 <= requested < document.page_count:
            rendered = document.render_page(requested, dpi=dpi)
            page = requested
            show(rendered)

    if not single:
        back = ttk.Button(controls, text="Previous", command=lambda: move(-1))
        back.pack(side="left", before=status)
        forward = ttk.Button(controls, text="Next", command=lambda: move(1))
        forward.pack(side="right")
        win.bind("<Left>", lambda event: move(-1))
        win.bind("<Right>", lambda event: move(1))
    show(image)
    return win
