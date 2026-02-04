from kivymd.app import MDApp
from kivy.lang import Builder
from app.ui.dashboard import DashboardScreen

class NCRPApp(MDApp):
    def build(self):
        self.title = "NCRP Cyber Crime Processing System"
        self.theme_cls.primary_palette = "Indigo"
        self.theme_cls.theme_style = "Light"
        return DashboardScreen()

if __name__ == "__main__":
    NCRPApp().run()
