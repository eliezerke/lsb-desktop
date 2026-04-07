import os
import app.utils.rel_path as paths

class ContextManager(object): 
    __dbname__ = "lsb_songbook_db.lsb"
    
    def __init__(self):
        from sqlite3 import connect
        try:
            self.conn = connect(os.path.join("util", paths.res(self.__dbname__)))
        except:
            try:
                self.conn = connect(paths.res(self.__dbname__))
            except:
                pass
            
    def __enter__(self):
        cur = self.conn.cursor()
        return cur
    
    def __exit__(self, exc_type, exc, tb):
        self.conn.close()
        
    def __repr__(self) -> str:
        return f":db<{self}>"