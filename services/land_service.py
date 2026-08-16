def usable_land(land):
    if land is None or land.empty: return None
    return land[land.geometry.notna() & land.geometry.is_valid].copy()
