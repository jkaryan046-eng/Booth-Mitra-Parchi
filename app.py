import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from engine.statistics import dashboard_statistics
from engine.excel_import import import_excel
from engine.database import import_pdf
from engine.data_export import export_data
from engine.backup import backup_database, restore_database
from engine.bulk_import import import_batch
from engine.logging_setup import configure_logging
from engine.privacy import delete_all_data
from engine.ocr import find_tesseract
from engine.backup_schedule import run_scheduled_backup
from version import APP_VERSION_LABEL
from ui.review import open_review
from ui.search import open_search
from ui.designer import open_designer

home = Path.home() / "BoothMitraParchi"
home.mkdir(exist_ok=True)
db = home / "voters.db"
configure_logging(home)
try:
    run_scheduled_backup(db, home / "Backups")
except Exception:
    pass
root = tk.Tk()
root.title(APP_VERSION_LABEL)
root.geometry("1100x650")
ward = tk.StringVar()
part = tk.StringVar()
summary = tk.StringVar()
verified = tk.BooleanVar(value=True)

def refresh():
    s = dashboard_statistics(db)
    summary.set(f"Records: {s['total']}   |   Wards: {s['wards']}   |   Pending review: {s['pending_review']}")
    table.delete(*table.get_children())
    for row in s['parts']:
        table.insert('', 'end', values=[row[k] for k in ('ward','part','records','pending_review')])

def run_import(kind):
    if not ward.get().strip() or not part.get().strip():
        messagebox.showerror("Import", "Enter ward and part first")
        return
    path = filedialog.askopenfilename(filetypes=[(kind, '*.'+kind)])
    if not path:
        return
    try:
        fn = import_excel if kind == 'xlsx' else import_pdf
        result = fn(path, db, ward.get(), part.get())
        refresh()
        messagebox.showinfo("Import", str(result))
    except Exception as exc:
        messagebox.showerror("Import", str(exc))

def run_export():
    path = filedialog.asksaveasfilename(defaultextension='.xlsx', filetypes=[('Excel','*.xlsx'),('CSV','*.csv'),('JSON','*.json'),('ZIP','*.zip')])
    if path:
        try:
            count = export_data(db, path, ward.get().strip() or None, part.get().strip() or None, verified_only=verified.get())
            messagebox.showinfo("Export", f"Exported {count} records")
        except Exception as exc:
            messagebox.showerror("Export", str(exc))

def review():
    if not dashboard_statistics(db)["total"]:
        messagebox.showinfo("Review", "Import records first")
        return
    win = open_review(root, db, ward.get().strip() or None, part.get().strip() or None)
    win.protocol("WM_DELETE_WINDOW", lambda: (win.destroy(), refresh()))

def run_backup():
    path = filedialog.asksaveasfilename(
        title="Save database backup",
        defaultextension=".db",
        initialfile="BoothMitraParchi-backup.db",
        filetypes=[("SQLite database", "*.db")],
    )
    if not path:
        return
    try:
        backup_database(db, path)
        messagebox.showinfo("Backup", "Database backup created successfully")
    except Exception as exc:
        messagebox.showerror("Backup", str(exc))

def run_restore():
    path = filedialog.askopenfilename(
        title="Restore database backup",
        filetypes=[("SQLite database", "*.db")],
    )
    if not path:
        return
    if not messagebox.askyesno(
        "Restore",
        "This replaces the current database. Continue?",
        icon="warning",
    ):
        return
    try:
        restore_database(path, db)
        refresh()
        messagebox.showinfo("Restore", "Database restored successfully")
    except Exception as exc:
        messagebox.showerror("Restore", str(exc))

def run_batch_import():
    paths = filedialog.askopenfilenames(
        title="Select PDF or Excel files",
        filetypes=[("Voter lists", "*.pdf *.xlsx")],
    )
    if not paths:
        return
    ward_value = ward.get().strip()
    part_value = part.get().strip()
    if not ward_value or not part_value:
        messagebox.showerror("Batch Import", "Enter ward and part first")
        return
    items = [{"path": path, "ward": ward_value, "part": part_value} for path in paths]
    results = import_batch(items, db)
    refresh()
    succeeded = sum("result" in result for result in results)
    failed = len(results) - succeeded
    messagebox.showinfo(
        "Batch Import",
        f"{succeeded} files imported, {failed} failed",
    )

