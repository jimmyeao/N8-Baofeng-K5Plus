"""Swap the simulator's sample settings screens to English (preview only).

The real settings text lives in apps/settings/common.rs and is handled by
apply.py; sim/src/main.rs has its own hard-coded sample rows. This uses the
longest English help lines so the screenshots show the worst case.
"""
from pathlib import Path

p = Path(__file__).resolve().parents[2] / "sim" / "src" / "main.rs"
t = p.read_text(encoding="utf-8")
rep = {
    r"EINSTELLUNGEN\x1fZwei Frequenzen hoeren": r"SETTINGS\x1fBand, QTH, batt, version",
    r"\x01FUNK": r"\x01RADIO",
    r"\x08TON & SUCHLAUF": r"\x08TONE & SCAN",
    r"\x02DOPPELEMPFANG": r"\x02DUAL WATCH",
    r"\x04ANZEIGE": r"\x04DISPLAY",
    r"\x05TASTEN": r"\x05KEYS",
    r"\x06KENNUNG (ANI)": r"\x06ID (ANI)",
    r"FUNK\x1fFeste Leistung (Schaetzw.)": r"RADIO\x1fFixed power (estimated)",
    r"DOPPELEMPFANG\x1fSenden: aktive Seite/A/B": r"DUAL WATCH\x1fListen A and B in turn",
    "AKTIVE SEITE": "ACTIVE SIDE",
    r"AUDIO\x1fMikrofon lauter/leiser": r"AUDIO\x1fCalibrate batt. gauge",
    r"TASTEN\x1fSeitentaste 1 kurz": r"KEYS\x1fSquelch, power, offset",
    r"SYSTEM & INFO\x1fAkkuspannung jetzt": r"SYSTEM & INFO\x1fBatt. voltage now",
    "43 AKKU": "43 BATT",
    "45 PLATINE": "45 BOARD",
    '"+2"': '"DFLT"',
}
for a, b in rep.items():
    if a not in t:
        print("missing", a)
    t = t.replace(a, b)
p.write_text(t, encoding="utf-8", newline="\n")
print("done")
