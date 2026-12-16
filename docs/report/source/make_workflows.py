"""Draws the workflow diagrams used in the report and the slides (python make_workflows.py)."""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "figures") + os.sep
TEAL, RED, AMB, INK, LT, PINK, YEL = "#11705F", "#B3261E", "#D98E04", "#2B2118", "#E3F1EE", "#FBE9E7", "#FFF3D6"

def box(ax, x, y, w, h, text, fc=LT, ec=TEAL, fs=9.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK, weight="bold" if bold else "normal", wrap=True)

def arrow(ax, a, b, color=INK, rad=0.0, label=None):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, lw=1.4, color=color, connectionstyle=f"arc3,rad={rad}"))
    if label: ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.12, label, ha="center", fontsize=8.5, color=color, weight="bold")

def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off"); return fig, ax

# ---------------------------------------------------------------- student workflow
fig, ax = canvas(11, 6.7)
steps = [("1 Home\nwhat the assistant is,\nred emergency bar", LT), ("2 Chat\nmenu button or\nfree text (AR / EN)", LT), ("3 Crisis check\nkeywords OR model\non every message", YEL),
         ("4 Answer\napproved reply,\narticle or menu", LT)]
for i, (t, fc) in enumerate(steps):
    box(ax, 0.3 + i * 2.7, 3.6, 2.2, 1.25, t, fc=fc)
    if i: arrow(ax, (0.3 + i * 2.7 - 0.5, 4.22), (0.3 + i * 2.7, 4.22))
box(ax, 0.3 + 3 * 2.7, 1.7, 2.2, 1.2, "5 Booking form\ncalendar, time,\ncontact method", fc=LT)
box(ax, 0.3 + 2 * 2.7, 1.7, 2.2, 1.2, "6 Contact box\nphone / WhatsApp / e-mail\nvalidated twice", fc=LT)
box(ax, 0.3 + 1 * 2.7, 1.7, 2.2, 1.2, "7 Booking ID\nshown to the student\n(no name asked)", fc=LT)
box(ax, 0.3, 1.7, 2.2, 1.2, "8 Leave\nclose the page;\nnothing else is kept", fc=LT)
arrow(ax, (9.6, 3.6), (9.6, 2.9)); arrow(ax, (8.9 - 0.2, 2.3), (7.9 + 0.0, 2.3)); arrow(ax, (6.2 - 0.2, 2.3), (5.2 + 0.0, 2.3)); arrow(ax, (3.5 - 0.2, 2.3), (2.5, 2.3))
box(ax, 4.1, 5.35, 5.4, 0.95, "CRISIS?  chat locks, hotline 16328 + unit contacts,\n'I'm safe' returns to the chat", fc=PINK, ec=RED, fs=9.5, bold=True)
arrow(ax, (6.8, 4.85), (6.8, 5.35), color=RED, label="yes")
fig.savefig(OUT + "workflow_student.png", dpi=170, bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- staff workflow
fig, ax = canvas(11, 4.2)
items = [("1 Login\n/staff/login\nuser + password\n(CSRF, 5-try lock)", LT), ("2 Dashboard\nKPIs, bookings table,\ncharts (counts only)", LT), ("3 Update status\nnew / confirmed /\ndone / cancelled", LT), ("4 AI test bench\ntype a message, see both\nlayers decide", LT)]
for i, (t, fc) in enumerate(items):
    box(ax, 0.3 + i * 2.7, 2.2, 2.3, 1.5, t, fc=fc)
    if i: arrow(ax, (0.3 + i * 2.7 - 0.4, 2.95), (0.3 + i * 2.7, 2.95))
box(ax, 3.0, 0.3, 2.5, 1.2, "5 Evaluation page\nmetrics, confusion matrix,\ncrisis gate, 5 models", fc=LT)
box(ax, 5.7, 0.3, 2.5, 1.2, "6 Logout\nsession cleared,\nlanguage kept", fc=LT)
arrow(ax, (8.0, 2.2), (5.5, 1.5), rad=-0.1); arrow(ax, (5.5, 0.9), (5.7, 0.9))
ax.text(9.7, 0.9, "No names and no chat text exist\nin the data staff can see.", ha="center", fontsize=9.5, color=RED, weight="bold")
fig.savefig(OUT + "workflow_staff.png", dpi=170, bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- crisis workflow
fig, ax = canvas(11, 5.2)
box(ax, 0.2, 3.3, 2.1, 1.1, "Student message", fc="white")
box(ax, 2.8, 3.3, 2.1, 1.1, "Normalise text", fc=LT)
box(ax, 5.4, 4.0, 2.4, 0.9, "Layer 1\nspecialist keywords", fc=YEL, ec=AMB)
box(ax, 5.4, 2.8, 2.4, 0.95, "Layer 2\nP(crisis) >= 0.0538\n(2 or more words)", fc=YEL, ec=AMB)
box(ax, 8.3, 3.2, 2.4, 1.2, "keyword OR model", fc=PINK, ec=RED, bold=True)
arrow(ax, (2.3, 3.85), (2.8, 3.85)); arrow(ax, (4.9, 3.85), (5.4, 4.45)); arrow(ax, (4.9, 3.85), (5.4, 3.3))
arrow(ax, (7.8, 4.45), (8.3, 4.0)); arrow(ax, (7.8, 3.3), (8.3, 3.6))
box(ax, 8.3, 1.2, 2.4, 1.2, "CRISIS SCREEN\nchat locks\nhotline 16328", fc=PINK, ec=RED, bold=True)
box(ax, 5.4, 1.2, 2.4, 1.2, "Normal conversation\n(intent, booking,\narticles)", fc=LT)
arrow(ax, (9.5, 3.2), (9.5, 2.4), color=RED, label="yes"); arrow(ax, (8.6, 3.2), (7.8, 2.3), label="no")
box(ax, 0.6, 0.15, 10.0, 0.65, "While the crisis flag is set the normal conversation cannot run; 'I'm safe' clears it; only the count of crisis screens is stored.", fc="white", ec="#999", fs=9)
fig.savefig(OUT + "workflow_crisis.png", dpi=170, bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- evolution timeline
fig, ax = canvas(11, 3.3)
ax.plot([0.5, 10.5], [1.5, 1.5], color=TEAL, lw=3)
vs = [("v1", "15 Nov", "Flask app, NB vs LR,\ncrisis gate, Excel"), ("v2", "16 Nov", "AI test bench,\nmodel docs"), ("v3", "2 Dec", "UI v3 (AR/EN, light/dark)\n12 articles, 13 tests"),
      ("v4", "12 Dec", "200k generated rows,\nthreshold 0.0533"), ("v5", "12 Dec", "Sage design,\nSTART_HERE.py"), ("v6", "13 Dec", "calendar booking,\n18 articles, 5 models")]
for i, (v, d, t) in enumerate(vs):
    x = 1.1 + i * 1.78
    ax.add_patch(plt.Circle((x, 1.5), 0.2, fc=TEAL, ec="white", lw=2)); ax.text(x, 1.5, v, color="white", ha="center", va="center", fontsize=8, weight="bold")
    ax.text(x, 2.0 if i % 2 == 0 else 0.95, d, ha="center", fontsize=9, weight="bold", color=INK, va="bottom" if i % 2 == 0 else "top")
    ax.text(x, 2.5 if i % 2 == 0 else 0.45, t, ha="center", fontsize=8.2, color="#444", va="bottom" if i % 2 == 0 else "top")
fig.savefig(OUT + "evolution.png", dpi=170, bbox_inches="tight"); plt.close(fig)
print("ok")
