import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from csv_loder import load_students_csv
from student import Student
from calculation import kmedoids, make_gower, kmedoids_pp_init
from chart_drawer import draw_scatter
from export import export_csv

students: list[Student] = []
points_full: list[tuple] = []
points: list[tuple[float, float]] = []
current_labels: list[int] | None = None
current_medoids: list[tuple] | None = None
grade_w = None
project_w = None
attendance_w = None
gender_w = None


def on_load_file():
    global students, points_full, points, current_medoids, current_labels

    path = filedialog.askopenfilename(
        title="Select Student CSV",
        filetypes=[("CSV Files", "*.csv")]
    )
    if not path:
        return

    students = load_students_csv(path)

    points_full = [s.feature() for s in students]
    points = [(p[0], p[1]) for p in points_full]

    current_medoids = None
    current_labels = None

    for lab in top.grid_slaves(row=0, column=1):
        lab.configure(text=f"Loaded {len(students)} students")

    draw_scatter(plot_frame, points)


def on_run():
    global current_medoids, current_labels

    if not points_full:
        messagebox.showerror("Error", "Upload a CSV file first!")
        return

    try:
        k_val = int(k_spin.get())
    except Exception:
        messagebox.showerror("Error", "Invalid k value.")
        return

    if k_val < 2 or k_val > len(points_full):
        messagebox.showerror("Error", f"k must be between 2 and {len(points_full)}")
        return

    WEIGHTS = {
    0: float(grade_w.get()),
    1: float(project_w.get()),
    2: float(attendance_w.get()),
    3: float(gender_w.get()),
}
    dist = make_gower(numeric_idx=[0, 1, 2], categorical_idx=[3], weights=WEIGHTS)

    init_medoids = kmedoids_pp_init(points_full, k_val, dist)
    result = kmedoids(points_full, init_medoids, dist=dist)

    current_labels = result["labels"]
    current_medoids = result["medoids"]

    medoids_2d = [(m[0], m[1]) for m in current_medoids] if current_medoids else None
    draw_scatter(plot_frame, points, labels=current_labels, medoids=medoids_2d)

    def fmt_pct(x: float | None) -> str:
        return f"{(x or 0) * 100:.1f}%"  

    def fmt_full_point(p) -> str:
        g = fmt_pct(p[0])
        pr = fmt_pct(p[1])
        at = fmt_pct(p[2])
        gd = str(p[3]).strip() if len(p) > 3 else "unspecified"
        return f"(grade={g}, project={pr}, attendance={at}, gender={gd})"

    def cluster_indices(labels: list[int], cluster_id: int) -> list[int]:
        return [i for i, lbl in enumerate(labels) if lbl == cluster_id]

    def _cluster_stats(idxs: list[int]):
        if not idxs:
            return {"n": 0, "g": 0.0, "pr": 0.0, "at": 0.0, "male": 0, "female": 0, "unspec": 0}
        n = len(idxs)
        gs = sum(points_full[i][0] for i in idxs) / n
        pr = sum(points_full[i][1] for i in idxs) / n
        at = sum(points_full[i][2] for i in idxs) / n if len(points_full[0]) > 2 else 0.0
        male = female = unspec = 0
        for i in idxs:
            gdr = str(points_full[i][3]).strip().lower() if len(points_full[i]) > 3 else "unspecified"
            if gdr in ("male", "m"):
                male += 1
            elif gdr in ("female", "f"):
                female += 1
            else:
                unspec += 1
        return {"n": n, "g": gs, "pr": pr, "at": at, "male": male, "female": female, "unspec": unspec}

    result_box.delete("1.0", "end")

    k_val = int(k_spin.get())
    result_box.insert("end", f"Clusters: {k_val}\n")
    result_box.insert("end", "Initial medoids:\n")
    for m in init_medoids:
        result_box.insert("end", f"  {fmt_full_point(m)}\n")

    result_box.insert("end", f"\nTotal Iterations: {result['iterations']}\n\n")
    for step, meds in result["history"]:
        fmts = ", ".join(fmt_full_point(m) for m in meds)
        result_box.insert("end", f"Iteration {step}: {fmts}\n\n")

    result_box.insert("end", "\nFinal medoids :\n")
    for m in current_medoids:
        result_box.insert("end", f"  {fmt_full_point(m)}\n")

    result_box.insert("end", "\nCluster summaries:\n")
    for c in range(k_val):
        idxs = cluster_indices(current_labels, c)
        stats = _cluster_stats(idxs)
        result_box.insert("end", f"\nCluster {c + 1}  (size={stats['n']}):\n")
        result_box.insert("end", f"  Avg Grade:      {fmt_pct(stats['g'])}\n")
        result_box.insert("end", f"  Avg Project:    {fmt_pct(stats['pr'])}\n")
        if len(points_full[0]) > 2:
            result_box.insert("end", f"  Avg Attendance: {fmt_pct(stats['at'])}\n")
        if len(points_full[0]) > 3:
            result_box.insert("end",
                              f"  Gender mix:     M={stats['male']}, F={stats['female']}, Unspec={stats['unspec']}\n")

        try:
            midx = points_full.index(current_medoids[c])
            result_box.insert("end", f"  Medoid student: {students[midx].student_id} {students[midx].name}\n")
        except ValueError:
            result_box.insert("end", "  Medoid student: (not found)\n")

        result_box.insert("end", "  Members:\n")
        show = idxs[:25]
        for i in show:
            result_box.insert("end", f"   - {students[i].student_id} {students[i].name}\n")
        if len(idxs) > len(show):
            result_box.insert("end", f"   ... and {len(idxs) - len(show)} more\n")


