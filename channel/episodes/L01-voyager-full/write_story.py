"""Writes story.json. v2 "retention cut": fault on screen at 0 s, cause by 1:10, a new picture every few seconds."""
import json
from pathlib import Path

C = "Artist concept: NASA/JPL-Caltech"


def img(name, **k):
    return {"img": name + ".jpg", "credit": "NASA/JPL-Caltech", **k}


def art(name, **k):
    return img(name, **{"credit": C, **k})


def dg(n, **k):
    return {"diagram": n, **k}


def big(lines, bg="PIA17036", **k):
    """Title card over a darkened picture, never over an empty screen."""
    return art(bg, big=lines, dim=.5, **k)


def shots(*v):
    return {"shots": list(v)}


S = []


def s(text, v, chapter=None, pause=.15, sfx=None):
    d = {"text": text, "v": v, "pause": pause}
    if chapter:
        d["chapter"] = chapter
    if sfx:
        d["sfx"] = sfx
    S.append(d)


# ---------- cold open: fault, stakes, promise, twist ----------
s("Voyager {1|one}, the most distant spacecraft NASA has, started sending home *gibberish.*",
  shots(art("PIA17462", f=[.75, .5], z=[1.25, 1.05], big=["VOYAGER 1", "BROKE DOWN"], y=620, label="NOVEMBER 2023"),
        dg("binary")),
  "The impossible repair", sfx="hook")
s("It was {15 billion|fifteen billion} miles away. Inside it, one chip was *dead.*",
  shots(dg("signal", top="NO REPAIR CREW IS COMING", hours=22.5),
        dg("memory")), sfx="deadchip")
s("The tools to test a fix no longer existed. Every command took almost a *day* to arrive.",
  shots(dg("list", bad=True, items=["NO TEST BED", "NO EMULATOR", "NO DEV TOOLS"]),
        big(["22.5 HOURS", "ONE WAY"], "PIA21839")))
s("So engineers moved its software around, while it was still flying. Checked only by *reading* it.",
  shots(dg("memory", mode="split"),
        img("PIA26275", z=[1.25, 1.05], big=["ZERO", "TEST RUNS"], y=560, dim=.6, credit="Voyager team, JPL: NASA/JPL-Caltech")))
s("It worked. And then, almost three years later, Voyager went *silent* again.",
  shots(big(["IT WORKED"], "PIA17049"),
        dg("binary", mode="carrier")), pause=.5, sfx="carrier")

# ---------- just enough background ----------
s("Voyager launched in {1977|nineteen seventy seven}, on a mission designed to last about *five* years.",
  shots(img("PIA21746", fit="contain", side=["LAUNCHED", "1977"], credit="NASA/JPL-Caltech/KSC"),
        img("PIA21738", z=[1.0, 1.15], f=[.4, .6], label="BUILT FOR ABOUT 5 YEARS")),
  "A machine from 1977")
s("It flew past Jupiter, then Saturn. In {2012|twenty twelve} it crossed into interstellar space, and kept talking.",
  shots(img("PIA00014", fit="contain", side=["JUPITER", "1979"], credit="NASA/JPL"),
        img("PIA01364", fit="contain", label="SATURN · PHOTOGRAPHED BY VOYAGER 2", credit="NASA/JPL"),
        art("PIA17036", z=[1.0, 1.2], big=["INTERSTELLAR", "2012"], y=660)))
s("On board are three computers. The one that matters here packs up every measurement and hands it to the radio.",
  shots(dg("computers"), dg("computers", on="FDS"),
        img("PIA21729", z=[1.35, 1.1], f=[.4, .5], label="SYSTEM TEST · 1976")))
s("Its memory holds about eight thousand words. And its backup memory had already failed, back in {1981|nineteen eighty one}.",
  shots(dg("memory", mode="healthy"),
        big(["NO SPARE", "SINCE 1981"], "PIA21738", red=True)), pause=.4, sfx="nospare")

