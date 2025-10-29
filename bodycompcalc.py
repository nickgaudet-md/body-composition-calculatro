import tkinter as tk
from tkinter import ttk, messagebox


class BodyCompositionCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Body Composition + BMI Calculator")
        self.root.geometry("560x720")
        self.root.resizable(False, False)
        self.root.configure(bg="#1E1E1E")

        # Unit system
        self.is_metric = tk.BooleanVar(value=True)

        # Mass & Height
        self.total_mass_kg = tk.DoubleVar(value=70.0)
        self.height_cm = tk.DoubleVar(value=170.0)

        # Adjustable percentages
        self.fat_mass_pct = tk.DoubleVar(value=20.0)
        self.muscle_mass_pct = tk.DoubleVar(value=17.0)

        # Fixed
        self.BONE_PCT = 4.0
        self.WATER_PCT = 59.0
        self.ADJUSTABLE_MAX = 100.0 - self.BONE_PCT - self.WATER_PCT  # 37.0

        # Slider step
        self.SLIDER_STEP = 0.5

        # Setup UI
        self.setup_styles()
        self.create_widgets()
        self.update_all()

        # Trace changes
        self.is_metric.trace_add("write", self.update_all)
        self.total_mass_kg.trace_add("write", self.update_all)
        self.height_cm.trace_add("write", self.update_all)
        self.fat_mass_pct.trace_add("write", self.on_fat_change)
        self.muscle_mass_pct.trace_add("write", self.on_muscle_change)

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Dark.TLabelframe", background="#2D2D2D", foreground="#E0E0E0")
        style.configure("Dark.TLabelframe.Label", font=("Helvetica", 10, "bold"), background="#2D2D2D", foreground="#E0E0E0")
        style.configure("Dark.Horizontal.TScale", background="#2D2D2D", troughcolor="#424242")
        style.configure("Dark.TEntry", fieldbackground="#424242", foreground="#E0E0E0", insertcolor="#E0E0E0")

    def create_widgets(self):
        # Title
        tk.Label(self.root, text="Body Composition + BMI Calculator",
                 font=("Helvetica", 18, "bold"), bg="#1E1E1E", fg="#E0E0E0").pack(pady=12)

        # Unit Toggle
        unit_frame = tk.Frame(self.root, bg="#1E1E1E")
        unit_frame.pack(pady=5)
        tk.Label(unit_frame, text="Units:", font=("Helvetica", 10, "bold"), bg="#1E1E1E", fg="#E0E0E0").pack(side="left", padx=5)
        tk.Radiobutton(unit_frame, text="Metric (kg/cm)", variable=self.is_metric, value=True,
                       bg="#1E1E1E", fg="#E0E0E0", selectcolor="#424242", activebackground="#2D2D2D").pack(side="left")
        tk.Radiobutton(unit_frame, text="Imperial (lbs/in)", variable=self.is_metric, value=False,
                       bg="#1E1E1E", fg="#E0E0E0", selectcolor="#424242", activebackground="#2D2D2D").pack(side="left", padx=10)

        # === Physical Inputs ===
        inputs_frame = ttk.LabelFrame(self.root, text=" Physical Measurements ", style="Dark.TLabelframe")
        inputs_frame.pack(pady=10, padx=20, fill="x")

        # Weight
        mass_sub = tk.Frame(inputs_frame, bg="#2D2D2D")
        mass_sub.pack(fill="x", padx=10, pady=3)
        tk.Label(mass_sub, text="Weight:", width=12, anchor="w", bg="#2D2D2D", fg="#E0E0E0").pack(side="left")
        self.mass_entry = ttk.Entry(mass_sub, width=12, font=("Helvetica", 11), justify="center", style="Dark.TEntry")
        self.mass_entry.pack(side="left", padx=5)
        self.mass_unit_label = tk.Label(mass_sub, text="(kg)", font=("Helvetica", 9), bg="#2D2D2D", fg="#90A4AE")
        self.mass_unit_label.pack(side="left")
        self.mass_entry.bind("<FocusOut>", self.on_mass_entry_change)
        self.mass_entry.bind("<Return>", self.on_mass_entry_change)

        # Height
        height_sub = tk.Frame(inputs_frame, bg="#2D2D2D")
        height_sub.pack(fill="x", padx=10, pady=3)
        tk.Label(height_sub, text="Height:", width=12, anchor="w", bg="#2D2D2D", fg="#E0E0E0").pack(side="left")
        self.height_entry = ttk.Entry(height_sub, width=12, font=("Helvetica", 11), justify="center", style="Dark.TEntry")
        self.height_entry.pack(side="left", padx=5)
        self.height_unit_label = tk.Label(height_sub, text="(cm)", font=("Helvetica", 9), bg="#2D2D2D", fg="#90A4AE")
        self.height_unit_label.pack(side="left")
        self.height_entry.bind("<FocusOut>", self.on_height_entry_change)
        self.height_entry.bind("<Return>", self.on_height_entry_change)

        # === BMI Display ===
        bmi_frame = ttk.LabelFrame(self.root, text=" BMI (Body Mass Index) ", style="Dark.TLabelframe")
        bmi_frame.pack(pady=10, padx=20, fill="x")
        self.bmi_value_label = tk.Label(bmi_frame, text="BMI: --.-", font=("Helvetica", 15, "bold"), bg="#2D2D2D", fg="#E0E0E0")
        self.bmi_value_label.pack(pady=6)
        self.bmi_category_label = tk.Label(bmi_frame, text="Category: --", font=("Helvetica", 11), bg="#2D2D2D", fg="#90A4AE")
        self.bmi_category_label.pack(pady=2)

        # === Composition Inputs ===
        comp_frame = ttk.LabelFrame(self.root, text=" Adjustable Body Composition (%) ", style="Dark.TLabelframe")
        comp_frame.pack(pady=10, padx=20, fill="x")

        self.create_slider(comp_frame, "Fat Mass", self.fat_mass_pct, "#C62828")
        self.create_slider(comp_frame, "Muscle Mass", self.muscle_mass_pct, "#1565C0")

        # Fixed
        fixed_frame = ttk.LabelFrame(self.root, text=" Fixed Composition (%) ", style="Dark.TLabelframe")
        fixed_frame.pack(pady=5, padx=20, fill="x")
        self.create_fixed_row(fixed_frame, "Bone Mass", self.BONE_PCT, "#424242")
        self.create_fixed_row(fixed_frame, "Water Mass", self.WATER_PCT, "#0D47A1")

        # Sum
        sum_frame = tk.Frame(self.root, bg="#1E1E1E")
        sum_frame.pack(pady=8)
        self.sum_label = tk.Label(sum_frame, text="Total: 0.0%", font=("Helvetica", 10, "bold"), bg="#1E1E1E", fg="#E0E0E0")
        self.sum_label.pack(side="left", padx=10)
        self.remaining_label = tk.Label(sum_frame, text="Adjustable Used: 37.0%", font=("Helvetica", 10), bg="#1E1E1E", fg="#2E7D32")
        self.remaining_label.pack(side="right", padx=10)

        # === Results ===
        result_frame = ttk.LabelFrame(self.root, text=" Absolute Mass ", style="Dark.TLabelframe")
        result_frame.pack(pady=10, padx=20, fill="x")

        self.result_labels = {}
        components = ["Fat Mass", "Muscle Mass", "Bone Mass", "Water Mass"]
        colors = ["#C62828", "#1565C0", "#424242", "#0D47A1"]

        for comp, color in zip(components, colors):
            frame = tk.Frame(result_frame, bg="#2D2D2D")
            frame.pack(fill="x", padx=5, pady=2)
            tk.Label(frame, text=f"{comp}:", width=14, anchor="w", bg="#2D2D2D", fg="#E0E0E0").pack(side="left")
            self.result_labels[comp] = tk.Label(frame, text="0.0", font=("Helvetica", 10, "bold"), fg="#FFFFFF", bg=color, width=14)
            self.result_labels[comp].pack(side="right")

        self.result_unit_label = tk.Label(result_frame, text="", font=("Helvetica", 8), bg="#2D2D2D", fg="#90A4AE")
        self.result_unit_label.pack(pady=3)

    def create_slider(self, parent, label, variable, color):
        frame = tk.Frame(parent, bg="#2D2D2D")
        frame.pack(fill="x", padx=5, pady=3)

        tk.Label(frame, text=f"{label}:", bg="#2D2D2D", fg="#E0E0E0", width=14, anchor="w").pack(side="left")

        # Entry box with manual input
        entry = ttk.Entry(frame, textvariable=variable, width=6, justify="center", font=("Helvetica", 10), style="Dark.TEntry")
        entry.pack(side="right", padx=5)
        entry.bind("<Return>", lambda e, var=variable: self.on_entry_submit(var))

        # Slider with 0.5 step
        slider = ttk.Scale(frame, from_=0, to=self.ADJUSTABLE_MAX, orient="horizontal", variable=variable,
                           style="Dark.Horizontal.TScale",
                           command=lambda val, var=variable: self.on_slider_move(var, val))
        slider.pack(side="right", fill="x", expand=True, padx=5)

        # Snap to 0.5 steps
        def snap_to_step(*args):
            val = round(float(variable.get()) / self.SLIDER_STEP) * self.SLIDER_STEP
            val = round(val, 1)
            if val > self.ADJUSTABLE_MAX:
                val = self.ADJUSTABLE_MAX
            variable.set(val)

        variable.trace_add("write", snap_to_step)

    def on_entry_submit(self, variable):
        """Called when Enter is pressed in entry box"""
        try:
            val = float(variable.get())
            val = round(val, 1)
            if val < 0:
                val = 0.0
            elif val > self.ADJUSTABLE_MAX:
                val = self.ADJUSTABLE_MAX
            variable.set(val)
        except:
            variable.set(0.0)

    def on_slider_move(self, var, value):
        """Snap slider to 0.5 steps"""
        try:
            val = round(float(value) / self.SLIDER_STEP) * self.SLIDER_STEP
            val = round(val, 1)
            if val > self.ADJUSTABLE_MAX:
                val = self.ADJUSTABLE_MAX
            var.set(val)
        except:
            pass

    def create_fixed_row(self, parent, label, value, color):
        frame = tk.Frame(parent, bg="#2D2D2D")
        frame.pack(fill="x", padx=5, pady=2)
        tk.Label(frame, text=f"{label}:", bg="#2D2D2D", fg="#E0E0E0", width=14, anchor="w").pack(side="left")
        tk.Label(frame, text=f"{value:.1f}%", bg=color, fg="#FFFFFF", font=("Helvetica", 10, "bold"), width=10).pack(side="right", padx=5)

    def on_mass_entry_change(self, event=None):
        try:
            val = float(self.mass_entry.get())
            if not self.is_metric.get():
                val /= 2.20462
            if val < 0:
                val = 0
            self.total_mass_kg.set(round(val, 1))
        except:
            self.update_display()

    def on_height_entry_change(self, event=None):
        try:
            val = float(self.height_entry.get())
            if not self.is_metric.get():
                val *= 2.54
            if val < 50 or val > 250:
                messagebox.showwarning("Invalid Height", "Height must be 50–250 cm (20–98 in)")
                val = 170.0
            self.height_cm.set(round(val, 1))
        except:
            self.update_display()

    def on_fat_change(self, *args):
        fat = self.fat_mass_pct.get()
        if fat > self.ADJUSTABLE_MAX:
            fat = self.ADJUSTABLE_MAX
            self.fat_mass_pct.set(fat)
        muscle = round(self.ADJUSTABLE_MAX - fat, 1)
        self.muscle_mass_pct.set(muscle)
        self.update_all()

    def on_muscle_change(self, *args):
        muscle = self.muscle_mass_pct.get()
        if muscle > self.ADJUSTABLE_MAX:
            muscle = self.ADJUSTABLE_MAX
            self.muscle_mass_pct.set(muscle)
        fat = round(self.ADJUSTABLE_MAX - muscle, 1)
        self.fat_mass_pct.set(fat)
        self.update_all()

    def calculate_bmi(self):
        kg = self.total_mass_kg.get()
        cm = self.height_cm.get()
        if cm <= 0:
            return None
        m = cm / 100.0
        bmi = kg / (m * m)
        return round(bmi, 1)

    def get_bmi_category(self, bmi):
        if bmi is None:
            return "Unknown", "#90A4AE"
        if bmi < 18.5:
            return "Underweight", "#42A5F5"
        elif bmi < 25:
            return "Normal", "#2E7D32"
        elif bmi < 30:
            return "Overweight", "#FF8F00"
        else:
            return "Obese", "#B71C1C"

    def update_display(self):
        kg = self.total_mass_kg.get()
        cm = self.height_cm.get()

        if self.is_metric.get():
            mass_val = round(kg, 1)
            height_val = round(cm, 1)
            mass_unit = "kg"
            height_unit = "cm"
        else:
            mass_val = round(kg * 2.20462, 1)
            height_val = round(cm / 2.54, 1)
            mass_unit = "lbs"
            height_unit = "in"

        self.mass_entry.delete(0, tk.END)
        self.mass_entry.insert(0, str(mass_val))
        self.mass_unit_label.config(text=f"({mass_unit})")

        self.height_entry.delete(0, tk.END)
        self.height_entry.insert(0, str(height_val))
        self.height_unit_label.config(text=f"({height_unit})")

    def update_composition(self):
        fat_pct = self.fat_mass_pct.get()
        muscle_pct = self.muscle_mass_pct.get()
        total_pct = fat_pct + muscle_pct + self.BONE_PCT + self.WATER_PCT
        used = fat_pct + muscle_pct

        self.sum_label.config(text=f"Total: {total_pct:.1f}%", fg="#2E7D32")
        self.remaining_label.config(text=f"Adjustable Used: {used:.1f}%", fg="#2E7D32")

    def update_absolute_mass(self):
        kg = self.total_mass_kg.get()
        conv = 1.0 if self.is_metric.get() else 2.20462
        unit = "kg" if self.is_metric.get() else "lbs"

        components = {
            "Fat Mass": self.fat_mass_pct.get(),
            "Muscle Mass": self.muscle_mass_pct.get(),
            "Bone Mass": self.BONE_PCT,
            "Water Mass": self.WATER_PCT
        }

        for comp, pct in components.items():
            mass_kg = (pct / 100.0) * kg
            mass_disp = round(mass_kg * conv, 1)
            self.result_labels[comp].config(text=f"{mass_disp:.1f}")

        self.result_unit_label.config(text=f"All values in {unit}")

    def update_bmi_display(self):
        bmi = self.calculate_bmi()
        if bmi is None:
            self.bmi_value_label.config(text="BMI: --.-", fg="#90A4AE")
            self.bmi_category_label.config(text="Category: Invalid height", fg="#B71C1C")
            return

        category, color = self.get_bmi_category(bmi)
        self.bmi_value_label.config(text=f"BMI: {bmi:.1f}", fg="#E0E0E0")
        self.bmi_category_label.config(text=f"Category: {category}", fg=color)

    def update_all(self, *args):
        self.update_display()
        self.update_composition()
        self.update_absolute_mass()
        self.update_bmi_display()


# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = BodyCompositionCalculator(root)
    root.mainloop()
