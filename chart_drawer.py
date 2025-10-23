from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

_mpl_canvas = None

def draw_scatter(parent, points, labels=None, medoids=None,
                 x_label="Grade (0–1)", y_label="Project (0–1)"):
    global _mpl_canvas

    if _mpl_canvas is not None:
        try:
            _mpl_canvas.get_tk_widget().destroy()
        except Exception:
            pass
        _mpl_canvas = None

    plt.style.use("seaborn-v0_8-darkgrid")

    fig = Figure(figsize=(5, 4), dpi=100)
    ax = fig.add_subplot(111)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.set_title("Student Clusters", pad=10)
    ax.grid(True, alpha=0.3)

    colors = plt.cm.tab10.colors

    def _set_limits(ax, xs, ys, pad=0.03):
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        xr = max(1e-6, xmax - xmin)
        yr = max(1e-6, ymax - ymin)
        ax.set_xlim(max(0.0, xmin - xr * pad), min(1.0, xmax + xr * pad))
        ax.set_ylim(max(0.0, ymin - yr * pad), min(1.0, ymax + yr * pad))

    if not points:
        _mpl_canvas = FigureCanvasTkAgg(fig, master=parent)
        _mpl_canvas.draw()
        _mpl_canvas.get_tk_widget().pack(fill="both", expand=True)
        return

    if labels is None:
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        ax.scatter(xs, ys, s=40, color="#444", label="Students")
        _set_limits(ax, xs, ys)
    else:
        unique = sorted(set(labels))
        xs_all, ys_all = [], []
        for j, lab in enumerate(unique):
            xs = [p[0] for i, p in enumerate(points) if labels[i] == lab]
            ys = [p[1] for i, p in enumerate(points) if labels[i] == lab]
            ax.scatter(xs, ys, s=45, color=colors[j % len(colors)], label=f"Cluster {lab+1}")
            xs_all += xs
            ys_all += ys

        if medoids:
            for j, (mx, my) in enumerate(medoids):
                ax.scatter([mx], [my], s=140, marker="X",
                           color=colors[j % len(colors)],
                           edgecolor="black", linewidths=1.5)
                xs_all.append(mx)
                ys_all.append(my)

        _set_limits(ax, xs_all, ys_all)

        ax.legend(loc="upper right", fontsize=9,
                  frameon=True, facecolor="white", edgecolor="#ccc")

    fig.tight_layout()
    _mpl_canvas = FigureCanvasTkAgg(fig, master=parent)
    _mpl_canvas.draw()
    _mpl_canvas.get_tk_widget().pack(fill="both", expand=True)
