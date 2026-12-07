import tkinter as tk
from tkinter import ttk
import math

def open_page_preview(parent, settings):
    settings.validate()
    win = tk.Toplevel(parent)
    win.title("Full Page Preview")
    w,h = {"A4":(210,297),"A5":(148,210),"Letter":(215.9,279.4)}[settings.page_type]
    scale = min(440/w, 520/h)
    canvas = tk.Canvas(win,width=w*scale+30,height=h*scale+30,bg="#dddddd")
    canvas.pack(padx=10,pady=10)
    canvas.create_rectangle(15,15,15+w*scale,15+h*scale,fill="white")
    n = settings.slips_per_page
    cols = 1 if n <= 3 else 2 if n <= 12 else 3
    rows = math.ceil(n/cols)
    cw,ch = (w-16)/cols,(h-16)/rows
    for i in range(n):
        x = 15+(8+(i%cols)*cw)*scale
        y = 15+(8+(i//cols)*ch)*scale
        x2,y2 = x+cw*scale,y+ch*scale
        canvas.create_rectangle(x+2,y+2,x2-2,y2-2,outline=settings.box_color_hex)
        canvas.create_text((x+x2)/2,(y+y2)/2,text=f"पर्ची {i+1}",font=("Nirmala UI",9))
        if settings.crop_marks:
            canvas.create_line(x-3,y,x+3,y)
            canvas.create_line(x,y-3,x,y+3)
    if settings.page_numbers:
        canvas.create_text(15+w*scale/2,15+(h-3)*scale,text="1")
    ttk.Label(win,text=f"{settings.page_type} | {n} slips | {cols} x {rows}").pack()
    ttk.Label(win,text="Layout schematic only").pack(pady=4)
    return win
