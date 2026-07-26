import tkinter as tk
from tkinter import messagebox

class KarateScoreboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Karate Scoreboard (Sportdata Lite Pro)")
        self.root.geometry("900x650")
        self.root.configure(bg="#2c3e50")

        # Переменные поединка
        self.default_time = 180  # 3 минуты по умолчанию
        self.time_left = self.default_time
        self.is_running = False
        
        self.score_ao = 0
        self.score_aka = 0
        
        self.senshu_player = None  # 'Ao', 'Aka' или None

        self.create_widgets()
        self.update_timer_display()

    def create_widgets(self):
        # --- НАСТРОЙКА ВРЕМЕНИ И ТАЙМЕР ---
        self.top_frame = tk.Frame(self.root, bg="#2c3e50")
        self.top_frame.pack(pady=10)

        # Панель изменения времени
        self.time_setter_frame = tk.Frame(self.top_frame, bg="#2c3e50")
        self.time_setter_frame.pack()

        tk.Label(self.time_setter_frame, text="Мин:", fg="white", bg="#2c3e50", font=("Helvetica", 10)).pack(side="left")
        self.entry_min = tk.Entry(self.time_setter_frame, width=3, font=("Helvetica", 12), justify="center")
        self.entry_min.insert(0, "03")
        self.entry_min.pack(side="left", padx=2)

        tk.Label(self.time_setter_frame, text="Сек:", fg="white", bg="#2c3e50", font=("Helvetica", 10)).pack(side="left")
        self.entry_sec = tk.Entry(self.time_setter_frame, width=3, font=("Helvetica", 12), justify="center")
        self.entry_sec.insert(0, "00")
        self.entry_sec.pack(side="left", padx=2)

        self.btn_set_time = tk.Button(self.time_setter_frame, text="Применить время", command=self.set_custom_time, bg="#34495e", fg="white", font=("Helvetica", 9))
        self.btn_set_time.pack(side="left", padx=5)

        # Дисплей таймера
        self.lbl_timer = tk.Label(self.top_frame, text="03:00", font=("Helvetica", 54, "bold"), fg="#f1c40f", bg="#2c3e50")
        self.lbl_timer.pack(pady=5)

        self.btn_timer = tk.Button(self.top_frame, text="СТАРТ", font=("Helvetica", 14, "bold"), command=self.toggle_timer, bg="#27ae60", fg="white", width=15)
        self.btn_timer.pack()

        # --- ИГРОКИ (АО / АКА) ---
        self.players_frame = tk.Frame(self.root, bg="#2c3e50")
        self.players_frame.pack(fill="both", expand=True, padx=20, pady=5)

        # Переменные для Checkbuttons (Нарушения)
        self.ao_penalties_vars = [tk.BooleanVar() for _ in range(5)]
        self.aka_penalties_vars = [tk.BooleanVar() for _ in range(5)]
        
        # Переменные для Senshu
        self.senshu_ao_var = tk.BooleanVar()
        self.senshu_aka_var = tk.BooleanVar()

        # ================= AO (СИНИЙ) =================
        self.frame_ao = tk.Frame(self.players_frame, bg="#2980b9", bd=5, relief="ridge")
        self.frame_ao.pack(side="left", fill="both", expand=True, padx=10, pady=5)

        tk.Label(self.frame_ao, text="AO (Синий)", font=("Helvetica", 22, "bold"), fg="white", bg="#2980b9").pack(pady=5)
        
        # Кнопка Senshu для АО
        self.chk_senshu_ao = tk.Checkbutton(self.frame_ao, text="SENSHU", variable=self.senshu_ao_var, 
                                            command=lambda: self.toggle_senshu('Ao'), font=("Helvetica", 12, "bold"), 
                                            fg="#f1c40f", bg="#2980b9", selectcolor="#2c3e50", activebackground="#2980b9", activeforeground="#f1c40f")
        self.chk_senshu_ao.pack()

        self.lbl_score_ao = tk.Label(self.frame_ao, text="0", font=("Helvetica", 72, "bold"), fg="white", bg="#2980b9")
        self.lbl_score_ao.pack()

        # Баллы ПЛЮС АО
        btn_ao_pts = tk.Frame(self.frame_ao, bg="#2980b9")
        btn_ao_pts.pack(pady=2)
        tk.Button(btn_ao_pts, text="+1 Yuko", font=("Helvetica", 10, "bold"), width=9, command=lambda: self.add_score('Ao', 1)).pack(side="left", padx=2)
        tk.Button(btn_ao_pts, text="+2 Waza", font=("Helvetica", 10, "bold"), width=9, command=lambda: self.add_score('Ao', 2)).pack(side="left", padx=2)
        tk.Button(btn_ao_pts, text="+3 Ippon", font=("Helvetica", 10, "bold"), width=9, command=lambda: self.add_score('Ao', 3)).pack(side="left", padx=2)

        # Баллы МИНУС АО
        btn_ao_minus = tk.Frame(self.frame_ao, bg="#2980b9")
        btn_ao_minus.pack(pady=2)
        tk.Button(btn_ao_minus, text="-1 Yuko", bg="#34495e", fg="white", width=9, command=lambda: self.add_score('Ao', -1)).pack(side="left", padx=2)
        tk.Button(btn_ao_minus, text="-2 Waza", bg="#34495e", fg="white", width=9, command=lambda: self.add_score('Ao', -2)).pack(side="left", padx=2)
        tk.Button(btn_ao_minus, text="-3 Ippon", bg="#34495e", fg="white", width=9, command=lambda: self.add_score('Ao', -3)).pack(side="left", padx=2)

        # Нарушения АО (5 Чекбоксов)
        tk.Label(self.frame_ao, text="Нарушения (Chui / Hansoku):", font=("Helvetica", 12, "bold"), fg="white", bg="#2980b9").pack(pady=(15, 2))
        ao_cb_frame = tk.Frame(self.frame_ao, bg="#2980b9")
        ao_cb_frame.pack()
        for i in range(5):
            cb = tk.Checkbutton(ao_cb_frame, text=f"C{i+1}" if i < 4 else "H", variable=self.ao_penalties_vars[i],
                                command=lambda: self.check_penalties('Ao'), bg="#2980b9", fg="white", 
                                selectcolor="#2c3e50", font=("Helvetica", 10, "bold"), activebackground="#2980b9", activeforeground="white")
            cb.pack(side="left", padx=4)


        # ================= AKA (КРАСНЫЙ) =================
        self.frame_aka = tk.Frame(self.players_frame, bg="#c0392b", bd=5, relief="ridge")
        self.frame_aka.pack(side="right", fill="both", expand=True, padx=10, pady=5)

        tk.Label(self.frame_aka, text="AKA (Красный)", font=("Helvetica", 22, "bold"), fg="white", bg="#c0392b").pack(pady=5)
        
        # Кнопка Senshu для АКА
        self.chk_senshu_aka = tk.Checkbutton(self.frame_aka, text="SENSHU", variable=self.senshu_aka_var, 
                                             command=lambda: self.toggle_senshu('Aka'), font=("Helvetica", 12, "bold"), 
                                             fg="#f1c40f", bg="#c0392b", selectcolor="#2c3e50", activebackground="#c0392b", activeforeground="#f1c40f")
        self.chk_senshu_aka.pack()

        self.lbl_score_aka = tk.Label(self.frame_aka, text="0", font=("Helvetica", 72, "bold"), fg="white", bg="#c0392b")
        self.lbl_score_aka.pack()

        # Баллы ПЛЮС АКА
        btn_aka_pts = tk.Frame(self.frame_aka, bg="#c0392b")
        btn_aka_pts.pack(pady=2)
        tk.Button(btn_aka_pts, text="+1 Yuko", font=("Helvetica", 10, "bold"), width=9, command=lambda: self.add_score('Aka', 1)).pack(side="left", padx=2)
        tk.Button(btn_aka_pts, text="+2 Waza", font=("Helvetica", 10, "bold"), width=9, command=lambda: self.add_score('Aka', 2)).pack(side="left", padx=2)
        tk.Button(btn_aka_pts, text="+3 Ippon", font=("Helvetica", 10, "bold"), width=9, command=lambda: self.add_score('Aka', 3)).pack(side="left", padx=2)

        # Баллы МИНУС АКА
        btn_aka_minus = tk.Frame(self.frame_aka, bg="#c0392b")
        btn_aka_minus.pack(pady=2)
        tk.Button(btn_aka_minus, text="-1 Yuko", bg="#34495e", fg="white", width=9, command=lambda: self.add_score('Aka', -1)).pack(side="left", padx=2)
        tk.Button(btn_aka_minus, text="-2 Waza", bg="#34495e", fg="white", width=9, command=lambda: self.add_score('Aka', -2)).pack(side="left", padx=2)
        tk.Button(btn_aka_minus, text="-3 Ippon", bg="#34495e", fg="white", width=9, command=lambda: self.add_score('Aka', -3)).pack(side="left", padx=2)

        # Нарушения АКА (5 Чекбоксов)
        tk.Label(self.frame_aka, text="Нарушения (Chui / Hansoku):", font=("Helvetica", 12, "bold"), fg="white", bg="#c0392b").pack(pady=(15, 2))
        aka_cb_frame = tk.Frame(self.frame_aka, bg="#c0392b")
        aka_cb_frame.pack()
        for i in range(5):
            cb = tk.Checkbutton(aka_cb_frame, text=f"C{i+1}" if i < 4 else "H", variable=self.aka_penalties_vars[i],
                                command=lambda: self.check_penalties('Aka'), bg="#c0392b", fg="white", 
                                selectcolor="#2c3e50", font=("Helvetica", 10, "bold"), activebackground="#c0392b", activeforeground="white")
            cb.pack(side="left", padx=4)

        # --- СБРОС ---
        tk.Button(self.root, text="Сбросить бой", font=("Helvetica", 12, "bold"), command=self.reset_match, bg="#7f8c8d", fg="white", width=20).pack(pady=15)

    # --- УПРАВЛЕНИЕ ВРЕМЕНЕМ ---
    def set_custom_time(self):
        try:
            minutes = int(self.entry_min.get())
            seconds = int(self.entry_sec.get())
            if minutes < 0 or seconds < 0 or seconds >= 60:
                raise ValueError
            self.default_time = minutes * 60 + seconds
            if not self.is_running:
                self.time_left = self.default_time
                self.update_timer_display()
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное время (Мин >= 0, Сек от 0 до 59)")

    def toggle_timer(self):
        if self.is_running:
            self.is_running = False
            self.btn_timer.config(bg="#27ae60", text="СТАРТ")
        else:
            self.is_running = True
            self.btn_timer.config(bg="#e74c3c", text="СТОП")
            self.run_timer()

    def run_timer(self):
        if self.is_running and self.time_left > 0:
            self.time_left -= 1
            self.update_timer_display()
            self.root.after(1000, self.run_timer)
        elif self.time_left == 0 and self.is_running:
            self.is_running = False
            self.btn_timer.config(bg="#27ae60", text="СТАРТ")
            self.determine_winner_at_timeout()

    def update_timer_display(self):
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        self.lbl_timer.config(text=f"{minutes:02d}:{seconds:02d}")

    # --- ЛОГИКА БАЛЛОВ ---
    def add_score(self, player, points):
        if player == 'Ao':
            self.score_ao = max(0, self.score_ao + points)
            self.lbl_score_ao.config(text=str(self.score_ao))
        else:
            self.score_aka = max(0, self.score_aka + points)
            self.lbl_score_aka.config(text=str(self.score_aka))
        self.check_8_points_difference()

    def check_8_points_difference(self):
        if abs(self.score_ao - self.score_aka) >= 8:
            self.is_running = False
            self.btn_timer.config(bg="#27ae60", text="СТАРТ")
            winner = "AO (Синий)" if self.score_ao > self.score_aka else "AKA (Красный)"
            messagebox.showinfo("Досрочная победа", f"Разница в 8 баллов! Победитель: {winner}")

    # --- ЛОГИКА SENSHU ---
    def toggle_senshu(self, player):
        if player == 'Ao':
            if self.senshu_ao_var.get():
                self.senshu_aka_var.set(False)
                self.senshu_player = 'Ao'
            else:
                self.senshu_player = None
        else:
            if self.senshu_aka_var.get():
                self.senshu_ao_var.set(False)
                self.senshu_player = 'Aka'
            else:
                self.senshu_player = None

    # --- ЛОГИКА НАРУШЕНИЙ ---
    def check_penalties(self, player):
        vars_list = self.ao_penalties_vars if player == 'Ao' else self.aka_penalties_vars
        
        # Подсчитываем сколько галочек выставлено
        checked_count = sum(1 for v in vars_list if v.get())
        
        # Если активирован последний чекбокс (5-й, индекс 4), то это автоматический Хансоку
        if vars_list[4].get() or checked_count == 5:
            self.is_running = False
            self.btn_timer.config(bg="#27ae60", text="СТАРТ")
            opponent = "AKA (Красный)" if player == 'Ao' else "AO (Синий)"
            
            # Принудительно выставляем все галочки до конца для наглядности дисквалификации
            for v in vars_list:
                v.set(True)
                
            messagebox.showwarning("Дисквалификация", f"{player.upper()} получил Хансоку (5 нарушений)! Победитель {opponent}.")

    # --- ОПРЕДЕЛЕНИЕ ПОБЕДИТЕЛЯ ПО ИСТЕЧЕНИИ ВРЕМЕНИ ---
    def determine_winner_at_timeout(self):
        if self.score_ao > self.score_aka:
            messagebox.showinfo("Конец боя", f"Время истекло! Победитель: AO (Синий)\nСчет: {self.score_ao}:{self.score_aka}")
        elif self.score_aka > self.score_ao:
            messagebox.showinfo("Конец боя", f"Время истекло! Победитель: AKA (Красный)\nСчет: {self.score_aka}:{self.score_ao}")
        else:
            # Если баллы равны, проверяем преимущество Senshu
            if self.senshu_player == 'Ao':
                messagebox.showinfo("Конец боя", f"Ничья по баллам ({self.score_ao}:{self.score_aka})!\nПобедитель по Senshu: AO (Синий)")
            elif self.senshu_player == 'Aka':
                messagebox.showinfo("Конец боя", f"Ничья по баллам ({self.score_aka}:{self.score_ao})!\nПобедитель по Senshu: AKA (Красный)")
            else:
                messagebox.showinfo("Конец боя", f"Ничья ({self.score_ao}:{self.score_aka})!\nSenshu отсутствует. Победителя определяют судьи (Hantei).")

    # --- СБРОС МАТЧА ---
    def reset_match(self):
        self.is_running = False
        self.time_left = self.default_time
        self.score_ao = 0
        self.score_aka = 0
        self.senshu_player = None
        
        self.lbl_score_ao.config(text="0")
        self.lbl_score_aka.config(text="0")
        
        self.senshu_ao_var.set(False)
        self.senshu_aka_var.set(False)
        
        for v in self.ao_penalties_vars:
            v.set(False)
        for v in self.aka_penalties_vars:
            v.set(False)
            
        self.btn_timer.config(bg="#27ae60", text="СТАРТ")
        self.update_timer_display()

if __name__ == "__main__":
    root = tk.Tk()
    app = KarateScoreboard(root)
    root.mainloop()