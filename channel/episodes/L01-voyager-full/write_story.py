import json
C="Artist concept: NASA/JPL-Caltech"
def img(name,**k):
    d={"img":name+".jpg"}; d.update(k); d.setdefault("credit","NASA/JPL-Caltech"); return d
def art(name,**k): k.setdefault("credit",C); return img(name,**k)
def dg(n,**k): return {"diagram":n,**k}
def big(lines,**k): return {"big":lines,**k}
S=[]
def s(text,v,ch=None,pause=.3,sfx=None):
    d={"text":text,"v":v,"pause":pause}
    if ch: d["chapter"]=ch
    if sfx: d["sfx"]=sfx
    S.append(d)
# cold open
s("In {2023|twenty twenty three}, a computer failed {15 billion|fifteen billion} miles from Earth.",art("PIA17462",f=[.75,.5],z=[1.0,1.14],big=["15 BILLION","MILES AWAY"],y=620),"The impossible repair",sfx="hook")
s("You cannot touch it. You cannot swap a single part. And every question you ask takes {45|forty five} hours to answer.",dg("signal",top="ONE QUESTION AND ANSWER",hours=45.0))
s("The development tools are gone. So is the test equipment. And if your fix is wrong, you may never hear from it again.",img("PIA21729",label="SYSTEM TEST · 1976",z=[1.05,1.2]))
s("This is how engineers repaired Voyager {1|one} anyway. And why, almost three years later, it went silent again.",art("PIA17049",z=[1.0,1.18],big=["HOW THEY","FIXED IT"],y=800),pause=.7,sfx="deadchip")
# the machine
s("Voyager {1|one} launched on September 5th, {1977|nineteen seventy seven}.",img("PIA21746",fit="contain",label="5 SEPTEMBER 1977",credit="NASA/JPL-Caltech/KSC"),"A machine from 1977")
s("It was built to study Jupiter and Saturn, on a mission designed to last about five years.",img("PIA21738",z=[1.0,1.15],f=[.4,.6],label="BUILT FOR ABOUT 5 YEARS"))
s("It reached Jupiter in {1979|nineteen seventy nine}, and sent back storms bigger than our whole planet.",img("PIA00014",fit="contain",label="JUPITER · VOYAGER 1 · 1979",credit="NASA/JPL"))
s("In {1980|nineteen eighty}, it swept past Saturn. That flyby bent its path up and out of the plane of the planets.",img("PIA01364",fit="contain",label="SATURN · PHOTOGRAPHED BY VOYAGER 2",credit="NASA/JPL"))
s("Ten years later, it turned around and took one last family portrait. In it, Earth is a single pale dot.",img("PIA00452",fit="contain",label="PALE BLUE DOT · 1990",credit="NASA/JPL"))
s("In {2012|twenty twelve}, it crossed into interstellar space, the region between the stars. And it kept talking.",art("PIA17036",z=[1.0,1.18],label="INTERSTELLAR SPACE · 2012"),pause=.6)
# computers
s("To understand what broke, you need to know that Voyager carries three computers, each with a backup.",dg("computers"),"Three very old computers")
s("One handles commands. One keeps the spacecraft pointed, so its antenna can find Earth.",dg("computers",on="AACS"))
s("And one, the flight data system, collects the measurements, packs them up, and hands them to the radio.",dg("computers",on="FDS"))
s("Its memory holds about eight thousand words. Your phone holds billions of bytes.",dg("memory",mode="healthy"),pause=.4)
s("And its backup memory had already failed, back in {1981|nineteen eighty one}. There was no spare left.",big(["SPARE MEMORY","FAILED 1981"],y=480,label="NO BACKUP"),pause=.7,sfx="deadchip")
# gibberish
s("On November 14th, {2023|twenty twenty three}, the data coming home stopped making sense.",dg("binary"),"November 2023: gibberish",sfx="carrier")
s("The radio still worked. Voyager could still hear commands. But the message was a repeating pattern of ones and zeros, like a dial tone.",dg("binary"))
s("Engineers suspected the flight data system. But the one machine that could report what was wrong, was the broken one.",img("PIA23214",z=[1.0,1.15],label="DEEP SPACE NETWORK",credit="Goldstone antennas: NASA/JPL-Caltech"))
s("So on March 1st, {2024|twenty twenty four}, they sent what they called a poke. A command that nudged the computer to try a different part of its software.",dg("signal",top="THE POKE · MARCH 2024",hours=22.5),sfx="poke")
s("Two days later, something in the stream changed. One section was different from the rest.",dg("binary"))
s("It did not look like normal data. But an engineer with the Deep Space Network managed to decode it.",img("PIA13277",z=[1.0,1.18],label="SOMETHING NEW",credit="Goldstone antenna: NASA/JPL-Caltech"))
s("It was a copy of the computer's entire memory. Its program, its variables, everything. For the first time, they could look inside.",big(["THE WHOLE","MEMORY"],y=480),pause=.7,sfx="back")
# dead chip
s("They compared it with what should have been there. About three percent of the memory was corrupted.",dg("memory"),"One dead chip",sfx="deadchip")
s("The cause was traced to a single chip. It stored just {256|two hundred and fifty six} words.",dg("memory"))
s("But those words held part of the program that packages Voyager's data. Without them, Voyager could only babble.",dg("binary"),pause=.4)
s("You cannot repair a chip from {15 billion|fifteen billion} miles away. But maybe you can stop using it.",big(["DON'T FIX IT.","AVOID IT."],y=480),pause=.7,sfx="records")
# the fix
s("The plan was to move the damaged code somewhere safe. There was just one problem.",dg("memory",mode="split"),"The fix nobody could test",sfx="relocate")
s("No single free space was big enough to hold it.",big(["NOT ENOUGH","ROOM"],y=480,red=True))
s("So they cut the code into pieces, and tucked each piece into a different gap.",dg("memory",mode="split"))
s("Then every part had to be adjusted so it still worked as a whole. Every reference to the old address had to be found and changed.",dg("memory",mode="split"))
s("There were no development tools left. No hardware test bed. No software emulator.",dg("list",items=["NO DEVELOPMENT TOOLS","NO TEST BED","NO EMULATOR","CHECKED BY READING IT"]))
s("A chief engineer at the lab put it plainly. Verification of the code was by inspection only. In other words, people read it. Very carefully.",img("PIA21729",z=[1.2,1.05],f=[.6,.5],label="VERIFIED BY INSPECTION ONLY"),pause=.5)
s("On April 18th, {2024|twenty twenty four}, they sent it.",dg("signal",top="PATCH SENT · 18 APRIL 2024",hours=22.5),sfx="signal")
s("Twenty two and a half hours for the patch to arrive. Twenty two and a half more to learn if it worked.",dg("signal",mode="back",top="WAITING FOR THE ANSWER",hours=22.5),pause=.8)
s("On April 20th, Voyager answered. For the first time in five months, engineers could read the health of their spacecraft.",img("PIA26275",z=[1.0,1.15],label="20 APRIL 2024",credit="Voyager team, JPL: NASA/JPL-Caltech"),sfx="back")
s("More patches followed. By June, all four remaining science instruments were returning usable data.",dg("list",items=["ENGINEERING DATA","MORE PATCHES","SCIENCE DATA","4 INSTRUMENTS BACK"]),pause=.8)
# again
s("That should be the end of the story. It is not.",big(["THEN IT","HAPPENED AGAIN"],y=480),"2026: silent again",sfx="deadchip",pause=.6)
s("On November 14th, {2026|twenty twenty six}, three years to the day, the data stopped again.",dg("binary",mode="carrier"),sfx="carrier")
s("Only the empty carrier signal came home. A phone line with nobody speaking.",img("PIA25137",z=[1.0,1.15],label="CARRIER SIGNAL ONLY",credit="Madrid antenna: NASA/JPL-Caltech"))
s("The timing could hardly be worse. Days later, Voyager passed one full light day from Earth.",art("PIA21839",z=[1.0,1.18],big=["ONE","LIGHT-DAY"],y=520,label="18 NOVEMBER 2026"))
s("A command now needs a whole day to get there. The reply needs another whole day to come back.",dg("signal",top="ONE WAY",hours=24.0))
s("This had happened twice before, in {1981|nineteen eighty one} and in {2023|twenty twenty three}. Each time, for a different reason.",dg("timeline"))
s("So the team opened the records from both. The notes from {1981|nineteen eighty one} described a problem with what are called state vectors.",img("PIA21738",z=[1.3,1.1],f=[.75,.3],label="45-YEAR-OLD RECORDS"),sfx="records")
s("That is a list of settings inside the flight data system. Get them wrong, and the data stops.",dg("computers",on="FDS"))
s("They reset the computer and set that list correctly. On December 8th, health reports came back.",dg("binary",mode="ok"),sfx="back")
s("Then, once they were confident it was safe, they switched the science back on. That data reached Earth on December 19th.",art("PIA17036",z=[1.15,1.0],label="SCIENCE RETURNS · 19 DECEMBER 2026"),pause=.8)
# open end
s("But one question was still open at NASA's last update. What scrambled those settings in the first place?",big(["WHY?"],y=480),"What is still unsolved",sfx="deadchip",pause=.5)
s("Engineers are studying fresh copies of the computers' memory. And there is more to fix. Some onboard clocks are now out of step, with corrections planned for early {2027|twenty twenty seven}.",dg("computers",on="CCS"))
s("Voyager's power is slowly running out, and instruments are being switched off one by one. It will not last forever.",art("PIA04495",z=[1.15,1.0],credit="Artist concept: NASA/JPL"))
s("But it was built to last about five years. It is now in its fiftieth, and people are still finding ways to keep it talking.",art("PIA17049",z=[1.15,1.0],big=["STILL","TALKING"],y=800),pause=.5)
s("So here is a question for you. Would you have pressed send, on a fix you could never test?",art("PIA17462",f=[.75,.5],z=[1.14,1.0],big=["WOULD YOU","PRESS SEND?"],y=620),pause=1.2)
json.dump({"id":"L01-voyager-full","format":"long","voice":"am_michael","speed":1.1,
 "cover":{"img":"PIA17462.jpg","f":[.9,.45],"zoom":1.12,"lines":["ONE DEAD","CHIP.","NO TOOLS."]},"scenes":S},
 open(__file__.replace("write_story.py","story.json"),"w"),indent=1)
print(sum(len(x["text"].split()) for x in S), len(S))
