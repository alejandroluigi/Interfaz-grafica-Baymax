import serial, time
import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.patches as patches
import numpy as np

# ====== IMAGEN BAYMAX ======
from PIL import Image, ImageTk

# ================== SERIAL ==================
PORT = "COM3"
BAUD = 9600

arduino = serial.Serial(PORT, BAUD, timeout=1)
time.sleep(2)

# ================== TK ==================
root = tk.Tk()
root.title("🤖 BIG HERO - BIOMEDICAL MONITOR")
root.geometry("1300x520")
root.configure(bg="#0b1020")

# ================== IMAGEN BIG HERO ==================
try:
    img = Image.open("baymax.png").resize((184,81))
    baymax = ImageTk.PhotoImage(img)
    lbl_img = tk.Label(root, image=baymax, bg="#0b1020")
    lbl_img.place(x=1160,y=20)
except:
    pass


# ================== PANEL DE DATOS ==================
panel=tk.Frame(root,bg="#141a33",bd=3,relief="groove")
panel.pack(side=tk.TOP,pady=5)

titulo=tk.Label(panel,text="📟 DATOS BIOMÉTRICOS EN TIEMPO REAL",
     bg="#141a33",fg="white",font=("Arial",14,"bold"))
titulo.grid(row=0,column=0,columnspan=3,pady=(5,8))

lbl_alt=tk.Label(panel,text="O Oxigenacion: -- %",
   fg="#4fc3f7",bg="#141a33",font=("Arial",18,"bold"))
lbl_pul=tk.Label(panel,text="❤️ PULSO: -- BPM",
   fg="red",bg="#141a33",font=("Arial",18,"bold"))
lbl_tmp=tk.Label(panel,text="🌡 TEMP: -- °C",
   fg="#4caf50",bg="#141a33",font=("Arial",18,"bold"))

lbl_alt.grid(row=1,column=0,padx=30,pady=5)
lbl_pul.grid(row=1,column=1,padx=30,pady=5)
lbl_tmp.grid(row=1,column=2,padx=30,pady=5)

# ================== FIGURA ==================
fig = Figure(figsize=(12,4), facecolor="#0b1020")
fig.subplots_adjust(wspace=0.35)

ax_alt = fig.add_subplot(131)
ax_ecg = fig.add_subplot(132)
ax_tmp = fig.add_subplot(133)

for ax in (ax_alt,ax_ecg,ax_tmp):
    ax.set_facecolor("#141a33")
    ax.tick_params(colors="white")
    for s in ax.spines.values(): s.set_color("white")

# ==================================================
# O Oxigeno
# ==================================================
ax_alt.set_title("Oxigeno (%)",color="white",fontsize=12)
ax_alt.set_xlim(0,1)
ax_alt.set_ylim(0,100)
ax_alt.set_xticks([])

ax_alt.add_patch(patches.Rectangle(
  (0.25,0),0.5,200,fill=False,ec="white",lw=2))

for y in range(0,201,20):
    ax_alt.text(0.05,y,f"{y}",
        color="gray",fontsize=7)

barra = ax_alt.bar(0.50,0,width=0.45,color="#4fc3f7")[0]

puntero = ax_alt.annotate("",
    xy=(0.85,0),xytext=(0.70,0),
    arrowprops=dict(arrowstyle="->",
    color="yellow",lw=2))

# ==================================================
# ❤️ ECG
# ==================================================
ax_ecg.set_title("PULSO ECG",color="red",fontsize=12)
ax_ecg.set_xlim(0,50)
ax_ecg.set_ylim(0,140)
ax_ecg.grid(True,ls="--",color="#2b335a")

x=list(range(50))
y=[70]*50

line_ecg, = ax_ecg.plot(x,y,color="red",lw=2)

ecg_x = np.linspace(0,1,50)
ecg_y = np.zeros(50)

fase = 0
bpm = 70

def ecg_wave(t):
    return (
        0.1*np.exp(-((t-0.2)/0.03)**2) +
        -0.15*np.exp(-((t-0.45)/0.02)**2) +
        1.0*np.exp(-((t-0.5)/0.01)**2) +
        -0.25*np.exp(-((t-0.55)/0.02)**2) +
        0.3*np.exp(-((t-0.75)/0.04)**2)
    )

# ==================================================
# 🌡 TERMOMETRO
# ==================================================
ax_tmp.set_title("TERMÓMETRO",color="white",fontsize=12)
ax_tmp.axis("off")
ax_tmp.set_xlim(0,6)
ax_tmp.set_ylim(30,45)

for t in range(34,42):
    ax_tmp.text(0.6,t,str(t),
    color="white",fontsize=8)

bulbo=patches.Circle((3,32),2.1,fill=False,ec="white",lw=2)
tubo=patches.Rectangle((2.4,32),1.2,11,fill=False,ec="white",lw=2)

ax_tmp.add_patch(bulbo)
ax_tmp.add_patch(tubo)

relleno_bulbo=patches.Circle((3,32),2,color="green")
relleno_tubo=patches.Rectangle((2.45,32),1.1,1,color="green")

ax_tmp.add_patch(relleno_bulbo)
ax_tmp.add_patch(relleno_tubo)

texto_temp=ax_tmp.text(
    3,44,"-- °C",
    color="white",ha="center",
    fontsize=13,weight="bold")

# ================== CANVAS ==================
canvas=FigureCanvasTkAgg(fig,root)
canvas.get_tk_widget().pack(fill=tk.BOTH,expand=True)

# ================== UPDATE ==================
def update():
    try:
        d=arduino.readline().decode().strip()
        if d.startswith("<") and d.endswith(">"):
            oxig,pul,tmp=map(float,d[1:-1].split(","))

            lbl_alt.config(text=f"O Oxigeno: {oxig:.1f} %")
            lbl_pul.config(text=f"❤️ PULSO: {pul:.1f} BPM")
            lbl_tmp.config(text=f"🌡 TEMP: {tmp:.1f} °C")

            barra.set_height(oxig)
            puntero.xy=(0.85,oxig)

            global bpm, fase, ecg_y

            bpm = pul
            periodo = 60 / bpm

            fase += 0.05
            if fase >= periodo:
                fase = 0

            ecg_val = ecg_wave(fase / periodo)

            ecg_y = np.roll(ecg_y, -1)
            ecg_y[-1] = ecg_val * 100 + 70

            line_ecg.set_ydata(ecg_y)

            if tmp<35:
                col="#1e88e5"
            elif tmp<38:
                col="#43a047"
            else:
                col="#e53935"

            relleno_tubo.set_height(tmp-32)
            relleno_tubo.set_color(col)
            relleno_bulbo.set_color(col)

            texto_temp.set_text(f"{tmp:.1f} °C")
            texto_temp.set_y(tmp+0.7)

            # ================= ALARMA ==================
            alerta = False

            if pul < 60 or pul > 100:
                alerta = True
            if tmp < 35 or tmp > 38.5:
                alerta = True
            if oxig < 95 or oxig > 100:
                alerta = True

            if alerta:
                root.configure(bg="#400000")
                root.bell()
            else:
                root.configure(bg="#0b1020")

            canvas.draw()
    except:
        pass

    root.after(150,update)

update()
root.mainloop()
arduino.close()