# ---------- the fault ----------
s("On November 14th, {2023|twenty twenty three}, the data coming home turned into a repeating pattern of ones and zeros.",
  shots(img("PIA23214", z=[1.0, 1.15], label="14 NOVEMBER 2023", credit="Goldstone antennas: NASA/JPL-Caltech"),
        dg("binary")), "Gibberish", sfx="carrier")
s("Voyager could still hear commands. But the one machine that could report the damage, was the damaged one.",
  shots(dg("signal", top="COMMANDS STILL ARRIVE", hours=22.5),
        big(["THE WITNESS", "IS THE VICTIM"], "PIA17462")))
s("So in March {2024|twenty twenty four}, they sent a poke. A command that nudged the computer to try a different part of its software.",
  shots(big(["SEND A", "POKE"], "PIA13277"),
        dg("signal", top="THE POKE · MARCH 2024", hours=22.5)), sfx="poke")
s("What came back did not look like normal data. Then an engineer with the Deep Space Network decoded it.",
  shots(dg("binary"),
        img("PIA13277", z=[1.0, 1.18], label="SOMETHING IS DIFFERENT", credit="Goldstone antenna: NASA/JPL-Caltech")))
s("It was a copy of the computer's *entire* memory. For the first time, they could look inside.",
  shots(big(["THE WHOLE", "MEMORY"], "PIA17049"), dg("memory")), pause=.5, sfx="back")

# ---------- dead chip ----------
s("About three percent of it was corrupted. The cause was traced to a single chip, holding just {256|two hundred and fifty six} words.",
  shots(dg("memory"), big(["ONE CHIP", "256 WORDS"], "PIA21738", red=True), dg("memory")),
  "One dead chip", sfx="deadchip")
s("But those words held part of the program that packages Voyager's data. Without them, it could only babble.",
  shots(dg("computers", on="FDS"), dg("binary")))
s("You cannot replace a chip from {15 billion|fifteen billion} miles away. But maybe you can *stop using it.*",
  shots(big(["YOU CAN'T", "REPLACE IT"], "PIA17462"),
        big(["SO DON'T", "USE IT"], "PIA17049")), pause=.5, sfx="records")

# ---------- the fix ----------
s("Move the damaged code somewhere safe. Just one problem. No single free space was big enough to hold it.",
  shots(dg("memory", mode="split"), big(["NOT ENOUGH", "ROOM"], "PIA21839", red=True)),
  "The fix nobody could test", sfx="relocate")
s("So they cut the code into pieces, and tucked each piece into a different gap.",
  dg("memory", mode="split"), sfx="relocate")
s("Then every reference to an old address had to be found and changed. Miss one, and the fix fails.",
  shots(dg("memory", mode="moved"), big(["MISS ONE", "AND IT FAILS"], "PIA17036")))
s("With no test bed and no emulator, verification was by inspection only. In other words, people read it. Very carefully.",
  shots(dg("list", bad=True, items=["NO TEST BED", "NO EMULATOR", "INSPECTION ONLY"]),
        img("PIA21729", z=[1.2, 1.05], f=[.6, .5], label="VERIFIED BY INSPECTION ONLY")), pause=.4)
s("On April 18th, {2024|twenty twenty four}, they pressed send.",
  dg("signal", top="PATCH SENT · 18 APRIL 2024", hours=22.5), pause=.4, sfx="signal")
s("Twenty two and a half hours for the patch to arrive. Twenty two and a half more to learn if it worked.",
  shots(dg("signal", top="PATCH ON ITS WAY", hours=22.5),
        dg("signal", mode="back", top="WAITING FOR THE ANSWER", hours=22.5)), pause=1.0, sfx="signal")
s("On April 20th, Voyager *answered.* For the first time in five months, engineers could read the health of their spacecraft.",
  shots(dg("binary", mode="ok"),
        img("PIA26275", z=[1.0, 1.15], label="20 APRIL 2024", credit="Voyager team, JPL: NASA/JPL-Caltech")), sfx="answer")
