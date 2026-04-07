import os

def res(relative_path):
    try:
        base_path = os.getenv("FLET_APP_STORAGE_DATA")
        return os.path.join(base_path, relative_path)
    except:
        base_path = os.path.abspath(".")      
        return os.path.join(base_path, relative_path)