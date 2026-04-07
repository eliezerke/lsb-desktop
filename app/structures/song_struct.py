from dataclasses import dataclass, asdict
from typing import Any

@dataclass
class SongStruct:
    id: int | None
    title: str | None
    lyrics: str | None
    favorite: bool | None
    approved: bool | None
    key: str | None
    
    def __repr__(self) -> str:
        return f"Song: {self.id} -> {self.title}, approved: {self.approved}, in-favorites: {self.favorite}"
    
    def __init__(self, id=None, title=None, lyrics=None, approved=None, key=None, favorite=None) -> None:
        self.id = id
        self.title = title
        self.lyrics = lyrics
        self.approved = approved
        self.key = key
        self.favorite = favorite        
    def as_json(self):
        return asdict(self)
    
@dataclass 
class Favorites:
    id : int | None
    title : str | None
    def __init__(self, fav_list) -> None:
        self.id = fav_list[0]
        self.title = fav_list[1]
    
    def jsonify(self):
        return asdict(self)
    
@dataclass 
class History:
    title : str | None
    def __init__(self, fav_list) -> None:
        self.title = fav_list[0]
    
    def jsonify(self):
        return asdict(self)