import requests
from app.db import databank
import time
class AppUpdaterObject():
    """
        This class is responsible for contacting the server and 
        requesting song info from it.
        __init__(self) -> None:
        setting up the download env for the app
        
        from here we import this module to the ui for updates
        
        but we use threading module in the ui to manage the while loop 
        found in this class to ensure no bugs e.g., 
            - app slow down
            - cuncurency
            - sync
        in ui we import this module -> auto
        
        from auto import CheckSessionUpdates as bck
        from threading import Thread
        
        thread = Thread(target=bck, args=(success_pop, failed_pop, root_window, book_name, banner), daemon=True)
        thread.start()
            # code #
        thread.join()
        
        <dev.eliezer.media@gmail.com>
        
    """
    
    def __init__(self, bk_data) -> None:
        self.db = databank.DataBank(datastore=bk_data)
        self.bk_data = bk_data
    """ Does the uploading, syncing and fetching of requested information to-from the api update/"""
    def download(self):
        global act
        try:
            req = requests.post("https://eliezerkenya.pythonanywhere.com/api/lsb/update/", headers={"Content-Type": "application/json"}, json={"update-lib": self.bk_data, "what_i_have": self.db.whats_new()})
            return req.json()
        except:
            return {}
        
class CheckSessionUpdates(object):
    """ 
    ***              ****                ****             ****       ****
    Manipulating stuff using the CheckSessionUpdates class as our parent class 
    But not through inheritance.  
      
    <dev.eliezer.media@gmail.com>
    """
    def __init__(self, pop_up, screen, bk_data, ring):
        self.up = AppUpdaterObject(bk_data.get("songbook"))
        def categ(dt):
            if dt == "en":
                return "English"
            if dt == "sw":
                return "Swahili"
            if dt == "bs":
                return "Believer's"
            
        downl = self.up.download()
        bk_data.set("update_state", f"Update {categ(bk_data.get("songbook"))} infobase > updates...")
        try:
            ring.current.visible = True
        except:
            pass
        screen.update()
        time.sleep(1)
        self.db = databank.DataBank(datastore=bk_data.get("songbook"))
        if downl == []:
            bk_data.set("update_state", "Error:: content not on server!")
            time.sleep(1)
            
        for i, song in enumerate(downl):
                while self.db.insert_song(data=song):
                    try:
                        ring.current.visible = True
                    except:
                        pass
                    screen.update()
                    bk_data.set("update_state" ,f"Progress:: verifying & installing -> <{bk_data.get("songbook")}-lib> | {song["id"]}")
                    

                    if i == len(downl) -1:
                        bk_data.set("update_state", "Successfully updated:: restart or search")
                        
                        time.sleep(1)
                        pop_up(message="Update complete!")
                        screen.update()     
                                 
        try:
            ring.current.visible = False
        except:
            pass
        screen.update()
        bk_data.set("update_state", "")
        
