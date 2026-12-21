def rect(box, color, radius=12, **kw):
    return dict(op="rect", box=box, color=color, radius=radius, **kw)

def text(box, label, size, color="#F6FAFF", **kw):
    return dict(op="text", box=box, text=label, size=size, bold=True, color=color, **kw)

def wave():
    return [rect([120+i*72, 450-h//2, 40, h], "$accent" if i < 6 else "#AA97FF", 6)
            for i,h in enumerate([90,210,140,360,540,290,410,160,240,100,60])]

def compact(size):
    return dict(elements=wave()+[text([60,754,880,165],"Soundboard",size,align="center")])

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
            text([x+12,y+210,165,182],"{"+key+"}",25,when=key),
            text([x+12,y+210,165,182],"Empty",20,"#8594AC",unless=key)])
    return nodes + [
        rect([800,35,192,448],"#223749"),
        text([810,86,172,140],"SOUNDBOARD",17,"$accent",align="center"),
        text([810,234,172,160],"VB-CABLE",23,align="center"),
        rect([800,515,192,448],"#502A3A"),
        rect([842,687,18,108],"#FF91AA",4),
        text([874,610,100,248],"Stop",26,"#FFB6C7")]

layout = dict(large=compact(24), small=compact(14), expanded=expanded())
colors = dict(background="#101827", textColor="#F6FAFF", accent="#58E6C6")
