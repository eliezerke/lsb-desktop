from flet import AlertDialog, Row, IconButton, Icons, Text, TextField, Column
import flet as ft

class User_Song(AlertDialog):
    def __init__(self, data : dict | None):
        super().__init__()
        self.data = data
        self.adaptive=True
        self.open =True
        self.scrollable = True
        
        self.no = no = ft.Ref[ft.TextField]()
        self.ttl = ttl = ft.Ref[ft.TextField]()
        self.lyc = lyc = ft.Ref[ft.TextField]()
        
        
        self.title = Row(
            controls=
            [
                IconButton(Icons.ARROW_BACK, on_click=self.data["ky"]),
                Text("Add New Song"), 
            ]
        )
        self.content = Column(
            controls=
            [
                Text("Type your song below, separating each staza with empty line"),
                Column(
                    controls=
                    [
                        TextField(ref=no, hint_text="No:"),
                        TextField(ref=ttl, hint_text="Title"),
                        TextField(ref=lyc, hint_text="Lyrics", multiline=True, height=300),
                    ]
                )
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )
        self.actions = [
            ft.FilledButton(content="Save", color="blue",on_click=self.save_song),
            ft.FilledButton(content="cancel", color="red",on_click=self.data["ky"])
        ]
        self.on_dismiss = self.data["ky"]
        
    def did_mount(self):
        self.cche = self.data["root"].on_keyboard_event
        self.data["root"].on_keyboard_event = None
        
    def will_mount(self):
        self.data["root"].on_keyboard_event = self.cche
        
    def save_song(self):
        ret = self.data["db"].insert_song({"id": self.no.current.value, "title": self.ttl.current.value, "lyrics": self.lyc.current.value, "key": "Db"})
        if ret:
            self.data["pops"][0](message="Saved successfully!")
        else:
            self.data["pops"][1](message="Failed to save!")
        