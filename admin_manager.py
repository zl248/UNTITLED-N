import json
import os
from config import ADMIN_IDS, ADMINS_DB

all_admins = set(ADMIN_IDS)

def load_admins():
    global all_admins
    if os.path.exists(ADMINS_DB):
        try:
            with open(ADMINS_DB, 'r') as f:
                saved_admins = json.load(f)
                all_admins = set(ADMIN_IDS) | set(saved_admins)
        except:
            all_admins = set(ADMIN_IDS)
    else:
        all_admins = set(ADMIN_IDS)

def save_admins():
    dynamic_admins = list(all_admins - set(ADMIN_IDS))
    with open(ADMINS_DB, 'w') as f:
        json.dump(dynamic_admins, f)

def is_admin(user_id: int) -> bool:
    return user_id in all_admins

async def add_admin(user_id: int) -> bool:
    if user_id not in all_admins:
        all_admins.add(user_id)
        save_admins()
        return True
    return False

async def get_all_admins():
    return list(all_admins)

load_admins()
