import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
import os

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class ExifAnalyzerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("EXIF Analyzer PRO")
        self.geometry("1000x750")
        self.minsize(900, 600)
        
        self.current_lang = "RU"
        self.current_image_path = None
        
        # Списки тегов для сортировки по категориям
        self.cat_device = ['Make', 'Model', 'Software', 'Orientation', 'DateTime', 'HostComputer', 'XResolution', 'YResolution', 'ResolutionUnit']
        self.cat_exposure = ['ExposureTime', 'FNumber', 'ISOSpeedRatings', 'FocalLength', 'Flash', 'ExposureProgram', 'WhiteBalance', 'BrightnessValue', 'MaxApertureValue']
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self.setup_ui()
        self.apply_theme_to_ttk("Dark") # Применяем стили для стандартных компонентов
        
    def setup_ui(self):
        # ================= БОКОВАЯ ПАНЕЛЬ =================
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(4, weight=1)
        
        self.lbl_settings = ctk.CTkLabel(self.sidebar, text="НАСТРОЙКИ", font=ctk.CTkFont(size=18, weight="bold"))
        self.lbl_settings.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.lbl_theme = ctk.CTkLabel(self.sidebar, text="Тема оформления", anchor="w")
        self.lbl_theme.grid(row=1, column=0, padx=20, pady=(10, 0), sticky="w")
        self.combo_theme = ctk.CTkOptionMenu(self.sidebar, values=["Dark", "Light"], command=self.change_theme)
        self.combo_theme.grid(row=2, column=0, padx=20, pady=(5, 10), sticky="ew")
        
        self.preview_frame = ctk.CTkFrame(self.sidebar, width=200, height=200, corner_radius=10)
        self.preview_frame.grid(row=5, column=0, padx=20, pady=20)
        self.preview_frame.grid_propagate(False)
        
        self.lbl_preview = ctk.CTkLabel(self.preview_frame, text="Нет фото", text_color="gray")
        self.lbl_preview.place(relx=0.5, rely=0.5, anchor="center")
        
        self.btn_select = ctk.CTkButton(self.sidebar, text="Выбрать фото", height=40, font=ctk.CTkFont(weight="bold"), command=self.load_file)
        self.btn_select.grid(row=6, column=0, padx=20, pady=(10, 10), sticky="ew")
        
        self.btn_save = ctk.CTkButton(self.sidebar, text="Сохранить данные", height=40, fg_color="transparent", border_width=2, state="disabled", command=self.save_data)
        self.btn_save.grid(row=7, column=0, padx=20, pady=(0, 20), sticky="ew")

        # ================= РАБОЧАЯ ЗОНА (С разделителем) =================
        self.main_frame = ctk.CTkFrame(self, corner_radius=10, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)

        # PanedWindow позволяет тянуть границу между верхней и нижней областью
        self.paned_window = tk.PanedWindow(self.main_frame, orient=tk.VERTICAL, bd=0, sashwidth=8)
        self.paned_window.grid(row=0, column=0, sticky="nsew")

        # --- ВЕРХНЯЯ ЧАСТЬ: МЕТАДАННЫЕ ---
        self.top_pane = ctk.CTkFrame(self.paned_window, fg_color="transparent")
        self.paned_window.add(self.top_pane, minsize=250)
        
        self.lbl_meta_title = ctk.CTkLabel(self.top_pane, text="МЕТАДАННЫЕ (можно разворачивать)", font=ctk.CTkFont(size=16, weight="bold"))
        self.lbl_meta_title.pack(anchor="w", pady=(0, 5))
        
        # Дерево (Treeview)
        self.tree_frame = ctk.CTkFrame(self.top_pane, corner_radius=10)
        self.tree_frame.pack(fill=tk.BOTH, expand=True)
        
        self.tree = ttk.Treeview(self.tree_frame, columns=("Value",), selectmode="none")
        self.tree.heading("#0", text="Свойство", anchor="w")
        self.tree.heading("Value", text="Значение", anchor="w")
        self.tree.column("#0", width=200, minwidth=150)
        self.tree.column("Value", width=400, minwidth=200)
        
        # Скроллбар для дерева
        self.scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        # --- НИЖНЯЯ ЧАСТЬ: ИСТОРИЯ ---
        self.bottom_pane = ctk.CTkFrame(self.paned_window, fg_color="transparent")
        self.paned_window.add(self.bottom_pane, minsize=100)
        
        self.lbl_history = ctk.CTkLabel(self.bottom_pane, text="История загрузок:", font=ctk.CTkFont(size=14, weight="bold"))
        self.lbl_history.pack(anchor="w", pady=(10, 5))
        
        self.text_history = ctk.CTkTextbox(self.bottom_pane, font=ctk.CTkFont(family="Consolas", size=12), corner_radius=10, text_color="gray")
        self.text_history.pack(fill=tk.BOTH, expand=True)
        self.text_history.configure(state="disabled")

    def apply_theme_to_ttk(self, theme_name):
        """Настраивает цвета стандартных виджетов под темную/светлую тему"""
        style = ttk.Style(self)
        style.theme_use("default")
        
        # Определяем цвета в зависимости от темы
        if theme_name == "Dark":
            bg_color = "#2b2b2b"  # Фон окна и панели
            fg_color = "#ffffff"  # Цвет текста
            field_bg = "#1e1e1e" # Фон полей ввода данных (само дерево)
            sash_color = "#1f1f1f" # Цвет разделителя
            
            # --- ЦВЕТА ДЛЯ ИСПРАВЛЕНИЯ БАГА (Темная тема) ---
            active_bg = "#3a3a3a"  # Фон строки при наведении
            active_fg = "#ffffff"  # Цвет текста при наведении
            
        else: # Тема Light
            bg_color = "#f0f0f0"
            fg_color = "#000000"
            field_bg = "#ffffff"
            sash_color = "#d9d9d9"
            
            # --- ЦВЕТА ДЛЯ ИСПРАВЛЕНИЯ БАГА (Светлая тема) ---
            active_bg = "#e0e0e0"  
            active_fg = "#000000"

        # Стилизация дерева (основная часть)
        style.configure("Treeview", 
                        background=field_bg, 
                        foreground=fg_color, 
                        fieldbackground=field_bg, 
                        borderwidth=0, 
                        font=("Consolas", 11),
                        # Убираем все тени и границы, которые могут быть
                        relief="flat")
                        
        # Стилизация заголовков таблицы
        style.configure("Treeview.Heading", 
                        background=bg_color, 
                        foreground=fg_color, 
                        font=("Arial", 11, "bold"),
                        relief="flat",
                        borderwidth=1)
                        
        # --- ВОТ ИСПРАВЛЕНИЕ БАГА ---
        # Мы явно указываем цвета для состояния 'active' (наведение)
        style.map("Treeview", 
                  # Цвет фона: активный, выбранный, и по умолчанию (active_bg)
                  background=[('selected', active_bg), ('active', active_bg)],
                  # Цвет текста: активный, выбранный, и по умолчанию
                  foreground=[('selected', active_fg), ('active', active_fg)])
        
        # Стилизация ползунка изменения размера (PanedWindow)
        self.paned_window.configure(bg=sash_color)

    def change_theme(self, new_theme: str):
        ctk.set_appearance_mode(new_theme)
        self.apply_theme_to_ttk(new_theme)

    def load_file(self):
        filepath = filedialog.askopenfilename(
            filetypes=(("Images", "*.jpg *.jpeg *.png *.tif *.tiff"), ("All files", "*.*"))
        )
        if filepath:
            self.current_image_path = filepath
            self.update_preview(filepath)
            self.add_to_history(filepath)
            self.extract_and_display(filepath)
            self.btn_save.configure(state="normal", fg_color=["#3B8ED0", "#1F6AA5"], text_color=["white", "white"])

    def update_preview(self, filepath):
        try:
            my_image = ctk.CTkImage(light_image=Image.open(filepath), dark_image=Image.open(filepath), size=(180, 180))
            self.lbl_preview.configure(image=my_image, text="")
        except Exception:
            self.lbl_preview.configure(image='', text="Ошибка превью")

    def add_to_history(self, filepath):
        filename = os.path.basename(filepath)
        self.text_history.configure(state="normal")
        self.text_history.insert("0.0", f"[+] {filename} -> {filepath}\n")
        self.text_history.configure(state="disabled")

    def extract_and_display(self, image_path):
        # Очищаем дерево от старых данных
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            image = Image.open(image_path)
            exif_data = image._getexif()
            
            if not exif_data:
                self.tree.insert("", "end", text="ОШИБКА", values=("Метаданные не найдены",))
                return

            # Создаем категории (родительские узлы)
            node_device = self.tree.insert("", "end", text="📱 Устройство", open=True)
            node_exposure = self.tree.insert("", "end", text="📷 Параметры съемки", open=True)
            node_geo = self.tree.insert("", "end", text="🌍 Геолокация", open=True)
            node_other = self.tree.insert("", "end", text="⚙️ Прочие данные", open=False)

            gps_info = {}
            
            for tag_id, value in exif_data.items():
                tag_name = TAGS.get(tag_id, f"UnknownTag_{tag_id}")
                
                if tag_name == "GPSInfo":
                    for gps_tag_id in value:
                        gps_tag = GPSTAGS.get(gps_tag_id, f"GPS_{gps_tag_id}")
                        gps_info[gps_tag] = value[gps_tag_id]
                    continue # Пропускаем, так как геоданные выведем отдельно
                        
                # Безопасный вывод бинарных данных
                if isinstance(value, bytes):
                    clean_value = f"<Бинарные данные: {len(value)} байт>" if len(value) > 100 else str(value)
                else:
                    clean_value = str(value)
                    
                # Распределяем по категориям
                if tag_name in self.cat_device:
                    self.tree.insert(node_device, "end", text=tag_name, values=(clean_value,))
                elif tag_name in self.cat_exposure:
                    self.tree.insert(node_exposure, "end", text=tag_name, values=(clean_value,))
                else:
                    self.tree.insert(node_other, "end", text=tag_name, values=(clean_value,))

            # Обработка геолокации
            if gps_info:
                for key, val in gps_info.items():
                    val_str = f"<Бинарные данные: {len(val)} байт>" if isinstance(val, bytes) else str(val)
                    self.tree.insert(node_geo, "end", text=key, values=(val_str,))
                
                # Добавляем десятичные координаты, если возможно
                gps_decimal = self.get_decimal_coordinates(gps_info)
                if 'LatitudeDecimal' in gps_decimal:
                    lat = round(gps_decimal['LatitudeDecimal'], 6)
                    lon = round(gps_decimal['LongitudeDecimal'], 6)
                    self.tree.insert(node_geo, "end", text="=> Широта (Десятичная)", values=(lat,))
                    self.tree.insert(node_geo, "end", text="=> Долгота (Десятичная)", values=(lon,))
                    self.tree.insert(node_geo, "end", text="=> Google Maps", values=(f"https://www.google.com/maps?q={lat},{lon}",))
            else:
                self.tree.insert(node_geo, "end", text="Статус", values=("GPS данные отсутствуют",))
                
        except Exception as e:
            self.tree.insert("", "end", text="ОШИБКА", values=(f"Ошибка чтения файла: {e}",))

    def get_decimal_coordinates(self, info):
        for key in ['Latitude', 'Longitude']:
            if 'GPS' + key in info and 'GPS' + key + 'Ref' in info:
                try:
                    e = info['GPS' + key]
                    ref = info['GPS' + key + 'Ref']
                    decimal = float(e[0]) + (float(e[1]) / 60.0) + (float(e[2]) / 3600.0)
                    if ref in ['S', 'W']:
                        decimal = -decimal
                    info[key + 'Decimal'] = decimal
                except (IndexError, TypeError, ValueError):
                    pass
        return info

    def save_data(self):
        """Собирает данные из дерева и сохраняет в txt"""
        if not self.current_image_path:
            return
            
        save_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=f"metadata_{os.path.basename(self.current_image_path)}.txt",
            filetypes=(("Text files", "*.txt"), ("All files", "*.*"))
        )
        
        if save_path:
            try:
                with open(save_path, 'w', encoding='utf-8') as f:
                    f.write(f"Файл: {self.current_image_path}\n")
                    f.write("="*40 + "\n\n")
                    
                    # Проходимся по всем родительским узлам и их детям
                    for category_id in self.tree.get_children():
                        category_name = self.tree.item(category_id, "text")
                        f.write(f"[{category_name}]\n")
                        
                        for child_id in self.tree.get_children(category_id):
                            prop = self.tree.item(child_id, "text")
                            val = self.tree.item(child_id, "values")[0]
                            f.write(f"{prop}: {val}\n")
                        f.write("\n")
                        
                messagebox.showinfo("Успех", "Данные успешно сохранены!")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при сохранении:\n{e}")

if __name__ == "__main__":
    app = ExifAnalyzerApp()
    app.mainloop()