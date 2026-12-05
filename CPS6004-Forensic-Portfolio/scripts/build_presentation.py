#!/usr/bin/env python3
"""Build the 20-minute CPS6004 forensic portfolio presentation.

All case facts and conclusions are sourced from the committed final portfolio,
its result files and the CPS6004 Assessment 2 presentation brief.
"""
from pathlib import Path
# Final evidence refresh: all fourteen report screenshots are embedded and checked.
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.oxml.xmlchemy import OxmlElement

ROOT = Path(__file__).resolve().parents[1]
SHOT = ROOT / "screenshots"
OUT = ROOT / "report" / "CPS6004_Forensic_Portfolio_Presentation.pptx"

# Palette
NAVY = "10233F"
NAVY2 = "183657"
INK = "172B45"
TEAL = "00A995"
CYAN = "3AA6C8"
MINT = "DDF5F0"
PAPER = "F3F6FA"
WHITE = "FFFFFF"
MUTED = "64758B"
LINE = "D9E2EC"
AMBER = "F2B84B"
RED = "D85C66"
GREEN = "2E9B76"
PALE_RED = "FBEAEC"
PALE_AMBER = "FFF4DB"
PALE_BLUE = "E7F1F8"
GREY = "EEF2F6"
FONT = "Aptos"
FONT_HEAD = "Aptos Display"

SW, SH = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
prs.core_properties.title = "CPS6004 – Digital Forensics and Cybercrime Investigation"
prs.core_properties.subject = "20-minute individual presentation: St Mary's Renewables incident"
prs.core_properties.author = "Wahid Tausif Islam"
prs.core_properties.keywords = "CPS6004, digital forensics, St Mary's Renewables, incident investigation"

def rgb(h):
    return RGBColor.from_string(h)

def rect(slide, x, y, w, h, fill, radius=True, line=None, transparency=0):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    if transparency:
        shape.fill.transparency = transparency
    if line:
        shape.line.color.rgb = rgb(line)
        shape.line.width = Pt(0.8)
    else:
        shape.line.fill.background()
    if radius:
        try:
            shape.adjustments[0] = 0.12
        except Exception:
            pass
    return shape

def text(slide, value, x, y, w, h, size=18, color=INK, bold=False,
         font=FONT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
         margin=0.03, italic=False, fit=True):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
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
    run = p.add_run()
    run.text = value
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = rgb(color)
    if fit:
        try:
            tf.fit_text(font_family=font, max_size=size)
        except Exception:
            pass
    return box

def bullet(slide, value, x, y, w, size=17, color=INK, dot=TEAL, h=0.58):
    circ = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y+0.13), Inches(0.11), Inches(0.11))
    circ.fill.solid()
    circ.fill.fore_color.rgb = rgb(dot)
    circ.line.fill.background()
    return text(slide, value, x+0.22, y, w-0.22, h, size=size, color=color)

def line(slide, x1, y1, x2, y2, color=LINE, width=1.5, dash=None):
    sh = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    sh.line.color.rgb = rgb(color)
    sh.line.width = Pt(width)
    if dash:
        sh.line.dash_style = dash
    return sh

def pill(slide, label, x, y, w, fill=MINT, color=TEAL, size=10):
    rect(slide, x, y, w, 0.31, fill, radius=True)
    text(slide, label, x+0.06, y+0.015, w-0.12, 0.27, size=size, color=color, bold=True,
         align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0)

def card(slide, x, y, w, h, title, body=None, accent=TEAL, fill=WHITE,
         title_size=17, body_size=14, border=LINE):
    rect(slide, x, y, w, h, fill, radius=True, line=border)
    rect(slide, x, y, 0.07, h, accent, radius=False)
    text(slide, title, x+0.22, y+0.16, w-0.4, 0.38, size=title_size, color=NAVY, bold=True)
    if body:
        text(slide, body, x+0.22, y+0.62, w-0.42, h-0.72, size=body_size, color=MUTED)
    return

def metric(slide, x, y, w, h, value, label, accent=TEAL, fill=WHITE, value_size=29):
    rect(slide, x, y, w, h, fill, radius=True, line=LINE)
    text(slide, value, x+0.12, y+0.10, w-0.24, 0.52, size=value_size, color=accent, bold=True,
         align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    text(slide, label, x+0.12, y+0.67, w-0.24, h-0.75, size=12, color=MUTED, bold=True,
         align=PP_ALIGN.CENTER)

def add_image(slide, filename, x, y, w, h, caption=None):
    path = SHOT / filename
    if not path.exists():
        raise FileNotFoundError(path)
    rect(slide, x, y, w, h, WHITE, radius=True, line=LINE)
    pad = 0.10
    maxw, maxh = w-2*pad, h-2*pad-(0.34 if caption else 0)
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(maxw/iw, maxh/ih)
    pw, ph = iw*scale, ih*scale
    px = x+(w-pw)/2
    py = y+pad+(maxh-ph)/2
    slide.shapes.add_picture(str(path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))
    if caption:
        text(slide, caption, x+0.12, y+h-0.30, w-0.24, 0.20, size=9, color=MUTED,
             italic=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0)
    return

def notes(slide, timing, script):
    slide.notes_slide.notes_text_frame.text = f"TARGET TIME: {timing}\n\n{script.strip()}"

def base_slide(section, title, number, source=None, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(PAPER)
    rect(slide, 0, 0, SW, 1.08, NAVY, radius=False)
    text(slide, section.upper(), 0.48, 0.13, 3.2, 0.20, size=9, color="7DE0D0", bold=True, margin=0)
    text(slide, title, 0.48, 0.38, 12.2, 0.52, size=27, color=WHITE, bold=True, font=FONT_HEAD, margin=0)
    rect(slide, 0.48, 1.16, 0.68, 0.045, TEAL, radius=False)
    line(slide, 0.48, 7.18, 12.86, 7.18, LINE, 0.7)
    if source:
        text(slide, source, 0.50, 7.22, 10.9, 0.16, size=8, color=MUTED, margin=0)
    text(slide, f"{number:02d} / 23", 11.85, 7.21, 0.98, 0.18, size=8, color=MUTED,
         align=PP_ALIGN.RIGHT, margin=0)
    if subtitle:
        text(slide, subtitle, 0.50, 1.30, 12.0, 0.30, size=13, color=MUTED, margin=0)
    return slide

# 1. Cover
s = prs.slides.add_slide(prs.slide_layouts[6])
s.background.fill.solid()
s.background.fill.fore_color.rgb = rgb(NAVY)
# subtle abstract network pattern
for x,y,r in [(9.6,1.0,1.5),(11.3,2.0,0.85),(8.7,4.1,1.0),(11.7,5.1,1.25),(7.5,6.2,0.48)]:
    sh=s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(r), Inches(r))
    sh.fill.solid(); sh.fill.fore_color.rgb=rgb(NAVY2); sh.fill.transparency=24
    sh.line.color.rgb=rgb("2D5C78"); sh.line.transparency=25
for a,b,c,d in [(9.9,1.8,11.5,2.3),(9.6,2.4,8.9,4.4),(9.5,4.8,11.8,5.5),(8.8,4.8,7.7,6.3),(11.7,2.8,12.1,5.2)]:
    line(s,a,b,c,d,"2B6578",1.2)
for x,y in [(9.9,1.8),(11.5,2.3),(8.9,4.4),(11.8,5.5),(7.7,6.3)]:
    dot=s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x-0.07), Inches(y-0.07), Inches(0.14), Inches(0.14))
    dot.fill.solid(); dot.fill.fore_color.rgb=rgb(TEAL); dot.line.fill.background()
