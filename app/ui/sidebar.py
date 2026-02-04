from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel

class SideBar(MDBoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.orientation = "vertical"
        self.size_hint_x = 0.22
        self.padding = 15
        self.spacing = 12
        self.dashboard = None

        self.add_widget(
            MDLabel(
                text="[b]NCRP MODULES[/b]",
                halign="center",
                markup=True
            )
        )

        self._btn("📂 Upload Complaints", lambda x: self.dashboard.open_file_popup())
        self._btn("📊 Parsed Data", lambda x: self.dashboard.view_parsed_data())
        self._btn("🧑‍⚖️ Uploaded Files", lambda x: self.dashboard.view_uploaded_complaints())
        self._btn("📑 Generate Report", lambda x: self.dashboard.generate_report_ui())
        self._btn("🧾 Audit Log", lambda x: self.dashboard.open_audit_log())
        self._btn("⬇️ Download Excel", lambda x: self.dashboard.open_save_popup())
        self._btn("🔄 Reset UI", lambda x: self.dashboard.reset_all())
        self._btn("❌ Exit", lambda x: self.dashboard.exit_app())

    def _btn(self, text, callback):
        self.add_widget(MDRaisedButton(text=text, on_release=callback))
