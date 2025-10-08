import ctypes
import tkinter as tk
from tkinter import ttk
import win32gui
import win32process
import psutil

# Constantes da API do Windows
WDA_NONE = 0
WDA_EXCLUDEFROMCAPTURE = 0x11

# Função para aplicar/retirar a proteção
def set_affinity(hwnd, hide):
    affinity = WDA_EXCLUDEFROMCAPTURE if hide else WDA_NONE
    ctypes.windll.user32.SetWindowDisplayAffinity(hwnd, affinity)

# Função para listar janelas visíveis
def enum_windows():
    windows = []

    def callback(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd):
            tid, pid = win32process.GetWindowThreadProcessId(hwnd)
            try:
                proc = psutil.Process(pid)
                windows.append((hwnd, win32gui.GetWindowText(hwnd), proc.name()))
            except:
                pass
        return True

    win32gui.EnumWindows(callback, None)
    return windows

# Atualiza a lista de checkboxes
def update_windows():
    for widget in frame.winfo_children():
        widget.destroy()

    windows = enum_windows()
    for hwnd, title, proc_name in windows:
        var = tk.BooleanVar()
        var.set(False)
        cb = tk.Checkbutton(frame, text=f"{title} ({proc_name})", variable=var,
                            command=lambda h=hwnd, v=var: set_affinity(h, v.get()))
        cb.pack(anchor='w')

# GUI
root = tk.Tk()
root.title("Controle de Captura de Janelas")

canvas = tk.Canvas(root)
scrollbar = ttk.Scrollbar(root, orient="vertical", command=canvas.yview)
frame = ttk.Frame(canvas)

frame.bind(
    "<Configure>",
    lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")
    )
)

canvas.create_window((0, 0), window=frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Botão para atualizar a lista de janelas
update_btn = tk.Button(root, text="Atualizar Janelas", command=update_windows)
update_btn.pack(pady=5)

update_windows()
root.mainloop()