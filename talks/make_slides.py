import json
import re
import statistics, math, pathlib, random
ROOT = pathlib.Path(__file__).resolve().parents[1] / "runs/deck/project"
(ROOT / "slides").mkdir(parents=True, exist_ok=True)
INK, PAPER, AMBER, TEAL, ROSE, MUTED, DIM = "#F2E9D4", "#2B241C", "#8A5E14", "#2F5A68", "#9A3B28", "#5C5142", "#B8AA8C"
HATCH = "background-image:repeating-linear-gradient(45deg, rgba(43,36,28,.20) 0px, rgba(43,36,28,.20) 2px, transparent 2px, transparent 10px);"

css = f"""
section {{ padding:128px; background:{INK}; color:{PAPER}; font-family:'EB Garamond', Georgia, serif; }}
section.paper {{ background:{PAPER}; color:{INK}; }}
h1, h2, h3 {{ font-family:'EB Garamond', Georgia, serif; font-weight:600; margin:0; }}
h1 {{ font-size:120px; line-height:1.05; }}
h2 {{ font-size:72px; line-height:1.1; }}
h3 {{ font-size:44px; line-height:1.15; }}
p {{ font-size:32px; line-height:1.4; margin:0; }}
.lead {{ color:{MUTED}; margin-top:24px; font-style:italic; }}
.paper .lead {{ color:#4A5568; }}
.eyebrow {{ font-size:24px; letter-spacing:6px; color:{AMBER}; font-weight:600; margin-bottom:16px; }}
.paper .eyebrow {{ color:#8A5A0B; }}
.small {{ font-size:24px; color:{MUTED}; }}
.paper .small {{ color:#4A5568; }}
.foot {{ position:absolute; left:128px; bottom:72px; width:1500px; font-size:24px; font-style:italic; color:{MUTED}; }}
.paper .foot {{ color:#4A5568; }}
.lab {{ position:absolute; margin:0; font-size:24px; text-align:center; }}
.rise {{ animation: rise .7s ease-out both; }}
.d1 {{ animation-delay:.25s; }} .d2 {{ animation-delay:.5s; }} .d3 {{ animation-delay:.75s; }} .d4 {{ animation-delay:1s; }} .d5 {{ animation-delay:1.25s; }}
.grow {{ animation: grow 1.1s ease-out both; transform-origin:left center; }}
.float {{ animation: float 5s ease-in-out infinite alternate; }}
@keyframes rise {{ from {{ opacity:0; transform:translateY(36px); }} }}
@keyframes grow {{ from {{ transform:scaleX(0); }} }}
@keyframes float {{ to {{ transform:translateY(-18px); }} }}
.card {{ box-sizing:border-box; border:2px solid {PAPER}; border-radius:2px; padding:32px; background:#F8F1E0; box-shadow:8px 8px 0 rgba(43,36,28,.12); }}
.paper .card {{ background:#FFFDF7; border-color:#DDD3BC; }}
.todo {{ box-sizing:border-box; border:2px dashed {AMBER}; border-radius:2px; padding:32px; }}
"""
order, sections = [], {}
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV".split()
def frame(n):
    ticks = "".join(f'<line x1="{x}" y1="8" x2="{x}" y2="{20 if x%200==0 else 14}" stroke="{PAPER}" stroke-width="1"/>' for x in range(40, 1840, 40))
    return (f'<svg data-alt="decorative" style="position:absolute;left:28px;top:28px" width="1864" height="1024" viewBox="0 0 1864 1024">'
            f'<rect x="2" y="2" width="1860" height="1020" fill="none" stroke="{PAPER}" stroke-width="3"/>'
            f'<rect x="10" y="10" width="1844" height="1004" fill="none" stroke="{PAPER}" stroke-width="1"/>{ticks}</svg>'
            f'<p class="lab" style="left:1592px;top:976px;width:200px;text-align:right;letter-spacing:4px">PLATE {ROMAN[n]}</p>')
def slide(i, body, notes, cls="", section=None, transition="fade"):
    body = frame(len(order)) + "\n" + body
    order.append(i)
    if section: sections[f"s{len(sections)+1}"] = {"description": section, "start": i}
    c = f' class="{cls}"' if cls else ""
    (ROOT / f"slides/{i}.html").write_text(f'<section id="{i}"{c} data-transition="{transition}">\n{body}\n<aside>{notes}</aside>\n</section>\n')

def box(x, y, w, h, color, extra="", cls="", r=14, inner=""):
    return f'<div class="{cls}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border:2px solid {PAPER};background-color:{color};{"" if inner or color == "#F8F1E0" else HATCH}border-radius:{min(r,6) if r<30 else r}px;{extra}">{inner}</div>'
def lab(x, y, w, text, extra="", cls=""):
    return f'<p class="lab {cls}" style="left:{x}px;top:{y}px;width:{w}px;{extra}">{text}</p>'
def svg(x, y, w, h, body, label):
    return f'<svg aria-label="{label}" style="position:absolute;left:{x}px;top:{y}px" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'
def foot(text): return f'<p class="foot">{text}</p>'
def head(eyebrow, title, lead=None):
    return f'<p class="eyebrow">{eyebrow}</p>\n<h2>{title}</h2>' + (f'\n<p class="lead">{lead}</p>' if lead else "")

