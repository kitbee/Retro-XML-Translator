import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from googletrans import Translator
import xml.etree.ElementTree as ET
import os
import threading
import json
import shutil

# --- Constants ---
# Localization data for the UI
LOCALES = {
    'en': {
        'title': "Retro XML Translator", 'select_file': "Select XML File", 'no_file': "No file selected",
        'translate': "Translate", 'status_ready': "Ready", 'status_processing': "Processing...",
        'status_complete': "Translation complete!", 'error_file': "Error: Select file first!",
        'language': "Interface Language", 'src_lang': "Source Language", 'trg_lang': "Target Language",
        'auto': "Auto Detect", 'theme': "Theme", 'light': "Light", 'dark': "Dark",
        'backup': "Backup original file", 'backup_done': "Backup created at: {}",
        'file_ops': "File Operations", 'trans_settings': "Translation Settings"
    },
    'ru': {
        'title': "Ретро Переводчик XML", 'select_file': "Выбрать XML файл", 'no_file': "Файл не выбран",
        'translate': "Перевести", 'status_ready': "Готов", 'status_processing': "Обработка...",
        'status_complete': "Перевод завершен!", 'error_file': "Ошибка: Сначала выберите файл!",
        'language': "Язык интерфейса", 'src_lang': "Исходный язык", 'trg_lang': "Целевой язык",
        'auto': "Автоопределение", 'theme': "Тема", 'light': "Светлая", 'dark': "Темная",
        'backup': "Создать резервную копию", 'backup_done': "Резервная копия создана: {}",
        'file_ops': "Операции с файлами", 'trans_settings': "Настройки перевода"
    },
    'de': {
        'title': "Retro XML Übersetzer", 'select_file': "XML-Datei auswählen", 'no_file': "Keine Datei ausgewählt",
        'translate': "Übersetzen", 'status_ready': "Bereit", 'status_processing': "Wird verarbeitet...",
        'status_complete': "Übersetzung abgeschlossen!", 'error_file': "Fehler: Zuerst Datei auswählen!",
        'language': "Oberflächensprache", 'src_lang': "Ausgangssprache", 'trg_lang': "Zielsprache",
        'auto': "Automatisch erkennen", 'theme': "Thema", 'light': "Hell", 'dark': "Dunkel",
        'backup': "Originaldatei sichern", 'backup_done': "Sicherung erstellt unter: {}",
        'file_ops': "Dateioperationen", 'trans_settings': "Übersetzungseinstellungen"
    },
    'it': {
        'title': "Traduttore XML Retro", 'select_file': "Seleziona file XML", 'no_file': "Nessun file selezionato",
        'translate': "Traduci", 'status_ready': "Pronto", 'status_processing': "Elaborazione...",
        'status_complete': "Traduzione completata!", 'error_file': "Errore: Seleziona prima il file!",
        'language': "Lingua dell'interfaccia", 'src_lang': "Lingua sorgente", 'trg_lang': "Lingua di destinazione",
        'auto': "Rileva automaticamente", 'theme': "Tema", 'light': "Chiaro", 'dark': "Scuro",
        'backup': "Backup file originale", 'backup_done': "Backup creato in: {}",
        'file_ops': "Operazioni file", 'trans_settings': "Impostazioni di traduzione"
    },
    'fr': {
        'title': "Traducteur XML Rétro", 'select_file': "Sélectionner fichier XML", 'no_file': "Aucun fichier sélectionné",
        'translate': "Traduire", 'status_ready': "Prêt", 'status_processing': "Traitement...",
        'status_complete': "Traduction terminée!", 'error_file': "Erreur: Sélectionnez d'abord un fichier!",
        'language': "Langue de l'interface", 'src_lang': "Langue source", 'trg_lang': "Langue cible",
        'auto': "Détection automatique", 'theme': "Thème", 'light': "Clair", 'dark': "Sombre",
        'backup': "Sauvegarder le fichier original", 'backup_done': "Sauvegarde créée à: {}",
        'file_ops': "Opérations sur les fichiers", 'trans_settings': "Paramètres de traduction"
    }
}
# Language flags for display
LANGUAGE_FLAGS = {'en': '🇬🇧', 'ru': '🇷🇺', 'de': '🇩🇪', 'it': '🇮🇹', 'fr': '🇫🇷'}
# Theme color palettes
THEMES = {
    'Light': {
        'bg': '#E0E0E0', 'fg': '#000000', 'btn_bg': '#C0C0C0',
        'btn_fg': '#000000', 'entry_bg': '#FFFFFF', 'entry_fg': '#000000',
        'progress_bg': '#C0C0C0'
    },
    'Dark': {
        'bg': '#1E1E1E', 'fg': '#E0E0E0', 'btn_bg': '#333333',
        'btn_fg': '#E0E0E0', 'entry_bg': '#2E2E2E', 'entry_fg': '#E0E0E0',
        'progress_bg': '#333333'
    }
}

