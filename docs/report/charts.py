import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import os
HERE=os.path.dirname(os.path.abspath(__file__))
R=os.environ.get("REPORTS_DIR", os.path.join(HERE,"..","Counselling-Unit-Support-Assistant","reports"))+os.sep   # folder with metrics.json, model_report.json, model_selection.json
M=json.load(open(R+"metrics.json")); MR=json.load(open(R+"model_report.json")); MS=json.load(open(R+"model_selection.json"))
TEAL="#11705F"; DARK="#2B2118"; CREAM="#FAF6EE"; RED="#B3261E"; AMB="#D98E04"; GREY="#6B7280"; LT="#E3F1EE"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#999","axes.titleweight":"bold"})
O=os.path.join(HERE,"figures")+os.sep
def save(n): plt.tight_layout(); plt.savefig(O+n,dpi=200,facecolor="white"); plt.close()

# 1 class distribution
cls=["booking","services","stress","crisis","other"]; cnt=[65,60,81,82,78]
fig,ax=plt.subplots(figsize=(6.4,3.4))
b=ax.bar(cls,cnt,color=[TEAL,TEAL,AMB,RED,GREY]); ax.bar_label(b,padding=2)
ax.set_ylabel("Messages"); ax.set_title("Training data: 366 messages, 5 classes\n(dashed line = brief minimum of 40 per class)",fontsize=10); ax.axhline(40,ls="--",c="#333",lw=1.2,zorder=0)
ax.set_ylim(0,95); save("class_dist.png")

# 2 confusion matrix
cm=np.array(M["holdout"]["confusion_matrix"]); 
fig,ax=plt.subplots(figsize=(5.2,4.4))
ax.imshow(cm,cmap="BuGn")
for i in range(5):
    for j in range(5):
        ax.text(j,i,cm[i,j],ha="center",va="center",color="white" if cm[i,j]>10 else DARK,fontsize=13,fontweight="bold" if i==j else None)
ax.set_xticks(range(5),cls,rotation=30); ax.set_yticks(range(5),cls); ax.set_xlabel("Predicted"); ax.set_ylabel("Actual")
ax.set_title("Confusion matrix (hold-out, n = 92)"); [s.set_visible(True) for s in ax.spines.values()]; save("confusion.png")

# 3 threshold sweep
sw=MR["sensitivity"]["sweep"]; th=[s["threshold"] for s in sw]
fig,ax=plt.subplots(figsize=(6.4,3.6))
ax.plot(th,[s["crisis_recall"]*100 for s in sw],"-o",c=RED,label="Crisis recall (model alone)")
ax.plot(th,[s["false_alarm"]*100 for s in sw],"-o",c=AMB,label="False-alarm rate")
ax.axvline(0.2485,ls="--",c=TEAL); ax.text(0.2485+0.012,40,"deployed\nthreshold 0.2485",color=TEAL,fontsize=8)
ax.set_xlabel("Crisis probability threshold"); ax.set_ylabel("%"); ax.set_title("Sensitivity: recall vs. false alarms (5-fold CV)"); ax.legend(fontsize=8,loc="center right"); save("threshold.png")

# 4 learning curve
lc=MR["learning_curve"]
fig,ax=plt.subplots(figsize=(6.0,3.4))
ax.plot([p["n_train"] for p in lc],[p["macro_f1"] for p in lc],"-o",c=TEAL,lw=2)
for p in lc: ax.annotate(f'{p["macro_f1"]:.2f}',(p["n_train"],p["macro_f1"]),textcoords="offset points",xytext=(0,8),ha="center",fontsize=9)
ax.set_ylim(0.45,0.9); ax.set_xlabel("Training messages"); ax.set_ylabel("Macro-F1"); ax.set_title("Learning curve: more data still helps"); save("learning.png")

# 5 model comparison
c=MS["candidates"]; names=["Naive Bayes","Logistic Regression"]; keys=["naive_bayes","logistic_regression"]
fig,ax=plt.subplots(figsize=(6.0,3.4)); x=np.arange(3); w=0.36
vals=lambda k:[c[k]["cv_accuracy"],c[k]["cv_macro_f1"],c[k]["cv_false_alarm_rate_two_layer"]]
for i,(k,n,col) in enumerate(zip(keys,names,[GREY,TEAL])):
    bb=ax.bar(x+(i-.5)*w,vals(k),w,label=n,color=col); ax.bar_label(bb,fmt="%.2f",padding=2,fontsize=9)
ax.set_xticks(x,["CV accuracy","CV macro-F1","False-alarm rate\n(lower is better)"]); ax.set_ylim(0,1); ax.legend(fontsize=9); ax.set_title("Model selection (5-fold cross-validation)"); save("models.png")

# 6 per-class
pc=M["holdout"]["per_class"]; fig,ax=plt.subplots(figsize=(6.6,3.5)); x=np.arange(5); w=.26
for i,(m,col) in enumerate(zip(["precision","recall","f1-score"],[TEAL,RED,AMB])):
    bb=ax.bar(x+(i-1)*w,[pc[k][m] for k in cls],w,label=m,color=col)
