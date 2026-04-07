# DATABASE STORAGE PATH
DATA_BANK_PATH = "lsb_songbook_db"

# CREATE QUERIES
CREATE_DB = """\
CREATE DATABASE lsb_songbook
"""
EN_SONGBOOK = """\
CREATE TABLE IF NOT EXISTS songbook_en (
    id INTEGER NOT NULL,
    title VACRCHAR(100) NOT NULL UNIQUE,
    lyrics TEXT(10000) NOT NULL UNIQUE,
    key VARCHAR(8),
    fav BOOLEAN,
    approved BOOLEAN,
    PRIMARY KEY(id)
)
"""
USR_SONGBOOK = """\
CREATE TABLE IF NOT EXISTS songbook_usr (
    id INTEGER NOT NULL,
    title VACRCHAR(100) NOT NULL UNIQUE,
    lyrics TEXT(10000) NOT NULL UNIQUE,
    key VARCHAR(8),
    fav BOOLEAN,
    approved BOOLEAN,
    PRIMARY KEY(id)
)
"""
USR_HISTORY = """\
CREATE TABLE IF NOT EXISTS history_usr (
    id INTEGER NOT NULL,
    title VACRCHAR(100) NOT NULL UNIQUE,
    PRIMARY KEY(id)
)
"""
EN_HISTORY = """\
CREATE TABLE IF NOT EXISTS history_en (
    id INTEGER NOT NULL,
    title VACRCHAR(100) NOT NULL UNIQUE,
    PRIMARY KEY(id)
)
"""
BS_HISTORY = """\
CREATE TABLE IF NOT EXISTS history_bs (
    id INTEGER NOT NULL,
    title VACRCHAR(100) NOT NULL UNIQUE,
    PRIMARY KEY(id)
)
"""
SW_HISTORY = """\
CREATE TABLE IF NOT EXISTS history_sw (
    id INTEGER NOT NULL,
    title VACRCHAR(100) NOT NULL UNIQUE,
    PRIMARY KEY(id)
)
"""
SW_SONGBOOK = """\
CREATE TABLE IF NOT EXISTS songbook_sw (
    id INTEGER NOT NULL,
    title VACRCHAR(100) NOT NULL UNIQUE,
    lyrics TEXT(10000) NOT NULL UNIQUE,
    key VARCHAR(8),
    fav BOOLEAN,
    approved BOOLEAN,
    PRIMARY KEY(id)
)
"""
BS_SONGBOOK = """\
CREATE TABLE IF NOT EXISTS songbook_bs (
    id INTEGER NOT NULL,
    title VACRCHAR(100) NOT NULL UNIQUE,
    lyrics TEXT(10000) NOT NULL UNIQUE,
    key VARCHAR(8),
    fav BOOLEAN,
    approved BOOLEAN,
    PRIMARY KEY(id)
)
"""
SETTINGS_TBL = """\
CREATE TABLE IF NOT EXISTS settings(
    setting VARCHAR(30) NOT NULL UNIQUE,
    value VARCHAR(40),
    is_state BOOLEAN,
    PRIMARY KEY(setting)
)
"""

DEFAULT_TABLES = [
    SW_SONGBOOK,
    EN_SONGBOOK,
    BS_SONGBOOK,
    USR_SONGBOOK,
    SETTINGS_TBL,
    EN_HISTORY,
    SW_HISTORY,
    BS_HISTORY,
    USR_HISTORY
] 

## SELECT QUERIES
GET_HISTORY = """
SELECT DISTINCT title FROM history_{} limit 20
"""

