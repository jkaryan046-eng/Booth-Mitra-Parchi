import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import os
import traceback


def main(data_dir=None, *, gui_smoke=False):
    from engine.statistics import dashboard_statistics
    from engine.excel_import import import_excel
    from engine.database import import_pdf
    from engine.data_export import export_data
    from ui.review import open_review
    from ui.search import open_search
    from ui.designer import open_designer

    home = Path(data_dir) if data_dir is not None else Path.home() / "BoothMitraParchi"
    home.mkdir(parents=True, exist_ok=True)
    db = home / "voters.db"
    root = tk.Tk()
    root.title("Booth Mitra Parchi")
    root.geometry("1000x620")
    root.minsize(760, 475)
    style = ttk.Style(root)
    style.configure("Treeview", rowheight=27)
    style.configure("Dashboard.TLabel", font=("Segoe UI", 23, "bold"))
    style.configure("DashboardSummary.TLabel", font=("Segoe UI", 11))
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

    shell = ttk.Frame(root)
    shell.pack(fill="both", expand=True)
    sidebar = ttk.Frame(shell, padding=12)
    sidebar.pack(side="left", fill="y")
    main = ttk.Frame(shell, padding=(10, 18, 16, 14))
    main.pack(side="left", fill="both", expand=True)
    ttk.Label(sidebar, text="MODULES", font=("Segoe UI", 12, "bold")).pack(pady=12)
    for label, action in [("Dashboard", refresh), ("Import Excel", lambda: run_import("xlsx")), ("Import PDF", lambda: run_import("pdf")), ("Data Export", run_export), ("Data Verification", review), ("Voter Search", lambda: open_search(root, db, ward.get().strip())), ("Parchi Designer", lambda: open_designer(root))]:
        ttk.Button(sidebar, text=label, command=action).pack(fill="x", pady=5)
    ttk.Label(main, text="Booth Mitra Parchi", style="Dashboard.TLabel").pack(anchor="w")
    ttk.Label(main, textvariable=summary, style="DashboardSummary.TLabel").pack(anchor="w", pady=(6, 18))
    controls = ttk.LabelFrame(main, text='Import and export filters', padding=10)
    controls.pack(fill='x', pady=(0, 12))
    for label, variable in [('Ward',ward),('Part',part)]:
        ttk.Label(controls,text=label).pack(side='left',padx=4)
        ttk.Entry(controls,textvariable=variable,width=10).pack(side='left',padx=4)
    ttk.Checkbutton(controls, text="Export verified records only", variable=verified).pack(side="left", padx=(14, 0))
    table_frame = ttk.Frame(main)
    table_frame.pack(fill="both", expand=True)
    table = ttk.Treeview(table_frame, columns=('ward','part','records','pending_review'),show='headings')
    for key in table['columns']:
        table.heading(key,text=key.replace('_',' ').title())
        table.column(key,width=140)
    scroll = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right", fill="y")
    table.pack(side="left", fill="both", expand=True)
    refresh()
    if gui_smoke:
        designer = open_designer(root)
        root.update()
        designer.destroy()
        root.destroy()
    else:
        root.mainloop()


def cli():
    import argparse
    from tempfile import TemporaryDirectory

    parser = argparse.ArgumentParser()
    parser.add_argument("--sample-output", type=Path, help="Export A4 and thermal synthetic PDFs to a directory.")
    parser.add_argument("--gui-smoke", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.sample_output:
        from engine.pdf_preview import export_sample_pdf
        from engine.slip_settings import SlipSettings

        args.sample_output.mkdir(parents=True, exist_ok=True)
        for paper, total, filename in (
            ("A4", 18, "a4-sample.pdf"), ("Thermal 58 mm", 3, "thermal-58-sample.pdf"),
            ("Thermal 80 mm", 3, "thermal-80-sample.pdf"),
        ):
            settings = SlipSettings(election_name="नमूना निर्वाचन", polling_station="परीक्षण केंद्र",
                                    page_type=paper)
            export_sample_pdf(settings, args.sample_output / filename, count=total, overwrite=True)
    elif args.gui_smoke:
        with TemporaryDirectory() as directory:
            main(directory, gui_smoke=True)
    else:
        main()


if __name__ == "__main__":
    smoke_log = os.environ.get("BOOTH_MITRA_SMOKE_LOG")
    if smoke_log:
        with Path(smoke_log).open("w", encoding="utf-8") as log:
            log.write("Python entry point started.\n")
            log.flush()
            try:
                cli()
            except Exception:
                traceback.print_exc(file=log)
                raise SystemExit(1) from None
            log.write("Application exited successfully.\n")
    else:
        cli()
