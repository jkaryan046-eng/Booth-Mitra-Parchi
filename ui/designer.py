import os
import sys
import tkinter as tk
import webbrowser
from dataclasses import asdict
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from engine.pdf_preview import export_sample_pdf
from engine.print_layout import MAX_SAMPLE_SLIPS, PAPER_SIZES_MM, THERMAL_PAPERS, PrintLayout
from engine.slip_settings import SlipSettings
from ui.page_preview import open_page_preview
from ui.preview import open_preview


def open_designer(parent):
    win = tk.Toplevel(parent)
    win.title("Parchi & Banner Designer")
    win.geometry("760x620")
    win.minsize(650, 580)
    defaults = asdict(SlipSettings())
    fields = {
        key: tk.BooleanVar(win, value=value) if isinstance(value, bool)
        else tk.StringVar(win, value=str(value))
        for key, value in defaults.items()
    }
    count = tk.StringVar(win, value="18")
    summary = tk.StringVar(win)

    panel = ttk.Frame(win, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="Parchi & Banner Designer", font=("Segoe UI", 18, "bold")).pack(anchor="w")

    def group(title):
        frame = ttk.LabelFrame(panel, text=title, padding=8)
        frame.pack(fill="x", pady=(8, 0))
        frame.columnconfigure(1, weight=1)
        return frame

    def field(frame, row, key, label, *, values=None, readonly=False):
        ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=2)
        options = {"textvariable": fields[key]}
        if values:
            widget = ttk.Combobox(frame, **options, values=values, state="readonly" if readonly else "normal")
        else:
            widget = ttk.Entry(frame, **options)
        widget.grid(row=row, column=1, sticky="ew", padx=8, pady=2)
        return widget

    details = group("Slip details")
    for row, (key, label) in enumerate((
        ("election_name", "चुनाव का नाम · Election"), ("election_date", "मतदान तारीख · Date"),
        ("election_time", "मतदान समय · Time"), ("polling_station", "मतदान केंद्र · Polling station"),
    )):
        field(details, row, key, label)

    artwork = group("Banner and logo")
    for row, (kind, label) in enumerate((("banner", "Banner image"), ("logo", "Logo image"))):
        path_key = f"{kind}_path"
        field(artwork, row, path_key, label)
        ttk.Button(artwork, text="Browse…", command=lambda key=path_key: browse(key)).grid(row=row, column=2)
        ttk.Spinbox(artwork, textvariable=fields[f"{kind}_size_pct"], from_=0, to=100, width=5).grid(row=row, column=3, padx=(8, 2))
        ttk.Label(artwork, text="%").grid(row=row, column=4)

    def browse(key):
        path = filedialog.askopenfilename(parent=win, filetypes=[("PNG or JPEG images", "*.png *.jpg *.jpeg")])
        if path:
            fields[key].set(path)

    paper = group("Print layout")
    field(paper, 0, "page_type", "Paper", values=tuple(PAPER_SIZES_MM), readonly=True)
    capacity = field(paper, 1, "slips_per_page", "Slips per sheet", values=(1, 4, 6, 8, 10, 12, 16, 20, 24))
    color = field(paper, 2, "box_color_hex", "Border color")
    flags = ttk.Frame(paper)
    flags.grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 0))
    cut_marks = ttk.Checkbutton(flags, text="Cut marks", variable=fields["crop_marks"])
    cut_marks.pack(side="left", padx=(0, 10))
    ttk.Checkbutton(flags, text="Page numbers", variable=fields["page_numbers"]).pack(side="left", padx=(0, 10))
    ttk.Checkbutton(flags, text="Plain slip", variable=fields["plain_slip"]).pack(side="left")

    samples = group("Synthetic printing")
    ttk.Label(samples, text="Sample slips").grid(row=0, column=0, sticky="w")
    ttk.Spinbox(samples, textvariable=count, from_=1, to=MAX_SAMPLE_SLIPS, width=7).grid(row=0, column=1, sticky="w", padx=8)
    ttk.Label(samples, textvariable=summary).grid(row=0, column=2, sticky="e")
    actions = ttk.Frame(samples)
    actions.grid(row=1, column=0, columnspan=3, sticky="w", pady=(8, 0))
    design = ttk.Frame(panel)
    design.pack(fill="x", pady=(8, 0))

    def update_summary(*args):
        selected = fields["page_type"].get()
        thermal = selected in THERMAL_PAPERS
        for widget in (capacity, color, cut_marks):
            widget.state(["disabled"] if thermal else ["!disabled"])
        try:
            per_sheet = 1 if thermal else int(fields["slips_per_page"].get())
            if not 1 <= per_sheet <= 24:
                raise ValueError()
            layout = PrintLayout.for_paper(selected, per_sheet)
            pages = layout.page_count(int(count.get()))
        except ValueError:
            summary.set(f"Use 1–{MAX_SAMPLE_SLIPS} samples and 1–24 slips per sheet")
        else:
            summary.set(f"{pages} {'page' if pages == 1 else 'pages'} · {layout.width:g} × {layout.height:g} mm")

    for var in (fields["page_type"], fields["slips_per_page"], count):
        var.trace_add("write", update_summary)
    update_summary()

    def collect():
        data = {}
        for key, variable in fields.items():
            value = variable.get()
            if type(defaults[key]) is int:
                if key == "slips_per_page" and fields["page_type"].get() in THERMAL_PAPERS:
                    try:
                        value = int(value)
                    except ValueError:
                        value = 1
                    data[key] = value if 1 <= value <= 24 else 1
                    continue
                try:
                    value = int(value)
                except ValueError:
                    raise ValueError(f"Enter a whole number for {key.replace('_', ' ')}.") from None
            data[key] = value
        settings = SlipSettings(**data)
        settings.validate()
        return settings

    def sample_count():
        try:
            return int(count.get())
        except ValueError:
            raise ValueError("Enter a whole number for sample slips.") from None

    def choose_pdf(open_after=False):
        settings = collect()
        total = sample_count()
        layout = PrintLayout.for_paper(settings.page_type, settings.slips_per_page)
        layout.page_count(total)
        path = filedialog.asksaveasfilename(parent=win, defaultextension=".pdf",
                                            initialfile="booth-mitra-sample.pdf", filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        export_sample_pdf(settings, path, count=total, overwrite=True)
        if open_after:
            if sys.platform == "win32":
                os.startfile(path)
            elif not webbrowser.open(Path(path).resolve().as_uri()):
                raise RuntimeError(f"PDF saved to {path}. Open it in a PDF viewer to print.")
        else:
            messagebox.showinfo("Sample PDF", f"Saved {total} synthetic slips.\n{path}", parent=win)

    def save():
        settings = collect()
        path = filedialog.asksaveasfilename(parent=win, defaultextension=".json", filetypes=[("Design", "*.json")])
        if path:
            settings.save(path)
            messagebox.showinfo("Designer", "Design saved", parent=win)

    def load():
        path = filedialog.askopenfilename(parent=win, filetypes=[("Design", "*.json")])
        if path:
            for key, value in asdict(SlipSettings.load(path)).items():
                fields[key].set(value)

    def button(container, label, action):
        def run():
            try:
                action()
            except Exception as exc:
                messagebox.showerror(label, str(exc), parent=win)
        ttk.Button(container, text=label, command=run).pack(side="left", padx=(0, 5))

    button(actions, "Slip Preview", lambda: open_preview(win, collect()))
    button(actions, "Print Preview", lambda: open_page_preview(win, collect(), sample_count()))
    button(actions, "Save Sample PDF", choose_pdf)
    button(actions, "Open PDF to Print", lambda: choose_pdf(open_after=True))
    button(design, "Load Design…", load)
    button(design, "Save Design…", save)
    return win