CUR_THEME = """\
SELECT is_state FROM settings 
    WHERE setting = 'current_theme'
"""
IS_AUTO_UPDATE_ENABLED = """\
SELECT is_state FROM settings
    WHERE setting = 'auto_update'
"""
LOAD_MAIN_SETTINGS = """\
SELECT setting, value FROM settings where is_state = null
"""
LOAD_INSTANCE_SETTINGS = """\
SELECT setting, is_state FROM settings where value = null
"""
LOAD_CURRENT_SONG = """
SELECT value FROM settings WHERE setting = 'current_song'
"""
WHATS_NEW = """
SELECT id FROM songbook_{} WHERE id > 0
"""
LOAD_SONG_BY_ID = """
SELECT id, title, lyrics, key, fav from songbook_{} WHERE id = {}
"""
LOAD_SONG_BY_TITLE = """
SELECT id, title, lyrics, key, fav from songbook_{} WHERE title = {}
"""
CHECK_FAV_BY_ID = """
SELECT fav from songbook_{} WHERE id = {}
"""
SONG_INDEX = """
SELECT id, title from songbook_{} WHERE approved = true
"""
LOAD_FAVORITES = """
SELECT id, title FROM songbook_{} WHERE fav = true
"""

## UPDATE TABLES
AUTO_UPDATE = """\
UPDATE settings
    SET is_state = {} WHERE setting = 'auto_update'
"""
THEME_UPDATE = """\
UPDATE settings
    SET is_state = {} WHERE setting = 'current_theme'
"""
FONT_SIZE = """\
UPDATE settings
    SET value = {} WHERE setting = 'font_size'
"""
FONT_FAMILY = """\
UPDATE settings
    SET value = {} WHERE setting = 'font_family'
"""

SW_CLEAR_FAVOURITES = """\
UPDATE songbook_sw
    SET fav = false WHERE id > 0
"""
EN_CLEAR_FAVOURITES = """\
UPDATE songbook_{}
    SET fav = false WHERE id > 0
"""
SET_REM_FAVORITE = """\
UPDATE songbook_{}
    SET fav = {} WHERE id = {} AND approved = true
"""
EN_CLEAR_FAVOURITES_ID = """\
UPDATE songbook_{}
    SET fav = false WHERE id = {}
"""
SW_CLEAR_FAVOURITES_ID = """\
UPDATE songbook_{}
    SET fav = false WHERE id = {}
"""

# DEFAULT SETTINGS
DEFAULT_FONT_SIZE = """\
INSERT INTO settings (setting, value) 
    VALUES('font_size', '30')
"""
DEFAULT_PRESENT_SIZE = """\
INSERT INTO settings (setting, value)
    VALUES('present_font', '45')
"""
DEFAULT_SMALL_FONT_SIZE = """\
INSERT INTO settings (setting, value) 
    VALUES('small_font', '12')
"""
DEFAULT_SMALLER_FONT_SIZE = """\
INSERT INTO settings (setting, value)
    VALUES ('smaller_font', '16')
"""
DEFAULT_TITLE_FONT_SIZE = """
INSERT INTO settings (setting, value)
    VALUES ('smaller_font', '28')
"""
AUTO_UPDATE_ENABLED = """
INSERT INTO settings (setting, is_state) 
VALUES ('auto_update', true)
"""
DEFAULT_THEME = """
INSERT INTO settings (setting, is_state) 
VALUES ('current_theme', NULL)
"""
DEFAULT_SONGBOOK = """
INSERT INTO settings (setting, value) 
VALUES ('current_songbook', 'en')
"""

# INSERT QUERIES
NEW_SONG = """
INSERT INTO songbook_{} (id, title, lyrics, key, approved) 
VALUES (?, ?, ?, ?, true)
"""

WRITE_HISTORY = """
INSERT INTO history_{} (id, title) VALUES ({}, '{}')
"""

# DELETE
CLEAR_HIST = """
DELETE FROM history_{}
"""

DEFAULT_SETTINGS = [
        DEFAULT_FONT_SIZE, 
        DEFAULT_PRESENT_SIZE, 
        DEFAULT_SMALL_FONT_SIZE,
        DEFAULT_SMALLER_FONT_SIZE,
        DEFAULT_TITLE_FONT_SIZE,
        AUTO_UPDATE_ENABLED,
        DEFAULT_THEME,
        DEFAULT_SONGBOOK
    ]