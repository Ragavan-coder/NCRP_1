from kivymd.uix.filemanager import MDFileManager

class FileSelector:

    def __init__(self, callback):
        self.manager = MDFileManager(
            select_path=callback,
            ext=[".pdf", ".csv", ".xlsx"],
            preview=True
        )

    def open(self):
        self.manager.show("/")

    def close(self):
        self.manager.close()
