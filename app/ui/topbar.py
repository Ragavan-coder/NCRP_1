from kivymd.uix.toolbar import MDTopAppBar

class TopBar(MDTopAppBar):
    def __init__(self, **kwargs):
        super().__init__(
            title="NCRP Complaint Processing Dashboard",
            elevation=6,
            **kwargs
        )
