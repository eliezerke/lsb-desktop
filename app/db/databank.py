from app.db import database
from app.other.q1 import (
    DEFAULT_SETTINGS, 
    DEFAULT_TABLES, 
    CUR_THEME, 
    THEME_UPDATE,
    NEW_SONG, 
    LOAD_CURRENT_SONG, 
    LOAD_SONG_BY_ID, 
    LOAD_SONG_BY_TITLE, 
    SONG_INDEX, 
    LOAD_MAIN_SETTINGS, 
    LOAD_FAVORITES,
    CHECK_FAV_BY_ID,
    SET_REM_FAVORITE,
    EN_CLEAR_FAVOURITES,
    GET_HISTORY,
    AUTO_UPDATE,
    IS_AUTO_UPDATE_ENABLED,
    WHATS_NEW,
    WRITE_HISTORY,
    CLEAR_HIST
    )
from app.other.destructive import DESTRUCT_TABLES, RES_THEME

from app.structures import song_struct

class DataBank():
    def __init__(self, datastore: str | None = None) -> None:
        self.datastore = "en" if datastore is None else datastore
        self.formatter = song_struct.SongStruct
        self.fav = song_struct.Favorites 
        self.hist = song_struct.History
        self.conn = database.ContextManager
        self.initialize_db()
        
    def whats_new(self) -> list:
        with self.conn() as new:
            new.execute(WHATS_NEW.format(self.datastore))
            what_i_have = new.fetchall()
            return what_i_have
        
    def check_auto_update(self) -> dict:
            with self.conn() as db:
                try:
                    db.execute(IS_AUTO_UPDATE_ENABLED)
                    res = db.fetchone()
                    res = {"aup": res[0]}
                except:
                    res = {"aup": False}
                return res
        
    def auto_update(self, state):
        with self.conn() as db:
            try:
                db.execute(AUTO_UPDATE.format(state))
                db.connection.commit()
            except:
                pass
                
        
    def load_index(self) -> dict:
        index = {}
        with self.conn() as db:
            try:
                db.execute(SONG_INDEX.format(self.datastore))
                res = db.fetchall()
            except:
                res = []
            try:
                for x in res: index[x[0]] = x[1]
            except: 
                pass
            return index
        
    def load_song(self, id) -> dict:
        with self.conn() as db:
            try:
                db.execute(LOAD_SONG_BY_ID.format(self.datastore, int(id)))
                res = db.fetchone()
                res = self.formatter(id=res[0], title=res[1], lyrics=res[2], key=res[3], favorite=res[4])
            except:
                res = self.formatter()
            return res.as_json()
        
    def load_song_by_title(self, id) -> dict:
        with self.conn() as db:
            try:
                db.execute(LOAD_SONG_BY_TITLE.format(self.datastore, str(id)))
                res = db.fetchone()
                res = self.formatter(id=res[0], title=res[1], lyrics=res[2], key=res[3], favorite=res[4])
            except:
                res = self.formatter()
            return res.as_json()
        
    def load_settings(self) -> list:
            with self.conn() as db:
                # first i load main settings 
                # then i'll load the instance settings
                
                try:
                    db.execute(LOAD_MAIN_SETTINGS)
                    res = db.fetchall()
                except:
                    res = []
                return res
            
    def load_theme(self) -> dict:
            with self.conn() as db:
                try:
                    db.execute(CUR_THEME)
                    res = db.fetchone()
                    res = {"theme": res[0]}
                except:
                    res = {"theme": False}
                return res
    
    def update_theme(self, value):
        with self.conn() as db:
            try:
                db.execute(THEME_UPDATE.format(value))
                db.connection.commit()
                return True
            except:
                return False
        
    def initialize_db(self) -> None:
        """ Here we initialize all tables ino the db and parse default values """
        with self.conn() as db:
            for table in DEFAULT_TABLES:
                try:
                    db.execute(table)
                    db.connection.commit()
                except:
                    pass
                
            for table in DEFAULT_SETTINGS:
                try:
                    db.execute(table)
                    db.connection.commit()
                except:
                    pass
            
    def insert_song(self, data: dict) -> bool:
        with self.conn() as db:
            try:
                db.execute(NEW_SONG.format(self.datastore), (data["id"], data["title"], data["lyrics"],data["key"]))
                db.connection.commit()
                return True
            except:
                return False
          
    def default_song(self):
        with self.conn() as db:
            try:
                db.execute(LOAD_CURRENT_SONG)
                res = int(db.fetchone()[0])
            except:
                res = -1
            
            if res > 0:
                return res
            else:
                return 1
            
    def is_fav(self, id):
        with self.conn() as db:
            res = db.execute(CHECK_FAV_BY_ID.format(self.datastore, id))
            res = res.fetchone()
        return res
        
    def add_to_fav(self, id):
        with self.conn() as db:
            res = db.execute(SET_REM_FAVORITE.format(self.datastore, True, id))
            res = res.fetchone()
            db.connection.commit()
        return res
    
    def remove_fav(self, id):
        with self.conn() as db:
            res = db.execute(SET_REM_FAVORITE.format(self.datastore, False, id))
            res = res.fetchone()
            db.connection.commit()
        return res
    
    def clear_fav_list(self, msg, handler):
        with self.conn() as db:
            db.execute(EN_CLEAR_FAVOURITES.format(self.datastore)) 
            db.connection.commit()
            handler()
            msg(message="Favorites list cleared successfully!")
        return True  
    
    def get_favorites(self) -> list:
        fav = []
        with self.conn() as db:
            db.execute(LOAD_FAVORITES.format(self.datastore))
            res = db.fetchall()
            for i in res:
                self.fav(i)
                fav.append(self.fav(i).jsonify())
        return fav 
    
    def get_history(self) -> list:
        histr = []
        with self.conn() as db:
            db.execute(GET_HISTORY.format(self.datastore))
            res = db.fetchall()
            for i in res:
                self.hist(i)
                histr.append(self.hist(i).jsonify())
        return histr 
    
    def add_to_history(self, id, title):
        with self.conn() as db:
            try:
                db.execute(WRITE_HISTORY.format(self.datastore, id, title))
                db.connection.commit()
            except:
                pass
        
    def clear_hist_list(self, handler):
        with self.conn() as db:
            db.execute(CLEAR_HIST.format(self.datastore)) 
            db.connection.commit()
            handler(message="All history cleared successfully!")
            
    async def delete_extra(self):
        with self.conn() as db:
            for table in DESTRUCT_TABLES:
                try:
                    db.execute(table)
                    db.connection.commit()
                    return True
                except:
                    return False
                
                    
    def reset_theme(self):
        with self.conn() as db:
            try:
                db.execute(RES_THEME)
                db.connection.commit()
            except Exception as e:
                print(e)