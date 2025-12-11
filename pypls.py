#!/bin/python3
# YouTube Music Playlist to m3u file
# 2025, Lily (https://sometgirl.online)
# https://github.com/sometgirldotonline/random-tools/blob/main/pypls.py
musicFolder = "/home/n/Music" # where your MP3s go
playlistFolder = "/home/n/Music/pls" # Where the m3us go
playlistPrefix = "../" # if your playlist folder is a subdirectory of your music folder. Relative paths work best.
cookieFile = "/home/n/cookies.txt" # extract your cookies using one of the extensions suggested in the yt-dlp docs.
archiveTxt = "/home/n/Music/pls/archive.txt" # this is important so yt-dlp can keep track of what it has downloaded already.
playlistUrls = ["https://music.youtube.com/playlist?list=LM"] # add more playlist urls here
nameFmt = "$ARTIST - $TRACK"

class MyLogger(object):
    def debug(self, msg):
        pass
    def warning(self, msg):
        pass
    def error(self, msg):
        print(msg)
        
ydl_opts = {
    'cookiefile': cookieFile,
    'extract_flat': True,
    'quiet': True,
    'format': 'bestaudio/best',
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '192',
    },
    {
        'key': 'EmbedThumbnail', 
    },
    {
        'key': 'FFmpegMetadata',
        'add_metadata': True
    }],
    'logger': MyLogger(),
    'embed_metadata': True,'writethumbnail': True,
    'embed_thumbnail': True,
}
playlists = {}
from urllib.parse import urlparse, parse_qs
from yt_dlp import YoutubeDL
import re
import pathlib

print(f":::::: Starting Up ::::::")
with YoutubeDL(ydl_opts) as ydl:
    for i, pls in enumerate(playlistUrls):
        print(f":::::: Extracting metadata for: {parse_qs(urlparse(pls).query).get("list")[0]} ({i+1}/{len(playlistUrls)}) ::::::")
        info = ydl.sanitize_info(ydl.extract_info(pls, download=False))
        playlists[parse_qs(urlparse(pls).query).get("list")[0]] = info
ydl_opts["download_archive"] = archiveTxt
plAsKeys = list(playlists.keys())
with YoutubeDL(ydl_opts) as ydl:
    for pl in playlists:
        pls = playlists[pl]
        print(f":::::: Downloading: {pls.get("title")} ({plAsKeys.index(pl)+1}/{len(plAsKeys)}) ::::::")
        plTrackNames = []
        safe = re.sub(r'[<>:"/\\|?*]', "_", pls.get("title"))
        path = pathlib.Path(playlistFolder) / f"{safe}.m3u"   
        with open(str(path), 'w') as plf:
            for idx, entry in enumerate(pls.get("entries")):
                print(f"    :::::: Downloading: {entry.get("title")} ({idx+1}/{len(pls.get("entries"))}) ::::::")
                raw = nameFmt.replace("$ARTIST", entry["channel"]).replace("$TRACK", entry["title"])
                safe = re.sub(r'[<>:"/\\|?*]', "_", raw)
                plTrackNames.append(f"{safe}.mp3")
                path = pathlib.Path(musicFolder) / f"{safe}"
                ydl_opts["outtmpl"] = {"default":str(path)}
                try:
                    ydl.download([entry["url"]])
                    plf.write(f"{playlistPrefix}{safe}.mp3\n")
                except Exception as e:
                    print(e)
