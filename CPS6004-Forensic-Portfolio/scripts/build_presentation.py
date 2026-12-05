#!/usr/bin/env python3
"""Build the CPS6004 forensic case-reconstruction presentation."""
from pathlib import Path
import json
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

ROOT = Path(__file__).resolve().parents[1]
SHOT = ROOT / "screenshots"
SLIDE_CROPS = ROOT / "report" / "slide_crops"
NOTES_FILE = ROOT / "report" / "presentation_notes.json"
OUT = ROOT / "report" / "CPS6004_Forensic_Portfolio_Presentation.pptx"

# Curated nocturne palette, grouped by narrative section and evidence type.
NIGHT = "0B1722"
NAVY = "142A3C"
PETROL = "103A3D"
BLUE = "1C3651"
FOREST = "183B35"
PLUM = "2B2440"
SLATE = "263649"
CLAY = "75473D"
OLIVE = "3D432D"
TEAL_DARK = "123843"
INDIGO = "202B43"
PURPLE = "382C43"
MOSS = "24423B"
SAND = "D7B36E"
WARM = "D7C29A"
STEEL = "304154"
WINE = "482B34"
DEEP_TEAL = "0E3634"
BRICK = "522C2A"
AMBER_DARK = "43331F"
VIOLET = "302642"
EMERALD = "103A34"
CHARCOAL = "1B2730"

INK = "132632"
PAPER = "F2EEE3"
WHITE = "F4F1E8"
MUTED = "B9C5C7"
DARK_MUTED = "56646A"
TEAL = "4ED7C4"
MINT = "9BE2CE"
GOLD = "F1B74E"
CORAL = "FF786B"
LILAC = "B6A5FF"
BLUE_ACCENT = "85C9F2"
GREEN = "70D1A5"
LINE = "647884"
FONT = "Aptos"
FONT_HEAD = "Georgia"
MONO = "Consolas"

SW, SH = 13.333, 7.5
prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
prs.core_properties.title = "CPS6004 – Digital Forensics and Cybercrime Investigation"
prs.core_properties.subject = "20-minute evidence-led reconstruction of the St Mary's Renewables incident"
prs.core_properties.author = "Wahid Tausif Islam"
prs.core_properties.keywords = "CPS6004, digital forensics, St Mary's Renewables, incident investigation"

def rgb(value):
    return RGBColor.from_string(value)

PALETTES = {
    "backgrounds": [
        "101B2B", "392A31", "142F41", "172F3D", "14383B", "19363B",
        "202B39", "472E31", "1D3442", "213444", "123A3C", "1B3446",
        "2C2A44", "35372F", "3B3930", "273940", "432C3B", "342D44",
        "462D30", "3E302D", "2E2742", "123B36", "262C34",
    ],
    "accents": [
        GOLD, GOLD, MINT, TEAL, MINT, BLUE_ACCENT, GOLD, CORAL, GOLD, CORAL,
        TEAL, BLUE_ACCENT, GOLD, MINT, GOLD, CORAL, CORAL, TEAL, GOLD,
        MINT, LILAC, GOLD, TEAL,
    ],
}
ACCENT_SURFACES = {
    TEAL: "17474B", MINT: "284B47", GOLD: "5A4829",
    CORAL: "5B3434", LILAC: "443957", BLUE_ACCENT: "2B4556",
    GREEN: "22483C",
}
BRIGHT_ACCENTS = set(ACCENT_SURFACES)
PALE_FILLS = {"FFFFFF", "F4F1E8", "F2EEE3", "F0EEE8", "EAE8E0", "D9D9D9"}

def theme_fill(value):
    """Turn old light cards into deep surfaces; keep deliberate dark hues."""
    value=value.upper()
    if value in ACCENT_SURFACES:
        return ACCENT_SURFACES[value]
    if value in PALE_FILLS:
        return "303943" if value != "D9D9D9" else "3B444D"
    channels=[int(value[i:i+2],16) for i in (0,2,4)]
    if max(channels) <= 118:
        return value
    return "".join(f"{max(24,int(c*0.37)):02X}" for c in channels)

def theme_text(value):
    value=value.upper()
    if value in BRIGHT_ACCENTS:
        return value
    if value in {MUTED, DARK_MUTED}:
        return "B7C2C8"
    return PAPER

def theme_rule(value):
    value=value.upper()
    if value in BRIGHT_ACCENTS:
        return value
    return "71808A"

def accent_for_slide(slide_no):
    return PALETTES["accents"][max(0,min(slide_no-1,22))]

def rect(slide, x, y, w, h, fill, line_color=None, line_width=0.8,
         transparency=0, shape_type=MSO_SHAPE.RECTANGLE):
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(theme_fill(fill))
    if transparency:
        sh.fill.transparency = transparency
    if line_color:
        sh.line.color.rgb = rgb(theme_rule(line_color))
        sh.line.width = Pt(line_width)
    else:
        sh.line.fill.background()
    return sh

def circle(slide, x, y, diameter, fill, line_color=None, line_width=0.8, transparency=0):
    outline=line_color or (fill if fill.upper() in BRIGHT_ACCENTS else LINE)
    return rect(slide, x, y, diameter, diameter, fill, outline, max(1.0,line_width),
                transparency, MSO_SHAPE.OVAL)

def line(slide, x1, y1, x2, y2, color=LINE, width=1.4, dash=None):
    sh = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    sh.line.color.rgb = rgb(theme_rule(color))
    sh.line.width = Pt(width)
    if dash:
        sh.line.dash_style = dash
    return sh

def txt(slide, value, x, y, w, h, size=18, color=WHITE, bold=False,
        font=FONT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
        margin=0.02, italic=False, rotation=0):
    if size >= 28 and 0.74 <= y <= 0.90:
        y += 0.15
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    box.rotation = rotation
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.space_before = Pt(0)
    p.space_after = Pt(0)
    r = p.add_run()
    r.text = value
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = rgb(theme_text(color))
    return box

def label(slide, value, x, y, w=3.5, color=TEAL, size=12):
    key = value.strip()[:2]
    sections = {
        "01": "1. CASE OVERVIEW (2–3 MINUTES)",
        "02": "2. FORENSIC PROCESS AND METHODOLOGY (3–4 MINUTES)",
        "03": "3. KEY FINDINGS AND EVIDENCE CORRELATION (6–7 MINUTES)",
        "04": "4. INCIDENT RESPONSE AND RECOMMENDATIONS (3–4 MINUTES)",
        "05": "5. ETHICAL, LEGAL AND PROFESSIONAL REFLECTION (2–3 MINUTES)",
        "06": "6. CONCLUSION (1–2 MINUTES)",
    }
    lowered = value.lower()
    if key in sections and key.isdigit():
        section = sections[key]
    elif "route through" in lowered or "presentation content" in lowered:
        section = "PRESENTATION CONTENT & STRUCTURE"
    elif "sources" in lowered or "evidence base" in lowered:
        section = "REFERENCES"
    elif "assessment 2" in lowered:
        section = "ASSESSMENT 2"
    else:
        section = value.upper()
    slide_no=len(prs.slides)
    accent=accent_for_slide(slide_no)
    txt(slide, "CPS6004   /   CYBERCRIME AND DIGITAL FORENSICS   /   ASSESSMENT 2",
        0.72, 0.18, 10.8, 0.18, size=9.5, color=MUTED,
        bold=True, margin=0)
    if section != "PRESENTATION CONTENT & STRUCTURE":
        txt(slide, section, x, 0.49, 11.7, 0.23, size=11.5,
            color=accent, bold=True, margin=0)
        line(slide,x,0.79,x+0.62,0.79,accent,1.5)
    return slide

def page_num(slide, n, color=TEAL, x=12.70, y=0.32):
    txt(slide, f"{n:02d}", x, 0.245, 0.32, 0.20, size=9.5,
        color=accent_for_slide(n), bold=True, align=PP_ALIGN.CENTER, margin=0)

def source(slide, value, color=MUTED, x=0.72, y=7.12, w=11.6):
    txt(slide, value, x, y, w, 0.18, size=10.5, color=color, margin=0)

