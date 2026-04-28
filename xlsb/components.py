from flet import (
    Container, Row, Column, 
    Colors, MainAxisAlignment,
    BorderSide, View, IconButton, 
    Icons, Text, ThemeMode, 
    TextAlign, FontWeight, 
    ScrollMode, Border, Button, 
    TextOverflow,
    CrossAxisAlignment
)
import flet as ft

class LsbTopBar(Container):
    def __init__(self, controls, bgcolor="#99003cfa"):
        super().__init__(bgcolor=bgcolor, padding=10, expand=False,  adaptive=True, height=75)
        self.content = Row(controls=controls, alignment=MainAxisAlignment.SPACE_BETWEEN)
        self.border = Border.only(bottom=BorderSide(.2, Colors.BLUE_GREY))
        
class LsbContentBody(Container):
    def __init__(self, col1=[], col2=[], col3=[]):
        super().__init__(expand=True,  adaptive=True, height=85)
        self.content = Row(
            controls=
               [
                Container(content=Column(controls=col1), margin=2, border_radius=10, width=300, padding=5, border=Border.all(.5, "#44003cfa")), 
                Container(content=Column(controls=col2),padding=45, border_radius=20,margin=2, border=Border.only(top=BorderSide(.5, "#33003cfa"), bottom=BorderSide(.5, "#33003cfa")), expand=True, alignment=ft.Alignment.CENTER),
                Container(content=Column(controls=col3, width=290, scroll=ScrollMode.ADAPTIVE)), 
               ]
             ,alignment=MainAxisAlignment.SPACE_BETWEEN, margin=5, expand=True)
        
class LsbBottomBar(Container):
    def __init__(self, controls):
        super().__init__(bgcolor="#22030000", expand=False,  adaptive=True)
        self.content = Row(controls=controls, alignment=MainAxisAlignment.SPACE_BETWEEN, margin=3, height=25)
        
class LsbRow(Row):
    def __init__(self, controls=[]):
        super().__init__()
        self.controls = controls

class LsbNavControl(View):
    def __init__(self, path='/', controls=[]):
        super().__init__(route=path)
        self.controls = controls
        self.padding = 0
        
class LsbSettingsControl(View):
    def __init__(self, lead, path='/', controls=[]):
        super().__init__(route=path)
        self.controls = controls
        self.padding = 0
        self.appbar = ft.AppBar(
            leading=ft.IconButton(ft.Icons.ARROW_BACK, tooltip="back", on_click=lead["exit"], icon_color="white", icon_size=30),
            bgcolor="blue",
            title=Text("Settings", size=25, color="white", weight=ft.FontWeight.BOLD),
            actions=[], toolbar_height=75
        )
        
class TopActions():
    def __init__(self, data={}) -> None:  
        self.add = IconButton(icon=Icons.ADD, bgcolor="#023DFD", icon_color=Colors.WHITE, tooltip="Add song", on_click=data["new"]) 
        self.fav = IconButton(icon=Icons.FAVORITE, bgcolor="#023DFD", icon_color=Colors.WHITE, tooltip="Favourites", on_click=data["fav"])
        self.settings = IconButton(icon=Icons.SETTINGS, bgcolor="#023DFD", icon_color=Colors.WHITE, tooltip="Settings", on_click=data["settings"],)
        self.theme = IconButton(icon=Icons.DARK_MODE, bgcolor="#023DFD", icon_color=Colors.WHITE, tooltip="Theme")
        
class PresentModeTop(Row):
    def __init__(self, ref):
        super().__init__()
        self.alignment = MainAxisAlignment.SPACE_AROUND
        self.controls = [
            Text(value="SONG TITLE", ref=ref ,text_align=TextAlign.CENTER, size=28, weight=FontWeight.BOLD, color="grey")
            
            ]
        
class PresentModeContent(Container):
    def __init__(self, ref):
        super().__init__()
        self.expand = True
        self.padding = 5
        self.content = Row(
            controls=[
                Text(value="", ref=ref, size=40, text_align=TextAlign.CENTER, margin=3, weight=FontWeight.W_600, color="white", expand=True),
                
            ], expand=True, alignment=MainAxisAlignment.SPACE_AROUND
        )
        
class IndexTile(Button):
    def __int__(self):
        super().__init__(margin=5)
        self.content=Row(
            controls=
                [
                Text("", weight=FontWeight.BOLD,no_wrap=True,size=12, margin=2),
                Text("", weight=FontWeight.BOLD,no_wrap=True,size=12,overflow=TextOverflow.ELLIPSIS, width=200,)
                            
                ]
                        
             )