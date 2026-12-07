import tkinter as tk
from tkinter import ttk, messagebox
from engine.verification import pending_records, verify_record

def open_review(parent, db_path, ward=None, part=None):
    win = tk.Toplevel(parent)
    win.title("मतदाता डेटा सत्यापन")
    win.geometry("850x600")
    records = {}
    fields = ("name", "relation_name", "house_no", "age", "gender", "epic", "serial")
    labels = ("नाम", "पिता/पति का नाम", "मकान नंबर", "उम्र", "लिंग", "EPIC", "सरल क्रमांक")
    tree = ttk.Treeview(win, columns=("ward","part","name","epic"), show="headings", height=8)
    for key in tree["columns"]:
        tree.heading(key, text=key.title())
        tree.column(key, width=150)
    tree.pack(fill="x", padx=12, pady=12)
    form = ttk.Frame(win)
    form.pack(fill="x", padx=12)
    values = {}
    for i, (key, label) in enumerate(zip(fields, labels)):
        ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", pady=3)
        values[key] = tk.StringVar()
        ttk.Entry(form, textvariable=values[key], width=50).grid(row=i,column=1,sticky="ew")
    form.columnconfigure(1, weight=1)
    def refresh():
        try:
            rows = pending_records(db_path, ward, part)
            records.clear()
            tree.delete(*tree.get_children())
            for row in rows:
                key = str(row["id"])
                records[key] = row
                tree.insert("", "end", iid=key, values=[row.get(k,"") for k in tree["columns"]])
            for var in values.values():
                var.set("")
        except Exception as exc:
            messagebox.showerror("Review", str(exc), parent=win)
    def select(event=None):
        selection = tree.selection()
        if selection:
            row = records[selection[0]]
            for key, var in values.items():
                var.set(str(row.get(key) or ""))
    def save():
        selection = tree.selection()
        if not selection:
            return
        if not messagebox.askyesno("Review", "क्या आपने मूल सूची से रिकॉर्ड जांच लिया है?", parent=win):
            return
        try:
            verify_record(db_path, int(selection[0]), {k:v.get().strip() for k,v in values.items()})
            refresh()
        except Exception as exc:
            messagebox.showerror("Review", str(exc), parent=win)
    tree.bind("<<TreeviewSelect>>", select)
    ttk.Button(win, text="सुधारें और सत्यापित करें", command=save).pack(pady=8)
    ttk.Button(win, text="Refresh", command=refresh).pack()
    refresh()
    return win