def run_delete_all_data():
    if not messagebox.askyesno(
        "Delete all voter data",
        "This permanently deletes every voter record. Continue?",
        icon="warning",
    ):
        return
    try:
        count = delete_all_data(db)
        refresh()
        messagebox.showinfo("Privacy", f"{count} voter records deleted")
    except Exception as exc:
        messagebox.showerror("Privacy", str(exc))

def show_about():
    messagebox.showinfo(
        "About",
        "Booth Mitra Parchi\n\n"
        "Offline voter slip generator\n"
        "Developed by Rohitaksh Tech & Media",
    )

def show_contact():
    messagebox.showinfo(
        "Contact",
        "Rohitaksh Tech & Media\n\n"
        "Email: manishxvz@gmail.com\n"
        "Contact: 9589295040, 9584995040\n"
        "Address: New Purena, Raipur (C.G.) 492001",
    )

def show_help():
    messagebox.showinfo(
        "Help",
        "Quick start:\n\n"
        "1. Enter Ward and Part.\n"
        "2. Import Excel or PDF voter data.\n"
        "3. Verify records marked for review.\n"
        "4. Search and export verified records.\n"
        "5. Use Parchi Designer to preview and print slips.\n\n"
        "Daily database backups are stored in:\n"
        f"{home / 'Backups'}",
    )

def show_onboarding():
    win = tk.Toplevel(root)
    win.title("Welcome to Booth Mitra Parchi")
    win.geometry("620x390")
    win.transient(root)
    win.grab_set()
    ttk.Label(
        win,
        text="Welcome",
        font=("Segoe UI", 22, "bold"),
    ).pack(pady=(24, 10))
    ttk.Label(
        win,
        text=(
            "Import voter lists, review records, search voters,\n"
            "and create print-ready Parchi layouts.\n\n"
            "Daily backups are created automatically."
        ),
        justify="center",
    ).pack(pady=10)
    ttk.Button(win, text="Start using Booth Mitra Parchi", command=win.destroy).pack(pady=18)
    return win

def show_ocr_status():
    executable = find_tesseract()
    if executable:
        messagebox.showinfo("OCR", f"Tesseract found: {executable}")
    else:
        messagebox.showwarning(
            "OCR",
            "Tesseract not found. Set TESSERACT_PATH or install Tesseract.",
        )

shell = ttk.Frame(root)
shell.pack(fill="both", expand=True)
sidebar = ttk.Frame(shell, padding=12)
sidebar.pack(side="left", fill="y")
main = ttk.Frame(shell)
main.pack(side="left", fill="both", expand=True)
ttk.Label(sidebar, text="MODULES", font=("Segoe UI", 12, "bold")).pack(pady=12)
for label, action in [("Dashboard", refresh), ("Import Excel", lambda: run_import("xlsx")), ("Import PDF", lambda: run_import("pdf")), ("Batch Import", run_batch_import), ("Data Export", run_export), ("Data Verification", review), ("Voter Search", lambda: open_search(root, db, ward.get().strip())), ("Parchi Designer", lambda: open_designer(root)), ("OCR Status", show_ocr_status), ("Backup Database", run_backup), ("Restore Database", run_restore), ("Delete All Data", run_delete_all_data), ("Help", show_help), ("About", show_about), ("Contact", show_contact)]:
    ttk.Button(sidebar, text=label, command=action).pack(fill="x", pady=5)
ttk.Label(main, text="Booth Mitra Parchi", font=("Segoe UI",24,"bold")).pack(pady=16)
ttk.Label(main, textvariable=summary).pack(pady=12)
controls = ttk.Frame(main, padding=12)
controls.pack(fill='x')
for label, variable in [('Ward',ward),('Part',part)]:
    ttk.Label(controls,text=label).pack(side='left',padx=4)
    ttk.Entry(controls,textvariable=variable,width=10).pack(side='left',padx=4)
ttk.Checkbutton(main,text="Export verified records only",variable=verified).pack()
table = ttk.Treeview(main,columns=('ward','part','records','pending_review'),show='headings')
for key in table['columns']:
    table.heading(key,text=key.replace('_',' ').title())
    table.column(key,width=140)
table.pack(fill='both',expand=True,padx=16,pady=16)
refresh()
onboarding_marker = home / "onboarding.completed"
if not onboarding_marker.exists():
    show_onboarding()
    onboarding_marker.write_text("completed", encoding="utf-8")
root.mainloop()
