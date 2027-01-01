import tkinter as tk
from tkinter import ttk
from pathlib import Path

def open_preview(parent, settings):
    settings.validate()
    win = tk.Toplevel(parent)
    win.title("Sample Parchi Preview")
    win.geometry("650x650")
    card = tk.Frame(win, bg="white", highlightbackground=settings.box_color_hex, highlightthickness=2)
    card.pack(fill="both", expand=True, padx=20, pady=20)
    images = []
    def image(path, percent, width):
        if not path or not percent:
            return
        try:
            from PIL import Image, ImageTk
            with Image.open(path) as source:
                source.thumbnail((max(1, int(width*percent/100)), 140))
                photo = ImageTk.PhotoImage(source.copy(), master=win)
            images.append(photo)
            tk.Label(card, image=photo, bg="white").pack()
        except Exception as exc:
            tk.Label(card, text="Image preview unavailable: "+str(exc), bg="white", wraplength=500).pack()
    def label(value, size=12):
        tk.Label(card, text=value, font=("Nirmala UI",size), bg="white", fg="black", wraplength=550).pack(pady=3)
    if not settings.plain_slip:
        image(settings.banner_path, settings.banner_size_pct, 550)
        image(settings.logo_path, settings.logo_size_pct, 550)
    label(settings.election_name or "चुनाव का नाम", 16)
    label(settings.election_date + "   " + settings.election_time)
    label("मतदाता सूचना पर्ची", 16)
    for line in ("नाम: नमूना मतदाता", "पिता / पति: नमूना नाम", "वार्ड: 01   भाग: 01", "सरल क्रमांक: 001", "EPIC: SAMPLE0000"):
        label(line)
    label(settings.polling_station or "मतदान केंद्र का पता")
    label(settings.company_name)
    label(settings.company_address)
    label(f"{settings.company_email} | {settings.company_contacts}", 10)
    ttk.Label(win, text=f"Sample only | {settings.page_type} | {settings.slips_per_page} slips/page").pack(pady=5)
    win.preview_images = images
    return win