s("More patches followed. By June, all four remaining science instruments were returning usable data.",
  shots(dg("list", items=["ENGINEERING DATA", "MORE PATCHES", "SCIENCE DATA", "4 INSTRUMENTS BACK"]),
        big(["4 OF 4", "BACK"], "PIA17049")), pause=.6)

# ---------- silent again ----------
s("That should be the end of the story. It is not.",
  big(["THEN IT", "HAPPENED AGAIN"], "PIA04495", red=True), "2026: silent again", sfx="drop", pause=.5)
s("On November 14th, {2026|twenty twenty six}, three years to the day, the data stopped.",
  shots(big(["14 NOV", "2026"], "PIA21839", red=True), dg("binary", mode="carrier")), sfx="carrier")
s("Only the empty carrier signal came home. A phone line with nobody speaking.",
  shots(dg("binary", mode="carrier"),
        img("PIA25137", z=[1.0, 1.15], label="CARRIER SIGNAL ONLY", credit="Madrid antenna: NASA/JPL-Caltech")))
s("Days later, Voyager passed one full light day from Earth. Ask it a question, and the reply takes two days.",
  shots(art("PIA21839", z=[1.0, 1.18], big=["ONE", "LIGHT-DAY"], y=520, label="18 NOVEMBER 2026"),
        dg("signal", top="ONE WAY", hours=24.0)))
s("This had happened in {1981|nineteen eighty one} and in {2023|twenty twenty three}, each time for a different reason. So the team opened the old records.",
  shots(dg("timeline"), img("PIA21738", z=[1.3, 1.1], f=[.75, .3], label="45-YEAR-OLD RECORDS")), sfx="records")
s("The notes from {1981|nineteen eighty one} pointed to state vectors. A list of settings inside the computer. Get them wrong, and the data stops.",
  shots(big(["STATE", "VECTORS"], "PIA21746"), dg("computers", on="FDS"),
        dg("list", bad=True, items=["BAD SETTINGS", "NO DATA"])))
s("They reset the computer and set that list correctly. On December 8th, health reports came back.",
  shots(dg("computers", on="FDS"), dg("binary", mode="ok")), sfx="answer")
s("Then they switched the science back on. That data reached Earth on December 19th.",
  art("PIA17036", z=[1.2, 1.0], label="SCIENCE RETURNS · 19 DECEMBER 2026"), pause=.5)

# ---------- open question ----------
s("But at NASA's last update, one question was still open. What scrambled those settings in the first place?",
  shots(big(["ONE THING", "LEFT"], "PIA17462"), big(["WHY?"], "PIA04495")),
  "What is still unsolved", sfx="deadchip", pause=.4)
s("Engineers are studying fresh copies of the computers' memory. Some onboard clocks are out of step, with corrections planned for early {2027|twenty twenty seven}.",
  shots(dg("memory", mode="healthy"), dg("computers", on="CCS"),
        img("PIA23214", z=[1.2, 1.0], credit="Goldstone antennas: NASA/JPL-Caltech")))
s("Voyager's power is slowly running out, and instruments are being switched off one by one.",
  art("PIA04495", z=[1.2, 1.0], credit="Artist concept: NASA/JPL"))
s("It was built to last about five years. It is now in its fiftieth, and people are still finding ways to keep it talking.",
  shots(big(["BUILT FOR", "5 YEARS"], "PIA21746"),
        art("PIA17049", z=[1.15, 1.0], big=["STILL", "TALKING"], y=660)), pause=.4)
s("So, would *you* have pressed send, on a fix you could never test?",
  art("PIA17462", f=[.75, .5], z=[1.14, 1.0], big=["WOULD YOU", "PRESS SEND?"], y=620), pause=1.1)

spec = {"id": "L01-voyager-full", "format": "long", "voice": "am_michael", "speed": 1.1,
        "cover": {"img": "PIA17462.jpg", "f": [.9, .45], "zoom": 1.12, "lines": ["ONE DEAD", "CHIP.", "NO TOOLS."]},
        "scenes": S}
Path(__file__).with_name("story.json").write_text(json.dumps(spec, indent=1))
print(sum(len(x["text"].split()) for x in S), "words,", len(S), "scenes")
