import customtkinter as ctk
from tkinter import filedialog, messagebox

# Number input filter
def validate_number(P):
    if P == "" or P == ".": return True
    try:
        float(P)
        return True
    except ValueError:
        return False

# Generation error handling
def error(msg, l, w, h, t):
    errors = []

    # Check zeros
    if l <= 0: errors.append("• Length must be greater than zero.")
    if w <= 0: errors.append("• Width must be greater than zero.")
    if h <= 0: errors.append("• Height must be greater than zero.")
    if t <= 0: errors.append("• Thickness must be greater than zero.")

    # Check wall overlap
    if t * 2 >= l: errors.append(f"• Thickness ({t}mm) creates wall overlap for Length ({l}mm).")
    if t * 2 >= w: errors.append(f"• Thickness ({t}mm) creates wall overlap for Width ({w}mm).")

    # Check height/depth
    if t >= h: errors.append(f"• Thickness ({t}mm) cannot be greater than Height ({t}mm).")

    error_msg = f"System Error: {msg}\n"

    if errors:
        error_msg += "\nPossible Causes:\n" + "\n".join(errors)
    else:
        error_msg += "\nSuggestion:\n• The geometry is too complex.\n• Try removing the Chamfer or reducing Thickness."

    messagebox.showerror("Generation Failed", error_msg)

# Box generation
def generate():
    btn.configure(text="LOADING...", state="disabled")
    app.update()

    l, w, h, t = 0, 0, 0, 0

    try:
        import cadquery as cq

        raw_values = [e.get() for e in input_fields]
        v = []
        for val in raw_values:
            if val == "." or val == "":
                v.append(0.0)
            else:
                v.append(float(val))

        l, w, h, t = v[0], v[1], v[2], v[3]

        part = cq.Workplane("XY").box(l, w, h)
        part = part.faces(">Z").shell(-t)

        if chk_chamfer.get() == 1:
            part = part.faces("<Z").edges().chamfer(t * 0.75)

        path = filedialog.asksaveasfilename(
            defaultextension=".stl",
            filetypes=[("STL", "*.stl"), ("STEP", "*.step")]
        )
        if path: cq.exporters.export(part, path)

    except Exception as e:
        error(str(e), l, w, h, t)
    finally:
        btn.configure(text="GENERATE", state="normal")

# ========== APP ==========
app = ctk.CTk()
app.geometry("380x260")
app.title("Box Maker")
app.resizable(False, False)

frame = ctk.CTkFrame(app)
frame.pack(padx=20, pady=(20, 0), fill="x")

config = [("Length (mm)", " "), ("Width (mm)", " "),
          ("Height (mm)", " "), ("Thickness (mm)", " ")]
input_fields = []

vcmd = (app.register(validate_number), '%P')

for i, (label, val) in enumerate(config):
    r = i // 2
    c = (i % 2) * 2
    ctk.CTkLabel(frame, text=label).grid(row=r, column=c, padx=(15, 5), pady=15, sticky="e")
    entry = ctk.CTkEntry(frame, placeholder_text=val, width=45, validate="key", validatecommand=vcmd)
    entry.insert(0, val)
    entry.grid(row=r, column=c + 1, padx=(0, 10), pady=15, sticky="w")
    input_fields.append(entry)

chk_chamfer = ctk.CTkCheckBox(frame, text="Chamfer Bottom Edges")
chk_chamfer.select()
chk_chamfer.grid(row=2, column=0, columnspan=4, padx=15, pady=(5, 15), sticky="w")

btn = ctk.CTkButton(app, text="GENERATE", command=generate, height=40, font=("Arial", 14))
btn.pack(padx=20, pady=20, fill="x")

app.mainloop()