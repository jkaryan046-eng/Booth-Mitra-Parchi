import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from engine.statistics import dashboard_statistics
from engine.excel_import import import_excel
from engine.database import import_pdf
from engine.data_export import export_data

home = Path.home() / "BoothMitraParchi"
home.mkdir(exist_ok=True)
db = home / "voters.db"
root = tk.Tk()
root.title("Booth Mitra Parchi")
root.geometry("900x600")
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
    path = filedialog.asksaveasfilename(defaultextension='.xlsx', filetypes=[('Excel','*.xlsx'),('CSV','*.csv'),('JSON','*.json')])
    if path:
        try:
            count = export_data(db, path, ward.get().strip() or None, part.get().strip() or None, verified_only=verified.get())
            messagebox.showinfo("Export", f"Exported {count} records")
        except Exception as exc:
            messagebox.showerror("Export", str(exc))

ttk.Label(root, text="Booth Mitra Parchi", font=("Segoe UI",24,"bold")).pack(pady=16)
ttk.Label(root, textvariable=summary).pack(pady=12)
controls = ttk.Frame(root, padding=12)
controls.pack(fill='x')
for label, variable in [('Ward',ward),('Part',part)]:
    ttk.Label(controls,text=label).pack(side='left',padx=4)
    ttk.Entry(controls,textvariable=variable,width=10).pack(side='left',padx=4)
for label, action in [('Import Excel',lambda:run_import('xlsx')),('Import PDF',lambda:run_import('pdf')),('Export Data',run_export),('Refresh',refresh)]:
    ttk.Button(controls,text=label,command=action).pack(side='left',padx=4)
ttk.Checkbutton(root,text="Export verified records only",variable=verified).pack()
table = ttk.Treeview(root,columns=('ward','part','records','pending_review'),show='headings')
for key in table['columns']:
    table.heading(key,text=key.replace('_',' ').title())
    table.column(key,width=140)
table.pack(fill='both',expand=True,padx=16,pady=16)
refresh()
root.mainloop()
