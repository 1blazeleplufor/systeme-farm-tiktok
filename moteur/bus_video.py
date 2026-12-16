"""Bus de nuit en VIDÉO : décor validé (bus_decor.py) + héros assis validé (bus_persos.py), sans rien modifier.
Les plans s'enchaînent sur les temps ; même bandeau titre que les autres scènes (parking.caption).

  python bus_video.py video.mp4 <durée>        (dossier de travail avec drive.npz + extract.wav)
  env BUS_SEQ="M,C,W" (plans dans l'ordre), BUS_BEATS=8 (temps par plan)
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo
import bus_persos  # noqa: F401  (branche le héros dans le décor)
import bus_decor as B
import parking as K

OUT, DUR = K.OUT, K.DUR
SEQ = os.environ.get("BUS_SEQ", "M,C,W,R").split(",")
NB = int(os.environ.get("BUS_BEATS", "8"))
FIRST = int(os.environ.get("BUS_FIRST", str(NB)))
CUTS = []
b = FIRST
while b < len(K.BEATS) and len(CUTS) < len(SEQ) - 1:
    CUTS.append(float(K.BEATS[b])); b += NB


def frame(surf, t):
    c = cairo.Context(surf)
    c.set_source_rgb(0.04, 0.035, 0.07); c.paint()
    k = sum(1 for x in CUTS if t >= x)
    st = ([0.0] + CUTS)[k]; en = (CUTS + [DUR])[k]
    u = K.ease(min(1.0, (t - st) / max(0.5, en - st)))
    c.save(); B.SHOTS[SEQ[k]](c, t, u); c.restore()
    B.finish(c, t)
    K.caption(c, t)
    for ct in CUTS:
        if 0 <= t - ct < 0.1:
            c.set_source_rgba(1, 1, 1, 0.1 * (1 - (t - ct) / 0.1)); c.paint()
    surf.flush()


if __name__ == "__main__":
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, B.W, B.H)
    if "--still" in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")]:
            frame(surf, t); surf.write_to_png(f"still_{t:05.1f}.png")
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{B.W}x{B.H}", "-r", str(K.FPS),
                           "-i", "-", "-i", "extract.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], stdin=subprocess.PIPE)
    for f in range(int(DUR * K.FPS)):
        frame(surf, f / K.FPS); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
