"""Conversion d'une vidéo au format attendu par Meta (H.264, 1080 px, 30 i/s, AAC)."""
import os, subprocess
R = "C:/Users/GIGABYTE/Downloads/FD_PROJET_FIDELITE/FD_PROJET_FIDELITE/FD/out/revio"


def video(it):
    os.makedirs("medias", exist_ok=True)
    s, d = f"{R}/{it.get('dossier', '')}/{it['video']}", f"medias/{it['video']}"
    if os.path.exists(d):
        return d
    t = d + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-threads", "4", "-i", s, "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high", "-maxrate", "10M", "-bufsize", "20M",
                    "-vf", "scale='min(1080,iw)':-2:flags=lanczos,scale=out_range=tv,format=yuv420p", "-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", t], check=True)
    os.replace(t, d)
    return d
