# todo_gui_ctk.py
# Moderne To-Do app met customtkinter (donkerblauw thema + afgeronde hoeken)
import os
import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox

TASKS_FILE = "taskfile.txt"

# ---------- opslag ----------
def load_tasks():
    tasks = []
    try:
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            tasks = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        pass
    return tasks

def save_tasks(tasks):
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        for t in tasks:
            f.write(t + "\n")

# ---------- app ----------
class TodoApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Thema & venster
        ctk.set_appearance_mode("dark")           # "light" of "dark"
        ctk.set_default_color_theme("blue")

        self.title("To-Do Lijst")
        self.geometry("720x520")
        self.minsize(620, 440)

        # Kleuren (donkerblauw palette)
        self.bg_main = "#0A1E3F"       # hoofdachtergrond
        self.bg_panel = "#102654"      # panel/list achtergrond
        self.btn_color = "#1E3D7C"     # knoppen
        self.btn_hover = "#2C53A5"
        self.ok_color = "#2E8B57"      # opslaan/positief
        self.ok_hover = "#3FA36C"

        # Venster-achtergrond
        self.configure(fg_color=self.bg_main)

        # Icoon proberen (logo.ico / logo.png in dezelfde map)
        self._set_icon()

        # Data
        self.tasks = load_tasks()

        # UI
        self._build_ui()
        self._refresh_listbox()

        # Sneltoetsen
        self.bind("<Return>", lambda e: self.add_task())
        self.bind("<Delete>", lambda e: self.delete_task())

    # --------- icoon ----------
    def _set_icon(self):
        try:
            if os.path.exists("logo.ico"):
                self.iconbitmap("logo.ico")
            elif os.path.exists("logo.png"):
                png = tk.PhotoImage(file="logo.png")
                self.iconphoto(True, png)
        except Exception:
            pass

    # --------- UI ----------
    def _build_ui(self):
        # Top: invoer + toevoegen
        top = ctk.CTkFrame(self, fg_color=self.bg_main)
        top.pack(fill="x", padx=14, pady=(14, 8))

        self.entry = ctk.CTkEntry(
            top, placeholder_text="Nieuwe task...",
            corner_radius=12, height=36
        )
        self.entry.pack(side="left", fill="x", expand=True)

        self.btn_add = ctk.CTkButton(
            top, text="Toevoegen", command=self.add_task,
            corner_radius=12, height=36,
            fg_color=self.btn_color, hover_color=self.btn_hover
        )
        self.btn_add.pack(side="left", padx=(10, 0))

        # Middle: lijst
        middle = ctk.CTkFrame(self, fg_color=self.bg_main)
        middle.pack(fill="both", expand=True, padx=14, pady=8)

        list_frame = ctk.CTkFrame(middle, fg_color=self.bg_panel, corner_radius=16)
        list_frame.pack(fill="both", expand=True)

        self.listbox = tk.Listbox(
            list_frame,
            font=("Segoe UI", 11),
            activestyle="dotbox",
            bg=self.bg_panel,
            fg="white",
            highlightthickness=0,
            selectbackground="#1E90FF",
            selectforeground="white",
            bd=0
        )
        self.listbox.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)

        scroll = tk.Scrollbar(list_frame, command=self.listbox.yview)
        scroll.pack(side="right", fill="y", padx=10, pady=10)
        self.listbox.config(yscrollcommand=scroll.set)

        # Contextmenu (rechtsklik)
        self.menu = tk.Menu(self, tearoff=0)
        self.menu.add_command(label="Markeer als klaar", command=self.complete_task)
        self.menu.add_command(label="Markeer als niet klaar", command=self.uncomplete_task)
        self.menu.add_command(label="Bewerken", command=self.edit_task)
        self.menu.add_separator()
        self.menu.add_command(label="Verwijderen", command=self.delete_task)
        self.listbox.bind("<Button-3>", self._show_context_menu)   # Win/Linux
        self.listbox.bind("<Control-1>", self._show_context_menu)  # macOS alternatief

        # Bottom: acties
        bottom = ctk.CTkFrame(self, fg_color=self.bg_main)
        bottom.pack(fill="x", padx=14, pady=(8, 14))

        self.btn_done = ctk.CTkButton(
            bottom, text="Markeer als klaar", command=self.complete_task,
            corner_radius=12, fg_color=self.btn_color, hover_color=self.btn_hover
        )
        self.btn_done.pack(side="left", padx=(0, 5))

        self.btn_undone = ctk.CTkButton(
            bottom, text="Markeer als niet klaar", command=self.uncomplete_task,
            corner_radius=12, fg_color=self.btn_color, hover_color=self.btn_hover
        )
        self.btn_undone.pack(side="left", padx=(0, 5))

        self.btn_edit = ctk.CTkButton(
            bottom, text="Bewerken", command=self.edit_task,
            corner_radius=12, fg_color=self.btn_color, hover_color=self.btn_hover
        )
        self.btn_edit.pack(side="left", padx=5)

        self.btn_delete = ctk.CTkButton(
            bottom, text="Verwijderen", command=self.delete_task,
            corner_radius=12, fg_color=self.btn_color, hover_color=self.btn_hover
        )
        self.btn_delete.pack(side="left")

        self.btn_save = ctk.CTkButton(
            bottom, text="Opslaan", command=self.save_now,
            corner_radius=12, fg_color=self.ok_color, hover_color=self.ok_hover
        )
        self.btn_save.pack(side="right")

    # --------- helpers ----------
    def _show_context_menu(self, event):
        try:
            index = self.listbox.nearest(event.y)
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(index)
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def _refresh_listbox(self):
        self.listbox.delete(0, tk.END)
        for i, t in enumerate(self.tasks, start=1):
            self.listbox.insert(tk.END, f"{i}. {t}")

    def _selected_index(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Geen selectie", "Selecteer eerst een task.")
            return None
        return sel[0]

    # --------- acties ----------
    def add_task(self):
        text = self.entry.get().strip()
        if not text:
            messagebox.showinfo("Leeg", "Lege task wordt niet toegevoegd.")
            return
        self.tasks.append(text)
        self.entry.delete(0, tk.END)
        save_tasks(self.tasks)
        self._refresh_listbox()

    def complete_task(self):
        idx = self._selected_index()
        if idx is None:
            return
        t = self.tasks[idx]
        if not t.endswith(" ✅"):
            self.tasks[idx] = t + " ✅"
            save_tasks(self.tasks)
            self._refresh_listbox()

    def uncomplete_task(self):
        idx = self._selected_index()
        if idx is None:
            return
        t = self.tasks[idx]
        if t.endswith(" ✅"):
            self.tasks[idx] = t[:-2] if t.endswith(" ✅") else t
            save_tasks(self.tasks)
            self._refresh_listbox()

    def edit_task(self):
        idx = self._selected_index()
        if idx is None:
            return
        current = self.tasks[idx].replace(" ✅", "")
        dlg = ctk.CTkInputDialog(text="Wijzig de task:", title="Task bewerken")
        # placeholder vooraf invullen
        dlg._entry.delete(0, tk.END)
        dlg._entry.insert(0, current)
        new_text = dlg.get_input()
        if new_text is None:
            return
        new_text = new_text.strip()
        if new_text:
            had_check = self.tasks[idx].endswith(" ✅")
            self.tasks[idx] = new_text + (" ✅" if had_check else "")
            save_tasks(self.tasks)
            self._refresh_listbox()

    def delete_task(self):
        idx = self._selected_index()
        if idx is None:
            return
        t = self.tasks[idx]
        if messagebox.askyesno("Verwijderen", f"Task verwijderen?\n\n{t}"):
            self.tasks.pop(idx)
            save_tasks(self.tasks)
            self._refresh_listbox()

    def save_now(self):
        save_tasks(self.tasks)
        messagebox.showinfo("Opgeslagen", "Taken zijn opgeslagen.")

# ---------- run ----------
if __name__ == "__main__":
    app = TodoApp()
    app.mainloop()
