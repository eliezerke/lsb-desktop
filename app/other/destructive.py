EN_TABLE = """
DROP TABLE songbook_en
"""
SW_TABLE = """
DROP TABLE songbook_sw
"""
ST_TABLE = """
DROP TABLE settings
"""
RES_THEME = """
UPDATE settings SET is_state = null WHERE setting = 'current_theme'
"""

DESTRUCT_TABLES = [
    EN_TABLE,
    SW_TABLE,
    ST_TABLE
]