ax.set_xticks(x,cls); ax.set_ylim(0,1.12); ax.legend(ncol=3,fontsize=8,loc="upper center"); ax.set_title("Per-class metrics (hold-out)"); save("perclass.png")

# 7 layers
fig,ax=plt.subplots(figsize=(5.6,3.2))
b=ax.bar(["Keyword layer\nalone","Model layer\nalone","Both layers\n(deployed)"],[56,97,100],color=[AMB,TEAL,RED]); ax.bar_label(b,fmt="%d%%",padding=2)
ax.set_ylim(0,115); ax.set_ylabel("Crisis recall (%)"); ax.set_title("Crisis recall on the 36-message test set"); save("layers.png")

# 8 architecture diagram
def box(ax,x,y,w,h,t,fc=LT,ec=TEAL,fs=10,bold=False,tc=DARK):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.02,rounding_size=0.08",fc=fc,ec=ec,lw=1.6))
    ax.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=fs,color=tc,fontweight="bold" if bold else None)
def arr(ax,x1,y1,x2,y2,c=DARK):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",mutation_scale=14,lw=1.6,color=c))
fig,ax=plt.subplots(figsize=(10,5.4)); ax.set_xlim(0,10); ax.set_ylim(0,5.4); ax.axis("off")
box(ax,0.2,3.9,2.2,1.1,"Student\nBrowser\n(HTML / CSS / JS)",fc="#fff",bold=True)
box(ax,3.4,3.9,3.0,1.1,"Flask app  (app.py)\nroutes + REST API\nsession, CSRF, i18n",fc=TEAL,ec=TEAL,tc="white",bold=True)
box(ax,7.5,3.9,2.3,1.1,"Staff browser\n(login required)",fc="#fff",bold=True)
arr(ax,2.4,4.45,3.4,4.45); arr(ax,3.4,4.25,2.4,4.25); arr(ax,6.4,4.45,7.5,4.45); arr(ax,7.5,4.25,6.4,4.25)
box(ax,0.2,1.9,2.9,1.3,"core/text_clean.py\nArabic / English\nnormalisation",fs=9.5)
box(ax,3.4,1.9,3.0,1.3,"core/crisis.py (Layer 1)\nspecialist keywords\n+ typo tolerance",fc="#FBE9E7",ec=RED,fs=9.5)
box(ax,6.7,1.9,3.1,1.3,"core/model.py (Layer 2)\nTF-IDF + Logistic Regr.\nmodels/intent_model.joblib",fc="#FBE9E7",ec=RED,fs=9.5)
arr(ax,3.9,3.9,1.9,3.2); arr(ax,4.9,3.9,4.9,3.2); arr(ax,5.9,3.9,8.0,3.2)
box(ax,0.2,0.1,2.9,1.1,"core/content.py\ncore/articles.py\napproved replies, 12 articles",fs=9)
box(ax,3.4,0.1,3.0,1.1,"core/excel_db.py\ninstance/bookings.xlsx\n(no names, no chat text)",fc="#FFF4D6",ec=AMB,fs=9)
box(ax,6.7,0.1,3.1,1.1,"train.py / evaluate.py\nmodel_report.py\nreports/*.json, *.png",fs=9)
arr(ax,1.65,1.9,1.65,1.2); arr(ax,4.9,1.9,4.9,1.2); arr(ax,8.25,1.9,8.25,1.2)
ax.set_title("System architecture",fontweight="bold",loc="left"); save("architecture.png")

# 9 flow diagram
fig,ax=plt.subplots(figsize=(10,3.9)); ax.set_xlim(0,10); ax.set_ylim(0,3.9); ax.axis("off")
box(ax,0.1,1.5,1.5,0.9,"Student\nmessage",fc="#fff",bold=True)
box(ax,2.0,1.5,1.9,0.9,"1. Normalise\ntext",fs=10)
box(ax,4.3,1.5,2.1,0.9,"2. Crisis check\nkeywords OR\nP(crisis) ≥ 0.2485",fc="#FBE9E7",ec=RED,fs=9,bold=True)
box(ax,7.0,2.7,2.9,0.9,"CRISIS SCREEN\nchat locks, shows 16328,\nunit contacts, urgent booking",fc=RED,ec=RED,tc="white",fs=9,bold=True)
box(ax,7.0,1.5,2.9,0.9,"3. Intent: booking / services\n/ stress / other",fs=9)
box(ax,7.0,0.2,2.9,0.9,"4. Approved reply, booking form,\nor “please pick from the menu”",fs=9)
arr(ax,1.6,1.95,2.0,1.95); arr(ax,3.9,1.95,4.3,1.95)
arr(ax,6.4,2.2,7.0,3.15,c=RED); ax.text(6.35,2.95,"yes",color=RED,fontweight="bold")
arr(ax,6.4,1.95,7.0,1.95); ax.text(6.5,1.65,"no",fontweight="bold")
arr(ax,8.45,1.5,8.45,1.1)
ax.set_title("What happens to every message (crisis check is always first)",fontweight="bold",loc="left"); save("flow.png")
print("ok")