def redraw(_evt=None):
    meds = [(m[0], m[1]) for m in (current_medoids or [])] if current_medoids else None
    draw_scatter(plot_frame, points, labels=current_labels, medoids=meds)
    
def spin(parent, var, col, label):
    ttk.Label(parent, text=label).grid(row=0, column=col, padx=(6, 2))
    sp = ttk.Spinbox(parent, from_=0.0, to=1.0, increment=0.05,
                     width=4, textvariable=var, format="%.2f")
    sp.grid(row=0, column=col + 1)
    return sp



window = tk.Tk()
window.title("K-medoids")
window.geometry("900x650")

window.columnconfigure(0, weight=1)
window.rowconfigure(1, weight=1)

top = ttk.Frame(window, padding=10)
top.grid(row=0, column=0, sticky="ew")
top.columnconfigure(1, weight=1)

ttk.Button(top, text="Load CSV", command=on_load_file).grid(row=0, column=0, padx=(0, 8))
ttk.Label(top, text="", foreground="#555").grid(row=0, column=1, sticky="w")

ttk.Label(top, text="Weights:").grid(row=0, column=2, padx=(8, 6))

grade_w = tk.DoubleVar(value=0.50)
project_w = tk.DoubleVar(value=0.50)
attendance_w = tk.DoubleVar(value=0.20)
gender_w = tk.DoubleVar(value=0.30)

spin(top, grade_w,      3,  "Grade")
spin(top, project_w,    5,  "P-Marks")
spin(top, attendance_w, 7,  "Attendance")
spin(top, gender_w,     9,  "Gender")

ttk.Label(top, text="k:").grid(row=0, column=11, padx=(16, 4))
k_spin = ttk.Spinbox(top, from_=2, to=999, width=5)
k_spin.set(2)
k_spin.grid(row=0, column=12)

ttk.Button(top, text="Run", command=on_run).grid(row=0, column=13, padx=(16, 8))
ttk.Button(top, text="Export", command=lambda: export_csv(students, points_full, current_labels, current_medoids)).grid(row=0, column=14)

body = ttk.Frame(window, padding=10)
body.grid(row=1, column=0, sticky="nsew")
body.columnconfigure(0, weight=2)
body.columnconfigure(1, weight=1)
body.rowconfigure(0, weight=1)

plot_frame = ttk.Frame(body)
plot_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

right = ttk.Frame(body)
right.grid(row=0, column=1, sticky="nsew")
right.rowconfigure(1, weight=1)

ttk.Label(right, text="Result", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w")

result_box = tk.Text(right, height=18, wrap="word")
result_box.grid(row=1, column=0, sticky="nsew")

scroll = ttk.Scrollbar(right, orient="vertical", command=result_box.yview)
scroll.grid(row=1, column=1, sticky="ns")
result_box.configure(yscrollcommand=scroll.set)

window.mainloop()