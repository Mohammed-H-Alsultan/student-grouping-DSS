import csv
from tkinter import filedialog, messagebox

def export_csv(students, points, labels, medoids):
    if not students:
        messagebox.showerror("Error", "select a CSV file first!")
        return

    if not labels:
        messagebox.showerror("Error", "Run clustering first!")
        return

    if len(labels) != len(students):
        messagebox.showerror("Error", "Number of labels does not match student count!")
        return

    medoid_idx = set()
    if medoids:
        for medoid in medoids:
            try:
                idx = points.index(medoid)
                medoid_idx.add(idx)
            except ValueError:
                pass

    path = filedialog.asksaveasfilename(
        title="Save Clustered CSV",
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")],
        initialfile="clustered_students.csv"
    )
    
    if not path:
        return

    fields = [
        "Student ID", "Name", "FinalGrade", "ProjectMark",
        "Attendance", "Gender", "Cluster", "IsMedoid"
    ]

    try:
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for i, s in enumerate(students):
                writer.writerow({
                    "Student ID": getattr(s, "student_id", ""),
                    "Name": getattr(s, "name", ""),
                    "FinalGrade": getattr(s, "final_grade", ""),
                    "ProjectMark": getattr(s, "project_marks", ""),
                    "Attendance": getattr(s, "attendance", ""),
                    "Gender": getattr(s, "gender", "") or "unspecified",
                    "Cluster": labels[i] + 1,
                    "IsMedoid": "Yes" if i in medoid_idx else "No",
                })
        messagebox.showinfo("Exported", f"Saved to:\n{path}")
    except Exception as e:
        messagebox.showerror("Error", f"Could not export file:\n{e}")