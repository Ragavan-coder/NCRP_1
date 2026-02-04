from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.datatables import MDDataTable
from kivy.metrics import dp


class PreviewTable(MDBoxLayout):
    """
    Safe wrapper for MDDataTable.
    Recreates table every time to avoid KivyMD crashes.
    """

    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.df = None
        self.table = None

    def load_dataframe(self, df):
        self.df = df

        # 🔥 REMOVE OLD TABLE (CRITICAL)
        if self.table:
            self.remove_widget(self.table)
            self.table = None

        # ✅ CREATE NEW TABLE (SAFE)
        self.table = MDDataTable(
            size_hint=(1, 1),
            use_pagination=True,
            rows_num=10,
            elevation=2,
            column_data=[
                (str(col), dp(32)) for col in df.columns
            ],
            row_data=df.fillna("").astype(str).values.tolist()
        )

        self.add_widget(self.table)

    def clear(self):
        if self.table:
            self.remove_widget(self.table)
            self.table = None
        self.df = None
