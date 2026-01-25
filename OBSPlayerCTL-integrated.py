# Put media player information in OBS. See variables for settings. Any with an underscore (_) at the start should not be modified as they are considered "internal"
# This code is licensed under MPL 2.0 License
# (c) 2025, Lily of sometgirl.online
import obspython as obs
import time
import subprocess
lastArtURL = None
_obs_modes = {
    "flatpak": ["flatpak-spawn", "--host", "playerctl"],
    "native": ["playerctl"]
}
_elem_key_name = {
    "art": "url",
    "title": "text",
    "artist": "text"
}
OBS_MODE = _obs_modes["flatpak"] # Only supports "flatpak" or "native"
elems = {
    "art": "[media] art", # browser element to show image
    "title":"[media] title", # text to show title
    "artist":"[media] artist", # text to show artist
}
metas = { # you shouldnt have to edit this in most cases
    "art":"mpris:artUrl", # the meta name in playerCTL for the source
    "title":"xesam:title",
    "artist":"xesam:artist"
}
ignore = ["firefox", "kdeconnect"] #ignore some players, i ignore firefox because i use plasma w/ plasma-browser-integration and that has its own session with typically better metadata
def update_prop(name, prop, val):
    src = obs.obs_get_source_by_name(name)
    if src is not None:
        config = obs.obs_source_get_settings(src)
        obs.obs_data_set_string(config, prop, val)
        obs.obs_source_update(src, config)
        obs.obs_data_release(config)
        obs.obs_source_release(src)
def unlock_script():
    obs.remove_current_callback()


def tick():
    global lastArtURL, _elem_key_name, elems, metas, OBS_MODE
    try:
        players = subprocess.run(OBS_MODE+["--list-all"],capture_output=True, text=True, check=True).stdout.strip().split("\n")
    except Exception as e:
        print(e)
        return
    if players[0] == '':
        for elem in elems:
            metaname = metas[elem]
            elemname = elems[elem]
            settingKn = _elem_key_name[elem]
            # cl.set_input_settings(elemname,{settingKn:"No player"},overlay=True)
        return
    selectedPlayer = None
    for player in players:
        if subprocess.run(OBS_MODE+["status", "-p", player],capture_output=True, text=True, check=True).stdout.strip() == "Playing" and selectedPlayer is None and player.split(".")[0] not in ignore:
            selectedPlayer = player
    if selectedPlayer == None:
        for elem in elems:
            elemname = elems[elem]
            settingKn = _elem_key_name[elem]
            data = "Nothing is playing"
            if elem == "art":
                data = """data:text/html,<html><body style="background-color:white;color:black;display:flex;justify-content:center;align-items:center;height:100vh;margin:0;font-family:sans-serif;font-weight:bold;text-align:center;"><h1>NO<br>MEDIA</h1></body></html>"""

            update_prop(elemname, settingKn, data)
        return # did not find a player, don't show any of them
    print(f"Chose: {selectedPlayer}")
    for elem in elems:
        metaname = metas[elem]
        elemname = elems[elem]
        settingKn = _elem_key_name[elem]
        try:
            data = subprocess.run(OBS_MODE+["-p", selectedPlayer, "metadata", metaname], capture_output=True, text=True, check=True).stdout.strip()
        except: 
            if elem == "art":
                try:
                    data = f"https://www.google.com/s2/favicons?domain={subprocess.run(OBS_MODE+["-p", selectedPlayer, "metadata", "xesam:url"],capture_output=True, text=True, check=True).stdout.strip()}&sz=150"
                except:
                    print("could not get an art")
                    data = ""
            else:
                data = "No data"
        if elem == "art":
            if data != lastArtURL:
                lastArtURL = data
                update_prop(elemname, settingKn, data)
        else:
            update_prop(elemname, settingKn, data)
def script_description():
    return "Get media information into OBS by polling playerctl on Linux"

def script_load(settings):
    print("Loaded pymeta")
    tick()
    obs.timer_add(tick, 5000)
def script_unload():
    obs.timer_remove(tick)

