import json
from pathlib import Path

def rect(box, color, radius=12, **kw):
    return dict(op="rect", box=box, color=color, radius=radius, **kw)

def text(box, label, size, color="#F6FAFF", **kw):
    return dict(op="text", box=box, text=label, size=size, bold=True, color=color, **kw)

def wave():
    return [rect([120+i*72, 450-h//2, 40, h], "$accent" if i < 6 else "#AA97FF", 6)
            for i,h in enumerate([90,210,140,360,540,290,410,160,240,100,60])]

def compact(size):
    return dict(elements=wave()+[text([60,754,880,165],"Soundboard",size,"$textColor",align="center")])

def expanded():
    nodes = []
    for i in range(8):
        x,y = 8+198*(i%4), 35+480*(i//4)
        color = "$accent" if i<4 else "#BCA6FF"
        key = f"settings.pad{i+1}"
        nodes.extend([
            rect([x,y,189,448],"#222D42"),
            rect([x+12,y+65,28,133],color,7),
            text([x+12,y+65,28,133],f"{i+1:02}",16,"#121928",align="center"),
            text([x+12,y+210,165,182],"{"+key+"}",25,"$textColor",when=key),
            text([x+12,y+210,165,182],"Empty",20,"#8594AC",unless=key)])
    return nodes + [
        rect([800,35,192,270],"#223749"),
        text([806,45,180,118],"{settings.audioGroup}",18,"$accent",align="center"),
        text([806,167,180,110],"Home  {settings.audioPage}",16,align="center"),
        rect([800,330,92,265],"#303D59"),
        rect([900,330,92,265],"#303D59"),
        text([800,330,92,265],"Prev",21,align="center"),
        text([900,330,92,265],"Next",21,align="center"),
        rect([800,620,192,343],"#502A3A"),
        text([800,620,192,343],"Stop",26,"#FFB6C7",align="center")]

layout = dict(large=compact(24), small=compact(14), expanded=expanded())
colors = dict(background="#101827", textColor="#F6FAFF", accent="#58E6C6")

def package():
    boxes = {f"pad{i+1}": [8+198*(i%4),35+480*(i//4),189,448] for i in range(8)}
    audio = dict(slots=5, clips=boxes, stop=[800,620,192,343],
                 library=dict(swipe=True, progress=dict(color="#58E6C6", opacity=34, radius=12),
                              home=[800,35,192,270], previous=[800,330,92,265], next=[900,330,92,265]),
                 microphone="voice", output="destination", monitor="headphones",
                 voiceGain="micLevel", clipGain="clipLevel",
                 setup=dict(provider="vb-cable-46", trigger="firstOpen",
                            missing="No CABLE Input found. Open VB-CABLE setup if the driver is missing, or restart Windows after installing.",
                            retry="Open VB-CABLE setup",
                            starting="Soundboard is downloading and verifying VB-CABLE from VB-Audio. Windows will ask for administrator approval.",
                            opened="Choose Install Driver, then restart Windows. If setup offers to remove an existing driver, cancel and check your sound settings.",
                            ready="Select CABLE Input here. In your chat app, select CABLE Output as the microphone.",
                            linux="Choose a virtual sink and use its monitor as your chat microphone."))
    fields = [dict(key=k,label=label,type="string",default="",maxLength=128)
              for k,label in [("destination","Send mix to"), ("voice","Microphone (optional)"),
                              ("headphones","Hear clips locally (optional)"),
                              *((key,"Pad "+str(i+1)) for i,key in enumerate(boxes))]]
    fields += [dict(key=k,label=label,type="integer",default=gain,min=0,max=100,step=1)
               for k,label,gain in [("micLevel","Voice level (%)",85),("clipLevel","Clip level (%)",65)]]
    fields += [dict(key=k,label=k.title(),type="color",default=v) for k,v in colors.items()]
    tabs = [dict(id="mix",label="Mixer",fields=["destination","voice","headphones","micLevel","clipLevel"]),
            dict(id="sounds",label="Sounds",fields=list(boxes)),
            dict(id="theme",label="Colors",fields=list(colors))]
    panel = dict(api=2, settings=dict(api=1,fields=fields,tabs=tabs), layout=layout,
                 program=dict(api=1,pc=dict(audio=audio)),
                 help="Choose a folder in Sounds. Drag MP3 or WAV files to the card. The playing pad fills as the audio plays. Organize groups and pages in the expanded board. Deploy and keep Studio connected. Use CABLE Output as your chat microphone. Swipe left or right for pages, down to close.")
    return dict(widgetApi=1,runtime="studio-native-v1",
                widgets=[dict(id="soundboard",name="Soundboard",kind="scene",studio=panel,**colors)])


if __name__ == "__main__":
    Path("widget.json").write_text(json.dumps(package(),indent=2)+"\n",encoding="utf-8",newline="\n")