# ---------- cover: a slowly turning constellation
rng = random.Random(4)
pts = [(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(46)]
pts = [(x, y) for x, y in pts if x*x + y*y <= 1]
def net(cx, cy, r, color, spin, pts=pts):
    P = [(cx + r*x, cy + r*y) for x, y in pts]
    lines = "".join(f'<line x1="{a:.0f}" y1="{b:.0f}" x2="{c:.0f}" y2="{d:.0f}" stroke="{color}" stroke-opacity=".55"/>'
                    for i,(a,b) in enumerate(P) for c,d in P[i+1:] if math.hypot(a-c,b-d) < r*.42)
    dots = "".join(f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{4+(i%4)}" fill="{color if i%3==0 else INK}" stroke="{color}" stroke-width="2"/>' for i,(a,b) in enumerate(P))
    anim = f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="{360*spin} {cx} {cy}" dur="90s" repeatCount="indefinite"/>' if spin else ""
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r*k:.0f}" fill="none" stroke="{PAPER}" stroke-opacity=".25" stroke-dasharray="3 7"/>' for k in (.55, 1.06))
    axes = f'<line x1="{cx-r*1.12:.0f}" y1="{cy}" x2="{cx+r*1.12:.0f}" y2="{cy}" stroke="{PAPER}" stroke-opacity=".25"/><line x1="{cx}" y1="{cy-r*1.12:.0f}" x2="{cx}" y2="{cy+r*1.12:.0f}" stroke="{PAPER}" stroke-opacity=".25"/>'
    return f'{rings}{axes}<g>{lines}{dots}{anim}</g>'
slide("cover", svg(1060, 140, 760, 760, net(380, 380, 340, TEAL, 1) + net(380, 380, 200, AMBER, -1), "Two slowly turning constellations of points")
  + '<div style="position:absolute;left:128px;top:300px;width:1000px">'
  + '<p class="eyebrow rise">PLATO · PLATO’S KEY · VYGOTSKY</p><h1 class="rise d1">A hunt for the geometry of knowledge</h1>'
  + '<p class="lead rise d2">Where does an idea live inside a mind we built, and can we move it?</p></div>'
  + foot("Work in progress · small models on one laptop"),
  "Open with the question, not the method. The two constellations are the picture for the whole talk: two systems, different shapes, maybe the same structure.", section="Opening")

# ---------- map of the talk
parts = [("I","Plato","Is there one shape of knowledge that different minds find?",TEAL),
         ("II","Plato’s Key","Can a fact be carried from one model into another?",AMBER),
         ("III","Vygotsky","When does someone who sounds right actually understand?",ROSE),
         ("IV","The hunt","Learn it, watch it form, find it, move it.",PAPER)]
cards = "".join(f'<div class="card rise d{n+1}" style="position:absolute;left:{128+n*424}px;top:420px;width:392px;height:420px;border-top:8px solid {c}"><p class="eyebrow">PART {r}</p><h3>{t}</h3><p class="lead">{q}</p></div>' for n,(r,t,q,c) in enumerate(parts))
slide("map", head("FOUR SHORT TALKS IN ONE", "Each part stands on its own") + cards, "Say which parts you are giving today. Any one of them works as a ten minute talk with the opening slide in front.")

# ---------- Part I: cave
shadows = "".join(box(150+i*190, 0, 110, 150, "#8C8069", cls="float", extra=f"animation-delay:{i*.6}s;", r=[60,6,70][i]) for i in range(3))
cave = (box(128, 420, 700, 400, "#E3D7BA", r=24, inner="")
  + "".join(box(228+i*190, 500, 110, 160, "#8C8069", cls="float", extra=f"animation-delay:{i*.7}s;", r=[60,8,44][i]) for i in range(3))
  + lab(128, 750, 700, "what the prisoner sees: shadows", f"color:{MUTED}"))
forms = (box(1092, 420, 700, 400, "#EDE4CB", r=24)
  + box(1192, 510, 140, 140, AMBER, cls="rise d2", r=70) + box(1372, 510, 140, 140, TEAL, cls="rise d3", r=8) + box(1552, 510, 140, 140, ROSE, cls="rise d4", r=44)
  + lab(1092, 750, 700, "what casts them: the forms", f"color:{MUTED}"))
slide("cave", head("PART I · PLATO", "Shadows on a wall", "A prisoner who sees only shadows has to guess at the things that cast them. A language model sees only text.")
  + cave + forms + svg(848, 560, 224, 80, f'<line x1="10" y1="40" x2="200" y2="40" stroke="{AMBER}" stroke-width="4" stroke-dasharray="10 12"><animate attributeName="stroke-dashoffset" from="88" to="0" dur="2s" repeatCount="indefinite"/></line><path d="M192 26 L214 40 L192 54 Z" fill="{AMBER}"/>', "Arrow from shadows toward forms")
  + foot("Plato, Republic, book VII"),
  "The analogy is loose, and say so: text is the shadow, the world is what casts it. The question is whether learners of shadows end up reconstructing the same objects.", section="Part I: Plato")

# ---------- Part I: convergence
base = [(rng.uniform(-.9,.9), rng.uniform(-.9,.9)) for _ in range(22)]
def cloud(x0, noise, color, ang, delay):
    out = ""
    for i,(x,y) in enumerate(base):
        nx, ny = x + noise*math.sin(i*7.1), y + noise*math.cos(i*3.3)
        sx, sy = 210+170*(nx*math.cos(ang)-ny*math.sin(ang)), 210+170*(nx*math.sin(ang)+ny*math.cos(ang))
        out += f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="9" fill="{color}"/>'
    return out
slide("converge", head("PART I · A MODERN VERSION", "Different models, similar maps", "The Platonic Representation Hypothesis: as models grow, they increasingly agree about which things are close to which.")
  + svg(300, 440, 420, 420, cloud(0,.05,TEAL,0,0), "Points arranged by one model") + svg(1200, 440, 420, 420, cloud(0,.12,AMBER,1.9,0), "Nearly the same arrangement, turned, from another model")
  + lab(300, 870, 420, "model A", f"color:{TEAL}") + lab(1200, 870, 420, "model B: same shape, turned", f"color:{AMBER}")
  + lab(810, 620, 300, "≈", "font-size:120px", "rise d3")
  + foot("Huh, Cheung, Wang, Isola, 2024 · arXiv 2405.07987 · picture is illustrative, not data"),
  "A hypothesis with evidence, not a theorem. Similar geometry does not by itself mean one model can use the other's knowledge. That is what Part II tests.")

# ---------- Part II: the key, animated map then patch
def turning(x0, color, start, label):
    dots = "".join(f'<circle cx="{150+120*x:.0f}" cy="{150+120*y:.0f}" r="8" fill="{color}"/>' for x,y in base[:16])
    spin = f'<animateTransform attributeName="transform" type="rotate" values="{start} 150 150; 0 150 150; 0 150 150; {start} 150 150" keyTimes="0;0.4;0.85;1" dur="8s" repeatCount="indefinite"/>' if start else ""
    ghost = "".join(f'<circle cx="{150+120*x:.0f}" cy="{150+120*y:.0f}" r="12" fill="none" stroke="{PAPER}" stroke-opacity=".35"/>' for x,y in base[:16]) if start else ""
    return svg(x0, 420, 300, 300, ghost + f'<g>{dots}{spin}</g>', label)
slide("key", head("PART II · PLATO’S KEY", "Fit one map, then move a thought", "Line up two models’ internals on things both know. Then hand one model’s state to the other.")
  + turning(128, TEAL, 0, "Donor model states") + turning(660, TEAL, 130, "Donor states rotating onto the recipient's")
  + box(1180, 420, 612, 300, "#F8F1E0", extra=f"border:2px solid {DIM};")
  + lab(1210, 450, 552, "recipient is asked about <b>Germany</b>", f"color:{MUTED}")
  + lab(1210, 520, 552, "patch in the donor’s <b>France</b>", f"color:{TEAL}", "rise d3")
  + lab(1210, 600, 552, "it answers <b>Paris</b>, not Berlin", f"color:{AMBER};font-size:44px", "rise d5")
  + lab(128, 740, 300, "donor states") + lab(660, 740, 300, "rotated to fit") + lab(1180, 740, 612, "frozen recipient")
  + svg(450, 540, 190, 60, f'<line x1="6" y1="30" x2="160" y2="30" stroke="{PAPER}" stroke-width="3"/><path d="M156 18 L178 30 L156 42 Z" fill="{PAPER}"/>', "Arrow")
  + svg(980, 540, 190, 60, f'<line x1="6" y1="30" x2="160" y2="30" stroke="{PAPER}" stroke-width="3"/><path d="M156 18 L178 30 L156 42 Z" fill="{PAPER}"/>', "Arrow")
  + foot("Cheng, Liu, Sul, Baig, Yau, Ré, 2026 · arXiv 2612.33762 · the map is centering, a rotation and one scale"),
  "Stress how simple the map is. No network is trained to translate; it is a closed-form fit. The animation is a schematic of the rotation.", section="Part II: Plato's Key")

def bar(y, frac, color, name, value, delay):
    return (lab(128, y+8, 560, name, "text-align:right") + box(720, y, max(12,int(880*frac)), 56, color, cls=f"grow {delay}", r=8)
            + lab(720+int(880*frac)+24, y+8, 200, value, "text-align:left;font-weight:600", f"rise {delay}"))
slide("numbers", head("PART II · WHAT THEY REPORT", "The knowledge mostly survives the trip", "Share of same-model transfer accuracy kept across models, median over 132 donor and recipient pairs.")
  + bar(470, 1.0, "#CBBF9F", "moved within one model", "100%", "d1") + bar(560, .725, TEAL, "moved across models", "72.5%", "d2")
  + lab(128, 690, 560, "Controls, as absolute accuracy", f"text-align:right;color:{MUTED}")
  + lab(720, 690, 1000, "random, shuffled and wrong-donor maps: at or below <b>1.7%</b>", "text-align:left", "rise d4")
  + foot("arXiv 2612.33762, preprint, read in part · the two bars are a ratio, the control figure is raw accuracy"),
  "Do not put the 1.7% on the same axis: the bars are a ratio to within-model transfer, the control number is raw accuracy. Say the controls are why the result is believable.")

lim = [("One hop","Single facts, not chains of reasoning."),("English","One language, one family of model design."),("Shared reading","The models trained on overlapping web text, so shared world and shared data are tangled.")]
slide("open", head("PART II · WHAT IS STILL OPEN", "A fact moved. Did a concept?")
  + "".join(f'<div class="card rise d{n+1}" style="position:absolute;left:{128+n*568}px;top:340px;width:528px;height:300px"><h3>{t}</h3><p class="lead">{b}</p></div>' for n,(t,b) in enumerate(lim))
  + '<p class="rise d5" style="position:absolute;left:128px;top:720px;width:1664px;font-size:44px">Our question: does what moves depend on <b>how well the idea was understood</b>?</p>',
  "This is the bridge to Vygotsky. Also leave room here for your own replication result if you choose to show it.")

# ---------- Part III: blocks
cols = ["#C9806F", "#7FA3AD", "#D2AE5E", "#A3AF77", "#A993B5"]
def solid(x, y, w, h, color, kind, delay):
    d = 34
    if kind == 0:     # prism
        faces = (f'<polygon points="0,{d} {d},0 {w+d},0 {w},{d}" fill="{color}"/>'
                 f'<polygon points="{w},{d} {w+d},0 {w+d},{h} {w},{h+d}" fill="{color}"/>'
                 f'<rect x="0" y="{d}" width="{w}" height="{h}" fill="{color}"/>')
        hatch = "".join(f'<line x1="{w+k}" y1="{d-k}" x2="{w+k}" y2="{h+d-k}"/>' for k in range(6, d, 7))
    elif kind == 1:   # cylinder
        rx = w/2
        faces = (f'<path d="M0 {d/2} L0 {h+d/2} A{rx} {d/2} 0 0 0 {w} {h+d/2} L{w} {d/2} Z" fill="{color}"/>'
                 f'<ellipse cx="{rx}" cy="{d/2}" rx="{rx}" ry="{d/2}" fill="{color}"/>')
        hatch = "".join(f'<line x1="{w-k}" y1="{d*.8}" x2="{w-k}" y2="{h+d*.8}"/>' for k in (5, 11, 19, 29))
    else:             # triangular prism
        faces = (f'<polygon points="{w/2},{d} {w/2+d},0 {w+d},{h} {w},{h+d}" fill="{color}"/>'
                 f'<polygon points="0,{h+d} {w/2},{d} {w},{h+d}" fill="{color}"/>')
        hatch = "".join(f'<line x1="{w/2+k}" y1="{d-k+8}" x2="{w+k}" y2="{h+d-k-4}"/>' for k in range(7, d, 7))
    body = f'<g stroke="{PAPER}" stroke-width="2" stroke-linejoin="round">{faces}<g stroke-width="1">{hatch}</g></g>'
    return (f'<div class="rise" style="position:absolute;left:{x}px;top:{y}px;width:{w+d+4}px;height:{h+d+4}px;animation-delay:{delay:.2f}s">'
            f'<svg data-alt="decorative" width="{w+d+4}" height="{h+d+4}" viewBox="0 0 {w+d+4} {h+d+4}"><g transform="translate(2 2)">{body}</g></svg></div>')
blocks, br = "", random.Random(11)
for i in range(16):
    tall = br.random()<.5; wide = br.random()<.5
    w, h = (116 if wide else 66), (140 if tall else 62)
    x, y = 160 + (i%8)*206 + br.randint(-10,10), 440 + (i//8)*220
    blocks += solid(x, y+(140-h), w, h, br.choice(cols), br.randrange(3), i*.07)
    blocks += lab(x-10, y+182, w+54, f"<i>fig. {i+1}</i>", f"color:{MUTED}")
slide("blocks", head("PART III · VYGOTSKY", "Which of these are a “dax”?", "Blocks carry nonsense names. You see one, pick others, and get corrected. The rule hides behind color and shape.")
  + blocks + foot("After the Vygotsky–Sakharov concept formation task · the word “dax” and these blocks are ours"),
  "Play it live if you can: ask the room to pick. Most people start by color. The rule in our version is height and width together.", section="Part III: Vygotsky")

steps = [("Heaps","Grouped more or less at random.",DIM),("Complexes","Chained on whatever likeness is at hand.","#D9CFC0"),("Pseudoconcepts","Right on easy cases. Wrong on the ones built to catch it.","#E2BFA9"),("Concepts","The defining features, every time.","#BDD0C6")]
slide("stages", head("PART III · HOW PEOPLE GET IT WRONG", "A ladder, read from the mistakes")
  + "".join(box(128+n*424, 760-n*120, 392, 160+n*120, c, cls=f"rise d{n+1}", inner=f'<h3 style="margin:28px 28px 12px">{t}</h3><p style="margin:0 28px;font-size:24px">{b}</p>', r=16) for n,(t,b,c) in enumerate(steps)),
  "A simplification of Vygotsky's account, which has more sub-kinds. The third step is the one that matters for AI: it looks like understanding.")

def mini(x, y, color, tall): return box(x, y+(0 if tall else 60), 80, 140 if tall else 80, color, r=10)
left = "".join(mini(178+i*110, 470, ROSE if i<3 else TEAL, i<3) for i in range(6))
right = "".join(mini(1114+i*110, 470, [ROSE,TEAL,TEAL,ROSE,ROSE,TEAL][i], i<3) for i in range(6))
slide("pseudo", head("PART III · CATCHING A PSEUDOCONCEPT", "Break the coincidence")
  + box(128, 340, 728, 480, "#F8F1E0", extra=f"border:2px solid {DIM};") + box(1064, 340, 728, 480, "#F8F1E0", extra=f"border:2px solid {DIM};")
  + left + right
  + lab(128, 370, 728, "<b>Coincidence:</b> every tall block is red", "font-size:32px") + lab(1064, 370, 728, "<b>Broken:</b> color tells nothing", "font-size:32px")
  + lab(128, 690, 728, "“pick by color” scores perfectly", f"color:{AMBER};font-size:32px", "rise d3") + lab(1064, 690, 728, "“pick by color” falls apart", f"color:{AMBER};font-size:32px", "rise d5")
  + foot("Right on the left and wrong on the right is our working test for a pseudoconcept"),
  "Shortcut learning is well known in machine learning. What Vygotsky adds is a developmental order to look for.")

# ---------- Part IV
flow = [("Learn","Practise, keep what checks out, train on it.",AMBER,"tested once"),("Form","Catch the moment a rule replaces a shortcut.",ROSE,"tested once"),("Find","Read the concept inside the model.",TEAL,"tested once"),("Move","Carry it into another model.",PAPER,"first tries")]
body = head("PART IV · THE HUNT", "Learn it, watch it form, find it, move it", "The long goal: swappable modules of knowledge. Nobody has shown knowledge comes that way.")
for n,(t,b,c,state) in enumerate(flow):
    body += f'<div class="card rise d{n+1}" style="position:absolute;left:{128+n*432}px;top:460px;width:368px;height:340px;border-color:{c}"><h3 style="color:{c}">{t}</h3><p class="lead">{b}</p></div>'
    body += lab(128+n*432, 820, 368, state.upper(), f"color:{c};letter-spacing:3px")
    if n<3: body += svg(498+n*432, 600, 60, 40, f'<path d="M4 20 H44 M34 8 L50 20 L34 32" fill="none" stroke="{MUTED}" stroke-width="4"/>', "Then")
slide("program", body, "Be plain about state: first experiments done everywhere, results mixed; the robot transfer is the clearest.", section="Part IV: The hunt")

loop = [("1. Answer","The model tries many problems.",760,380,TEAL),("2. Check","An exact checker keeps the right ones.",1240,620,AMBER),("3. Train","It learns from only those.",280,620,ROSE)]
body = head("EXPERIMENT 1 · LEARNING", "A perfect checker can still play favorites")
body += svg(560, 440, 800, 440, f'<path id="p" d="M400 30 C720 30 780 360 620 390 L180 390 C20 360 80 30 400 30 Z" fill="none" stroke="{DIM}" stroke-width="6"/>' + "".join(f'<circle r="11" fill="{PAPER}"><animateMotion dur="6s" begin="-{i*1.5}s" repeatCount="indefinite" path="M400 30 C720 30 780 360 620 390 L180 390 C20 360 80 30 400 30 Z"/></circle>' for i in range(4)), "A loop with dots travelling round it")
for t,b,x,y,c in loop:
    body += box(x, y if x!=760 else 370, 400, 170, "#F8F1E0", extra=f"border:3px solid {c};", inner=f'<h3 style="margin:24px 24px 8px;color:{c}">{t}</h3><p style="margin:0 24px;font-size:24px">{b}</p>')
body += foot("Every training example is correct. The only thing that can go wrong is which examples survive.")
slide("loop", body, "This is the crisp idea. Ask the room to predict what happens to the skill the model is worst at.")

shares = [("largest digit",.28,TEAL),("count a digit",.22,TEAL),("reverse",.20,TEAL),("sort",.20,TEAL),("subtract",.05,ROSE),("add",.04,ROSE)]
body = head("PRELIMINARY · PILOT ONLY", "Who gets to be studied", "Share of the answers that passed the checker, one pilot run, round 10. Six skills were asked equally often.")
for n,(name,v,c) in enumerate(shares):
    y = 420+n*76
    body += lab(128, y+6, 360, name, "text-align:right") + box(520, y, int(v*3600), 52, c, cls=f"grow d{min(n+1,5)}", r=8) + lab(520+int(v*3600)+20, y+6, 160, f"{v:.0%}", "text-align:left;font-weight:600")
body += foot("Pilot with one seed, used to tune the setup. It shows who gets the training, not yet that anyone got worse.")
slide("pilot", body, "Do not claim forgetting. In the pilot the weak skills swung up and down; the controlled run exists to settle it.")

def results_chart():
    logs = ROOT.parents[2] / "papers/01-starved-skills/results"
    colors = {"natural": ROSE, "balanced": TEAL, "replay": AMBER, "accumulate": "#8C8069"}
    out = ""
    for p, seed in enumerate((1, 2, 3)):
        x0 = 90 + p * 530
        for v in (.25, .5, .75):
            y = 300 - (v - .25) * 560
            out += f'<line x1="{x0}" x2="{x0+470}" y1="{y}" y2="{y}" stroke="{DIM}" stroke-dasharray="3 7"/>'
            if p == 0:
                out += f'<text x="{x0-14}" y="{y+8}" text-anchor="end" font-size="24" fill="{PAPER}">{v:.0%}</text>'
        for arm, color in colors.items():
            rows = [json.loads(x) for x in (logs / f"{arm}-{seed}.jsonl").read_text().splitlines()]
            weak = rows[0]["weak"]
            pts = " ".join(f"{x0+470*i/30:.0f},{300-(sum(r['accuracy'][c] for c in weak)/len(weak)-.25)*560:.0f}" for i, r in enumerate(rows))
            out += f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="4"/>'
        out += f'<text x="{x0}" y="336" font-size="24" fill="{PAPER}">seed {seed} · round 0 to 30</text>'
    for i, (arm, color) in enumerate(colors.items()):
        out += f'<line x1="{90+i*260}" x2="{134+i*260}" y1="370" y2="370" stroke="{color}" stroke-width="6"/><text x="{146+i*260}" y="378" font-size="26" fill="{PAPER}">{arm}</text>'
    return svg(128, 390, 1664, 390, out, "Accuracy on the weak skills over thirty rounds, three seeds. No arm falls; replay ends highest.")

slide("result", head("EXPERIMENT 1 · RESULT", "They did not get worse", "Accuracy on the weak skills. Four ways of choosing training data, rules fixed before the run.")
  + results_chart()
  + lab(128, 810, 1664, "<b>Hypothesis not supported.</b> Forcing equal shares changed the outcome by 0.01.", f"color:{ROSE};font-size:40px")
  + foot("1.8M-parameter model, three seeds · replay also gets seed answers the model did not earn"),
  "Say it straight: I predicted the weak skills would decay and they did not. They got half to two thirds of an equal share and held anyway. Untested: less data per round, many more rounds, bigger models.")

body = head("A CATCH FOUND EARLY", "A random player can look like a thinker", "How often picking blocks at random earns the label “associative complex”: every pick shares something with the example.")
for n,(k,v) in enumerate([(2,.69),(3,.57),(5,.39),(8,.22)]):
    x = 320+n*340
    body += box(x, 830-int(v*440), 200, int(v*440), AMBER, cls=f"rise d{n+1}", r=10) + lab(x, 776-int(v*440), 200, f"<b>{v:.0%}</b>", "font-size:44px", f"rise d{n+1}") + lab(x, 846, 200, f"{k} picks", f"color:{MUTED}")
body += foot("20,000 simulated random players per bar · so every label is reported beside the random rate")
slide("chance", body, "A good slide for credibility: we tried to fool our own measure before using it on a model.")

def clue_chart():
    logs = ROOT.parents[2] / "papers/02-concept-formation/results"
    out = ""
    for p, (tag, label) in enumerate((("00", "no clue"), ("25", "a quarter"), ("50", "half"), ("75", "three quarters"), ("90", "90%"))):
        x0 = 90 + p * 316
        for v in (0, .5, 1):
            y = 290 - v * 250
            out += f'<line x1="{x0}" x2="{x0+280}" y1="{y}" y2="{y}" stroke="{DIM}" stroke-dasharray="3 7"/>'
            if p == 0:
                out += f'<text x="{x0-12}" y="{y+8}" text-anchor="end" font-size="24" fill="{PAPER}">{v:.0%}</text>'
        for seed, color in zip((1, 2, 3), (ROSE, TEAL, AMBER)):
            rows = [json.loads(x) for x in (logs / f"c{tag}-{seed}.jsonl").read_text().splitlines()]
            pts = " ".join(f"{x0+280*r['step']/40000:.0f},{290-r['conflict']*250:.0f}" for r in rows)
            out += f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="3"/>'
        out += f'<text x="{x0}" y="328" font-size="26" fill="{PAPER}">{label}</text>'
    return svg(128, 390, 1664, 345, out, "Accuracy when the clue lies, over 40,000 steps. With little clue the models learn the rule; with three quarters or more they do not.")

slide("shortcut", head("EXPERIMENT 2 · RESULT", "A clue that’s too good", "Right answers when a giveaway mark lies, over 40,000 training steps. Panels: how often training showed the mark.")
  + clue_chart()
  + lab(128, 790, 1664, "<b>Three quarters or more: none of six models reached the rule.</b>", f"color:{ROSE};font-size:40px")
  + foot("Tiny models, three seeds each · whether a smaller clue share slows learning is unclear"),
  "They looked like they understood while the mark was honest. I hoped to watch them grow out of that. Two started to climb, none arrived within 40,000 steps. Do not claim the clue delays learning at low shares, the seeds disagree.")

def bar(n, label, value, color):
    y = 430 + n * 80
    return (lab(128, y + 6, 640, label, "text-align:right") + box(800, y, int(value * 900), 52, color, cls=f"grow d{n+1}", r=8)
            + lab(800 + int(value * 900) + 20, y + 6, 160, f"{value:.0%}", "text-align:left;font-weight:600"))

def formation_chart():
    logs = ROOT.parents[2] / "papers/02c-sorting-game/results"
    lines = ((2, "matches both rule features", TEAL), (1, "matches one", AMBER), (0, "matches neither", ROSE))
    out = ""
    for p, seed in enumerate((1, 2, 3)):
        x0 = 90 + p * 530
        for v in (0, .5, 1):
            y = 280 - v * 240
            out += f'<line x1="{x0}" x2="{x0+470}" y1="{y}" y2="{y}" stroke="{DIM}" stroke-dasharray="3 7"/>'
            if p == 0:
                out += f'<text x="{x0-12}" y="{y+8}" text-anchor="end" font-size="24" fill="{PAPER}">{v:.0%}</text>'
        rows = [json.loads(x) for x in (logs / f"seed-{seed}.jsonl").read_text().splitlines()]
        for n, _, color in lines:
            pts = " ".join(f"{x0+470*r['step']/3000:.0f},{280-r['by_rule'][n]*240:.0f}" for r in rows if r["step"] <= 3000)
            out += f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="4"/>'
        out += f'<text x="{x0}" y="316" font-size="24" fill="{PAPER}">seed {seed} · steps 0 to 3,000</text>'
    for i, (_, label, color) in enumerate(lines):
        out += f'<line x1="{90+i*440}" x2="{134+i*440}" y1="356" y2="356" stroke="{color}" stroke-width="6"/><text x="{146+i*440}" y="364" font-size="26" fill="{PAPER}">{label}</text>'
    return svg(128, 390, 1664, 380, out, "How often blocks are picked as training goes, three seeds. Picks narrow from loose likeness to exactly the blocks that match the rule.")

slide("formation", head("EXPERIMENT 2 · WATCHING IT FORM", "From likeness to concept", "A tiny model plays the sorting game from scratch. How often it picks a block, by how much of the hidden rule the block matches.")
  + formation_chart()
  + lab(128, 800, 1664, "<b>One feature, then likeness, then the concept: in 2 of 3 models.</b> I asked for 3.", f"color:{ROSE};font-size:40px")
  + foot("Our own blocks and stage definitions, not Vygotsky’s · tiny models · verdict: unclear"),
  "All three narrowed from likeness to the concept. The third missed the one-feature stage by my definition. A smooth shift in weights could produce this too, so say stages are a description.")

slide("move", head("EXPERIMENT 3 · RESULT", "Same answers, different insides", "A simple map lets one model read the hidden rule out of another. How often it reads it right:")
  + bar(0, "from its own states", .98, TEAL) + bar(1, "from another model that learned it", .56, TEAL)
  + bar(2, "from a model that only follows the clue", .17, ROSE) + bar(3, "through a random rotation", .17, DIM)
  + lab(128, 790, 1664, "<b>Partly carries.</b> I asked for half the gain over chance; it got 49%.", f"color:{ROSE};font-size:40px")
  + foot("Median of 30 pairs; the clue-only bar is from a second test · tiny models · chance 17% · when asked to use it, the receiver mostly could not"),
  "Then say what failed: when the receiving model had to USE another model’s memory of the examples, not just be read, it mostly could not (32%, guessing 25%). The first two bars and the random one are medians over thirty pairs. The clue-only bar comes from the second test, on clue episodes, where those models answer correctly. Call part one unclear.")

def transfer_bars():
    rows = json.loads((ROOT.parents[2] / "papers/08-robot-stitching/results.json").read_text())["3"]["2"]
    med = lambda k: statistics.median(r[k] for r in rows)
    return (bar(0, "the receiver on its own", med("own"), TEAL) + bar(1, "with a trained model’s layers", med("sender linear"), TEAL)
            + bar(2, "same, but only a rotation map", med("sender rotation"), AMBER) + bar(3, "with layers that learned nothing", med("blank linear"), ROSE))

slide("transfer", head("EXPERIMENT 4 · IN A BODY", "Did anything actually transfer?", "Small policies steer a three-link arm. One policy’s first two layers feed another’s last. Share of targets reached:")
  + transfer_bars()
  + lab(128, 790, 1664, "<b>Yes, through a linear map.</b> The layers that learned nothing are the check.", f"color:{ROSE};font-size:40px")
  + foot("Median of 30 pairs · tiny policies, one body, joint angles only · a receiver did not pick up a skill it never learned this way"),
  "Always show the blank sender. Cut one layer earlier and it did nearly as well as a trained one. Random-network controls are known in model stitching; not our idea.")

def shortcut_curves():
    rows = json.loads((ROOT.parents[2] / "papers/09-shortcut/results.json").read_text())
    shares = sorted({r["share"] for r in rows})
    x = lambda i: 110 + i * 330
    y = lambda v: 300 - v * 260
    out = "".join(f'<line x1="90" x2="1450" y1="{y(v)}" y2="{y(v)}" stroke="{DIM}" stroke-dasharray="3 7"/><text x="78" y="{y(v)+8}" text-anchor="end" font-size="24" fill="{PAPER}">{v:.0%}</text>' for v in (0, .5, 1))
    for key, color, name in (("success", TEAL, "normal success"), ("reliance", AMBER, "reliance score"), ("goal", ROSE, "goal, marker moved")):
        pts = [(x(i), y(statistics.median(r[key] for r in rows if r["share"] == s))) for i, s in enumerate(shares)]
        out += f'<polyline points="{" ".join(f"{a},{b:.0f}" for a, b in pts)}" fill="none" stroke="{color}" stroke-width="5"/>'
        out += f'<text x="1465" y="{pts[-1][1]+8:.0f}" font-size="24" fill="{color}">{name}</text>'
    out += "".join(f'<text x="{x(i)}" y="340" text-anchor="middle" font-size="26" fill="{PAPER}">{s:.0%}</text>' for i, s in enumerate(shares))
    return svg(128, 390, 1790, 355, out, "As the marker sits on the goal more often in training, normal success stays near 97 percent while success with a moved marker falls from 85 to 10 percent")

slide("quiet", head("EXPERIMENT 5 · SHORTCUTS", "Perfect until the marker moves", "A marker usually sat on the goal during training. Across: how often it did. Eight policies each, medians.")
  + shortcut_curves()
  + lab(128, 790, 1664, "<b>Ordinary testing sees nothing.</b> A follow-up alarm works, if you know the suspect input.", f"color:{ROSE};font-size:40px")
  + foot("One toy arm with a planted cue · shortcut learning is long known · the score was not the pre-set test"),
  "The reliance score falls in step but is badly calibrated: 0.71 for a policy that reaches one goal in ten. The pre-set test here could not be judged. The follow-up with hidden shares passed: a reliance level set on one group of policies caught failing ones in others (balanced accuracy 0.95 to 1.00), but you must already know which input is the cue.")

def steady_curves():
    logs = sorted((pathlib.Path(__file__).resolve().parents[1] / "experiments/10-own-success/confirm").glob("*.txt"))
    runs = {}
    for log in logs:
        for name, round_, value in re.findall(r"^(\S+)\s+round (\d+): ([\d.]+)", log.read_text(), re.M):
            runs.setdefault(name, {}).setdefault(int(round_), []).append(float(value))
    x = lambda i: 110 + i * 82
    y = lambda v: 310 - v * 700
    out = "".join(f'<line x1="90" x2="1422" y1="{y(v)}" y2="{y(v)}" stroke="{DIM}" stroke-dasharray="3 7"/><text x="78" y="{y(v)+8}" text-anchor="end" font-size="24" fill="{PAPER}">{v:.0%}</text>' for v in (0, .2, .4))
    for key, color, name in (("hindsight-all-averaged", TEAL, "averaged weights"), ("hindsight-all", AMBER, "plain"), ("everything", ROSE, "nothing checked")):
        pts = [(x(i), y(statistics.median(runs[key][i]))) for i in range(17)]
        out += f'<polyline points="{" ".join(f"{a},{b:.0f}" for a, b in pts)}" fill="none" stroke="{color}" stroke-width="5"/>'
        out += f'<text x="1438" y="{pts[-1][1]+8:.0f}" font-size="24" fill="{color}">{name}</text>'
    out += "".join(f'<text x="{x(i)}" y="345" text-anchor="middle" font-size="24" fill="{PAPER}">{i}</text>' for i in range(0, 17, 4))
    return svg(128, 390, 1790, 360, out, "Over sixteen rounds of training on its own attempts, a policy with averaged weights climbs highest and most smoothly, the plain one climbs lower and unevenly, and one that keeps unchecked attempts falls")

slide("steady", head("EXPERIMENT 6 · LEARNING FROM ITSELF", "Slipping back is mostly jitter", "A weak policy trains on its own attempts, round after round. Median success of twelve runs:")
  + steady_curves()
  + lab(128, 790, 1664, "<b>A running average of the weights</b> climbs higher, with smaller setbacks.", f"color:{ROSE};font-size:40px")
  + foot("One toy arm, success still low · Block et al. 2023 found this first, in imitation learning · pre-set tests passed"),
  "The setbacks are within single runs, so medians of the plain line look smoother than each run: median largest one-round drop 7.5 points against 3. Checking what is kept still matters: unchecked falls from 7 percent to 4.")

def moved_bars():
    rows = [r for r in json.loads((pathlib.Path(__file__).resolve().parents[1] / "papers/11-use-a-moved-fact/results.json").read_text())]
    med = lambda k, trained=True: statistics.median(r[k] for r in rows if (r["sender"] != "blank") == trained)
    return (bar(0, "says the city it was handed", med("one"), TEAL) + bar(1, "country, by its own geography", med("own_table"), TEAL)
            + bar(2, "country, by the sender’s geography", med("sender_table"), AMBER) + bar(3, "country, from an untrained sender", med("own_table", False), ROSE))

slide("reason", head("EXPERIMENT 7 · KNOWLEDGE THAT MOVES", "Loaded, then reasoned with", "One model is handed where a person lives, from another that disagrees about which country each city is in:")
  + moved_bars()
  + lab(128, 790, 1664, "<b>The fact moves; the reasoning stays the receiver’s own.</b>", f"color:{ROSE};font-size:40px")
  + foot("Median of 20 pairs · tiny models, made-up world, shared names · pre-set tests passed · a few searches found no earlier test of this"),
  "This is the closest we have to I know kung fu: a fact, not a skill. The map needs people both models already know.")

def real_bars():
    runs = [json.loads(p.read_text())["rows"] for p in sorted((pathlib.Path(__file__).resolve().parents[1] / "papers/12-real-models").glob("run-*.json"))]
    mean = lambda rows, who, mispaired=False: statistics.mean(r["city"] for r in rows[1:] if (r["shared"], r["mispaired"], r["who"]) == (240, mispaired, who))
    med = lambda *a: statistics.median(mean(rows, *a) for rows in runs)
    return (bar(0, "sender, on its own fact", statistics.median(rows[0]["sender_city"] for rows in runs), TEAL)
            + bar(1, "receiver, handed that fact", med("own"), TEAL) + bar(2, "handed someone else’s", med("other's"), AMBER)
            + bar(3, "map fitted on mismatched people", med("own", True), ROSE))

slide("real", head("EXPERIMENT 8 · KNOWLEDGE THAT MOVES", "Real models: sometimes", "Two public models, Qwen and SmolLM2. A city taught to one is handed to the other. Share right:")
  + real_bars()
  + lab(128, 790, 1664, "<b>It crosses, weakly. One of six runs moved nothing.</b>", f"color:{ROSE};font-size:40px")
  + foot("Median of 6 runs, 40 people each · chance 5% · short of the pre-set line: unclear · the receiver learns shared people first"),
  "Four of six runs cleared the gap we set in advance and five were needed. Teaching was unstable; the next run checks it.")

slide("close", '<div style="position:absolute;left:128px;top:250px;width:1100px"><p class="eyebrow">WHERE THIS IS GOING</p><h1 class="rise">“I know kung fu.”</h1><p class="lead rise d2" style="font-size:44px">Not yet. First: what exactly would be loaded, and how would we know it was understanding?</p><p class="rise d4" style="margin-top:48px">Code, rules and mistakes, in the open:<br>github.com/mattl3w1s/concept-microscope</p></div>'
  + svg(1200, 200, 620, 680, net(310, 340, 280, AMBER, 1), "A turning constellation")
  + foot("Research and slides prepared with AI assistance"),
  "End on the invitation: tell me where this has been done already, or where it breaks.", section="Close")

(ROOT/"deck.css").write_text(css)
(ROOT/"deck.json").write_text(json.dumps({"v":5,"createdOnFiles":{"v":1,"at":"2026-12-31T15:16:16Z"},"lists":"css","format":{"v":1,"shared":["project/deck.css"]},
 "title":"A hunt for the geometry of knowledge","order":order,"sections":sections,
 "faces":{"eb-garamond":{"family":"EB Garamond","href":"https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400..700;1,400..700&display=swap"}},"designSystems":[]}, indent=1))
print(len(order), order)
