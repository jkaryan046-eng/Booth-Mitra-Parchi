import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import sys
import subprocess
from dataclasses import asdict
from engine.slip_settings import SlipSettings
from ui.preview import open_preview
from ui.page_preview import open_page_preview

def open_designer(parent):
    win = tk.Toplevel(parent)
    win.title("Parchi & Banner Designer")
    win.geometry("760x690")
    defaults = asdict(SlipSettings())
    fields = {}
    panel = ttk.Frame(win, padding=16)
    panel.pack(fill="both", expand=True)
    labels = {"election_name":"चुनाव का नाम","election_date":"मतदान तारीख","election_time":"मतदान समय","polling_station":"मतदान केंद्र","company_name":"Company Name","company_email":"Email","company_contacts":"Contact Numbers","company_address":"Address","banner_path":"Banner Image","logo_path":"Logo Image","banner_size_pct":"Banner Size (%)","logo_size_pct":"Logo Size (%)","page_type":"Page Size","slips_per_page":"Slips per Page","box_color_hex":"Border Color","crop_marks":"Cut Marks","page_numbers":"Page Numbers","plain_slip":"Plain Slip"}
    for i,(key,value) in enumerate(defaults.items()):
        ttk.Label(panel,text=labels[key]).grid(row=i,column=0,sticky="w",pady=4)
        var = tk.BooleanVar(value=value) if isinstance(value,bool) else tk.StringVar(value=str(value))
        fields[key] = var
        if isinstance(value,bool):
            widget = ttk.Checkbutton(panel,variable=var)
        elif key == "slips_per_page":
            widget = ttk.Combobox(panel,textvariable=var,values=(4,6,8,10,12,16,20,24))
        elif key == "page_type":
            widget = ttk.Combobox(panel,textvariable=var,values=("A4","A5","Letter"),state="readonly")
        else:
            widget = ttk.Entry(panel,textvariable=var)
        widget.grid(row=i,column=1,sticky="ew",padx=8)
        if key.endswith("_path"):
            def browse(v=var):
                path = filedialog.askopenfilename(parent=win,filetypes=[("Images","*.png *.jpg *.jpeg")])
                if path:
                    v.set(path)
            ttk.Button(panel,text="Browse",command=browse).grid(row=i,column=2)
    panel.columnconfigure(1,weight=1)
    def collect():
        data = {k:(int(v.get()) if type(defaults[k]) is int else v.get()) for k,v in fields.items()}
        settings = SlipSettings(**data)
        settings.validate()
        return settings
    def save():
        try:
            settings = collect()
            path = filedialog.asksaveasfilename(parent=win,defaultextension=".json",filetypes=[("Design","*.json")])
            if path:
                settings.save(path)
                messagebox.showinfo("Designer","Design saved",parent=win)
        except Exception as exc:
            messagebox.showerror("Designer",str(exc),parent=win)
    def load():
        try:
            path = filedialog.askopenfilename(parent=win,filetypes=[("Design","*.json")])
            if path:
                for k,v in asdict(SlipSettings.load(path)).items():
                    fields[k].set(v)
        except Exception as exc:
            messagebox.showerror("Designer",str(exc),parent=win)
    ttk.Button(panel,text="Save Design",command=save).grid(row=len(fields),column=0,pady=12)
    ttk.Button(panel,text="Load Design",command=load).grid(row=len(fields),column=1,pady=12)
    def preview():
        try:
            open_preview(win, collect())
        except Exception as exc:
            messagebox.showerror("Preview", str(exc), parent=win)
    ttk.Button(panel,text="Sample Preview",command=preview).grid(row=len(fields)+1,column=1,pady=4)
    def page_preview():
        try:
            open_page_preview(win, collect())
        except Exception as exc:
            messagebox.showerror("Preview", str(exc), parent=win)
    ttk.Button(panel,text="Full Page Preview",command=page_preview).grid(row=len(fields)+1,column=0,pady=4)
    def save_pdf():
        try:
            from engine.pdf_preview import export_sample_pdf
            settings = collect()
            path = filedialog.asksaveasfilename(parent=win,defaultextension=".pdf",filetypes=[("PDF","*.pdf")])
            if path:
                export_sample_pdf(settings,path)
                messagebox.showinfo("PDF","Sample PDF saved",parent=win)
        except Exception as exc:
            messagebox.showerror("PDF",str(exc),parent=win)
    ttk.Button(panel,text="Save Sample PDF",command=save_pdf).grid(row=len(fields)+2,column=0,columnspan=2,pady=8)
    def print_pdf():
        try:
            from engine.pdf_preview import export_sample_pdf
            settings = collect()
            import tempfile
            fd, path = tempfile.mkstemp(suffix=".pdf")
            os.close(fd)
            export_sample_pdf(settings, path)
            if sys.platform == "win32":
                os.startfile(path, "print")
            elif sys.platform == "darwin":
                subprocess.run(["open", "-a", "Preview", path], check=False)
            else:
                subprocess.run(["xdg-open", path], check=False)
            messagebox.showinfo("Print", "Print dialog or PDF viewer opened", parent=win)
        except Exception as exc:
            messagebox.showerror("Print", str(exc), parent=win)
    ttk.Button(panel,text="Print Sample",command=print_pdf).grid(row=len(fields)+2,column=2,pady=8)
    return win