# --- Main Application Class ---
class RetroTranslator:
    def __init__(self, master):
        self.master = master
        self.translator = Translator()
        self.file_path = ""
        self.backup_var = tk.BooleanVar(value=True)

        # --- Load Settings ---
        self.settings = self.load_settings()
        self.current_ui_lang = self.settings.get('ui_lang', 'en')
        self.target_lang = self.settings.get('target_lang', 'en')
        self.current_theme = self.settings.get('theme', 'Dark')

        # --- UI Setup ---
        self.setup_styles()
        self.setup_ui()
        self.apply_theme()
        self.update_ui_texts()

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')

    def setup_ui(self):
        self.master.title(LOCALES[self.current_ui_lang]['title'])
        self.master.geometry("800x600")
        self.master.minsize(600, 450)

        # --- Main Frame ---
        main_frame = ttk.Frame(self.master, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Top Frame for Settings ---
        settings_frame = ttk.Frame(main_frame)
        settings_frame.pack(fill=tk.X, pady=5)

        # Language selection
        self.lang_menu = self.create_combobox(settings_frame, self.get_language_options(), self.change_ui_language)
        self.lang_menu.pack(side=tk.LEFT, padx=(0, 10))

        # Theme selection
        self.theme_menu = self.create_combobox(settings_frame, list(THEMES.keys()), self.change_theme)
        self.theme_menu.pack(side=tk.LEFT)

        settings_frame.columnconfigure(0, weight=1)
        settings_frame.columnconfigure(1, weight=1)

        # --- File Operations Frame ---
        self.file_frame = ttk.LabelFrame(main_frame, text=LOCALES[self.current_ui_lang]['file_ops'])
        self.file_frame.pack(fill=tk.X, pady=10)

        self.select_btn = ttk.Button(self.file_frame, text=LOCALES[self.current_ui_lang]['select_file'], command=self.select_file)
        self.select_btn.pack(side=tk.LEFT, padx=10, pady=10)

        self.file_label = ttk.Label(self.file_frame, text=LOCALES[self.current_ui_lang]['no_file'], wraplength=400)
        self.file_label.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=10)

        # --- Translation Control Frame ---
        self.control_frame = ttk.LabelFrame(main_frame, text=LOCALES[self.current_ui_lang]['trans_settings'])
        self.control_frame.pack(fill=tk.X, pady=10)

        # Source language
        self.src_lang_var = tk.StringVar(value=LOCALES[self.current_ui_lang]['auto'])
        ttk.Label(self.control_frame, text=LOCALES[self.current_ui_lang]['src_lang']).grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        self.src_menu = self.create_combobox(self.control_frame, [LOCALES[self.current_ui_lang]['auto']] + self.get_translate_language_options(), bind=False)
        self.src_menu.grid(row=0, column=1, padx=10, pady=10, sticky=tk.EW)

        # Target language
        self.trg_lang_var = tk.StringVar()
        ttk.Label(self.control_frame, text=LOCALES[self.current_ui_lang]['trg_lang']).grid(row=0, column=2, padx=10, pady=10, sticky=tk.W)
        self.trg_menu = self.create_combobox(self.control_frame, self.get_translate_language_options(), bind=False)
        self.trg_menu.grid(row=0, column=3, padx=10, pady=10, sticky=tk.EW)

        self.control_frame.columnconfigure(1, weight=1)
        self.control_frame.columnconfigure(3, weight=1)

        # --- Action Frame ---
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=10)

        self.translate_btn = ttk.Button(action_frame, text=LOCALES[self.current_ui_lang]['translate'], command=self.start_translation)
        self.translate_btn.pack(pady=10)

        self.backup_checkbox = ttk.Checkbutton(action_frame, text=LOCALES[self.current_ui_lang]['backup'], var=self.backup_var)
        self.backup_checkbox.pack(pady=5)

        # --- Status and Progress Frame ---
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=10)

        self.progress = ttk.Progressbar(status_frame, orient=tk.HORIZONTAL, length=400, mode='determinate')
        self.progress.pack(fill=tk.X, padx=5, pady=5)

        self.status_label = ttk.Label(status_frame, text=LOCALES[self.current_ui_lang]['status_ready'], anchor=tk.CENTER)
        self.status_label.pack(fill=tk.X, padx=5, pady=5)

    def create_combobox(self, parent, values, command, bind=True):
        combobox = ttk.Combobox(parent, values=values, state='readonly')
        if bind:
            combobox.bind('<<ComboboxSelected>>', command)
        return combobox

    # --- Theme and Language Management ---
    def apply_theme(self):
        theme = THEMES[self.current_theme]
        self.master.configure(bg=theme['bg'])

        # Style configuration
        self.style.configure('TFrame', background=theme['bg'])
        self.style.configure('TLabel', background=theme['bg'], foreground=theme['fg'])
        self.style.configure('TButton', background=theme['btn_bg'], foreground=theme['btn_fg'])
        self.style.map('TButton', background=[('active', theme['btn_bg'])])
        self.style.configure('TCombobox', fieldbackground=theme['entry_bg'], foreground=theme['entry_fg'],
                             background=theme['btn_bg'])
        self.style.configure('Horizontal.TProgressbar', background=theme['progress_bg'], troughcolor=theme['bg'])
        self.style.configure('TLabelframe', background=theme['bg'], foreground=theme['fg'])
        self.style.configure('TLabelframe.Label', background=theme['bg'], foreground=theme['fg'])
        self.style.configure('TCheckbutton', background=theme['bg'], foreground=theme['fg'])


    def change_theme(self, event=None):
        self.current_theme = self.theme_menu.get()
        self.apply_theme()
        self.save_settings()

    def change_ui_language(self, event=None):
        selected = self.lang_menu.get()
        for code, flag in LANGUAGE_FLAGS.items():
            if flag in selected:
                self.current_ui_lang = code
                self.update_ui_texts()
                self.save_settings()
                break

    def update_ui_texts(self):
        lang = LOCALES[self.current_ui_lang]
        self.master.title(lang['title'])

        # Update widgets text
        self.file_frame.config(text=lang['file_ops'])
        self.control_frame.config(text=lang['trans_settings'])
        self.select_btn.config(text=lang['select_file'])
        if not self.file_path:
            self.file_label.config(text=lang['no_file'])

        self.translate_btn.config(text=lang['translate'])
        self.backup_checkbox.config(text=lang['backup'])
        self.status_label.config(text=lang['status_ready'])

        # Update comboboxes
        self.lang_menu.set(f"{LANGUAGE_FLAGS[self.current_ui_lang]} {lang['language']}")
        self.theme_menu.set(lang['theme'])

        # Update translation language comboboxes
        self.src_menu['values'] = [lang['auto']] + self.get_translate_language_options()
        self.trg_menu['values'] = self.get_translate_language_options()

        # Set default values
        self.src_menu.set(lang['auto'])
        target_lang_display = self.get_language_display_name(self.target_lang)
        if target_lang_display:
            self.trg_menu.set(target_lang_display)
        else:
            self.trg_menu.set(self.get_translate_language_options()[0])


    def get_language_options(self):
        return [f"{LANGUAGE_FLAGS[code]} {LOCALES[code]['language']}" for code in LOCALES]

    def get_translate_language_options(self):
        return [f"{LANGUAGE_FLAGS[code]} {name}" for code, name in self.get_all_languages().items()]

    def get_all_languages(self):
        return {code: LOCALES[code]['language'] for code in LOCALES}

    def get_language_display_name(self, lang_code):
        languages = self.get_all_languages()
        for code, name in languages.items():
            if code == lang_code:
                return f"{LANGUAGE_FLAGS[code]} {name}"
        return None

    # --- File and Translation Logic ---
    def select_file(self):
        path = filedialog.askopenfilename(filetypes=[("XML Files", "*.xml")])
        if path:
            self.file_path = path
            self.file_label.config(text=os.path.basename(path))

    def start_translation(self):
        if not self.file_path:
            messagebox.showerror("Error", LOCALES[self.current_ui_lang]['error_file'])
            return

        src_lang = 'auto'
        src_selection = self.src_menu.get()
        if src_selection != LOCALES[self.current_ui_lang]['auto']:
            src_lang = self.get_code_from_display_name(src_selection)

        trg_lang = self.get_code_from_display_name(self.trg_menu.get())

        if not trg_lang:
            messagebox.showerror("Error", "Invalid target language selected.")
            return

        self.target_lang = trg_lang
        self.save_settings()

        threading.Thread(
            target=self.process_xml,
            args=(self.file_path, src_lang, trg_lang),
            daemon=True
        ).start()

    def get_code_from_display_name(self, display_name):
        for code, flag in LANGUAGE_FLAGS.items():
            if flag in display_name:
                return code
        return None

    def process_xml(self, input_path, src_lang, trg_lang):
        self.toggle_controls('disabled')
        self.update_status(LOCALES[self.current_ui_lang]['status_processing'])

        try:
            if self.backup_var.get():
                backup_path = f"{input_path}.bak"
                shutil.copy(input_path, backup_path)
                self.update_status(LOCALES[self.current_ui_lang]['backup_done'].format(backup_path))

            output_path = os.path.join(os.path.dirname(input_path), "translated.xml")
            tree = ET.parse(input_path)
            root = tree.getroot()
            elements_to_translate = root.findall('.//game/desc')
            total = len(elements_to_translate)
            self.progress['maximum'] = total

            for i, desc_element in enumerate(elements_to_translate):
                if desc_element.text:
                    translated_text = self.translate_text(desc_element.text, src_lang, trg_lang)
                    desc_element.text = translated_text
                self.progress['value'] = i + 1

            tree.write(output_path, encoding='utf-8', xml_declaration=True)
            self.update_status(LOCALES[self.current_ui_lang]['status_complete'])

        except Exception as e:
            messagebox.showerror("Translation Error", str(e))
            self.update_status("Error")
        finally:
            self.toggle_controls('normal')
            self.progress['value'] = 0

    def translate_text(self, text, src, dest):
        try:
            return self.translator.translate(text, src=src, dest=dest).text
        except Exception as e:
            print(f"Translation error: {e}")
            return text  # Return original text on error

    def toggle_controls(self, state):
        for widget in [self.select_btn, self.translate_btn, self.lang_menu, self.theme_menu, self.src_menu, self.trg_menu, self.backup_checkbox]:
            widget.config(state=state)

    def update_status(self, text):
        self.status_label.config(text=text)

    # --- Settings Persistence ---
    def save_settings(self):
        settings_data = {
            'ui_lang': self.current_ui_lang,
            'target_lang': self.target_lang,
            'theme': self.current_theme
        }
        with open('settings.json', 'w') as f:
            json.dump(settings_data, f)

    def load_settings(self):
        try:
            with open('settings.json', 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

# --- Application Entry Point ---
if __name__ == "__main__":
    root = tk.Tk()
    app = RetroTranslator(root)
    root.mainloop()