pill(s,"ASSESSMENT 2  •  INDIVIDUAL PRESENTATION",0.78,0.72,3.45,fill="1D3A57",color="8BE6D8",size=10)
text(s,"FROM PHISHING TO\nDATA EXFILTRATION",0.78,1.55,8.7,1.75,size=34,color=WHITE,bold=True,font=FONT_HEAD,margin=0)
rect(s,0.80,3.55,1.05,0.07,TEAL,radius=False)
text(s,"Digital Forensics Investigation\nSt Mary’s Renewables Ltd.  |  WS-LPATEL",0.80,3.90,7.5,0.90,size=21,color="D8E5F0",margin=0)
text(s,"Wahid Tausif Islam",0.80,5.55,4.5,0.38,size=17,color=WHITE,bold=True,margin=0)
text(s,"CPS6004  •  Cybercrime and Digital Forensics  •  20 minutes",0.80,6.08,7.4,0.30,size=12,color="9FB4C8",margin=0)
text(s,"17 SEPTEMBER 2026  |  CASE INC-2026-441",8.6,6.78,4.0,0.22,size=9,color="7DE0D0",bold=True,align=PP_ALIGN.RIGHT,margin=0)
notes(s,"0:20","Introduce the presentation and the incident in one sentence: this is the reconstruction of a phishing-led compromise affecting the St Mary’s Renewables workstation WS-LPATEL on 17 September 2026. Explain that the presentation follows the six areas in the Assessment 2 brief and focuses on what the evidence supports, including what remains uncertain.")

