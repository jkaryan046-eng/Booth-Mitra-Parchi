import tkinter as tk
from tkinter import ttk, messagebox
from engine.database import search

def open_search(parent, db_path, initial_ward=""):
    win = tk.Toplevel(parent)
    win.title("मतदाता खोज")
    win.geometry("850x500")
    ward = tk.StringVar(value=initial_ward)
    query = tk.StringVar()
    bar = ttk.Frame(win, padding=12)
    bar.pack(fill="x")
    for label, var in [("वार्ड", ward), ("नाम / EPIC", query)]:
        ttk.Label(bar, text=label).pack(side="left", padx=4)
        ttk.Entry(bar, textvariable=var).pack(side="left", padx=4)
    fields = ("ward", "part", "serial", "name", "epic")
    tree = ttk.Treeview(win, columns=fields, show="headings")
    for field, label in zip(fields, ("वार्ड", "भाग", "क्रमांक", "नाम", "EPIC")):
        tree.heading(field, text=label)
        tree.column(field, width=120)
    tree.pack(fill="both", expand=True, padx=12, pady=12)
    status = tk.StringVar()
    ttk.Label(win, textvariable=status).pack()
    def run(event=None):
        if not ward.get().strip() or not query.get().strip():
            messagebox.showinfo("खोज", "वार्ड और नाम या EPIC दर्ज करें", parent=win)
            return
        try:
            rows = search(db_path, query.get().strip(), ward.get().strip())
            tree.delete(*tree.get_children())
            for row in rows:
                tree.insert("", "end", values=[row.get(f, "") for f in fields])
            status.set(f"प्रदर्शित रिकॉर्ड: {len(rows)} (अधिकतम 100)")
        except Exception as exc:
            messagebox.showerror("खोज", str(exc), parent=win)
    ttk.Button(bar, text="खोजें", command=run).pack(side="left")
    win.bind("<Return>", run)
    return win
