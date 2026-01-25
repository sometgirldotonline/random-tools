# Put media player information in OBS. See the elems variable to see how to name the browser sources and texts
# This code is licensed under MPL 2.0 License
# (c) 2025, Lily of sometgirl.online
# see OBSPlayerCTL-integrated.py for a more up-to-date version that works within OBS' own scripting function
import obsws_python as obs
import time
import subprocess
OBS_HOST = "0.0.0.0"
OBS_PORT = 4455
OBS_PASSWORD = "password" 
_elem_key_name = {
    "art": "url",
    "title": "text",
    "artist": "text"
}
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
lastArtURL = None
cl = obs.ReqClient(host=OBS_HOST, port=OBS_PORT, password=OBS_PASSWORD, timeout=3)
while True:
    try:
        players = subprocess.run(["playerctl", "--list-all"],capture_output=True, text=True, check=True).stdout.strip().split("\n")
    except:
        continue
    if players[0] == '':
        for elem in elems:
            metaname = metas[elem]
            elemname = elems[elem]
            settingKn = _elem_key_name[elem]
            cl.set_input_settings(elemname,{settingKn:"No player"},overlay=True)
        continue
    selectedPlayer = None
    for player in players:
        if subprocess.run(["playerctl", "status", "-p", player],capture_output=True, text=True, check=True).stdout.strip() == "Playing" and selectedPlayer is None:
            selectedPlayer = player
    if selectedPlayer == None:
        selectedPlayer = players[0]
    for elem in elems:
        metaname = metas[elem]
        elemname = elems[elem]
        settingKn = _elem_key_name[elem]
        try:
            data = subprocess.run(["playerctl", "-p", selectedPlayer, "metadata", metaname], capture_output=True, text=True, check=True).stdout.strip()
        except: 
            if elem == "art":
                try:
                    data = f"https://www.google.com/s2/favicons?domain={subprocess.run(["playerctl", "-p", selectedPlayer, "metadata", "xesam:url"],capture_output=True, text=True, check=True).stdout.strip()}&sz=150"
                except:
                    print("could not get an art")
                    data = ""
            else:
                data = "No data"
        if elem == "art":
            if data != lastArtURL:
                lastArtURL = data
                cl.set_input_settings(elemname,{settingKn:data},overlay=True)
        else:
            cl.set_input_settings(elemname,{settingKn:data},overlay=True)
    
    time.sleep(5)