# 2. Roadmap
s=base_slide("Presentation route","A 20-minute investigation story",2,"Structure and timings follow the CPS6004 Assessment 2 brief, pp. 5–6.")
sections=[
("01","CASE OVERVIEW","2:40","What happened and what was examined",TEAL),
("02","METHOD & INTEGRITY","3:00","How evidence was handled and tested",CYAN),
("03","KEY FINDINGS","7:00","Email • memory • network • disk",AMBER),
("04","RESPONSE","3:00","Containment, trade-offs and fixes",RED),
("05","REFLECTION","2:30","Ethics, uncertainty and judgement",CYAN),
("06","CONCLUSION","1:30","Most defensible reconstruction",GREEN),
]
for i,(n,t,tm,b,c) in enumerate(sections):
    x=0.55+(i%3)*4.12
    y=1.62+(i//3)*2.22
    rect(s,x,y,3.82,1.82,WHITE,radius=True,line=LINE)
    pill(s,n,x+0.18,y+0.16,0.55,fill=c,color=WHITE,size=10)
    text(s,t,x+0.88,y+0.16,2.72,0.28,size=15,color=NAVY,bold=True,margin=0)
    text(s,tm,x+0.20,y+0.65,1.10,0.48,size=25,color=c,bold=True,margin=0)
    text(s,b,x+0.20,y+1.20,3.35,0.38,size=12,color=MUTED,margin=0)
notes(s,"0:35","Set expectations. The brief asks for six sections and a 20-minute individual recording. This presentation allocates about two minutes forty seconds to the case overview, three minutes to methodology, seven minutes to findings, three minutes to response, two and a half minutes to reflection, and one and a half minutes to the conclusion. The final reference slide is a short source acknowledgement. Explain that the slides are prompts for narration, not a script to read aloud.")

# 3. Case overview
s=base_slide("01  Case overview","The incident at a glance",3,"Source: final portfolio, Executive Summary and Task 2; incident scenario in Assessment Brief, p. 3.")
metric(s,0.58,1.52,2.75,1.18,"17 SEP 2026","Incident date",TEAL)
metric(s,3.52,1.52,2.75,1.18,"WS-LPATEL","Affected workstation",CYAN,value_size=25)
metric(s,6.46,1.52,2.75,1.18,"5 FILES","Confidential files staged",AMBER)
metric(s,9.40,1.52,2.75,1.18,"48.65 MB","Wired TCP payload",RED)
text(s,"THE RECONSTRUCTED ATTACK PATH",0.68,3.02,4.2,0.25,size=12,color=MUTED,bold=True,margin=0)
steps=[
("01","Supplier-themed\nemail", "08:44"),
("02","Review page +\nviewer ZIP","08:47–49"),
("03","Hidden PowerShell\n+ persistence","08:50–54"),
("04","Tender files\narchived","09:09–11"),
("05","Encrypted upload\nattempts","09:13–34"),
]
for i,(n,t,tm) in enumerate(steps):
    x=0.62+i*2.48
    rect(s,x,3.55,2.12,1.50,WHITE,radius=True,line=LINE)
    pill(s,n,x+0.16,3.70,0.48,fill=PALE_BLUE,color=NAVY,size=9)
    text(s,t,x+0.16,4.10,1.80,0.56,size=15,color=NAVY,bold=True,margin=0)
    text(s,tm,x+0.16,4.75,1.80,0.18,size=10,color=TEAL,bold=True,margin=0)
    if i<4:
        text(s,"›",x+2.15,4.05,0.28,0.45,size=26,color=TEAL,bold=True,align=PP_ALIGN.CENTER,margin=0)
rect(s,0.65,5.45,11.95,0.85,NAVY,radius=True)
text(s,"Core question",0.90,5.66,1.55,0.25,size=13,color="7DE0D0",bold=True,margin=0)
text(s,"Did the confidential tender archive leave the organisation — and how certain can we be?",2.45,5.62,9.75,0.35,size=18,color=WHITE,bold=True,margin=0)
notes(s,"1:00","The case concerns St Mary’s Renewables, a UK renewable-energy consultancy, and workstation WS-LPATEL used by project manager Leena Patel. Security monitoring found recurring encrypted connections after a supplier-themed email. The investigation links that email to a review page, a viewer ZIP, hidden PowerShell, a scheduled task, collection of five confidential tender files, archive creation and outbound upload sessions. The central question is not simply whether traffic occurred. It is whether the evidence supports a defensible conclusion about the upload and its limits. The strongest conclusion is probable completion at the network or proxy layer, while remote possession of an identical archive remains unproven.")

# 4. Scope and objectives
s=base_slide("01  Case overview","Investigation objectives & evidence scope",4,"Source: final portfolio, Task 2; evidence register EV-01 to EV-13.")
objectives=[
("TRACE INITIAL ACCESS","Email identity, attachment, review URL and browser activity",TEAL),
("TEST EXECUTION & PERSISTENCE","PowerShell, process records, scheduled task and file artefacts",CYAN),
("RECONSTRUCT COLLECTION & TRANSFER","Five tender files, archive, beaconing and upload sessions",AMBER),
("EVALUATE RESPONSE & INTEGRITY","Containment sequence, acquisition, hashes and custody",RED),
]
for i,(t,b,c) in enumerate(objectives):
    x=0.60+(i%2)*3.55
    y=1.55+(i//2)*1.48
    card(s,x,y,3.28,1.18,t,b,accent=c,title_size=14,body_size=14)
rect(s,7.95,1.55,4.72,3.02,WHITE,radius=True,line=LINE)
text(s,"EVIDENCE SOURCES",8.20,1.78,3.7,0.28,size=16,color=NAVY,bold=True,margin=0)
source_items=["Phishing EML + mail headers","PCAPNG + network / proxy / DNS logs","Volatility 3 triage export + memory notes","Workstation image + Autopsy / Sleuth Kit","Incident log + Appendices D and E"]
for i,v in enumerate(source_items):
    bullet(s,v,8.22,2.22+i*0.43,4.15,size=14,h=0.36)
rect(s,0.62,4.88,12.02,1.15,PALE_BLUE,radius=True)
text(s,"SYSTEMS CORRELATED",0.86,5.07,2.0,0.25,size=11,color=NAVY,bold=True,margin=0)
text(s,"MAIL-GW1  •  DNS-SRV1  •  PROXY-SVR1  •  FILES-SRV1  •  DLP01  •  EDR-SRV1  •  IDP01  •  FIREWALL-EDGE1",2.82,5.02,9.45,0.40,size=13,color=NAVY,bold=True,margin=0)
text(s,"Host interfaces: wired 10.24.16.57  |  Wi-Fi 10.24.17.57",0.88,5.57,8.4,0.22,size=12,color=MUTED,margin=0)
notes(s,"0:45","The investigation had four linked objectives: trace the initial access route, test execution and persistence, reconstruct collection and transfer, and evaluate response and evidence integrity. The source set spans email, packet capture, proxy and DNS records, memory triage and examiner notes, the workstation image, incident-response records, and the supplied timeline and analyst summary. The investigation also correlates multiple enterprise systems rather than relying on one alert. Both workstation interfaces matter: wired address 10.24.16.57 and Wi-Fi address 10.24.17.57. This becomes important when evaluating the first containment action.")

# 5. Forensic process
s=base_slide("02  Forensic process & methodology","A repeatable forensic workflow",5,"Method aligned to NIST SP 800-86 [1] and recognised digital-evidence practice.")
stages=[
("01","IDENTIFY","Define host, incident,\nscope and evidence"),
("02","PRESERVE","Protect originals;\nrecord custody"),
("03","COLLECT","Acquire copies;\nrecord hashes"),
("04","EXAMINE","Review email, network,\nmemory and disk"),
("05","ANALYSE","Normalise time;\ncorrelate sources"),
("06","REPORT","Separate facts,\ninference and confidence"),
]
for i,(n,t,b) in enumerate(stages):
    x=0.52+i*2.13
    rect(s,x,2.05,1.82,2.08,WHITE,radius=True,line=LINE)
    pill(s,n,x+0.16,2.22,0.48,fill=MINT,color=TEAL,size=9)
    text(s,t,x+0.16,2.77,1.5,0.28,size=13,color=NAVY,bold=True,margin=0)
    text(s,b,x+0.16,3.18,1.5,0.68,size=12,color=MUTED,margin=0)
    if i<5:
        text(s,"→",x+1.82,2.78,0.28,0.38,size=18,color=TEAL,bold=True,align=PP_ALIGN.CENTER,margin=0)
rect(s,0.72,4.72,11.88,1.12,NAVY,radius=True)
text(s,"CONTROL THROUGHOUT",0.98,4.95,2.2,0.26,size=12,color="7DE0D0",bold=True,margin=0)
text(s,"Document actions  •  preserve originals  •  verify copies  •  retain raw outputs  •  record timezones",3.10,4.91,9.0,0.35,size=16,color=WHITE,bold=True,margin=0)
notes(s,"1:00","The process follows six stages. Identification defined the incident, workstation and sources. Preservation meant retaining the original archive and avoiding unnecessary changes. Collection used separate working copies and recorded hashes. Examination applied tools suited to each artefact type: email headers and MIME, packet and flow analysis, supplied memory triage records, and filesystem analysis. Analysis normalised timestamps and correlated independent sources. Reporting then separated direct observations from interpretations and stated confidence. The workflow is consistent with NIST SP 800-86, which integrates forensic techniques into incident response. The key point is that documentation and integrity controls apply throughout, not only at acquisition.")

# 6. Tools and frameworks
s=base_slide("02  Forensic process & methodology","Tools chosen for the evidence type",6,"Tool versions and use are documented in the final portfolio, Appendix A.")
tools=[
("HASH","GNU coreutils 9.7\nHashMyFiles 2.52","Independent MD5 / SHA-256 checks",TEAL),
("MAIL","Thunderbird 161.0","Offline EML, headers and MIME review",CYAN),
("NETWORK","Wireshark / TShark 4.2.2","DNS, TLS sessions, beacon intervals and flows",AMBER),
("MEMORY","Volatility 3 triage records","Process, command line, sockets, files and registry",RED),
("DISK","Autopsy 4.23.1\nSleuth Kit 4.15.0","Case ingest, partition and filesystem artefacts",GREEN),
]
for i,(tag,name,desc,c) in enumerate(tools):
    x=0.55+(i%3)*4.15
    y=1.50+(i//3)*1.65
    w=3.85 if i<3 else 3.85
    rect(s,x,y,w,1.38,WHITE,radius=True,line=LINE)
    pill(s,tag,x+0.16,y+0.16,1.08,fill=PALE_BLUE,color=NAVY,size=9)
    text(s,name,x+0.16,y+0.55,w-0.32,0.34,size=15,color=NAVY,bold=True,margin=0)
    text(s,desc,x+0.16,y+0.96,w-0.32,0.28,size=13,color=MUTED,margin=0)
rect(s,0.58,5.08,8.15,0.82,NAVY,radius=True)
text(s,"FRAMEWORKS",0.82,5.31,1.35,0.22,size=11,color="7DE0D0",bold=True,margin=0)
text(s,"NIST SP 800-86  •  ACPO Good Practice Guide v5  •  NIST SP 800-61 Rev. 3",2.23,5.27,6.18,0.30,size=13,color=WHITE,bold=True,margin=0)
add_image(s,"HashMyFiles_Task1_hash_verification.png",8.82,3.00,3.95,2.80,"Native HashMyFiles source / working-copy comparison")
notes(s,"1:05","Tool selection was based on the evidence type. GNU coreutils and the native HashMyFiles application independently calculated hashes. Thunderbird opened the supplied EML offline, without connecting an external mailbox. Wireshark and TShark examined DNS, TLS session timing and upload flows. Volatility 3 findings were reviewed from the supplied triage export and examiner notes, including process, command-line, network, file-scan and registry artefacts. Autopsy created the native case and ingested the workstation image; Sleuth Kit independently checked partition and file entries. The methods are framed by NIST SP 800-86, ACPO digital-evidence principles and NIST SP 800-61 Revision 3 for incident response. The screenshot shows the actual HashMyFiles comparison.")

# 7. Integrity and chain of custody
s=base_slide("02  Forensic process & methodology","Integrity: prove the working copy matches",7,"Source: results/05_archive_hashes.txt, results/06_evidence_register.csv and Figure 1.")
metric(s,0.62,1.52,2.55,1.15,"14","Evidence register items",TEAL)
metric(s,3.35,1.52,2.55,1.15,"MATCH","Source ↔ working copy",GREEN,value_size=24)
metric(s,6.08,1.52,2.55,1.15,"SHA-256","Primary integrity check",CYAN,value_size=22)
metric(s,8.81,1.52,2.55,1.15,"UTC + BST","Time normalisation",AMBER,value_size=21)
rect(s,0.65,3.02,7.30,2.20,WHITE,radius=True,line=LINE)
text(s,"TASK 1 SAMPLE — SHA-256",0.92,3.28,4.4,0.25,size=13,color=MUTED,bold=True,margin=0)
text(s,"32fa2d8537d2a1479fc0d25c5a9d4bd2\n601d961a1750e76144e0296efab293d5",0.92,3.75,6.7,0.68,size=18,color=NAVY,bold=True,font="Consolas",margin=0)
pill(s,"SOURCE HASH = WORKING-COPY HASH",0.92,4.64,3.65,fill=MINT,color=GREEN,size=9)
add_image(s,"HashVerification_terminal_report.png",8.22,2.85,4.38,2.65,"GNU coreutils: independent MD5 and SHA-256 check")
text(s,"Chain of custody: original retained • verified working copy • logged actions • signed amendment",0.82,5.48,11.7,0.22,size=12,color=MUTED,bold=True,align=PP_ALIGN.CENTER,margin=0)
text(s,"A hash proves equality at check time — it does not prove who created a file or whether it was altered before receipt.",0.82,5.82,11.7,0.32,size=13,color=RED,bold=True,align=PP_ALIGN.CENTER,margin=0)
notes(s,"0:55","The original assessment archive was retained unchanged and extracted into a separate working area. HashMyFiles and GNU coreutils independently calculated MD5 and SHA-256 for the sample and working copy; both pairs matched. The terminal screenshot shows the GNU comparison, while the preceding tool slide shows the native HashMyFiles GUI. The evidence register contains fourteen items and records source, size, hashes and examination. A hostname error was corrected by a signed, timestamped amendment while retaining the original entry. Network sources used UTC, while endpoint and incident logs used BST, so the timeline was normalised. A hash confirms equality at check time, but does not prove origin or pre-receipt integrity.")

# 8. Timeline
s=base_slide("03  Key findings & evidence correlation","One timeline, multiple independent sources",8,"All displayed times are BST (UTC+1); original UTC source times were retained.")
events=[
("08:44:58","Email delivered","EMAIL",CYAN),
("08:47:52","Edge launched","BROWSER",CYAN),
("08:50:18","Hidden PowerShell","MEMORY",RED),
("08:54:11","TelemetrySync task","PERSIST",RED),
("09:09:12","7z archive process","STAGING",AMBER),
("09:13:17","Wired upload begins","NETWORK",AMBER),
("09:20:05","DLP high alert","DLP",RED),
("09:31:02","Wired port quarantined","RESPONSE",GREEN),
("09:34:44","Wi-Fi attempt blocked","RESPONSE",GREEN),
("09:47:30","All-adapter isolation","RESPONSE",GREEN),
]
# two-row timeline with five events each
for row in range(2):
    y=2.10+row*2.05
    line(s,0.95,y+0.40,12.38,y+0.40,LINE,2)
    for col in range(5):
        idx=row*5+col
        tm,label,tag,c=events[idx]
        x=0.72+col*2.47
        dot=s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x+0.76), Inches(y+0.27), Inches(0.25), Inches(0.25))
        dot.fill.solid(); dot.fill.fore_color.rgb=rgb(c); dot.line.fill.background()
        text(s,tm,x,y-0.02,1.80,0.24,size=14,color=NAVY,bold=True,align=PP_ALIGN.CENTER,margin=0)
        text(s,label,x-0.08,y+0.70,1.98,0.42,size=13,color=INK,bold=True,align=PP_ALIGN.CENTER,margin=0)
        pill(s,tag,x+0.35,y+1.23,1.10,fill=PALE_BLUE,color=NAVY,size=8)
rect(s,0.80,6.28,11.75,0.48,NAVY,radius=True)
text(s,"Key transition: wired-only isolation did not stop the Wi-Fi path.",1.00,6.38,11.3,0.22,size=14,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
notes(s,"0:48","This timeline is built from email, endpoint, DNS, network, DLP and incident-response sources. The email was delivered at 08:44:58 BST. Edge launched at 08:47:52. Hidden PowerShell appears at approximately 08:50:18 to 08:50:22, followed by the TelemetrySync task at 08:54:11. The archive process starts at 09:09:12 and the first large upload session begins at 09:13:17. DLP alerts at 09:20:05. The wired port is quarantined at 09:31:02, but Wi-Fi renews and a further attempt is blocked at 09:34:44. Full all-adapter containment is recorded at 09:47:30. This cross-source sequence is more reliable than any single log.")

# 9. Email evidence
s=base_slide("03  Key findings & evidence correlation","Initial access: the supplier-themed email",9,"Source: EML, Thunderbird message source and results/30_email_header_and_attachment_analysis.txt.")
add_image(s,"Thunderbird_phishing_email_report.png",0.62,1.48,7.35,3.82,"Genuine Thunderbird view of the supplied EML")
add_image(s,"Thunderbird_message_source_report.png",8.25,1.48,4.38,2.35,"Thunderbird Message Source: original headers")
rect(s,8.25,3.98,4.38,1.32,WHITE,radius=True,line=LINE)
text(s,"IDENTITY DOES NOT ALIGN",8.48,4.13,3.85,0.22,size=13,color=NAVY,bold=True,margin=0)
bullet(s,"From: greengrid-energy.co.uk; Reply-To: greengrid-docs.example",8.48,4.45,3.90,size=10.5,h=0.34)
bullet(s,"SPF / DKIM pass for docs domain; DMARC fails for visible From",8.48,4.82,3.90,size=10.5,dot=RED,h=0.36)
rect(s,0.66,5.60,11.98,0.78,NAVY,radius=True)
text(s,"08:47:46",0.92,5.79,1.25,0.25,size=17,color="7DE0D0",bold=True,margin=0)
text(s,"HTML opened",2.12,5.80,1.65,0.22,size=13,color=WHITE,margin=0)
text(s,"→",3.80,5.77,0.32,0.30,size=20,color=TEAL,bold=True,margin=0)
text(s,"08:47:52",4.18,5.79,1.25,0.25,size=17,color="7DE0D0",bold=True,margin=0)
text(s,"Edge launched",5.42,5.80,1.55,0.22,size=13,color=WHITE,margin=0)
text(s,"→",7.04,5.77,0.32,0.30,size=20,color=TEAL,bold=True,margin=0)
text(s,"08:49:11",7.43,5.79,1.25,0.25,size=17,color="7DE0D0",bold=True,margin=0)
text(s,"Viewer ZIP downloaded",8.70,5.80,3.55,0.22,size=13,color=WHITE,margin=0)
notes(s,"0:48","The email impersonated GreenGrid Procurement and asked the recipient to review a revised cable schedule. The main Thunderbird view shows the supplied EML; the adjacent Message Source capture exposes the original header fields. The visible From address used greengrid-energy.co.uk, but Return-Path, Reply-To and Message-ID used greengrid-docs.example. SPF and DKIM passed for the docs domain, while DMARC failed for the visible From domain. This is why SPF or DKIM passing does not authenticate the displayed sender. Endpoint and proxy records show the HTML opened, Edge launched, and a viewer ZIP downloaded within roughly two minutes. This supports phishing-led initial access, but does not prove credentials were entered.")

# 10. Execution and persistence
s=base_slide("03  Key findings & evidence correlation","Execution & persistence: hidden PowerShell",10,"Source: supplied Volatility 3 triage export, memory notes and results/40_volatility3_analysis_summary.txt.")
add_image(s,"Volatility3_memory_analysis_report.png",0.58,1.48,7.55,4.90,"Supplied Volatility 3 triage output reviewed and correlated")
metric(s,8.42,1.52,1.86,1.18,"PID 6124","powershell.exe",RED,value_size=23)
metric(s,10.48,1.52,1.86,1.18,"08:54","Task created",AMBER,value_size=23)
rect(s,8.42,2.96,3.92,1.14,WHITE,radius=True,line=LINE)
text(s,"HIDDEN / ENCODED EXECUTION",8.66,3.16,3.40,0.25,size=12,color=NAVY,bold=True,margin=0)
text(s,"-WindowStyle Hidden\n-ExecutionPolicy Bypass\n-EncodedCommand",8.66,3.53,3.3,0.52,size=13,color=MUTED,font="Consolas",margin=0)
rect(s,8.42,4.34,3.92,1.45,PALE_AMBER,radius=True)
text(s,"PERSISTENCE",8.66,4.56,3.20,0.25,size=13,color="8C5B00",bold=True,margin=0)
text(s,"TelemetrySync scheduled task\nEvery 15 minutes for 4 hours\nRuns sync.ps1 at user logon",8.66,4.94,3.25,0.62,size=12,color=INK,margin=0)
text(s,"7z archive process: 09:09:12 BST  •  PID differs between sources; time and artefacts corroborate the event.",0.82,6.52,11.8,0.28,size=12,color=RED,bold=True,margin=0)
notes(s,"0:48","The supplied Volatility 3 triage records show powershell.exe PID 6124 starting at about 08:50:18 to 08:50:22 BST. Its command line used no profile, hidden window style, execution-policy bypass and an encoded command. The recovered script fragment checks telemetry-sync.example, tests for the archive and sends it to vaultshare-files.example using HTTP PUT. The TelemetrySync scheduled task was created at 08:54:11, runs hidden PowerShell from sync.ps1, and repeats every fifteen minutes for four hours. The 7z process starts at 09:09:12. Its PID differs between the triage export and examiner notes, so the conclusion relies on command line, timestamp and corroborating archive and network evidence rather than PID alone.")

# 11. Network beaconing
s=base_slide("03  Key findings & evidence correlation","Network: regular encrypted beaconing",11,"Source: PCAPNG, results/18_beacon_intervals.txt and Wireshark Figure 4.")
add_image(s,"Wireshark_C2_beacon_filter_report.png",0.58,1.52,7.55,4.72,"Wireshark display filter: ip.addr == 203.0.113.44")
metric(s,8.48,1.58,1.78,1.20,"12","TLS sessions",TEAL,value_size=29)
metric(s,10.48,1.58,1.78,1.20,"300.27s","Mean interval",CYAN,value_size=22)
rect(s,8.48,3.03,3.78,1.12,WHITE,radius=True,line=LINE)
text(s,"295–308 seconds",8.73,3.26,3.2,0.36,size=22,color=NAVY,bold=True,align=PP_ALIGN.CENTER,margin=0)
text(s,"Observed interval range",8.73,3.70,3.2,0.20,size=11,color=MUTED,align=PP_ALIGN.CENTER,margin=0)
rect(s,8.48,4.43,3.78,1.18,PALE_BLUE,radius=True)
text(s,"203.0.113.44",8.73,4.63,3.2,0.30,size=19,color=NAVY,bold=True,align=PP_ALIGN.CENTER,margin=0)
text(s,"telemetry-sync.example  •  PID 6124",8.73,5.06,3.2,0.22,size=11,color=MUTED,align=PP_ALIGN.CENTER,margin=0)
text(s,"Interpretation: high-confidence C2-like pattern. TLS application data is encrypted; commands are not visible.",0.82,6.50,11.9,0.30,size=14,color=RED,bold=True,margin=0)

notes(s,"0:48","Wireshark and TShark identified twelve initial TLS sessions to 203.0.113.44, mapped by DNS to telemetry-sync.example. The mean interval is 300.27 seconds, ranging from 295 to 308 seconds. The first nine used wired networking and the final three used Wi-Fi. Supplied process and socket records associate the endpoint with PowerShell PID 6124. This supports high-confidence C2-like activity. TLS encryption and the 128-byte capture snap length prevent inspection of application commands.")

# 12. Focused upload stream
s=base_slide("03  Key findings & evidence correlation","Network: inspect the first wired upload stream",12,"Source: Wireshark TCP stream 8 and results/17_upload_flow_summary.csv.")
add_image(s,"Wireshark_upload_stream_8_report.png",0.58,1.48,7.55,4.82,"Wireshark: tcp.stream eq 8, first wired upload")
metric(s,8.48,1.62,1.78,1.20,"32.51 MB","TCP payload",AMBER,value_size=22)
metric(s,10.48,1.62,1.78,1.20,"22,265","Payload packets",CYAN,value_size=22)
rect(s,8.48,3.10,3.78,1.12,WHITE,radius=True,line=LINE)
text(s,"225 seconds",8.73,3.34,3.2,0.34,size=22,color=NAVY,bold=True,align=PP_ALIGN.CENTER,margin=0)
text(s,"Observed stream duration",8.73,3.77,3.2,0.20,size=11,color=MUTED,align=PP_ALIGN.CENTER,margin=0)
rect(s,8.48,4.52,3.78,1.18,PALE_AMBER,radius=True)
text(s,"TLS APPLICATION DATA",8.73,4.73,3.2,0.24,size=13,color="8C5B00",bold=True,align=PP_ALIGN.CENTER,margin=0)
text(s,"Encrypted; content not readable",8.73,5.10,3.2,0.22,size=12,color=INK,align=PP_ALIGN.CENTER,margin=0)
notes(s,"0:21","This focused Wireshark view isolates TCP stream 8, the first wired upload. TShark records 32,505,856 payload bytes across 22,265 payload packets over about 225 seconds. Packet direction and metadata are visible; TLS application content remains encrypted.")

# 13. TCP conversation summary
s=base_slide("03  Key findings & evidence correlation","TShark: compare the three upload conversations",13,"Source: TShark 4.2.2 conversation table and results/17_upload_flow_summary.csv.")
add_image(s,"TShark_tcp_conversations_report.png",0.58,1.48,7.55,4.82,"TShark: TCP conversation summary from the original PCAPNG")
rect(s,8.48,1.62,3.78,1.12,PALE_BLUE,radius=True)
text(s,"32.51 MB",8.73,1.82,3.2,0.32,size=22,color=NAVY,bold=True,align=PP_ALIGN.CENTER,margin=0)
text(s,"First wired upload • stream 8",8.73,2.22,3.2,0.20,size=11,color=MUTED,align=PP_ALIGN.CENTER,margin=0)
rect(s,8.48,2.98,3.78,1.12,PALE_BLUE,radius=True)
text(s,"16.14 MB",8.73,3.18,3.2,0.32,size=22,color=NAVY,bold=True,align=PP_ALIGN.CENTER,margin=0)
text(s,"Resumed wired upload • stream 10",8.73,3.58,3.2,0.20,size=11,color=MUTED,align=PP_ALIGN.CENTER,margin=0)
rect(s,8.48,4.34,3.78,1.12,PALE_RED,radius=True)
text(s,"2.10 MB",8.73,4.54,3.2,0.32,size=22,color=RED,bold=True,align=PP_ALIGN.CENTER,margin=0)
text(s,"Later Wi-Fi attempt • stream 16",8.73,4.94,3.2,0.20,size=11,color=MUTED,align=PP_ALIGN.CENTER,margin=0)
text(s,"Conversation totals corroborate the packet-level flow summary.",0.82,6.35,11.7,0.26,size=13,color=NAVY,bold=True,align=PP_ALIGN.CENTER,margin=0)
notes(s,"0:21","The TShark conversation table independently shows three large connections to 192.0.2.145. The first two used the wired address and carried about 32.51 and 16.14 megabytes. The later Wi-Fi connection carried about 2.10 megabytes. These totals corroborate the flow analysis; they do not reveal encrypted file contents.")

# 14. Disk and file artefacts
s=base_slide("03  Key findings & evidence correlation","Disk: browser, archive and persistence artefacts",14,"Source: workstation image, Autopsy case summary and Sleuth Kit file listing / deleted-entry query.")
add_image(s,"SleuthKit_file_listing_report.png",0.58,1.48,5.65,4.95,"Sleuth Kit: recursive filesystem listing")
add_image(s,"SleuthKit_deleted_entries_report.png",6.42,1.48,2.92,2.15,"Sleuth Kit: deleted entries")
add_image(s,"Autopsy_case_open_in_gui_report.png",9.52,1.48,3.02,2.15,"Autopsy 4.23.1: case and data source")
rect(s,6.42,3.85,6.12,1.75,WHITE,radius=True,line=LINE)
text(s,"FILESYSTEM FINDINGS",6.68,4.05,5.55,0.24,size=14,color=NAVY,bold=True,margin=0)
bullet(s,"Cached review HTML and viewer ZIP",6.68,4.42,5.45,size=12.5,h=0.30)
bullet(s,"Archive artefact and TelemetrySync task",6.68,4.80,5.45,size=12.5,h=0.30)
bullet(s,"Deleted _YNC.PS1 is an inert training marker",6.68,5.18,5.45,size=12.5,h=0.30)
rect(s,6.42,5.78,6.12,0.52,PALE_AMBER,radius=True)
text(s,"Autopsy ingest completed; Data Source Integrity SHA-256 matched the manifest.",6.62,5.90,5.72,0.24,size=10.5,color="805700",bold=True,margin=0)

notes(s,"0:48","The workstation image was imported into a native Autopsy case. The case view shows the registered data source; the case summary records successful completion of ingest job zero and a Data Source Integrity SHA-256 matching the supplied manifest. Sleuth Kit independently confirmed the partition and FAT16 filesystem. Its recursive listing shows the cached review HTML, viewer ZIP, archive artefact, deleted script entry and TelemetrySync task. The deleted script entry is an inert synthetic training marker with a different hash; it is not the malicious script.")

# 15. Autopsy file-type results
s=base_slide("03  Key findings & evidence correlation","Autopsy: inspect file types by extension",15,"Source: genuine Autopsy 4.23.1 GUI capture after opening File Views > File Types > By Extension.")
add_image(s,"Autopsy_file_types_view_report.png",0.58,1.48,7.55,4.82,"Autopsy: populated File Types > By Extension result view")
rect(s,8.48,1.62,3.78,1.12,WHITE,radius=True,line=LINE)
text(s,"INGEST OUTPUT",8.73,1.84,3.2,0.25,size=14,color=NAVY,bold=True,align=PP_ALIGN.CENTER,margin=0)
text(s,"File-type index grouped by extension",8.73,2.20,3.2,0.25,size=11,color=MUTED,align=PP_ALIGN.CENTER,margin=0)
bullet(s,"Used to locate candidate HTML and ZIP artefacts",8.48,3.10,3.75,size=12,h=0.54)
bullet(s,"Cross-checked with Sleuth Kit paths and names",8.48,3.90,3.75,size=12,h=0.54)
bullet(s,"File type alone does not establish maliciousness",8.48,4.70,3.75,size=12,dot=AMBER,h=0.60)
notes(s,"0:21","This is the populated Autopsy File Types view after opening By Extension. It groups ingested files by extension and helps locate candidate HTML and ZIP artefacts. The candidate paths and names were checked against the independent Sleuth Kit listing; an extension alone does not establish maliciousness.")

# 16. Autopsy deleted-file results
s=base_slide("03  Key findings & evidence correlation","Autopsy: inspect the deleted-file results",16,"Source: genuine Autopsy 4.23.1 GUI capture after selecting Deleted Files > File System (2).")
add_image(s,"Autopsy_deleted_files_view_report.png",0.58,1.48,7.55,4.82,"Autopsy: populated Deleted Files > File System (2) result view")
rect(s,8.48,1.62,3.78,1.12,PALE_BLUE,radius=True)
text(s,"CROSS-CHECK",8.73,1.84,3.2,0.25,size=14,color=NAVY,bold=True,align=PP_ALIGN.CENTER,margin=0)
text(s,"Autopsy results compared with fls -d",8.73,2.20,3.2,0.25,size=11,color=MUTED,align=PP_ALIGN.CENTER,margin=0)
bullet(s,"Deleted script marker: _YNC.PS1",8.48,3.10,3.75,size=12,h=0.42)
bullet(s,"TelemetrySync task entry also appears",8.48,3.80,3.75,size=12,h=0.42)
bullet(s,"Recovered content identifies the script marker as inert",8.48,4.50,3.75,size=12,dot=AMBER,h=0.60)
notes(s,"0:21","The Deleted Files > File System (2) view shows the two deleted filesystem entries in Autopsy. The listing is cross-checked against Sleuth Kit's independent fls deleted-entry output. The _YNC.PS1 item is a synthetic inert training marker according to its recovered content and hash, not the malicious PowerShell script.")

# 17. Exfiltration
s=base_slide("03  Key findings & evidence correlation","Exfiltration: probable completion, not proof of possession",17,"Source: upload flow summary, DLP / proxy logs, EDR archive record and Wireshark Figure 5.")
text(s,"WIRED UPLOAD FLOWS TO 192.0.2.145",0.72,1.48,5.8,0.26,size=13,color=NAVY,bold=True,margin=0)
bars=[
    ("VS-7781  •  09:13–09:17",32.51,TEAL),
    ("VS-7782  •  09:17–09:19",16.14,CYAN),
    ("Wi-Fi  •  09:34–09:34",2.10,RED),
]
for i,(lab,val,c) in enumerate(bars):
    y=2.05+i*0.86
    text(s,lab,0.78,y,2.55,0.26,size=11.5,color=INK,bold=True,margin=0)
    rect(s,3.42,y+0.02,2.65,0.26,GREY,radius=True)
    rect(s,3.42,y+0.02,2.65*(val/35),0.26,c,radius=True)
    text(s,f"{val:.2f} MB",6.12,y-0.01,1.05,0.30,size=14,color=c,bold=True,margin=0)
text(s,"48.65 MB total wired TCP payload",0.82,4.66,6.70,0.25,size=14,color=AMBER,bold=True,margin=0)
add_image(s,"Wireshark_upload_endpoint_filter_report.png",7.72,1.48,4.82,3.18,"Wireshark: upload endpoint control packets")
rect(s,0.78,5.12,5.70,0.90,PALE_BLUE,radius=True)
text(s,"WHY COMPLETION IS PROBABLE",1.02,5.30,5.15,0.22,size=12,color=NAVY,bold=True,margin=0)
text(s,"Resume marker + FIN + proxy HTTP 200",1.02,5.64,5.15,0.22,size=13,color=INK,bold=True,margin=0)
rect(s,6.78,5.12,5.74,0.90,PALE_RED,radius=True)
text(s,"WHAT IS NOT PROVEN",7.02,5.30,5.12,0.22,size=12,color=RED,bold=True,margin=0)
text(s,"Remote retention of an identical archive",7.02,5.64,5.12,0.22,size=13,color=INK,bold=True,margin=0)
text(s,"EDR archive: 48.37 MB  •  277,744-byte difference may reflect transport overhead / retries.",0.82,6.42,11.7,0.25,size=11,color=MUTED,margin=0)
notes(s,"0:48","The upload destination was vaultshare-files.example at 192.0.2.145. Wireshark identifies the TCP control packets, while TLS payloads remain encrypted. Two wired sessions carried 32,505,856 and 16,143,832 payload bytes. The first reset. The second resumed, ended with FIN and had proxy HTTP 200. This supports probable completion at the network/proxy layer. The EDR archive record differs by 277,744 bytes. A later Wi-Fi attempt transferred 2,097,152 bytes before DLP reset it. Without a remote receipt or matching hash, remote possession is unconfirmed.")

# 18. Evidence correlation
s=base_slide("03  Key findings & evidence correlation","The conclusion is built across evidence sources",18,"Source: final portfolio Task 3; Appendix D chronology; Appendix E IOC validation.")
rows=[
("EMAIL","From / Reply-To mismatch • DMARC fail • review link",CYAN),
("MEMORY","Hidden PowerShell • PID 6124 • TelemetrySync task",RED),
("NETWORK","12 regular TLS sessions • 2 wired uploads • Wi-Fi retry",AMBER),
("DISK","Cached HTML • viewer ZIP • archive / task entries",GREEN),
("IR LOGS","DLP alert • wired-only quarantine • later full isolation",TEAL),
]
for i,(lab,detail,c) in enumerate(rows):
    y=1.52+i*0.76
    rect(s,0.72,y,2.10,0.55,c,radius=True)
    text(s,lab,0.86,y+0.12,1.82,0.25,size=12,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
    rect(s,3.05,y,9.40,0.55,WHITE,radius=True,line=LINE)
    text(s,detail,3.30,y+0.12,8.85,0.26,size=15,color=NAVY,bold=True,margin=0)
rect(s,0.80,5.55,5.70,0.80,MINT,radius=True)
text(s,"OBSERVED FACTS",1.05,5.73,1.85,0.23,size=12,color=GREEN,bold=True,margin=0)
text(s,"Headers • timestamps • byte counts • file entries",2.75,5.72,3.50,0.25,size=12,color=INK,margin=0)
rect(s,6.80,5.55,5.65,0.80,PALE_AMBER,radius=True)
text(s,"ANALYST INTERPRETATION",7.05,5.73,2.20,0.23,size=11,color="8C5B00",bold=True,margin=0)
text(s,"Phishing-led compromise • C2-like • probable upload",9.22,5.68,3.00,0.36,size=11,color=INK,margin=0)
notes(s,"0:48","The reconstruction is strongest because independent sources converge. Email headers and attachment details identify the initial lure. Memory triage links hidden PowerShell to the suspicious endpoints and persistence task. Network records show regular TLS sessions and large upload flows. Disk records contain the cached HTML, viewer ZIP, archive and task entries. Incident logs show the timing and limits of containment. Direct observations include headers, timestamps, byte counts, process records and file entries. The interpretation is that these events form a phishing-led compromise with C2-like traffic and a probable upload. The conclusion is stronger than any single artefact, but it remains qualified where encrypted payloads and missing remote confirmation prevent certainty.")

# 19. Incident response
s=base_slide("04  Incident response & recommendations","Response: containment worked in stages",19,"Source: Task4 incident log and final portfolio Task 4; times shown in BST.")
# timeline left
rect(s,0.62,1.50,7.15,4.90,WHITE,radius=True,line=LINE)
text(s,"RESPONSE SEQUENCE",0.90,1.75,3.0,0.26,size=14,color=NAVY,bold=True,margin=0)
response=[
("09:20","DLP alert — alert only",RED),
("09:31","Wired port quarantined",AMBER),
("09:32–34","Wi-Fi renewed; 2 MiB attempt blocked",RED),
("09:38–40","PowerShell terminated; task deleted",AMBER),
("09:47","All-adapter EDR containment",GREEN),
("10:02–06","Memory acquired and hash-verified",TEAL),
("10:28–11:41","E01 imaging with write blocker; verified",TEAL),
]
for i,(tm,desc,c) in enumerate(response):
    y=2.20+i*0.55
    pill(s,tm,0.92,y,1.18,fill=PALE_BLUE,color=NAVY,size=9)
    text(s,desc,2.30,y+0.02,5.05,0.27,size=14,color=INK,bold=(i in [2,3,4]),margin=0)
    if i<6: line(s,1.50,y+0.34,1.50,y+0.55,LINE,1.2)
rect(s,8.05,1.50,4.55,2.20,MINT,radius=True)
text(s,"WHAT WORKED",8.34,1.77,3.8,0.27,size=15,color=GREEN,bold=True,margin=0)
bullet(s,"Sessions revoked and password reset",8.34,2.25,3.85,size=13,dot=GREEN,h=0.38)
bullet(s,"All-adapter containment applied",8.34,2.76,3.85,size=13,dot=GREEN,h=0.38)
bullet(s,"Write-blocked image later verified",8.34,3.23,3.85,size=13,dot=GREEN,h=0.34)
rect(s,8.05,3.94,4.55,2.44,PALE_RED,radius=True)
text(s,"WHAT WEAKENED EVIDENCE",8.34,4.20,3.95,0.27,size=14,color=RED,bold=True,margin=0)
bullet(s,"DLP alert did not block first upload",8.34,4.67,3.85,size=13,dot=RED,h=0.38)
bullet(s,"Wired-only isolation left Wi-Fi active",8.34,5.16,3.85,size=13,dot=RED,h=0.38)
bullet(s,"Process / task removed before memory capture",8.34,5.66,3.85,size=13,dot=RED,h=0.42)
notes(s,"1:30","DLP raised a high-severity alert at 09:20, but it was alert-only and the wired upload had already started. At 09:31 the wired port was quarantined, but Wi-Fi renewed its lease and a further two-megabyte attempt continued until DLP reset it. This shows why isolation must cover every interface. EDR then terminated PowerShell and deleted the scheduled task before memory acquisition, reducing volatile and persistence evidence. Later actions were stronger: sessions were revoked, the password reset, and all-adapter EDR containment applied. Memory was acquired and hash-verified, followed by E01 imaging through a hardware write blocker with verification passed. The response was effective eventually, but earlier preservation and complete isolation would have improved the evidence.")

# 20. Recommendations
s=base_slide("04  Incident response & recommendations","Prioritised improvements for St Mary’s",20,"Recommendations are derived from the incident findings and NIST SP 800-61 Rev. 3 [2].")
recs=[
("P1  PREVENT EXFILTRATION","Block or hold confidential archive uploads to unapproved services.\nRetain proxy receipts and DLP decision logs.",RED),
("P1  ISOLATE COMPLETELY","Check wired, Wi-Fi, VPN and secondary interfaces.\nVerify containment from network telemetry.",AMBER),
("P1  PRESERVE BEFORE CLEAN-UP","Where safe, capture memory and export EDR data first.\nRetain scripts, task XML and hashes before remediation.",TEAL),
("P2  REDUCE INITIAL ACCESS","Enforce DMARC alignment; quarantine lookalike domains and risky HTML / ZIP attachments.",CYAN),
("P2  HARDEN EXECUTION & IDENTITY","Restrict encoded PowerShell; enable Script Block Logging, Module Logging and AMSI. Enforce phishing-resistant MFA.",GREEN),
("P3  IMPROVE READINESS","Synchronise clocks; rehearse multi-interface isolation; document emergency-rule approval and rollback.",NAVY2),
]
for i,(title,body,c) in enumerate(recs):
    x=0.62+(i%2)*6.08
    y=1.52+(i//2)*1.53
    card(s,x,y,5.72,1.28,title,body,accent=c,title_size=14,body_size=13)
notes(s,"1:30","The recommendations follow directly from the response gaps. First, confidential archive uploads to unapproved destinations should be blocked or held for approval rather than merely alerted, with proxy receipts retained. Second, containment must verify wired, Wi-Fi, VPN and other interfaces before the endpoint is declared isolated. Third, where safe, volatile evidence and EDR records should be preserved before automated remediation removes processes, scripts or scheduled tasks. For prevention, enforce DMARC alignment and quarantine lookalike review domains and risky HTML or archive attachments. Restrict hidden or encoded PowerShell and enable Script Block Logging, Module Logging and AMSI. Enforce phishing-resistant MFA and session revocation. Finally, synchronise clocks and rehearse the response sequence, including approval and rollback for emergency blocking rules.")

# 17. Ethical / legal reflection
s=base_slide("05  Ethical, legal & professional reflection","Professional judgement: accuracy over certainty",21,"Source: final portfolio Task 5; UK GDPR Article 5 [4]; Data Protection Act 2018 [5].")
cards=[
("CONFIDENTIALITY & PROPORTIONALITY","Collect only evidence relevant to the approved incident purpose. Restrict access, protect tender material and apply retention limits.",CYAN),
("INTEGRITY & ADMISSIBILITY","Preserve originals, verify copies, log actions and retain signed amendments. A hash supports integrity; it does not prove provenance.",TEAL),
("FALSE-POSITIVE CONTROL","OneDrive and Teams were treated as known-good. LAB-ENG07 was an approved test service. WmiPrvSE RWX was linked to a signed EDR plugin.",AMBER),
("UNCERTAINTY & ALTERNATIVES","TLS content is encrypted; proxy HTTP 200 is not a remote file hash. PID / timestamp conflicts and pre-capture remediation limit certainty.",RED),
]
for i,(t,b,c) in enumerate(cards):
    x=0.62+(i%2)*6.08
    y=1.55+(i//2)*1.78
    card(s,x,y,5.72,1.52,t,b,accent=c,title_size=14,body_size=14)
rect(s,0.84,5.42,11.65,0.85,NAVY,radius=True)
text(s,"Critical reflection",1.10,5.65,2.0,0.25,size=13,color="7DE0D0",bold=True,margin=0)
text(s,"Containment was necessary — but deleting the task and terminating PowerShell before memory capture reduced evidence.",3.15,5.58,9.00,0.42,size=14,color=WHITE,bold=True,margin=0)
notes(s,"2:30","This case still requires professional care even though the dataset is synthetic. Confidential tender and engineering material should be collected only for an approved purpose, with access restricted and retention controlled. UK GDPR Article 5 principles include minimisation, accuracy, storage limitation, integrity and confidentiality, alongside the Data Protection Act 2018. The report distinguishes malicious indicators from legitimate lookalikes: OneDrive and Teams were normal corporate services, LAB-ENG07 was an approved test service, and the WmiPrvSE memory heuristic mapped to a signed EDR plugin. The strongest uncertainty concerns exfiltration: TLS content is encrypted and proxy HTTP 200 does not prove remote retention of an identical file. There are also PID and timestamp differences. In hindsight, immediate containment was necessary, but terminating PowerShell and deleting the task before memory acquisition reduced volatile evidence. Another analyst could reasonably describe the upload as probable at the proxy layer rather than confirmed at the recipient.")

# 22. Conclusion
s=base_slide("06  Conclusion","The most defensible reconstruction",22,"Conclusion drawn from the correlated email, memory, network, disk and incident-response evidence.")
chain=[
("PHISH","Supplier-themed email",CYAN),
("EXECUTE","Hidden PowerShell",RED),
("PERSIST","TelemetrySync task",AMBER),
("STAGE","Five files → ZIP",TEAL),
("TRANSFER","Probable proxy completion",GREEN),
]
for i,(t,b,c) in enumerate(chain):
    x=0.58+i*2.53
    rect(s,x,2.00,2.12,1.32,WHITE,radius=True,line=LINE)
    pill(s,t,x+0.16,2.18,1.10,fill=PALE_BLUE,color=NAVY,size=9)
    text(s,b,x+0.16,2.67,1.80,0.44,size=14,color=NAVY,bold=True,margin=0)
    if i<4:
        text(s,"→",x+2.15,2.43,0.30,0.34,size=20,color=TEAL,bold=True,align=PP_ALIGN.CENTER,margin=0)
rect(s,0.78,3.92,5.68,1.35,MINT,radius=True)
text(s,"HIGH CONFIDENCE",1.05,4.18,2.25,0.25,size=13,color=GREEN,bold=True,margin=0)
text(s,"Phishing-led compromise, hidden execution, persistence and archive staging.",1.05,4.57,5.02,0.45,size=15,color=NAVY,bold=True,margin=0)
rect(s,6.80,3.92,5.70,1.35,PALE_AMBER,radius=True)
text(s,"PROBABLE — NOT PROVEN",7.08,4.18,3.15,0.25,size=13,color="8C5B00",bold=True,margin=0)
text(s,"Upload completed at network / proxy level; remote possession of an identical archive is unconfirmed.",7.08,4.55,5.00,0.50,size=14,color=NAVY,bold=True,margin=0)
text(s,"Organisational lesson: prevent unapproved egress, isolate every interface and preserve volatile evidence before remediation where safe.",0.90,5.88,11.55,0.46,size=16,color=NAVY,bold=True,align=PP_ALIGN.CENTER,margin=0)
notes(s,"1:30","The most defensible reconstruction is a supplier-themed phishing email followed by a review-page visit and viewer ZIP download. Hidden PowerShell executed and created scheduled-task persistence. Five confidential files were collected and archived. Regular encrypted sessions support C2-like activity, and two wired upload sessions with a resume marker, FIN and proxy HTTP 200 support probable upload completion. The later Wi-Fi attempt was reset after wired quarantine. The evidence does not establish remote retention of an identical archive. The main organisational lessons are to prevent unapproved egress, isolate every interface and preserve volatile evidence before remediation wherever it is safe to do so.")

# 23. References
s=base_slide("Sources","References & evidence base",23,"The investigation findings are from the committed Assessment 1 portfolio and supplied St Mary’s dataset.")
refs_left=[
("[1]","Kent, K. et al. (2006). Guide to Integrating Forensic Techniques into Incident Response. NIST SP 800-86. doi:10.6028/NIST.SP.800-86"),
("[2]","Nelson, A. et al. (2025). Incident Response Recommendations and Considerations for Cybersecurity Risk Management. NIST SP 800-61 Rev. 3. doi:10.6028/NIST.SP.800-61r3"),
("[3]","ACPO (2012). Good Practice Guide for Digital Evidence, Version 5. College of Policing Library."),
("[4]","UK GDPR, Article 5 — Principles relating to processing of personal data."),
]
refs_right=[
("[5]","Data Protection Act 2018. legislation.gov.uk/ukpga/2018/12/contents"),
("[6]","NirSoft (2026). HashMyFiles v2.52. nirsoft.net/utils/hash_my_files.html"),
("[7]","Mozilla (2026). Install Thunderbird on Linux. support.mozilla.org"),
("[8]","St Mary’s University. CPS6004 Assessment 2 Brief, issued 21 September 2026, pp. 5–6."),
]
for col,arr in enumerate([refs_left,refs_right]):
    x=0.66+col*6.18
    for i,(num,body) in enumerate(arr):
        y=1.55+i*1.16
        rect(s,x,y,5.72,0.94,WHITE,radius=True,line=LINE)
        text(s,num,x+0.18,y+0.18,0.52,0.28,size=13,color=TEAL,bold=True,margin=0)
        text(s,body,x+0.82,y+0.14,4.68,0.66,size=12,color=INK,margin=0)
rect(s,0.85,6.35,11.60,0.40,NAVY,radius=True)
text(s,"Questions",1.05,6.44,11.20,0.18,size=13,color=WHITE,bold=True,align=PP_ALIGN.CENTER,margin=0)
notes(s,"0:20","Close by acknowledging the main forensic and legal references and the supplied CPS6004 Assessment 2 brief. The detailed case evidence, hashes, tool outputs and screenshots are retained in the project repository. Thank the audience and invite questions.")

# Save and verify
OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)

# Re-open to verify slide count, speaker notes and embedded images.
check = Presentation(OUT)
assert len(check.slides) == 23, f"Expected 23 slides, found {len(check.slides)}"
for idx, slide in enumerate(check.slides, start=1):
    assert slide.has_notes_slide, f"Slide {idx} has no speaker notes"
    assert len(slide.notes_slide.notes_text_frame.text.strip()) > 20, f"Slide {idx} notes missing"
image_count = sum(1 for slide in check.slides for shape in slide.shapes if shape.shape_type == 13)
assert image_count >= 14, f"Expected all fourteen report screenshots embedded; found {image_count}"
size = OUT.stat().st_size
assert size > 500_000, f"Presentation unexpectedly small: {size}"
print(f"Created: {OUT}")
print(f"Slides: {len(check.slides)} | Speaker-note slides: {sum(1 for x in check.slides if x.has_notes_slide)}")
print(f"Embedded screenshots: {image_count} | File size: {size:,} bytes")
