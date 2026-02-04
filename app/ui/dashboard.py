import os
import string
import shutil
from pathlib import Path
from threading import Thread
from subprocess import Popen

from kivy.clock import Clock
from kivy.app import App
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.textinput import TextInput
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.snackbar import Snackbar
from kivymd.uix.label import MDLabel

from app.ui.topbar import TopBar
from app.ui.sidebar import SideBar
from app.ui.preview_table import PreviewTable

from app.logic.pipeline import process_files
from app.logic.audit import log_action
from app.logic.uploads import log_uploaded
from app.logic.reports import generate_report


EXCEL_PATH = Path("data/master_complaints.xlsx")


class DashboardScreen(MDScreen):
    """
    Main Dashboard Screen – FINAL STABLE VERSION
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.selected_files = []
        self.is_processing = False

        root = MDBoxLayout(orientation="vertical")
        root.add_widget(TopBar())

        body = MDBoxLayout()

        self.sidebar = SideBar()
        self.sidebar.dashboard = self
        body.add_widget(self.sidebar)

        body.add_widget(self._build_main_panel())

        root.add_widget(body)
        self.add_widget(root)

    # =====================================================
    # Utility
    # =====================================================

    def show_snackbar(self, message, duration=4):
        bar = Snackbar()
        bar.text = message
        bar.duration = duration
        bar.open()

    # =====================================================
    # Main Panel
    # =====================================================

    def _build_main_panel(self):
        panel = MDBoxLayout(
            orientation="vertical",
            padding=20,
            spacing=15
        )

        upload_card = MDCard(
            size_hint=(1, None),
            height="160dp",
            elevation=6,
            radius=[18],
            padding=20
        )

        self.upload_btn = MDRaisedButton(
            text="UPLOAD NCRP FILES (PDF / CSV / EXCEL)",
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            on_release=self.open_file_popup
        )

        upload_card.add_widget(self.upload_btn)

        self.download_btn = MDRaisedButton(
            text="DOWNLOAD MASTER EXCEL",
            pos_hint={"center_x": 0.5},
            disabled=True,
            on_release=self.open_save_popup
        )

        self.result_label = MDLabel(
            text="Ready for upload",
            halign="center",
            theme_text_color="Secondary"
        )

        self.table = PreviewTable()

        panel.add_widget(upload_card)
        panel.add_widget(self.download_btn)
        panel.add_widget(self.result_label)
        panel.add_widget(self.table)

        return panel

    # =====================================================
    # File Selection
    # =====================================================

    def open_file_popup(self, *args):
        if self.is_processing:
            self.show_snackbar("⏳ Processing already running")
            return

        self.upload_btn.disabled = True

        layout = BoxLayout(orientation="vertical", spacing=5)

        drive_bar = BoxLayout(size_hint_y=None, height="40dp", spacing=5)

        for letter in string.ascii_uppercase:
            drive = f"{letter}:/"
            if os.path.exists(drive):
                btn = Button(text=letter, size_hint_x=None, width="40dp")
                btn.bind(on_release=lambda x, d=drive: self._change_path(d))
                drive_bar.add_widget(btn)

        layout.add_widget(drive_bar)

        self.filechooser = FileChooserListView(
            path=os.path.expanduser("~"),
            filters=["*.pdf", "*.xlsx", "*.csv"],
            multiselect=True
        )

        layout.add_widget(self.filechooser)

        action_bar = BoxLayout(size_hint_y=None, height="40dp", spacing=5)
        select_btn = Button(text="Select")
        cancel_btn = Button(text="Cancel")

        select_btn.bind(on_release=self._confirm_selection)
        cancel_btn.bind(on_release=self._cancel_selection)

        action_bar.add_widget(select_btn)
        action_bar.add_widget(cancel_btn)

        layout.add_widget(action_bar)

        self.popup = Popup(
            title="Select NCRP Complaint Files",
            content=layout,
            size_hint=(0.95, 0.95),
            auto_dismiss=False
        )
        self.popup.open()

    def _change_path(self, path):
        self.filechooser.path = path

    def _confirm_selection(self, *args):
        self.popup.dismiss()
        files = self.filechooser.selection

        if not files:
            self._reset_upload_state()
            return

        self.selected_files = files
        self.is_processing = True

        log_uploaded(files)
        log_action("FILES_SELECTED", f"{len(files)} files")

        Thread(target=self._process_worker, daemon=True).start()

    def _cancel_selection(self, *args):
        self.popup.dismiss()
        self._reset_upload_state()

    # =====================================================
    # Background Processing
    # =====================================================

    def _process_worker(self):
        try:
            df = process_files(self.selected_files)
            Clock.schedule_once(lambda dt: self._update_ui(df))
        except Exception as e:
            Clock.schedule_once(lambda dt: self._show_error(str(e)))
        finally:
            self.is_processing = False

    # =====================================================
    # UI Update (FIXED)
    # =====================================================

    def _update_ui(self, df):
        if df.empty:
            self.show_snackbar("No valid complaints found")
            self._reset_upload_state()
            return

        self.table.load_dataframe(df)

        total_cases = len(df)

        # ✅ SAFE AMOUNT CALCULATION (FIX)
        if "Amount_Lost" in df.columns:
            amount = df["Amount_Lost"].fillna(0).astype(float).sum()
        else:
            amount = 0

        self.result_label.text = (
            f"[b]Processing Complete[/b]\n"
            f"Total Complaints: {total_cases}\n"
            f"Total Amount: ₹ {amount}\n\n"
            f"[i]Ready for next upload[/i]"
        )
        self.result_label.markup = True

        self.download_btn.disabled = False

        log_action("PROCESS_COMPLETE", f"{total_cases} complaints")
        self.show_snackbar("✅ NCRP complaints processed successfully")

        self._reset_upload_state()

    def _show_error(self, msg):
        self.show_snackbar(f"❌ {msg}", duration=6)
        self._reset_upload_state()

    def _reset_upload_state(self):
        self.selected_files = []
        self.upload_btn.disabled = False

    # =====================================================
    # Sidebar Actions
    # =====================================================

    def view_parsed_data(self):
        if self.table.df is not None:
            self.show_snackbar("📊 Parsed data displayed below")
        else:
            self.show_snackbar("❌ No parsed data available")

    def view_uploaded_complaints(self):
        path = "data/uploaded_files.csv"
        if os.path.exists(path):
            Popen(["explorer", path])
        else:
            self.show_snackbar("❌ No upload history found")

    def open_audit_log(self):
        path = "data/audit_log.csv"
        if os.path.exists(path):
            Popen(["explorer", path])
        else:
            self.show_snackbar("❌ No audit log found")

    def generate_report_ui(self):
        if self.table.df is None:
            self.show_snackbar("❌ No data to generate report")
            return

        report_path = generate_report(self.table.df)
        Popen(["explorer", str(report_path)])
        log_action("REPORT_GENERATED")
        self.show_snackbar("📑 Summary report generated")

    def reset_all(self):
        if self.is_processing:
            self.show_snackbar("❌ Cannot reset during processing")
            return

        self.table.clear()
        self.result_label.text = "Ready for upload"
        self.download_btn.disabled = True
        self.show_snackbar("🔄 UI reset complete")

    def open_save_popup(self):
        if not EXCEL_PATH.exists():
            self.show_snackbar("❌ Master Excel not found")
            return

        layout = BoxLayout(orientation="vertical", spacing=5, padding=5)

        chooser = FileChooserListView(
            path=os.path.expanduser("~"),
            dirselect=True
        )

        filename = TextInput(
            text="master_complaints.xlsx",
            size_hint_y=None,
            height="40dp",
            multiline=False
        )

        btn_bar = BoxLayout(size_hint_y=None, height="40dp", spacing=5)
        save_btn = Button(text="Save")
        cancel_btn = Button(text="Cancel")

        btn_bar.add_widget(save_btn)
        btn_bar.add_widget(cancel_btn)

        layout.add_widget(chooser)
        layout.add_widget(filename)
        layout.add_widget(btn_bar)

        popup = Popup(
            title="Save Excel File",
            content=layout,
            size_hint=(0.85, 0.85),
            auto_dismiss=False
        )

        def save_file(*args):
            if not chooser.selection:
                self.show_snackbar("❌ Select a folder")
                return

            target = os.path.join(chooser.selection[0], filename.text)
            shutil.copy(EXCEL_PATH, target)
            popup.dismiss()

            log_action("EXCEL_DOWNLOADED", target)
            self.show_snackbar("⬇️ Excel downloaded successfully")

        save_btn.bind(on_release=save_file)
        cancel_btn.bind(on_release=lambda x: popup.dismiss())

        popup.open()

    def exit_app(self):
        log_action("APP_EXIT")
        App.get_running_app().stop()
