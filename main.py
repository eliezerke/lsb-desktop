from xlsb.components import LsbContentBody, LsbNavControl, PresentModeContent, PresentModeTop, LsbSettingsControl
from app.update.auto import CheckSessionUpdates
from xlsb.add_song import User_Song
from app.other import support_jsons
from typing import Callable
from app.db import databank
import flet as ft     
import threading
import asyncio
import re

def main(screen: ft.Page) -> None:
    session = screen.session.store
    session.set('is_auto_upd_clicked', False)
    config_json = support_jsons.app_data
    app_messages = support_jsons.app_messages
    
    screen.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    screen.vertical_alignment = ft.MainAxisAlignment.CENTER
    screen.title = config_json["title"]
    screen.window.icon = config_json["icon"]
    screen.window.min_height = 700
    screen.window.min_width = 1300
    screen.padding = 0
    
    
    Index_List = ft.Ref[ft.ListView]()    
    main_disp_title = ft.Ref[ft.Text]()
    is_song_fav = ft.Ref[ft.Text]()
    song_verse = ft.Ref[ft.Text]()
    
     # TEXT WIDGETS - REF
    update_status = ft.Ref[ft.Text]()
    preview_pane = ft.Ref[ft.Text]()
    song_number = ft.Ref[ft.Text]()
    main_disp = ft.Ref[ft.Text]()
    song_key = ft.Ref[ft.Text]()
    search_res = ft.Ref[ft.Text]()
    act_float = ft.Ref[ft.FloatingActionButton]()
    
    # TOGGLE SWITCHES - SETTINGS
    toggle_theme = ft.Ref[ft.Switch]()
    toggle_update = ft.Ref[ft.Switch]()
    
    # LISTVIEW WIDGET - REF
    Index_List = ft.Ref[ft.ListView]()
    
    # ICON WIDGET - REF
    is_prev_availlable = ft.Ref[ft.Icon]()
    is_next_availlable = ft.Ref[ft.Icon]()
    
    # ROW WIDGETS - REF
    bottom_disp = ft.Ref[ft.Row]()
    div_tp = ft.Ref[ft.Container]()
    
    Progress_ring = ft.Ref[ft.ProgressRing]()
        
    class Iterate:
        def __init__(self, data):
            self.data = data
            self.pos = 0
            self.full = []
            self.chor = []
            self.seek_verse = "Verse 1"
            try:
                self.dat = re.sub("\r", "", data["lyrics"])
                self.dat = re.split("\n\n", self.dat)
            except:
                self.dat = " "
            for i, x in enumerate(self.dat):
                if re.split("\n", x)[0] in ["CHORUS", "chorus", "Chorus"]:
                    self.chor.append(x)
                    self.chor.append("CHORUS")
                if len(self.chor) > 0:
                    if i == 1:
                        pass
                    else:
                        self.full.append([x, f"Verse {i}"])
                    self.full.append(self.chor)
                    
                if len(self.chor) <= 0:
                    self.full.append([x, f"Verse {i + 1}"])        
                    
        def next(self):
            try:
                if type(self.full[self.pos]) == list and len(self.full[self.pos][0]) > 0:
                    self.seek_verse = self.full[self.pos][1]
                    return re.sub("CHORUS\n", "", self.full[self.pos][0])
                else:
                    self.seek_verse = f"Verse {self.pos + 2}"
                    return re.sub("CHORUS\n", "", self.full[self.pos][0])
            except:
                pass
            finally:    
                 if self.pos < len(self.full) - 1:
                     self.pos += 1
                 else:
                    pass
                    
        def prev(self):
            try:
                if self.pos > 0:
                     self.pos -= 1
                     if type(self.full[self.pos]) == list and len(self.full[self.pos]) > 0:
                        self.seek_verse = self.full[self.pos][1] 
                        return re.sub("CHORUS\n", "", self.full[self.pos][0])
                     else:
                        self.seek_verse = f"Verse {self.pos}"
                        return re.sub("CHORUS\n", "", self.full[self.pos][0])
                else:
                    pass
            except:
                pass
                 
    class JumpAcross:
        def __init__(self, e: dict) -> None:
            screen.update()
            self.inst = Iterate(e)
        
        def indicators(self):
                if abs(self.inst.pos) == len(self.inst.full)-1:
                    is_prev_availlable.current.visible = True
                    is_next_availlable.current.visible = False
                    
                elif abs(self.inst.pos - (len(self.inst.full)-1)) == len(self.inst.full)-1:
                    is_prev_availlable.current.visible = False
                    is_next_availlable.current.visible = True
                    
                else:
                    is_prev_availlable.current.visible = True
                    is_next_availlable.current.visible = True
                    
                        
        def next(self):
            try:
                self.indicators()
                preview_pane.current.value = self.inst.next()
                if len(preview_pane.current.value.split("\n")) < 5:
                    preview_pane.current.size = 95
                if 5 >= len(preview_pane.current.value.split("\n")) <= 10:
                    preview_pane.current.size = 70
                else:
                    if preview_pane.current.size != 95 or 70: 
                        preview_pane.current.size = 40 
                    else:
                        pass
                try:
                    song_verse.current.value = self.inst.seek_verse
                except:
                    pass
                song_number.current.value = "Song #" + str(self.inst.data["id"])
                main_disp_title.current.value = self.inst.data["title"] 
                song_key.current.value = self.inst.data["key"]
                song_number.current.value = "Song #" + str(self.inst.data["id"])
                main_disp_title.current.value = str(self.inst.data["id"]) + ". " + self.inst.data["title"]
                try:
                    main_disp.current.value = self.inst.data["lyrics"] 
                except:
                    pass
            except:
                try:
                    main_disp_title.current.value = str(self.inst.data["id"]) + ". " + self.inst.data["title"]
                except:
                    main_disp_title.current.value = "SONG TITLE"
                song_number.current.value = "Song #" + str(self.inst.data["id"])
            screen.update()
        
        def prev(self):
            try:
                self.indicators()
                preview_pane.current.value = self.inst.prev()
                if len(preview_pane.current.value.split("\n")) < 5:
                    preview_pane.current.size = 95
                if 5 >= len(preview_pane.current.value.split("\n")) <= 10:
                    preview_pane.current.size = 70
                else:
                    if preview_pane.current.size != 95 or 70: 
                        preview_pane.current.size = 40 
                    else:
                        pass 
                song_verse.current.value = self.inst.seek_verse
                song_key.current.value = self.inst.data["key"]
                main_disp_title.current.value = self.inst.data["title"] 
                song_number.current.value = "Song #" + str(self.inst.data["id"])
                main_disp_title.current.value = str(self.inst.data["id"]) + ". " + self.inst.data["title"]
            except:
                pass
            try:
                main_disp.current.value = self.inst.data["lyrics"] 
                song_number.current.value = "Song #" + str(self.inst.data["id"])
            except:
                try:
                    main_disp_title.current.value = str(self.inst.data["id"]) + ". " + self.inst.data["title"]
                except:
                    main_disp_title.current.value = "SONG TITLE"
                    
                song_number.current.value = "Song #" + str(self.inst.data["id"])
            screen.update()
            
    def add_song():
            dialog = User_Song(data={"root": screen, "pops": [success_pop_up, failed_pop_up], "db": databank.DataBank(datastore=session.get("songbook")), "ky": lambda : asyncio.create_task(screen.push_route("/etc"))})
            try:
                screen.show_dialog(dialog)
            except:
                pass
            
            
    class update_state(ft.Text):
        def __init__(self):
            super().__init__()
            self.val = "en"
            self.color = "yellow"
            
        def did_mount(self):
            self.running = True
            self.page.run_task(self.update_progress_state)

        def will_unmount(self):
            self.running = False

        async def update_progress_state(self):
            while self.running:
                self.value = session.get("update_state")
                await asyncio.sleep(.1)
                try:
                    self.update()
                    
                except:
                    pass
 
    async def erase_everything():
        await asyncio.create_task(databank.DataBank().delete_extra())
        try:
            screen.pop_dialog()
            from app.db.song_db import ContextManager
            from app.utils.rel_path import res
            try:
                c=  res(ContextManager.__dbname__)
                import os
                os.unlink(c)
            except:
                pass
        except:
            pass
        
    async def open_drawer():
        asyncio.create_task(screen.show_drawer())
            
    async def update_current_songbook(e, upd):
        def sub_list():
            controls = [
                ft.CupertinoButton(
                    padding=8, height=40, 
                    data=ind,
                    on_long_press=lambda e: add_favorite(e.control.data),
                    bgcolor="#11dbddfc",
                    on_click=lambda e: load_song(e.control.data),
                    content=ft.Row(
                    controls=[
                            ft.Image(config_json["image"]),  
                            ft.Text(str(ind) + ". " + text, color="#fe7a7a84", weight=ft.FontWeight.BOLD,no_wrap=True,size=13,overflow=ft.TextOverflow.ELLIPSIS,width=200,)]
                            ), margin=5
                            )  
                for ind, text in load_index().items()]
            return controls
        
        if e.data == 0:
            session.set("songbook", "en")
            act_float.current.visible = False
            Index_List.current.controls = sub_list()
            upd()
            await screen.close_drawer()
            screen.update()
            
        if e.data == 1:
            session.set("songbook", "sw")
            Index_List.current.controls = sub_list()
            upd()
            act_float.current.visible = False
            await screen.close_drawer()
            screen.update()
            
        if e.data == 2:
            session.set("songbook", 'bs')
            Index_List.current.controls = sub_list()
            upd()
            act_float.current.visible = False
            await screen.close_drawer()
            
            screen.update()
            
        if e.data == 3:
            session.set("songbook", 'usr')
            act_float.current.visible = True
            Index_List.current.controls = sub_list()
            upd()
            await screen.close_drawer()
            screen.update()
            
            
    def load_current_songbook() -> int:
        if session.get("songbook") == "en": return 0
        if session.get("songbook") == "sw": return 1
        if session.get("songbook") == "bs": return 2
        if session.get("songbook") == "usr": return 3
        else: session.set("songbook", "en")
        
    def favourites(handler: Callable):
        db = databank.DataBank(datastore=session.get("songbook"))
        if len(db.get_favorites()) > 0:
            screen.update()
            return ft.AlertDialog(
            adaptive=True,
            title=ft.Container(
            content=ft.Row(
                controls= [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=handler), 
                    ft.Text("Favourites")
                ]
                )),
            content=ft.ListView(
                height=300, width=400, padding=15,
                controls= [ft.CupertinoButton(on_click=lambda e: load_song(e.control.data),padding=5, data=text["id"], content=ft.Row(controls= [ft.Icon(ft.Icons.FAVORITE_BORDER_OUTLINED, color=ft.Colors.BLUE), ft.Text(text["title"], weight=ft.FontWeight.BOLD,no_wrap=True,size=12,overflow=ft.TextOverflow.ELLIPSIS, width=200,)]),margin=5,)  for text in db.get_favorites()],
                scroll=ft.ScrollMode.AUTO
            ),
            actions=[ft.TextButton("Clear all",on_click=lambda: db.clear_fav_list(success_pop_up, screen.pop_dialog)),ft.TextButton("Keep", on_click=handler)],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        
        else: 
            screen.update()
            return ft.AlertDialog(
            adaptive=True,
            title=ft.Container(
            content=ft.Row(
                controls= [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=handler),
                    ft.Text("Favourites")
                ]
                )),
            content=ft.Row(
                controls=
                [
                    ft.Text(app_messages["fav-null"], size=16, margin=25)    
                ]),
            actions=[ft.TextButton("Close", on_click=handler)],
            actions_alignment=ft.MainAxisAlignment.END,
        )
            
    def open_favourites(e: ft.Event[ft.OutlinedButton]): 
            screen.pop_dialog()
            
    def history(handler: Callable):
        db = databank.DataBank(datastore=session.get("songbook"))
        if len(db.get_history()) > 0:
            screen.update()
            return ft.AlertDialog(
            adaptive=True,
            title=ft.Container(
            content=ft.Row(
                controls= [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=handler), 
                    ft.Text("History")
                ]
                )),
            content=ft.ListView(
                height=300, width=400, padding=15,
                controls= [ft.CupertinoButton(padding=5, key=text["title"], content=ft.Row(controls= [ft.Icon(ft.Icons.HISTORY, color=ft.Colors.BLUE), ft.Text(text["title"], weight=ft.FontWeight.BOLD,no_wrap=False,size=12,overflow=ft.TextOverflow.ELLIPSIS, )]),margin=5,)  for text in db.get_history()],
                scroll=ft.ScrollMode.AUTO
            ),
            actions=[ft.TextButton("Clear all",on_click=lambda: db.clear_hist_list(success_pop_up)),ft.TextButton("Keep", on_click=handler)],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        
        else: 
            screen.update()
            return ft.AlertDialog(
            adaptive=True,
            title=ft.Container(
            content=ft.Row(
                controls= [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=handler),
                    ft.Text("History")
                ]
                )),
            content=ft.Row(
                controls=
                [
                    ft.Text(app_messages["hist-null"], size=16, margin=25)    
                ]),
            actions=[ft.TextButton("Close", on_click=handler)],
            actions_alignment=ft.MainAxisAlignment.END,
        )
            
    def open_history(e: ft.Event[ft.OutlinedButton]): 
            screen.pop_dialog()
            
    def success_pop_up(message):
        screen.show_dialog(ft.SnackBar(ft.Row(controls=[ft.Image(src=config_json["success"], width=30),ft.Text(message, size=16, color=config_json["accent_color"])]), bgcolor=config_json["blue_col"]))
        
    def failed_pop_up(message):
        screen.show_dialog(ft.SnackBar(ft.Row(controls=[ft.Image(src=config_json["failed"], width=30),ft.Text(message, size=16)]), bgcolor="red"))

    def load_index():
        db = databank.DataBank(datastore=session.get("songbook"))
        return db.load_index()
        
    def load_song(e):
        db = databank.DataBank(datastore=session.get("songbook"))
        song = db.load_song(e)
        session.set("song", song)
        try:
            song_a = session.get("song")
            preview_pane.current.value = re.split("\n\r\n", song_a['lyrics'])[0]
            song_number.current.value = "Song #" + str(song_a["id"])
            main_disp_title.current.value = song_a["title"] 
            song_key.current.value = song_a["key"]
            main_disp_title.current.value = str(song["id"]) + ". " + song_a["title"]
            main_disp.current.value = song_a["lyrics"]
            screen.update()
            
        except:
            pass
        screen.update()
        
        
    def config_presentation(e):   
        inst = JumpAcross(e)
        async def event(ev: ft.KeyboardEvent):                 
            if ev.key in ["-", "_"] and ev.alt:
                if screen.window.opacity >= 0.5:
                    screen.window.opacity -= .01
                    
            if ev.key in ["+", "="] and ev.alt:
                if screen.window.opacity < 1:
                    screen.window.opacity += .01
                 
            if ev.key == " ":
                if  main_disp_title.current.visible == True:
                    try:
                        main_disp_title.current.visible = False
                        bottom_disp.current.visible = False
                        div_tp.current.visible = False
                        screen.update()
                    except:
                        pass
                else:
                    try:
                        main_disp_title.current.visible = True
                        bottom_disp.current.visible = True
                        div_tp.current.visible = True
                        screen.update()
                    except:
                        pass
                
            if ev.key == "E" and ev.ctrl:
                preview_pane.current.text_align = ft.TextAlign.CENTER
                screen.update()
                
            if ev.key in ["_","-"] and ev.ctrl:
                if preview_pane.current.size >= 30:
                    preview_pane.current.size -= 1
                    screen.update()
                else:
                    pass
                
                
            if ev.key in ["+","="] and ev.ctrl:
                if preview_pane.current.size <= 85:
                    preview_pane.current.size += 1
                    screen.update()
                else:
                    pass
                
            if ev.key == "Enter":
                await asyncio.create_task(screen.push_route("/presentation"))
                
            if ev.key in ["Arrow Up", "Arrow Left"]:
                inst.prev()
                
            if ev.key in ["Arrow Down", "Arrow Right"]:
                inst.next()
                
            if ev.key == "Escape":
                screen.window.full_screen = False
                screen.window.frameless = False
                screen.window.title_bar_hidden =False
                screen.window.opacity = 1
                await asyncio.create_task(screen.push_route("/"))
                
        inst.next()
        screen.on_keyboard_event = event
        screen.update()
        
    def add_favorite(e):
        # ADDING/REMOVING TO FAVORITE
        try:
            db = databank.DataBank(datastore=session.get("songbook"))
            if db.is_fav(e)[0] in [False, None]:
                db.add_to_fav(e)
                success_pop_up(message=app_messages["fav-1"])
            else:
                db.remove_fav(e)
                failed_pop_up(message=app_messages["fav-0"])
        except:
            pass
    
    def fucused(e):
        e.control.width += 300
        e.control.border_color = config_json["accent_color"]
        
    def unfucus(e):
        e.control.width -= 300
        e.control.border_color = "transparent"
     
    def access_layers():
        # Enabling auto update fetching state from the database
        def auto_upd():
            is_auto_upd_on = databank.DataBank().check_auto_update()["aup"]
            if is_auto_upd_on == True and session.get("songbook") != "usr": asyncio.create_task(update_songbook())
            else: pass
                  
        def theme_stete():
            # THEME UPDATEER
            db = databank.DataBank()
            if db.load_theme()["theme"] in [False, 0]:
                screen.theme_mode = ft.ThemeMode.LIGHT
                
            if db.load_theme()["theme"] in [True, 1]:
                screen.theme_mode = ft.ThemeMode.DARK

            if db.load_theme()["theme"] not in [True, 0, 1, False]:
                screen.theme_mode = ft.ThemeMode.SYSTEM
                
                
        auto_upd()
        theme_stete()
        def search(e):
            search_str = e.control.value.upper()
            Index_List.current.controls = [
                ft.CupertinoButton(
                    padding=8, height=40, 
                    data=ind,
                    on_long_press=lambda e: add_favorite(e.control.data),
                    bgcolor="#11dbddfc",
                    on_click=lambda e: load_song(e.control.data),
                    content=ft.Row(
                    controls=[
                            ft.Image(config_json["image"]),  
                            ft.Text(str(ind) + ". " + text, color="#fe7a7a84", weight=ft.FontWeight.BOLD,no_wrap=True,size=13,overflow=ft.TextOverflow.ELLIPSIS,width=200,)]
                            ), margin=5, width=300
                            )  
                for ind, text in load_index().items()
                if search_str in text.upper() or search_str in str(ind)]
            
            search_res.current.value = f"{len(Index_List.current.controls)} found"
            screen.update()
            
        screen.views.clear()
        screen.update()
        
        def handle(e: ft.KeyboardEvent):
            if e.key == "Enter":
                asyncio.create_task(screen.push_route("/presentation"))
                
        screen.update()
        screen.on_keyboard_event = lambda e: handle(e)
        screen.views.append(ft.View(
                bgcolor="",
                route="/",
                padding=0,
                drawer = ft.NavigationDrawer(
                    controls=
                    [
                        ft.Row(
                          controls=
                          [
                              ft.Image(config_json["image"],expand=True, margin=20)
                          ]  
                        ),
                        ft.Text(config_json["name"], text_align=ft.TextAlign.CENTER, size=22, weight=ft.FontWeight.BOLD),
                        ft.Container(content=ft.Row(height=0.5), bgcolor="grey",margin=10),
                        
                        ft.Row(controls=[ft.Text("Select songbook", color="grey", margin=10, size=16)], margin=10),
                        
                        ft.NavigationDrawerDestination(label="Only Believe",selected_icon=ft.Icons.CHECKLIST,icon=ft.Icons.LIBRARY_BOOKS), 
                        ft.NavigationDrawerDestination(label="Nyimbo za Injili",selected_icon=ft.Icons.CHECKLIST,icon=ft.Icons.LIBRARY_BOOKS,),
                        ft.NavigationDrawerDestination(label="Believer's Songs",selected_icon=ft.Icons.CHECKLIST,icon=ft.Icons.LIBRARY_BOOKS, disabled=False),
                        # ft.NavigationDrawerDestination(label="Third Exodus",selected_icon=ft.Icons.CHECKLIST,icon=ft.Icons.LIBRARY_BOOKS, disabled=True),
                         
                        ft.Row(controls=[ft.Text("Select user-defined", color="grey", margin=10, size=16)], margin=10),
                        
                        ft.NavigationDrawerDestination(label="My library",selected_icon=ft.Icons.CHECKLIST,icon=ft.Icons.LIBRARY_BOOKS, disabled=False), 
                        
                         
                        ft.Row(controls=[ft.Text("", color="grey")], expand=True, height=50, alignment=ft.MainAxisAlignment.SPACE_AROUND),
                        ft.Container(content=ft.Row(height=0.5), bgcolor="grey",margin=10),
                        
                        ft.Row(controls=[ft.Text(config_json["copy"], color="grey")], expand=True, height=30, alignment=ft.MainAxisAlignment.SPACE_AROUND),
                        ft.Row(controls=[ft.Text(config_json["version"], color="grey")], expand=True, height=30, alignment=ft.MainAxisAlignment.CENTER),
                        
                    ],on_change=lambda e: asyncio.create_task(update_current_songbook(e, auto_upd)), indicator_color='blue', selected_index=load_current_songbook() if not None else 0 
                ),
            floating_action_button= ft.FloatingActionButton(ref=act_float, on_click=add_song,
                icon=ft.Icons.ADD, bgcolor=config_json["blue_col"], hover_color="pink",visible=True if session.get("songbook") == "usr" else False,margin=20, 
            ),
            appbar= ft.AppBar(title_spacing=10, actions_padding=10,center_title=True,
            leading=ft.IconButton(ft.Icons.MENU, tooltip="Menu", on_click=open_drawer, icon_size=30),
            bgcolor="blue80",
            title=ft.TextField(bgcolor="transparent", adaptive=True, on_blur=lambda e: unfucus(e),on_focus=lambda e: fucused(e),icon=ft.Icons.SEARCH, border_color="transparent", hint_text="Search song here...", on_change=search, cursor_color=config_json["accent_color"], focus_color=config_json["accent_color"], fill_color="#12ccffff",border_radius=20, selection_color="orange", height=40, cursor_height=20, width=300),
            actions=[
                    ft.ProgressRing(ref=Progress_ring, visible=False,color=config_json["accent_color"], width=20, height=20, margin=ft.Margin.only(right=10)),update_state(),
                    ft.IconButton(icon=ft.Icons.PLAY_ARROW, tooltip="present song", on_click=lambda: asyncio.create_task(screen.push_route("/presentation")), bgcolor="#442f3eff", margin=ft.Margin.only(right=10, left=15)),
                    ft.IconButton(ft.Icons.FAVORITE, tooltip="favourites", on_click=lambda e: screen.show_dialog(favourites(open_favourites)), bgcolor="#442f3eff", margin=ft.Margin.only(right=10)), 
                    ft.IconButton(ft.Icons.SETTINGS, tooltip="settings", on_click=lambda: asyncio.create_task(screen.push_route("/settings")), bgcolor="#442f3eff", margin=ft.Margin.only(right=10)), 
                    ft.PopupMenuButton(bgcolor="blue",menu_padding=5, padding=10,
            items=[ft.PopupMenuItem(icon=ft.Icons.UPDATE, content="Update", on_click=lambda: asyncio.create_task(update_songbook())), ft.PopupMenuItem(icon=ft.Icons.ARCHIVE, content="History", on_click=lambda e: screen.show_dialog(history(open_history))), ft.PopupMenuItem(icon=ft.Icons.INFO, content="About", on_click=lambda: asyncio.create_task(screen.push_route("/about")))],
            menu_position=ft.PopupMenuPosition.OVER)], toolbar_height=75, color=config_json["accent_color"]),spacing=10,
            controls=
            [ 
                LsbContentBody(
                    col1=
                    [
                            ft.Row(
                            controls= [
                                ft.Text("SONG INDEX", weight=ft.FontWeight.BOLD, color="#882f3eff"),
                                ft.Text(ref=search_res, value="0 found", weight=ft.FontWeight.BOLD, color="#882f3eff") 
                            ], margin=ft.Margin.only(left=20, right=20), alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                            ),
                            
                            ft.ListView(
                            ref=Index_List,
                            controls= [ft.CupertinoButton(padding=8, height=40,data=ind, on_long_press=lambda e: add_favorite(e.control.data),bgcolor="#11dbddfc",on_click=lambda e: load_song(e.control.data),content=ft.Row(controls=[ft.Image(config_json["image"]), ft.Text(str(ind) + ". " + text, color="#fe7a7a84", weight=ft.FontWeight.BOLD,no_wrap=True,size=13,overflow=ft.TextOverflow.ELLIPSIS,width=200,)]), margin=5,)  for ind, text in load_index().items()],
                            scroll=ft.ScrollMode.AUTO, expand=True, width =300
                            )
                        ],
                    col2 =
                        [
                            ft.Column(
                                controls=
                                [
                                    ft.Row(controls=[ft.Text("Sample Preview",expand=True, size=26, italic=True,text_align=ft.TextAlign.CENTER, weight=ft.FontWeight.BOLD, color="#79666666"),]), 
                                    ft.Container(
                                        height=.3,
                                        bgcolor="grey",
                                        expand=True,
                                        
                                    ),
                            ft.Row(
                                
                                controls=
                                [
                                    ft.Column(controls=[ft.Text(ref=preview_pane, tooltip="click here and press enter for projection",value="\n\n\nPlease select a song to preview \nor update the app \nGod bless you!\n\n",text_align=ft.TextAlign.CENTER, size=28, weight=ft.FontWeight.W_500, opacity=.6)], scroll=ft.ScrollMode.HIDDEN, height=450),
                                ], alignment=ft.MainAxisAlignment.SPACE_AROUND, expand=True
                            )
                                ],
                            ),
                            ft.Row(
                                controls=
                                [
                                    ft.Text(ref=song_number, value='Song #0', color="grey"),
                                    ft.Text(ref=song_key, value="Key", color="grey"),
                                    ft.Row(controls=[ft.Icon(ft.Icons.ARROW_DOWNWARD, color="grey"), ft.Icon(ft.Icons.ARROW_UPWARD, color="grey")]),
                                ], alignment=ft.MainAxisAlignment.SPACE_AROUND, margin=2, expand=True
                                ),
                        ],
                        
                        col3 = 
                        [
                        ft.Row(
                                controls= 
                                [
                                ft.Column(
                                    spacing=5,
                                controls = [
                                    ft.Row(controls = [ft.Text(ref=main_disp_title, value="", size=16, width=290,text_align=ft.TextAlign.CENTER, weight=ft.FontWeight.BOLD ,selectable=True),], alignment=ft.MainAxisAlignment.SPACE_AROUND),
                                    ft.Text(ref=main_disp, value="", size=12, width=300, selectable=True, expand=True, text_align=ft.TextAlign.CENTER),
                                    ft.Row(controls=[ft.Image(src=config_json["image"], width=100, opacity=.6),], alignment=ft.MainAxisAlignment.SPACE_AROUND,expand=True, width=300),
                                    ft.Row(controls=[ft.Text(""), ft.Text(config_json["description"], weight=ft.FontWeight.BOLD, opacity=.6, color=ft.Colors.BLUE), ft.Text("")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, expand=True, width=300),
                                    ft.Row(controls=[ft.Text(""), ft.Text(config_json["copy"], opacity=.6), ft.Text("")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, expand=True, width=300),
                                    ft.Row(controls=[ft.Text(""), ft.Text(config_json["version"], opacity=.6), ft.Text("")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, expand=True, width=300),
                                ], scroll=ft.ScrollMode.ADAPTIVE,
                            )
                        
                                ], alignment=ft.MainAxisAlignment.SPACE_AROUND,
                                ),
                        ],                         
                ),                
            ]
        ))
        screen.update()
        try:
            if session.get("song"): 
                song_a = session.get("song")
                preview_pane.current.value = re.split("\n\r\n", song_a['lyrics'])[0]
                song_number.current.value = "Song #" + str(song_a["id"])
                main_disp_title.current.value = song_a["title"] 
                song_key.current.value = song_a["key"]
                main_disp_title.current.value = str(song_a["id"]) + ". " + song_a["title"]
                main_disp.current.value = song_a["lyrics"]
                screen.update()
            else:
                try:
                    session.set("song", databank.DataBank().load_song(1))
                    song_a = session.get("song")
                    preview_pane.current.value = re.split("\n\r\n", song_a['lyrics'])[0]
                    song_number.current.value = "Song #" + str(song_a["id"])
                    main_disp_title.current.value = song_a["title"] 
                    song_key.current.value = song_a["key"]
                    main_disp_title.current.value = str(song_a["id"]) + ". " + song_a["title"]
                    main_disp.current.value = song_a["lyrics"]
                    screen.update()
                except:
                    screen.update()
        except:
            screen.update()
        screen.update()
                    
        if screen.route == "/presentation":
            screen.update()
            def update_history():
                databank.DataBank(datastore=session.get("songbook")).add_to_history(session.get("song")["id"], session.get("song")["title"])
            
            async def handle_exit(e: ft.KeyboardEvent) -> None:
                if e.key == "Escape":
                    screen.window.opacity = 1
                    screen.window.full_screen = False
                    screen.window.frameless = False
                    screen.window.title_bar_hidden =False
                    asyncio.create_task(screen.push_route("/"))
                    screen.update()
                
            screen.window.frameless = True
            screen.window.opacity = 1
            screen.padding = 0
            screen.window.title_bar_hidden =True
            screen.window.full_screen = True
            update_history()
            screen.on_keyboard_event = lambda e: asyncio.create_task(handle_exit(e))
            screen.views.clear()
            screen.views.append(
                LsbNavControl(
                    path="/presentation",
                    controls=
                    [
                       ft.Container(
                           ft.Column(
                               controls=
                               [    
                                #    PresentModeTop(main_disp_title) ,
                                #    ft.Container(ft.Row(height=1),padding=1, ref=div_tp,  bgcolor="grey", height=1.5, margin=2),
                                   PresentModeContent(preview_pane),
                                #    ft.Container(ft.Row(height=1),padding=0,expand=True),
                                   
                                   # footer div
                                   ft.Container(
                                       ft.Row(
                                           ref=bottom_disp,
                                       controls=[
                                           ft.Row(
                                               
                                               controls= 
                                               [
                                                   ft.Text(value="Song #0", ref=song_number, size=18, weight=ft.FontWeight.BOLD, color="grey")
                                               ]
                                               ),
                                           ft.Row(controls=
                                                [
                                                    ft.Text("Key", ref=song_key,size=18, weight=ft.FontWeight.BOLD, color="grey")
                                                ]
                                                ),
                                           ft.Row(controls=
                                                [
                                                    ft.Text(ref=song_verse, value="Verse", size=18, weight=ft.FontWeight.BOLD, color="grey"),
                                                    ft.Icon(ref=is_next_availlable, icon=ft.Icons.ARROW_DOWNWARD, color="grey"),
                                                    ft.Icon(ref=is_prev_availlable, icon=ft.Icons.ARROW_UPWARD, color="grey"),
                                                ]
                                                ),
                                           
                                           ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                                    ),padding=10,),

                               ],
                               ), 
                           
                           bgcolor="black", expand=True),
                    ],
                )
            )
            config_presentation(session.get("song"))
            screen.update()
            
        if screen.route == "/settings":
            screen.update()           
            sheet = ft.CupertinoActionSheet(
                    title=ft.Text(app_messages["confirm-reset"], size=22, text_align=ft.TextAlign.CENTER, weight=ft.FontWeight.BOLD),
                    message=ft.Text("This action can't be undone!", color=config_json["blue_col"], text_align=ft.TextAlign.CENTER),
                    actions=[

                            ft.CupertinoActionSheetAction(
                                        content=ft.Text("Erase everything"), destructive=True, on_click=erase_everything
                             ),
                            ],
                                cancel=ft.CupertinoActionSheetAction(content=ft.Text("Cancel"), on_click=screen.pop_dialog),
                            )
            
            def confirm(action):
                if action == "reset":
                    screen.show_dialog(ft.CupertinoBottomSheet(sheet))
                if action == "delete":
                    pass
            
            def auto_update():
                cr = databank.DataBank().check_auto_update()["aup"]
                if cr == True:
                    return True
                if cr == False:
                    return False
                return False
            
            def cur_theme():
                cr = databank.DataBank().load_theme()["theme"]
                if cr == True:
                    return True
                if cr == False:
                    return False
                return False
            
            async def theme_sts(e):
                # THEME UPDATEER
                try:
                    db = databank.DataBank()
                    if db.load_theme()["theme"] in [False, 0, None, '']:
                        db.update_theme(True)
                        success_pop_up(message=app_messages["dark-1"])
                        screen.theme_mode = ft.ThemeMode.DARK
                        screen.update()
                        
                    elif db.load_theme()["theme"] in [True, 1, None, '']:
                        db.update_theme(False)
                        screen.theme_mode = ft.ThemeMode.LIGHT
                        success_pop_up(message=app_messages["dark-0"])
                        screen.update()
                        
                except:
                    pass
            async def reset_theme():
                databank.DataBank().reset_theme()
                screen.theme_mode = ft.ThemeMode.SYSTEM
                success_pop_up(message=app_messages["dark-sys"])
                screen.update()
                
            async def auto_updater(e):
            # AUTO UPDATEER
                try:
                    db = databank.DataBank()
                    if db.check_auto_update()["aup"] in [False, 0]:
                        db.auto_update(True)
                        success_pop_up(message=app_messages["auto-upd-1"])
                        
                    elif db.check_auto_update()["aup"] in [True, 1]:
                        db.auto_update(False)
                        success_pop_up(message=app_messages["auto-upd-0"])
                        
                except:
                    pass
                    
            async def go_back(e: ft.KeyboardEvent):
                if e.key == "Escape":
                    await asyncio.create_task(screen.push_route("/"))
                    
            async def back():
                await asyncio.create_task(screen.push_route("/"))
                
            screen.update() 
            screen.on_keyboard_event = lambda e: go_back(e)
            screen.views.clear()
            screen.views.append(
                LsbSettingsControl(
                    {"exit": lambda : asyncio.create_task(back())},
                    path="/settings",
                    
                    controls=
                    [
                        ft.Container(
                            content=
                            ft.Row(
                                controls=
                                [  
                                    ft.Column( 
                                        controls=
                                        [
                                        ft.Text(value="General settings", size=26),
                                        ft.Row(
                                            controls= 
                                            [
                                                ft.Row(controls=[ ft.Text("Enable auto-update"),] ),
                                                ft.Row(controls= [ft.Switch(height=25, active_color="activeblue", value=auto_update(), ref=toggle_update, on_change=lambda : asyncio.create_task(auto_updater(session.get("is_auto_update_on"))))])
                                            ], alignment=ft.MainAxisAlignment.SPACE_EVENLY, margin=10,
                                        ), 
                                        ft.Row(
                                            controls= 
                                            [
                                                ft.Row(controls= [ ft.Text("Toggle theme light/dark")]),
                                                ft.Row(controls= [ ft.Switch(ref=toggle_theme, value=cur_theme(), height=25, active_color="activeblue", on_change=lambda: asyncio.create_task(theme_sts(session.get("current_app_theme"))))])
                                                
                                            ], alignment=ft.MainAxisAlignment.SPACE_EVENLY, margin=10
                                        ),

                                        ], 
                                        ),
                                ft.Column(
                                    controls=
                                    [
                                        ft.Text(value="Theme settings", size=26),
                                        ft.Row(
                                            controls=
                                            [
                                                ft.Row( controls=[ ft.Text("Reset theme"), ] ),
                                                ft.Row( controls= [ft.IconButton(icon=ft.Icons.CHECK, icon_color=config_json["blue_col"], on_click=lambda : asyncio.create_task(reset_theme()))]),
                                            ], alignment=ft.MainAxisAlignment.SPACE_EVENLY, margin=10,
                                        ),
                                        
                                        ]),     
                                ft.Column(
                                    controls=
                                    [
                                        ft.Text(value="Advanced settings", size=26),
                                        ft.Row(
                                            controls=
                                            [
                                                
                                                ft.Row( controls= [
                                                    ft.FilledButton(content="Restore factory settings", data="reset", bgcolor="red", on_click=lambda e : confirm(e.control.data))
                                                ])
                                            ], alignment=ft.MainAxisAlignment.SPACE_AROUND, margin=10,
                                        ),
                                        ]),     
                                ],  alignment=ft.MainAxisAlignment.SPACE_AROUND
                            ), padding=30, bgcolor="", margin=20,
                        )
                        
                    ]
                )
            )   
            screen.update()
            session.set("is_auto_update_on", databank.DataBank().check_auto_update()["aup"])    
            session.set("current_app_theme", databank.DataBank().load_theme()["theme"])
            screen.update()
            
        if screen.route == "/etc":
            screen.update()
            screen.views.clear()
            asyncio.create_task(screen.push_route("/"))
            screen.update()
            
        if screen.route == "/about":
            screen.update()
            screen.views.clear()
            screen.update()
            screen.views.append(ft.View(
                route="/about",
                appbar= ft.AppBar(
                leading=ft.IconButton(ft.Icons.ARROW_BACK, tooltip="back", icon_size=28, on_click=lambda: asyncio.create_task(screen.push_route("/"))),
                bgcolor=config_json["blue_col"],
                title=ft.Text(ref=main_disp_title, value="About", size=30),
                actions=[], toolbar_height=75, color=config_json["accent_color"]),
                controls=
                [
                    # ft.Image(config_json["image"], margin=30, placeholder_fit=ft.BoxFit(ft.BoxFit.COVER)),
                    ft.Container(
                    ft.Row(
                      controls=
                      [
                        ft.Image(config_json["image"], width=200, tooltip=config_json["name"]),
                        ft.Icon(ft.Icons.ARROW_BACK, size=100, color="grey"),
                        ft.Image(config_json["dev-pic"], width=120, tooltip="The developer"),
                          
                      ], alignment=ft.MainAxisAlignment.CENTER
                    ),  border_radius=20, margin=10, border=ft.Border.all(0.5, config_json["blue_col"]), padding=20
                    ),
                    
                    ft.Card(
                            shadow_color=ft.Colors.ON_PRIMARY,margin=10,
                            content=ft.Container(
                                margin=10,
                                padding=10,
                                content=ft.ListTile(
                                    leading=ft.Icon(ft.Icons.APP_REGISTRATION, size=40),
                                    title=ft.Text(config_json["name"], weight=ft.FontWeight.BOLD, size=20),
                                    subtitle=ft.Column(
                                        controls= 
                                        [
                                            ft.Text(config_json["copy"]),
                                            ft.Text(f"#{config_json["description"]}"),
                                            ft.Text(f" {config_json["version"]}", text_align=ft.TextAlign.CENTER),
                                        ]
                                    ), title_alignment=ft.ListTileTitleAlignment.CENTER
                                ),
                            ),
                        ),
                    ft.Card(
                            shadow_color=ft.Colors.ON_PRIMARY,margin=10,
                            content=ft.Container(
                                margin=10,
                                padding=10,
                                content=ft.ListTile(
                                    leading=ft.Icon(ft.Icons.LOCATION_CITY, size=40),
                                    title=ft.Text("Developer(Core)", weight=ft.FontWeight.BOLD, size=20),
                                    subtitle=ft.Column(
                                        controls=
                                        [
                                            ft.Text(config_json["dev"]),
                                            ft.Text(config_json["dev-mail"], on_tap=lambda : asyncio.create_task(ft.UrlLauncher().launch_url(f"tel:{re.sub(" ", "", config_json["dev-tel"])}"))),
                                            ft.Text(config_json["dev-post"], text_align=ft.TextAlign.CENTER),
                                            ft.Text(config_json["dev-loc"], text_align=ft.TextAlign.CENTER),
                                        ]
                                    ), title_alignment=ft.ListTileTitleAlignment.CENTER
                                ),
                            ),
                        ),
                    ft.Card(
                            shadow_color=ft.Colors.ON_PRIMARY,margin=10,
                            content=ft.Container(
                                margin=10,
                                padding=10,
                                content=ft.ListTile(
                                    leading=ft.Icon(ft.Icons.LOCATION_CITY, size=40),
                                    title=ft.Text("Developer", weight=ft.FontWeight.BOLD, size=20),
                                    subtitle=ft.Column(
                                        controls=
                                        [
                                            ft.Text(config_json["dev1"]),
                                            ft.Text(config_json["dev1-mail"], on_tap=lambda : asyncio.create_task(ft.UrlLauncher().launch_url(f"tel:{re.sub(" ", "", config_json["dev1-tel"])}"))),
                                            ft.Text(config_json["dev1-post"], text_align=ft.TextAlign.CENTER),
                                            ft.Text(config_json["dev1-loc"], text_align=ft.TextAlign.CENTER),
                                        ]
                                    ), title_alignment=ft.ListTileTitleAlignment.CENTER
                                ),
                            ),
                        ),
                    
                ], scroll=ft.ScrollMode.HIDDEN,
                bottom_appbar= ft.BottomAppBar(
                    
                    content=ft.Row(
                        controls=
                        [
                            ft.IconButton(ft.Icons.PHONE, on_click=lambda : asyncio.create_task(ft.UrlLauncher().launch_url(config_json["dev-tel"])), tooltip="call"), 
                            ft.IconButton(ft.Icons.EMAIL, on_click=lambda : asyncio.create_task(ft.UrlLauncher().launch_url(f"mailto:{config_json['dev-mail']}")), tooltip="email"),
                            ], alignment=ft.MainAxisAlignment.CENTER
                        ),
                    border_radius=50, margin=20
                    
                )
            ))
            screen.update()
            
    async def layer_access_pop(e):
        screen.views.remove(e.view)
        layered = screen.views[-1]
        await screen.push_route(str(layered.route))

    async def update_songbook():
        thread = threading.Thread(target=CheckSessionUpdates, args=([success_pop_up, screen, session, Progress_ring]), daemon=True)
        screen.run_thread(thread.start)
        screen.update()
        return True
    
    screen.theme = ft.Theme(color_scheme_seed=ft.Colors.BLUE_200)
    screen.on_route_change = access_layers
    screen.on_view_pop = layer_access_pop
    screen.padding = 0
    access_layers()
    
ft.run(main)