def image(slide, filename, x, y, w, h, frame=None):
    path = SHOT / filename
    if not path.exists():
        path = SLIDE_CROPS / filename
    if not path.exists():
        raise FileNotFoundError(path)
    with Image.open(path) as im:
        iw, ih = im.size
    pad = 0.035
    maxw, maxh = w - 2*pad, h - 2*pad
    scale = min(maxw / iw, maxh / ih)
    pw, ph = iw * scale, ih * scale
    px = x + (w - pw) / 2
    py = y + (h - ph) / 2
    rect(slide, px-0.035, py-0.035, pw+0.07, ph+0.07,
         frame or "F0EEE8", line_color="94A0A0", line_width=0.65)
    slide.shapes.add_picture(str(path), Inches(px), Inches(py),
                             width=Inches(pw), height=Inches(ph))
    return (px, py, pw, ph)

def caption(slide, value, x, y, w, color=MUTED):
    txt(slide, value, x, y, w, 0.22, size=10.5, color=color, italic=True, margin=0)

def pill(slide, value, x, y, w, fill, color, size=11):
    rect(slide, x, y, w, 0.30, fill, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(slide, value, x+0.07, y+0.015, w-0.14, 0.24, size=size, color=color,
        bold=True, valign=MSO_ANCHOR.MIDDLE, margin=0)

def setup_slide(bg):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide_no=len(prs.slides)
    slide.background.fill.fore_color.rgb = rgb(PALETTES["backgrounds"][slide_no-1])
    return slide

def attach_notes(slide, n):
    records = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
    item = records[n-1]
    slide.notes_slide.notes_text_frame.text = (
        f"TARGET TIME: {item['timing']}\n\n{item['narration'].strip()}"
    )

def build_slide_crops():
    """Regenerate fixed, lossless crops from untouched original captures."""
    specs = {
        "HashMyFiles_zoom.png": ("HashMyFiles_Task1_hash_verification.png", (0, 0, 1616, 205)),
        "HashVerification_terminal_zoom.png": ("HashVerification_terminal_report.png", (0, 0, 1600, 285)),
        "Thunderbird_email_zoom.png": ("Thunderbird_phishing_email_report.png", (0, 0, 1200, 560)),
        "Thunderbird_message_source_zoom.png": ("Thunderbird_message_source_report.png", (0, 0, 1070, 580)),
        "Volatility3_memory_zoom.png": ("Volatility3_memory_analysis_report.png", (0, 0, 1250, 690)),
        "Wireshark_C2_beacon_zoom.png": ("Wireshark_C2_beacon_filter_report.png", (0, 0, 1370, 330)),
        "Wireshark_upload_stream_8_zoom.png": ("Wireshark_upload_stream_8_report.png", (0, 0, 1370, 440)),
        "Wireshark_upload_endpoint_zoom.png": ("Wireshark_upload_endpoint_filter_report.png", (0, 0, 1370, 350)),
        "TShark_tcp_conversations_zoom.png": ("TShark_tcp_conversations_report.png", (0, 0, 1260, 500)),
        "SleuthKit_file_listing_zoom.png": ("SleuthKit_file_listing_report.png", (0, 0, 850, 680)),
        "Autopsy_file_types_zoom.png": ("Autopsy_file_types_view.png", (360, 75, 1219, 230)),
        "Autopsy_deleted_files_zoom.png": ("Autopsy_deleted_files_view.png", (360, 75, 1219, 230)),
    }
    SLIDE_CROPS.mkdir(parents=True, exist_ok=True)
    for out_name, (source_name, bounds) in specs.items():
        src = SHOT / source_name
        dst = SLIDE_CROPS / out_name
        if not src.is_file():
            raise FileNotFoundError(src)
        with Image.open(src) as original:
            if not (0 <= bounds[0] < bounds[2] <= original.width and
                    0 <= bounds[1] < bounds[3] <= original.height):
                raise ValueError(f"Bad crop {bounds} for {source_name}: {original.size}")
            original.crop(bounds).save(dst, format="PNG", optimize=True)

build_slide_crops()
assert NOTES_FILE.is_file(), "Timed narration source is missing."
NOTES = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
assert len(NOTES) == 23

# 1 — Cover: oversized title and genuine source email.
s = setup_slide(NIGHT)
rect(s, 7.55, 0, SW-7.55, SH, NAVY)
label(s,"CPS6004  /  Assessment 2",0.78,0.64,4.8,color=TEAL,size=12)
txt(s,"From the lure\nto a probable\n data transfer",0.76,1.35,6.25,2.75,
    size=43,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
txt(s,"St Mary’s Renewables",0.82,4.42,5.8,0.35,size=21,color=MINT,bold=True,margin=0)
txt(s,"WS-LPATEL   •   INC-2026-441",0.82,4.95,5.8,0.28,size=15,color=MUTED,bold=True,margin=0)
txt(s,"Wahid Tausif Islam",0.82,6.22,5.7,0.32,size=16,color=WHITE,bold=True,margin=0)
txt(s,"20-minute forensic case reconstruction",0.82,6.62,5.7,0.25,size=13,color=MUTED,margin=0)
image(s,"Thunderbird_email_zoom.png",7.85,1.52,4.90,3.35,frame="EAE8E0")
caption(s,"ORIGINAL THUNDERBIRD CAPTURE  /  supplied EML",7.90,5.02,4.8)
txt(s,"17 SEP 2026",7.90,5.56,2.5,0.30,size=15,color=GOLD,bold=True,margin=0)
txt(s,"PHISHING  →  EXECUTION  →  TRANSFER?",7.90,5.99,4.85,0.42,
    size=16,color=WHITE,bold=True,margin=0)
page_num(s,1,color=GOLD)
attach_notes(s,1)

# 2 — Assessment outline: match the brief's numbered headings and bullet hierarchy.
s = setup_slide("FFFFFF")
page_num(s,2,color=INK)
label(s,"Presentation Content & Structure",0.72,0.42,5.3,color=INK,size=12)
txt(s,"Presentation Content & Structure",0.74,0.78,11.8,0.48,
    size=29,color=INK,bold=True,font=FONT_HEAD,margin=0)
line(s,0.75,1.46,6.28,1.46,LINE,1.2)
txt(s,"Recommended order for the 20-minute assessment presentation:",0.76,1.55,11.8,0.25,
    size=14,color=INK,margin=0)
agenda=[
    ("1.","Case Overview (2–3 minutes)","Introduce St Mary’s Renewables and WS-LPATEL; state the objectives, scope and main evidence."),
    ("2.","Forensic Process and Methodology (3–4 minutes)","Explain the forensic stages, tool choices, evidence integrity and chain of custody."),
    ("3.","Key Findings and Evidence Correlation (6–7 minutes)","Compare email, network, memory, files and logs; separate observed facts from interpretation and explain uncertainty."),
    ("4.","Incident Response and Recommendations (3–4 minutes)","Review containment and evidence preservation; give prioritised, evidence-based improvements."),
    ("5.","Ethical, Legal and Professional Reflection (2–3 minutes)","Address privacy, confidentiality, integrity, proportionality, admissibility and professional duty."),
    ("6.","Conclusion (1–2 minutes)","Summarise the most defensible incident reconstruction and the key organisational lessons."),
]
for i,(n,title,body) in enumerate(agenda):
    y=1.88+i*0.78
    txt(s,n,0.82,y,0.38,0.26,size=16,color=GOLD,bold=True,margin=0)
    txt(s,title,1.30,y,11.1,0.26,size=15.5,color=WHITE,bold=True,margin=0)
    txt(s,"○  "+body,1.58,y+0.31,10.75,0.32,size=12.8,color=MUTED,margin=0)
    if i < len(agenda)-1:
        line(s,1.30,y+0.73,12.25,y+0.73,"D5D9DD",0.55)
txt(s,"Section timings follow the assessment brief; the reference slide is a short close.",0.82,6.86,11.3,0.22,
    size=10.5,color=MUTED,margin=0)
attach_notes(s,2)

# 3 — Case profile: large incident metrics and a clear attack-path ribbon.
s = setup_slide(PETROL)
page_num(s,3,color=GOLD)
label(s,"01  /  Case overview",0.76,0.38,4.8,color=MINT)
txt(s,"A workstation. Five files. One disputed outcome.",0.76,0.79,11.5,0.58,
    size=32,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
txt(s,"48.65",0.72,1.83,5.0,1.32,size=76,color=GOLD,bold=True,font=FONT_HEAD,margin=0)
txt(s,"MB",4.55,2.50,1.5,0.55,size=29,color=MINT,bold=True,margin=0)
txt(s,"wired TCP payload",0.83,3.20,4.6,0.30,size=19,color=MUTED,bold=True,margin=0)
line(s,6.25,1.72,6.25,3.95,"55767A",1.2)
txt(s,"17 SEP 2026",6.76,1.90,2.55,0.36,size=20,color=WHITE,bold=True,margin=0)
txt(s,"WS-LPATEL",9.90,1.90,2.35,0.36,size=20,color=WHITE,bold=True,margin=0)
txt(s,"INC-2026-441",6.76,2.43,2.55,0.30,size=15,color=MINT,margin=0)
txt(s,"5 confidential files staged",9.90,2.43,2.65,0.42,size=17,color=GOLD,bold=True,margin=0)
txt(s,"THE RECONSTRUCTED PATH",0.82,4.20,4.4,0.24,size=12,color=MINT,bold=True,margin=0)
line(s,1.18,5.22,12.18,5.22,"718C8E",2.0)
path=[
    ("08:44","PHISH","Email lure",TEAL),
    ("08:47","OPEN","Review page",BLUE_ACCENT),
    ("08:50","EXECUTE","Hidden PowerShell",CORAL),
    ("09:09","STAGE","Tender ZIP",GOLD),
    ("09:13","TRANSFER","TLS upload",MINT),
]
for i,(tm,tag,desc,c) in enumerate(path):
    x=0.88+i*2.60
    circle(s,x+0.18,5.04,0.36,c)
    txt(s,tm,x,4.55,1.75,0.25,size=14,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
    txt(s,tag,x-0.08,5.56,2.00,0.26,size=15,color=c,bold=True,align=PP_ALIGN.CENTER,margin=0)
    txt(s,desc,x-0.18,5.94,2.20,0.36,size=14,color=MUTED,align=PP_ALIGN.CENTER,margin=0)
txt(s,"Question: probable completion at the proxy layer — but can we prove remote possession?",0.82,6.64,11.65,0.30,
    size=17,color=WHITE,bold=True,margin=0)
source(s,"Source: final portfolio Executive Summary / Task 2; all incident times shown in BST.",x=0.82,y=7.12)
attach_notes(s,3)

# 4 — Scope: four questions surround the evidence lens.
s = setup_slide(BLUE)
page_num(s,4,color=GOLD)
label(s,"01  /  Scope and evidence",0.74,0.38,4.9,color=BLUE_ACCENT)
txt(s,"Four questions framed the investigation",0.74,0.78,11.4,0.58,
    size=32,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
circle(s,5.73,2.73,1.75,"E7B44E")
txt(s,"EVIDENCE\nLENS",5.88,3.23,1.45,0.50,size=16,color=INK,bold=True,align=PP_ALIGN.CENTER,margin=0)
# Connector rays distinguish this from a repeated card layout.
for x1,y1,x2,y2,c in [
    (4.38,2.50,5.92,3.08,TEAL),(8.97,2.50,7.28,3.08,BLUE_ACCENT),
    (4.38,4.45,5.93,4.10,GOLD),(8.97,4.45,7.27,4.10,CORAL)
]:
    line(s,x1,y1,x2,y2,c,1.6)
objectives=[
    (0.82,1.80,"01","TRACE INITIAL ACCESS","Email identity, review URL, browser activity",TEAL),
    (8.75,1.80,"02","TEST EXECUTION","PowerShell, process records, scheduled task",BLUE_ACCENT),
    (0.82,4.05,"03","RECONSTRUCT TRANSFER","Five files, archive and upload sessions",GOLD),
    (8.75,4.05,"04","EVALUATE RESPONSE","Containment, acquisition, hashes and custody",CORAL),
]
for x,y,n,title,body,c in objectives:
    txt(s,n,x,y,0.45,0.36,size=23,color=c,bold=True,margin=0)
    txt(s,title,x+0.53,y,3.75,0.32,size=16,color=WHITE,bold=True,margin=0)
    txt(s,body,x+0.53,y+0.48,3.65,0.60,size=16,color=MUTED,margin=0)
line(s,0.82,6.13,12.42,6.13,"5D7187",0.9)
txt(s,"SOURCES",0.84,6.33,1.15,0.26,size=12,color=GOLD,bold=True,margin=0)
txt(s,"EML + mail headers  •  PCAPNG / DNS / proxy  •  Volatility triage  •  workstation image  •  IR logs",2.05,6.29,10.05,0.40,
    size=15,color=WHITE,margin=0)
txt(s,"Correlated systems: MAIL-GW1  /  DNS-SRV1  /  PROXY-SVR1  /  DLP01  /  EDR-SRV1  /  IDP01  /  FIREWALL-EDGE1",0.84,6.78,11.65,0.23,
    size=11.5,color=MUTED,margin=0)
source(s,"Host interfaces: wired 10.24.16.57 • Wi-Fi 10.24.17.57.",x=0.84,y=7.13)
attach_notes(s,4)

# 5 — Method: a connected evidence lifecycle, not six repeated tiles.
s = setup_slide(FOREST)
page_num(s,5,color=GOLD)
label(s,"02  /  Forensic process",0.74,0.38,4.8,color=MINT)
txt(s,"Six stages. One auditable evidence trail.",0.74,0.78,11.6,0.58,
    size=32,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
# Serpentine lifecycle across two levels.
line(s,1.25,2.36,11.98,2.36,"698A77",1.7)
line(s,11.98,2.36,11.98,4.48,"698A77",1.7)
line(s,11.98,4.48,1.25,4.48,"698A77",1.7)
stages=[
    ("01","IDENTIFY","Host • incident • scope",TEAL),
    ("02","PRESERVE","Protect originals • log custody",BLUE_ACCENT),
    ("03","COLLECT","Acquire copies • verify hashes",GOLD),
    ("04","EXAMINE","Email • network • memory • disk",CORAL),
    ("05","ANALYSE","Normalise time • correlate sources",LILAC),
    ("06","REPORT","Facts • inference • confidence",MINT),
]
pos=[(0.90,2.10),(5.10,2.10),(9.80,2.10),(9.80,4.22),(5.10,4.22),(0.90,4.22)]
for i,((n,t,b,c),(x,y)) in enumerate(zip(stages,pos)):
    circle(s,x,y,0.52,c)
    txt(s,n,x,y+0.09,0.52,0.28,size=13,color=INK,bold=True,align=PP_ALIGN.CENTER,margin=0)
    tx=x+0.72
    tw=2.10 if x>9.0 else 3.45
    align=PP_ALIGN.LEFT
    txt(s,t,tx,y-0.04,tw,0.30,size=18,color=WHITE,bold=True,align=align,margin=0)
    txt(s,b,tx,y+0.45,tw,0.52,size=15.5,color=MUTED,align=align,margin=0)
rect(s,0.82,6.14,11.66,0.70,"0D2B28",line_color="4B7770",line_width=0.7)
txt(s,"CONTROL THROUGHOUT",1.02,6.34,2.30,0.23,size=13,color=MINT,bold=True,margin=0)
txt(s,"Document actions  •  preserve originals  •  retain raw outputs  •  record timezones",3.55,6.30,8.55,0.31,
    size=16,color=WHITE,bold=True,margin=0)
source(s,"Method aligned to NIST SP 800-86 [1] and recognised digital-evidence practice.",x=0.84,y=7.13)
attach_notes(s,5)

# 6 — Tools mapped directly to evidence, with native HashMyFiles capture.
s = setup_slide(PLUM)
page_num(s,6,color=TEAL)
label(s,"02  /  Tool selection",0.74,0.38,4.8,color=LILAC)
txt(s,"Use the tool that answers the evidence question",0.74,0.78,11.7,0.58,
    size=30,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
image(s,"HashMyFiles_zoom.png",0.77,1.55,11.80,1.44,frame="E7E7E2")
caption(s,"NATIVE HASHMYFILES CAPTURE  /  source and working-copy hashes",0.84,3.04,11.5)
tool_rows=[
    ("HASH","GNU coreutils 9.7  +  HashMyFiles 2.52","Independent MD5 / SHA-256 comparison",TEAL),
    ("MAIL","Thunderbird 161.0","Offline EML, headers and MIME review",BLUE_ACCENT),
    ("NETWORK","Wireshark / TShark 4.2.2","DNS, TLS sessions, beacon timing and flow",GOLD),
    ("MEMORY","Volatility 3 triage export","Processes, command lines, sockets and files",CORAL),
    ("DISK","Autopsy 4.23.1 / Sleuth Kit 4.15.0","Ingest, partition and filesystem artefacts",MINT),
]
for i,(tag,name,desc,c) in enumerate(tool_rows):
    col=0 if i<3 else 1
    row=i if i<3 else i-3
    x=0.84+col*6.05
    y=3.60+row*0.84
    txt(s,tag,x,y,1.22,0.24,size=12,color=c,bold=True,margin=0)
    txt(s,name,x+1.22,y-0.02,4.62,0.27,size=16,color=WHITE,bold=True,margin=0)
    txt(s,desc,x+1.22,y+0.33,4.70,0.30,size=14.5,color=MUTED,margin=0)
txt(s,"FRAMEWORKS",0.86,6.48,1.55,0.24,size=12,color=GOLD,bold=True,margin=0)
txt(s,"NIST SP 800-86  •  ACPO Guide v5  •  NIST SP 800-61 Rev. 3",2.50,6.44,9.60,0.30,size=15,color=WHITE,bold=True,margin=0)
source(s,"Tool versions and use are documented in the portfolio, Appendix B.",x=0.84,y=7.13)
attach_notes(s,6)

# 7 — Integrity: wide terminal evidence, oversized match verdict.
s = setup_slide(SLATE)
page_num(s,7,color=GOLD)
label(s,"02  /  Integrity and custody",0.74,0.38,5.0,color=BLUE_ACCENT)
txt(s,"Source and working copy: MATCH",0.74,0.78,10.8,0.58,
    size=34,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
image(s,"HashVerification_terminal_zoom.png",0.72,1.55,11.88,2.24,frame="EAE9E3")
caption(s,"GNU COREUTILS  /  independent MD5 and SHA-256 verification",0.79,3.84,11.4)
txt(s,"MATCH",0.78,4.32,3.20,0.75,size=45,color=GREEN,bold=True,font=FONT_HEAD,margin=0)
txt(s,"14",4.45,4.33,1.10,0.65,size=37,color=GOLD,bold=True,margin=0)
txt(s,"registered evidence items",5.58,4.54,2.55,0.35,size=16,color=MUTED,margin=0)
txt(s,"UTC  →  BST",8.62,4.40,3.10,0.48,size=24,color=BLUE_ACCENT,bold=True,margin=0)
txt(s,"cross-source time normalisation",8.62,4.91,3.35,0.30,size=14.5,color=MUTED,margin=0)
line(s,0.82,5.58,12.42,5.58,"607889",1.0)
steps=[("ORIGINAL","retained"),("COPY","verified"),("ACTIONS","logged"),("AMENDMENT","signed")]
for i,(a,b) in enumerate(steps):
    x=0.84+i*3.02
    txt(s,a,x,5.86,1.55,0.22,size=11.5,color=TEAL,bold=True,margin=0)
    txt(s,b,x,6.20,2.40,0.28,size=17,color=WHITE,bold=True,margin=0)
txt(s,"A matching hash proves equality at check time; it does not establish provenance or pre-receipt integrity.",0.84,6.68,11.5,0.26,
    size=14,color=CORAL,bold=True,margin=0)
source(s,"Sources: evidence register, results/05_archive_hashes.txt, GNU coreutils Task 1 record.",x=0.84,y=7.13)
attach_notes(s,7)

# 8 — Timeline: ten events across a two-row time rail.
s = setup_slide(CLAY)
page_num(s,8,color=GOLD)
label(s,"03  /  Cross-source chronology",0.72,0.38,5.2,color=GOLD)
txt(s,"The incident moved faster than containment",0.72,0.80,11.8,0.56,
    size=32,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
events=[
    ("08:44:58","Email delivered","EMAIL",TEAL),
    ("08:47:52","Edge launched","BROWSER",BLUE_ACCENT),
    ("08:50:18","Hidden PowerShell","MEMORY",CORAL),
    ("08:54:11","TelemetrySync task","PERSIST",CORAL),
    ("09:09:12","7z archive process","STAGING",GOLD),
    ("09:13:17","Wired upload begins","NETWORK","B7443A"),
    ("09:20:05","DLP alert only","DLP","B7443A"),
    ("09:31:02","Wired quarantined","RESPONSE",GREEN),
    ("09:34:44","Wi-Fi attempt blocked","RESPONSE",CORAL),
    ("09:47:30","All-adapter isolation","RESPONSE",GREEN),
]
for row in range(2):
    yline=2.52+row*2.18
    line(s,0.92,yline,12.42,yline,"C28E78",2.0)
    for col in range(5):
        tm,desc,tag,c=events[row*5+col]
        x=0.82+col*2.46
        circle(s,x+0.72,yline-0.17,0.34,c)
        if row==0:
            txt(s,tm,x,yline-0.68,1.95,0.27,size=15,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
            txt(s,desc,x-0.06,yline+0.34,2.10,0.52,size=16,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
            txt(s,tag,x+0.23,yline+0.94,1.20,0.21,size=10.5,color=MUTED,bold=True,align=PP_ALIGN.CENTER,margin=0)
        else:
            txt(s,tm,x,yline-0.70,1.95,0.27,size=15,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
            txt(s,desc,x-0.06,yline+0.35,2.10,0.54,size=16,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
            txt(s,tag,x+0.23,yline+0.98,1.20,0.21,size=10.5,color=MUTED,bold=True,align=PP_ALIGN.CENTER,margin=0)
rect(s,0.88,6.47,11.72,0.42,"B98E52")
txt(s,"KEY GAP   Wired-only quarantine left the Wi-Fi path active until DLP reset it.",1.08,6.56,11.3,0.25,
    size=15,color=INK,bold=True,margin=0)
source(s,"Times normalised to BST (UTC+1); source timezones retained.",color="E6D6C7",x=0.82,y=7.13)
attach_notes(s,8)

# 9 — Email: a genuine message with forensic callouts.
s = setup_slide(OLIVE)
page_num(s,9,color=CORAL)
label(s,"03  /  Initial access",0.74,0.38,4.4,color=GOLD)
txt(s,"A familiar supplier name. An unfamiliar route.",0.74,0.78,11.8,0.55,
    size=31,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
image(s,"Thunderbird_email_zoom.png",0.68,1.58,7.40,4.34,frame="E7E8E4")
caption(s,"ORIGINAL THUNDERBIRD VIEW  /  supplied EML",0.76,5.96,7.15)
image(s,"Thunderbird_message_source_zoom.png",8.45,1.58,4.20,2.25,frame="E7E8E4")
caption(s,"MESSAGE SOURCE  /  original headers",8.48,3.86,4.1)
# forensic annotation column
line(s,8.55,4.38,12.45,4.38,CORAL,2.4)
txt(s,"FROM",8.58,4.56,0.86,0.22,size=11,color=GOLD,bold=True,margin=0)
txt(s,"greengrid-energy.co.uk",9.46,4.50,3.10,0.32,size=16,color=WHITE,bold=True,margin=0)
txt(s,"REPLY-TO",8.58,4.98,0.95,0.22,size=11,color=GOLD,bold=True,margin=0)
txt(s,"greengrid-docs.example",9.55,4.92,3.02,0.32,size=16,color=WHITE,bold=True,margin=0)
txt(s,"SPF / DKIM passed for the docs domain;\nDMARC failed for the visible From domain.",8.58,5.47,3.88,0.66,
    size=16,color=CORAL,bold=True,margin=0)
txt(s,"08:47 HTML opened  →  08:47 Edge launched  →  08:49 viewer ZIP downloaded",0.78,6.50,11.8,0.34,
    size=16,color=WHITE,bold=True,margin=0)
source(s,"Source: supplied EML, Thunderbird message source and email-header analysis.",x=0.78,y=7.13)
attach_notes(s,9)

# 10 — Memory: connect process, command, task and destination.
s = setup_slide(INDIGO)
page_num(s,10,color=CORAL)
label(s,"03  /  Execution and persistence",0.74,0.38,5.4,color=BLUE_ACCENT)
txt(s,"Hidden PowerShell created a recurring route",0.74,0.78,11.8,0.55,
    size=31,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
image(s,"Volatility3_memory_zoom.png",0.67,1.55,7.38,4.77,frame="E6E7E4")
caption(s,"SUPPLIED VOLATILITY 3 TRIAGE  /  process, network, file and registry records",0.73,6.36,7.20)
txt(s,"PID 6124",8.48,1.64,3.72,0.64,size=37,color=CORAL,bold=True,font=FONT_HEAD,margin=0)
txt(s,"powershell.exe  •  08:50 BST",8.51,2.31,3.85,0.30,size=16,color=MUTED,bold=True,margin=0)
line(s,8.64,2.83,8.64,5.76,"7890A0",1.7)
process=[
    ("COMMAND","Hidden  •  ExecutionPolicy Bypass  •  EncodedCommand",CORAL),
    ("PERSISTENCE","TelemetrySync scheduled task  •  15-minute repeat",GOLD),
    ("DESTINATION","telemetry-sync.example  →  vaultshare-files.example",TEAL),
]
for i,(head,body,c) in enumerate(process):
    y=2.93+i*0.92
    circle(s,8.47,y+0.03,0.32,c)
    txt(s,head,8.98,y,3.30,0.22,size=11.5,color=c,bold=True,margin=0)
    txt(s,body,8.98,y+0.31,3.45,0.45,size=15,color=WHITE,bold=True,margin=0)
txt(s,"7z archive begins 09:09 BST. Conflicting process IDs are weighed against command, time and corroborating artefacts.",8.48,5.97,3.90,0.74,
    size=14.5,color=GOLD,bold=True,margin=0)
source(s,"Source: supplied Volatility 3 triage export and results/40_volatility3_analysis_summary.txt.",x=0.74,y=7.13)
attach_notes(s,10)

# 11 — Beaconing: interval plot and genuine packet evidence.
s = setup_slide(TEAL_DARK)
page_num(s,11,color=TEAL)
label(s,"03  /  Network behaviour",0.74,0.38,4.8,color=MINT)
txt(s,"A five-minute rhythm across two interfaces",0.74,0.78,11.5,0.55,
    size=31,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
txt(s,"300.27",0.74,1.62,4.0,0.90,size=53,color=TEAL,bold=True,font=FONT_HEAD,margin=0)
txt(s,"seconds mean interval",0.82,2.53,3.7,0.30,size=18,color=MUTED,bold=True,margin=0)
# Custom interval pulse plot.
line(s,0.90,4.16,7.05,4.16,"587B87",1.2)
intervals=[-0.05,0.02,-0.02,0.08,0.00,-0.08,0.05,-0.01,0.09,-0.04,0.03,-0.06]
for i,delta in enumerate(intervals):
    x=1.05+i*0.49
    y=3.16+delta
    line(s,x,4.15,x,y,TEAL,2.4)
    circle(s,x-0.055,y-0.055,0.11,TEAL)
txt(s,"12 TLS sessions",0.84,4.53,2.55,0.34,size=18,color=WHITE,bold=True,margin=0)
txt(s,"295–308 seconds",3.64,4.53,2.90,0.34,size=18,color=GOLD,bold=True,margin=0)
txt(s,"203.0.113.44",0.84,5.08,2.8,0.32,size=17,color=BLUE_ACCENT,bold=True,margin=0)
txt(s,"DNS: telemetry-sync.example  •  PowerShell PID 6124",0.84,5.52,5.95,0.42,size=15,color=MUTED,margin=0)
image(s,"Wireshark_C2_beacon_zoom.png",7.42,1.73,5.12,2.55,frame="E6E7E4")
caption(s,"WIRESHARK PACKET-LIST CROP",7.50,4.33,4.9)
rect(s,7.52,4.80,4.98,1.10,"0B2C33",line_color="2A6F73",line_width=0.8)
txt(s,"HIGH-CONFIDENCE C2-LIKE PATTERN",7.76,5.02,4.45,0.27,size=14,color=MINT,bold=True,margin=0)
txt(s,"TLS hides application commands.",7.76,5.42,4.45,0.28,size=16,color=WHITE,margin=0)
source(s,"Source: PCAPNG and results/18_beacon_intervals.txt.",x=0.84,y=7.13)
attach_notes(s,11)

# 12 — Upload stream: one flow, three visible measurements.
s = setup_slide(BLUE)
page_num(s,12,color=GOLD)
label(s,"03  /  First wired upload",0.74,0.38,5.0,color=BLUE_ACCENT)
txt(s,"22,265 packets carried 32.51 MB",0.74,0.78,11.6,0.56,
    size=33,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
image(s,"Wireshark_upload_stream_8_zoom.png",0.65,1.55,12.02,3.30,frame="E7E8E4")
caption(s,"WIRESHARK  /  TCP stream 8 from the original PCAPNG",0.73,4.90,11.6)
metrics=[
    ("32.51 MB","TCP payload",GOLD),
    ("22,265","payload packets",BLUE_ACCENT),
    ("225 s","observed duration",TEAL),
    ("TLS","application remains encrypted",CORAL),
]
for i,(val,lab,c) in enumerate(metrics):
    x=0.78+i*3.02
    txt(s,val,x,5.42,2.66,0.48,size=27,color=c,bold=True,margin=0)
    txt(s,lab,x,5.99,2.70,0.38,size=15,color=MUTED,margin=0)
    if i<3:
        line(s,x+2.74,5.45,x+2.74,6.47,"58718B",0.8)
txt(s,"Packet metadata is visible; TLS application content is not.",0.82,6.62,11.2,0.28,size=16,color=WHITE,bold=True,margin=0)
source(s,"Source: Wireshark TCP stream 8 and results/17_upload_flow_summary.csv.",x=0.82,y=7.13)
attach_notes(s,12)

# 13 — TShark: compare flows with proportional bars.
s = setup_slide(PURPLE)
page_num(s,13,color=GOLD)
label(s,"03  /  Transfer comparison",0.74,0.38,5.0,color=LILAC)
txt(s,"Three conversations. A clear size gradient.",0.74,0.78,11.8,0.56,
    size=31,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
image(s,"TShark_tcp_conversations_zoom.png",0.65,1.62,6.05,4.58,frame="E6E7E4")
caption(s,"TSHARK CONVERSATION TABLE",0.74,6.24,5.9)
flow_rows=[
    ("VS-7781  •  WIRED","32.51 MB",32.51,GOLD),
    ("VS-7782  •  RESUME","16.14 MB",16.14,BLUE_ACCENT),
    ("WI-FI RETRY","2.10 MB",2.10,CORAL),
]
for i,(name,val,num,c) in enumerate(flow_rows):
    y=2.03+i*1.28
    txt(s,name,7.10,y,4.95,0.26,size=13,color=c,bold=True,margin=0)
    txt(s,val,7.10,y+0.33,2.0,0.42,size=25,color=WHITE,bold=True,margin=0)
    rect(s,7.10,y+0.83,5.10*(num/32.51),0.15,c)
txt(s,"The first two flows used wired networking; the later attempt used Wi-Fi.",7.08,6.03,5.25,0.55,
    size=16,color=MUTED,bold=True,margin=0)
source(s,"Source: TShark 4.2.2 TCP conversation table and upload-flow summary.",x=0.82,y=7.13)
attach_notes(s,13)

# 14 — Disk: actual listing and a readable path tree.
s = setup_slide(MOSS)
page_num(s,14,color=GOLD)
label(s,"03  /  Disk artefacts",0.74,0.38,4.2,color=MINT)
txt(s,"The archive and task persist in the filesystem",0.74,0.78,11.7,0.56,
    size=31,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
image(s,"SleuthKit_file_listing_zoom.png",0.66,1.60,5.25,4.68,frame="E5E8E2")
caption(s,"GENUINE SLEUTH KIT OUTPUT",0.72,6.32,5.1)
txt(s,"PATHS OF INTEREST",6.35,1.68,3.4,0.24,size=12,color=GOLD,bold=True,margin=0)
# Hand-built directory tree emphasizes location without pretending to be a screenshot.
line(s,6.58,2.26,6.58,5.65,"698A77",1.6)
tree=[
    ("Downloads","Tender_Clarification_Viewer.zip",BLUE_ACCENT),
    ("AppData / Local / Temp","SMR_Tender_2026-09-17.zip",GOLD),
    ("AppData / Roaming","_YNC.PS1  •  inert training marker",CORAL),
    ("Windows / Tasks","TelemetrySync scheduled task",TEAL),
]
for i,(root,name,c) in enumerate(tree):
    y=2.12+i*0.91
    circle(s,6.44,y+0.09,0.27,c)
    line(s,6.58,y+0.23,7.05,y+0.23,c,1.2)
    txt(s,root,7.18,y,4.85,0.22,size=12,color=c,bold=True,margin=0)
    txt(s,name,7.18,y+0.30,5.03,0.33,size=16,color=WHITE,bold=True,margin=0)
rect(s,6.42,6.06,6.06,0.50,"102E2C",line_color="437367",line_width=0.7)
txt(s,"Ingest complete  •  source SHA-256 matched manifest",6.62,6.18,5.62,0.25,size=14,color=MINT,bold=True,margin=0)
source(s,"Source: workstation image, Autopsy case summary and Sleuth Kit file listing.",x=0.82,y=7.13)
attach_notes(s,14)

# 15 — Autopsy file types: archive results as the visual evidence.
s = setup_slide(WARM)
page_num(s,15,color=INK)
label(s,"03  /  Autopsy result",0.72,0.38,4.2,color=INK)
txt(s,"Two ZIP files indexed as archives",0.72,0.78,11.8,0.56,
    size=33,color=INK,bold=True,font=FONT_HEAD,margin=0)
image(s,"Autopsy_file_types_zoom.png",0.70,1.55,11.95,2.05,frame="ECEAE2")
caption(s,"GENUINE AUTOPSY 4.23.1  /  File Views → File Types → By Extension → Archives",0.78,3.66,11.6,color=DARK_MUTED)
for x,filename,desc in [
    (0.84,"Tender_Clarification_Viewer.zip","downloaded viewer archive"),
    (6.82,"SMR_Tender_2026-09-17.zip","tender archive artefact"),
]:
    line(s,x,4.36,x+5.28,4.36,"907746",1.0)
    txt(s,"ZIP",x,4.63,0.85,0.40,size=23,color="926519",bold=True,margin=0)
    txt(s,filename,x+1.02,4.60,4.35,0.48,size=17,color=INK,bold=True,font=MONO,margin=0)
    txt(s,desc,x+1.02,5.24,4.30,0.30,size=15,color=DARK_MUTED,margin=0)
txt(s,"Extension classification confirms type, not maliciousness.",0.86,6.26,11.2,0.36,
    size=19,color=INK,bold=True,margin=0)
source(s,"Sleuth Kit independently lists both files.",color=DARK_MUTED,x=0.86,y=7.13)
attach_notes(s,15)

# 16 — Autopsy deleted-file view: distinguish record from interpretation.
s = setup_slide(STEEL)
page_num(s,16,color=CORAL)
label(s,"03  /  Deleted-file results",0.74,0.38,4.8,color=BLUE_ACCENT)
txt(s,"Two entries. Different evidential meaning.",0.74,0.78,11.6,0.56,
    size=32,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
image(s,"Autopsy_deleted_files_zoom.png",0.70,1.54,11.95,2.08,frame="E7E8E4")
caption(s,"GENUINE AUTOPSY 4.23.1  /  Deleted Files → File System",0.78,3.69,11.6)
line(s,6.63,4.20,6.63,6.44,"62778A",1.0)
txt(s,"_YNC.PS1",0.88,4.35,5.15,0.48,size=24,color=CORAL,bold=True,font=MONO,margin=0)
txt(s,"352 bytes  •  inert training marker",0.90,4.94,5.3,0.30,size=16,color=WHITE,bold=True,margin=0)
txt(s,"RECOVERED CONTENT DOES NOT MATCH THE MALICIOUS SCRIPT",0.90,5.42,5.3,0.60,size=13,color=MUTED,bold=True,margin=0)
txt(s,"TelemetrySync",7.03,4.35,5.15,0.48,size=24,color=GOLD,bold=True,margin=0)
txt(s,"427 bytes  •  scheduled-task entry",7.05,4.94,5.2,0.30,size=16,color=WHITE,bold=True,margin=0)
txt(s,"CROSS-CHECKED WITH SLEUTH KIT fls -d",7.05,5.42,5.25,0.40,size=13,color=MUTED,bold=True,margin=0)
rect(s,0.90,6.23,11.48,0.44,"202F3D")
txt(s,"Interpret entries in context; a deleted-file label alone does not identify malicious content.",1.08,6.33,11.05,0.24,
    size=15,color=WHITE,bold=True,margin=0)
source(s,"Source: genuine Autopsy capture and Sleuth Kit deleted-entry output.",x=0.90,y=7.13)
attach_notes(s,16)

# 17 — Exfiltration: show transfer volume and the evidential limit separately.
s = setup_slide(WINE)
page_num(s,17,color=GOLD)
label(s,"03  /  Exfiltration assessment",0.74,0.38,5.2,color=CORAL)
txt(s,"Probable completion. Remote possession unknown.",0.74,0.78,11.7,0.56,
    size=31,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
image(s,"Wireshark_upload_endpoint_zoom.png",0.70,1.52,7.12,2.68,frame="E8E8E2")
caption(s,"WIRESHARK CONTROL-PACKET VIEW",0.76,4.23,6.9)
txt(s,"32.51 MB",8.20,1.62,3.8,0.67,size=36,color=GOLD,bold=True,font=FONT_HEAD,margin=0)
txt(s,"wired upload  •  VS-7781",8.22,2.32,3.8,0.28,size=15,color=MUTED,margin=0)
txt(s,"16.14 MB",8.20,2.82,3.8,0.67,size=36,color=BLUE_ACCENT,bold=True,font=FONT_HEAD,margin=0)
txt(s,"resumed wired flow  •  VS-7782",8.22,3.51,3.8,0.28,size=15,color=MUTED,margin=0)
# evidence signals are drawn as a three-part transfer path.
for i,(word,c) in enumerate([("RESUME",GOLD),("FIN",TEAL),("PROXY 200",MINT)]):
    x=0.86+i*2.20
    circle(s,x,4.91,0.34,c)
    txt(s,word,x+0.46,4.96,1.62,0.24,size=13,color=WHITE,bold=True,margin=0)
    if i<2:
        line(s,x+1.85,5.09,x+2.06,5.09,"A88076",1.2)
rect(s,7.15,4.84,5.20,1.02,"2D1C23",line_color="9C5B59",line_width=0.8)
txt(s,"NO REMOTE RECEIPT OR MATCHING HASH",7.39,5.02,4.70,0.25,size=12,color=CORAL,bold=True,margin=0)
txt(s,"Completion at proxy layer is probable;\nrecipient retention is not proven.",7.39,5.36,4.70,0.42,
    size=16,color=WHITE,bold=True,margin=0)
txt(s,"Wi-Fi retry: 2.10 MB before DLP reset  •  EDR archive: 48.37 MB  •  difference: 277,744 bytes",0.86,6.29,11.7,0.30,
    size=14,color=MUTED,bold=True,margin=0)
source(s,"Source: upload flow summary, DLP / proxy logs, EDR archive record and portfolio Figures 6–7.",x=0.86,y=7.13)
attach_notes(s,17)

# 18 — Evidence correlation: one central chronology, five independent anchors.
s = setup_slide(DEEP_TEAL)
page_num(s,18,color=GOLD)
label(s,"03  /  Evidence correlation",0.74,0.38,5.0,color=MINT)
txt(s,"Independent records converge on one sequence",0.74,0.78,11.7,0.56,
    size=31,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
# Evidence sources orbit the timeline rail; each source contributes a different fact.
line(s,1.10,3.42,12.20,3.42,"5F8981",2.0)
evidence=[
    ("EMAIL","From / Reply-To mismatch\nDMARC fail",TEAL),
    ("MEMORY","Hidden PowerShell\nPID 6124",CORAL),
    ("NETWORK","12 TLS sessions\n2 wired uploads",GOLD),
    ("DISK","Cached HTML\narchive / task entries",BLUE_ACCENT),
    ("IR LOGS","DLP alert\nlate full isolation",MINT),
]
for i,(head,body,c) in enumerate(evidence):
    x=0.87+i*2.47
    circle(s,x+0.69,3.20,0.44,c)
    txt(s,head,x,2.10,1.82,0.26,size=13,color=c,bold=True,align=PP_ALIGN.CENTER,margin=0)
    txt(s,body,x-0.10,2.48,2.02,0.54,size=14.5,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
    txt(s,f"0{i+1}",x+0.73,3.79,0.36,0.24,size=11,color=INK,bold=True,align=PP_ALIGN.CENTER,margin=0)
# Facts and inferences are visually separated.
rect(s,0.83,4.64,5.52,1.16,"123F3A",line_color="3B7369",line_width=0.7)
txt(s,"OBSERVED",1.08,4.85,1.45,0.26,size=13,color=MINT,bold=True,margin=0)
txt(s,"Headers  •  timestamps  •  bytes  •  file entries",2.55,4.81,3.48,0.45,size=15,color=WHITE,bold=True,margin=0)
rect(s,6.78,4.64,5.64,1.16,"2B252B",line_color="81584B",line_width=0.7)
txt(s,"INTERPRETED",7.03,4.85,1.65,0.26,size=13,color=GOLD,bold=True,margin=0)
txt(s,"Phishing-led  •  C2-like  •  probable upload",8.72,4.81,3.40,0.45,size=15,color=WHITE,bold=True,margin=0)
txt(s,"Strength comes from convergence; encryption and missing remote confirmation still limit certainty.",0.86,6.27,11.7,0.35,
    size=16,color=WHITE,bold=True,margin=0)
source(s,"Source: Task 3 findings, Appendix D chronology and Appendix E IOC validation.",x=0.86,y=7.13)
attach_notes(s,18)

# 19 — Response: a swimlane puts the Wi-Fi containment gap at the centre.
s = setup_slide(BRICK)
page_num(s,19,color=GOLD)
label(s,"04  /  Incident response",0.74,0.38,4.8,color=CORAL)
txt(s,"Containment worked in stages — with a costly gap",0.74,0.78,11.8,0.56,
    size=31,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
txt(s,"NETWORK / RESPONSE",0.84,1.93,2.15,0.23,size=11.5,color=BLUE_ACCENT,bold=True,margin=0)
line(s,0.92,2.62,12.40,2.62,"805D5A",1.5)
events=[
    ("09:20","DLP alert\nonly",CORAL,1.08),
    ("09:31","Wired port\nquarantined",GOLD,3.32),
    ("09:34","Wi-Fi retry\nblocked",CORAL,5.56),
    ("09:38–40","PowerShell ended;\ntask deleted",CORAL,7.80),
    ("09:47","All adapters\nisolated",GREEN,10.04),
]
for tm,desc,c,x in events:
    circle(s,x,2.45,0.34,c)
    txt(s,tm,x-0.45,2.12,1.26,0.22,size=12.5,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
    txt(s,desc,x-0.65,2.96,1.66,0.55,size=13.5,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
txt(s,"EVIDENCE PRESERVATION",0.84,4.15,2.50,0.23,size=11.5,color=MINT,bold=True,margin=0)
line(s,0.92,4.84,12.40,4.84,"805D5A",1.5)
for tm,desc,c,x in [
    ("10:02","Memory acquired;\nhashes verified",MINT,4.05),
    ("10:28–11:41","E01 image via write blocker;\nverification passed",TEAL,8.42),
]:
    circle(s,x,4.67,0.34,c)
    txt(s,tm,x-0.52,4.34,1.56,0.22,size=12.5,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
    txt(s,desc,x-1.02,5.16,2.38,0.55,size=13.5,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
# Explicit impact note, no duplicated content cards.
rect(s,0.85,6.28,11.55,0.46,"311D20",line_color="9D524C",line_width=0.7)
txt(s,"09:31 wired quarantine did not isolate Wi-Fi; remediation also preceded volatile-memory capture.",1.06,6.38,11.1,0.24,
    size=15,color=CORAL,bold=True,margin=0)
source(s,"What worked later: session revocation, password reset, all-adapter EDR containment and verified imaging.",x=0.85,y=7.13)
attach_notes(s,19)

# 20 — Recommendations as a priority staircase.
s = setup_slide(AMBER_DARK)
page_num(s,20,color=GOLD)
label(s,"04  /  Evidence-led improvements",0.74,0.38,5.0,color=GOLD)
txt(s,"Three priorities from one response review",0.74,0.78,11.5,0.56,
    size=31,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
# Rising terraces signal sequence and priority rather than six identical cards.
rect(s,0.82,4.86,3.73,1.45,"5A3328")
txt(s,"01",1.06,5.05,0.65,0.42,size=28,color=CORAL,bold=True,margin=0)
txt(s,"PREVENT / CONTAIN",1.82,5.09,2.45,0.28,size=14,color=WHITE,bold=True,margin=0)
txt(s,"Block unapproved uploads.\nVerify every interface is isolated.",1.06,5.58,3.20,0.54,size=16,color=WHITE,bold=True,margin=0)
rect(s,4.73,3.49,3.73,2.82,"6C4B28")
txt(s,"02",4.98,3.74,0.65,0.42,size=28,color=GOLD,bold=True,margin=0)
txt(s,"PRESERVE / HARDEN",5.75,3.78,2.35,0.28,size=14,color=WHITE,bold=True,margin=0)
txt(s,"Capture memory and EDR data when safe.\nEnforce DMARC; restrict encoded PowerShell.\nUse AMSI and phishing-resistant MFA.",4.98,4.34,3.18,1.18,size=15.5,color=WHITE,bold=True,margin=0)
rect(s,8.64,2.12,3.73,4.19,"75633D")
txt(s,"03",8.90,2.38,0.65,0.42,size=28,color=WHITE,bold=True,margin=0)
txt(s,"PREPARE / LEARN",9.65,2.42,2.40,0.28,size=14,color=WHITE,bold=True,margin=0)
txt(s,"Synchronise clocks.\nRehearse multi-interface isolation.\nRetain proxy receipts and DLP decisions.\nDocument approvals and rollback.",8.90,2.98,3.14,1.63,size=15.5,color=WHITE,bold=True,margin=0)
txt(s,"P1  →  P2  →  P3",0.92,6.55,4.2,0.30,size=17,color=GOLD,bold=True,margin=0)
source(s,"Priorities are derived from the incident and NIST SP 800-61 Rev. 3 [2].",x=0.92,y=7.13)
attach_notes(s,20)

# 21 — Reflection: place confidence between fact and uncertainty.
s = setup_slide(VIOLET)
page_num(s,21,color=LILAC)
label(s,"05  /  Ethical, legal and professional reflection",0.74,0.38,7.4,color=LILAC)
txt(s,"Accuracy requires a visible uncertainty boundary",0.74,0.78,11.7,0.56,
    size=31,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
# Confidence spectrum.
txt(s,"OBSERVED",0.84,1.77,1.5,0.24,size=12,color=MINT,bold=True,margin=0)
txt(s,"HIGH CONFIDENCE",4.12,1.77,2.3,0.24,size=12,color=GREEN,bold=True,margin=0)
txt(s,"PROBABLE",7.77,1.77,1.55,0.24,size=12,color=GOLD,bold=True,margin=0)
txt(s,"UNCONFIRMED",10.72,1.77,1.72,0.24,size=12,color=CORAL,bold=True,margin=0)
line(s,0.90,2.30,12.28,2.30,"6A637F",2.0)
for i,c in enumerate([MINT,GREEN,GOLD,CORAL]):
    circle(s,0.96+i*3.76,2.13,0.34,c)
circle(s,8.37,2.02,0.56,GOLD,line_color=WHITE,line_width=1.1)
txt(s,"TRANSFER COMPLETION AT PROXY LAYER",6.78,2.67,3.36,0.27,size=11.5,color=GOLD,bold=True,align=PP_ALIGN.CENTER,margin=0)
txt(s,"Remote retention of an identical archive remains unproven.",6.78,3.03,3.36,0.50,size=14.5,color=WHITE,align=PP_ALIGN.CENTER,margin=0)
line(s,0.82,3.85,12.45,3.85,"6A637F",0.9)
reflection=[
    ("CONFIDENTIALITY & PRIVACY","Approved scope • restricted access • retention limits",TEAL),
    ("INTEGRITY & ADMISSIBILITY","Originals • verified copies • signed corrections",BLUE_ACCENT),
    ("PROPORTIONALITY & DUTY","Minimise data • document limits • report impartially",CORAL),
]
for i,(head,body,c) in enumerate(reflection):
    x=0.86+i*4.05
    txt(s,head,x,4.18,3.56,0.28,size=14,color=c,bold=True,margin=0)
    txt(s,body,x,4.66,3.56,0.76,size=17,color=WHITE,bold=True,margin=0)
txt(s,"Critical reflection: containment was necessary; early clean-up reduced volatile and persistence evidence.",0.86,5.88,11.58,0.55,
    size=18,color=WHITE,bold=True,margin=0)
source(s,"UK GDPR Article 5 [4] • Data Protection Act 2018 [5] • final portfolio Task 5.",x=0.86,y=7.13)
attach_notes(s,21)

# 22 — Closing reconstruction: a continuous attack chain and calibrated conclusion.
s = setup_slide(EMERALD)
page_num(s,22,color=GOLD)
label(s,"06  /  Conclusion",0.74,0.38,4.2,color=MINT)
txt(s,"The most defensible reconstruction",0.74,0.78,11.8,0.56,
    size=34,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
chain=[
    ("PHISH","supplier\nthemed email",TEAL),
    ("EXECUTE","hidden\nPowerShell",CORAL),
    ("PERSIST","TelemetrySync\ntask",GOLD),
    ("STAGE","five files\n→ ZIP",BLUE_ACCENT),
    ("TRANSFER","probable proxy\ncompletion",MINT),
]
line(s,1.18,2.88,12.10,2.88,"5D8A7D",2.1)
for i,(head,body,c) in enumerate(chain):
    x=0.72+i*2.53
    circle(s,x+0.70,2.62,0.52,c)
    txt(s,f"{i+1:02d}",x+0.70,2.73,0.52,0.24,size=11,color=INK,bold=True,align=PP_ALIGN.CENTER,margin=0)
    txt(s,head,x+0.04,3.46,1.98,0.25,size=13,color=c,bold=True,align=PP_ALIGN.CENTER,margin=0)
    txt(s,body,x-0.02,3.84,2.12,0.62,size=16,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
rect(s,0.82,4.92,5.62,0.95,"19463E")
txt(s,"HIGH CONFIDENCE",1.05,5.08,2.05,0.24,size=12,color=MINT,bold=True,margin=0)
txt(s,"Phishing, execution, persistence, staging",1.05,5.43,5.08,0.27,size=15,color=WHITE,bold=True,margin=0)
rect(s,6.78,4.92,5.62,0.95,"463D2B")
txt(s,"PROBABLE  /  NOT PROVEN",7.02,5.08,2.72,0.24,size=12,color=GOLD,bold=True,margin=0)
txt(s,"Upload completion; remote possession",7.02,5.43,5.05,0.27,size=15,color=WHITE,bold=True,margin=0)
txt(s,"Prevent unapproved egress. Isolate every interface. Preserve volatile evidence when safe.",0.90,6.34,11.52,0.38,
    size=18,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
source(s,"Conclusion drawn from correlated email, memory, network, disk and response evidence.",x=0.90,y=7.13)
attach_notes(s,22)

# 23 — Readable reference spread and deliberate Q&A close.
s = setup_slide(CHARCOAL)
page_num(s,23,color=TEAL)
label(s,"Sources  /  evidence base",0.74,0.38,5.0,color=TEAL)
txt(s,"References",0.74,0.82,6.0,0.58,size=38,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
refs=[
    ("01","Kent et al. (2006). NIST SP 800-86: Forensic techniques in incident response.","doi:10.6028/NIST.SP.800-86"),
    ("02","Nelson et al. (2025). NIST SP 800-61 Rev. 3: Incident Response Recommendations.","doi:10.6028/NIST.SP.800-61r3"),
    ("03","ACPO (2012). Good Practice Guide for Digital Evidence (Version 5).","College of Policing"),
    ("04","UK GDPR, Article 5: Principles for processing personal data.","legislation.gov.uk"),
    ("05","Data Protection Act 2018.","legislation.gov.uk/ukpga/2018/12"),
    ("06","NirSoft (2026). HashMyFiles v2.52.","nirsoft.net/utils/hash_my_files.html"),
    ("07","Mozilla. Install Thunderbird on Linux.","support.mozilla.org"),
    ("08","St Mary’s University. CPS6004 Assessment 2 Brief, pp. 5–6.","Issued 21 September 2026"),
]
for i,(n,cite,site) in enumerate(refs):
    col=0 if i<4 else 1
    row=i if i<4 else i-4
    x=0.82+col*6.20
    y=1.68+row*1.10
    txt(s,n,x,y,0.46,0.32,size=14,color=TEAL if col==0 else GOLD,bold=True,margin=0)
    txt(s,cite,x+0.58,y,5.25,0.50,size=13.2,color=WHITE,bold=True,margin=0)
    txt(s,site,x+0.58,y+0.54,5.25,0.22,size=10.8,color=MUTED,margin=0)
txt(s,"Questions?",0.82,6.23,4.05,0.60,size=35,color=GOLD,bold=True,font=FONT_HEAD,margin=0)
txt(s,"Evidence, interpretation, uncertainty.",5.18,6.40,6.80,0.28,size=17,color=WHITE,bold=True,align=PP_ALIGN.RIGHT,margin=0)
attach_notes(s,23)

# Build and verify the editable deck.
OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
check = Presentation(OUT)
assert len(check.slides) == 23
assert len(NOTES) == 23
total_seconds = 0
for idx,slide in enumerate(check.slides,1):
    assert slide.has_notes_slide, f"Slide {idx} lacks notes."
    raw=slide.notes_slide.notes_text_frame.text.strip().splitlines()
    assert raw and raw[0].startswith("TARGET TIME: ")
    mm,ss=map(int,raw[0].split(": ")[1].split(":"))
    total_seconds += mm*60+ss
    assert len(raw)>2 and len("\n".join(raw[2:]))>20
assert total_seconds == 1200, f"Speaker note timings total {total_seconds} seconds."
assert len(list(SLIDE_CROPS.glob("*.png"))) == 12, "Expected 12 lossless evidence crops."
image_count=sum(shape.shape_type==13 for sl in check.slides for shape in sl.shapes)
assert image_count >= 13, f"Only {image_count} screenshot images embedded."
for idx in range(1,24):
    bg=check.slides[idx-1].background.fill.fore_color.rgb
    assert bg is not None and str(bg) == PALETTES["backgrounds"][idx-1], f"Slide {idx} has the wrong planned section background."
    assert str(bg) not in {"FFFFFF","FAFAFA","FDFDFD"}, f"Slide {idx} has a white background."
for slide_num,filename in (
    (1,"Thunderbird_email_zoom.png"),
    (6,"HashMyFiles_zoom.png"),
    (7,"HashVerification_terminal_zoom.png"),
    (9,"Thunderbird_email_zoom.png"),
    (10,"Volatility3_memory_zoom.png"),
    (11,"Wireshark_C2_beacon_zoom.png"),
    (12,"Wireshark_upload_stream_8_zoom.png"),
    (13,"TShark_tcp_conversations_zoom.png"),
    (14,"SleuthKit_file_listing_zoom.png"),
    (15,"Autopsy_file_types_zoom.png"),
    (16,"Autopsy_deleted_files_zoom.png"),
    (17,"Wireshark_upload_endpoint_zoom.png"),
):
    path=SLIDE_CROPS/filename
    assert any(sh.shape_type==13 and sh.image.blob==path.read_bytes()
               for sh in check.slides[slide_num-1].shapes), f"Missing evidence on slide {slide_num}."
size=OUT.stat().st_size
assert size>500_000
print(f"Created {OUT}")
print(f"Slides: {len(check.slides)} | notes: 23 | total narrated time: {total_seconds//60}:{total_seconds%60:02d}")
print(f"Original evidence screenshots: {image_count} | file: {size:,} bytes")
