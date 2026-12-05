#!/usr/bin/env python3
"""Generate Druid presets.inc from name lists (names only; the sounds are original, built from the archetype of each name)."""
import re, json, hashlib, random, sys
# ---------- name lists ----------
F1="""Wagnerian|Tom Sawyer|T8 Strings|Epic Brass|Dual Bass|Bridge Seq|Soft Triangles|Double Arp|Fusion Bass|Listen|MOONSTER|Tarkus (F1 seq)|BiSync|Lo Drone|Crystal|Aliens|Slither Lead|Konserve|Evolver|Deep|Modern Music|SlowWah FastClav|P'08 in da House|Chaos|Verse|Tonga Conga|Delay<MW>EarlRef|Talker|Hi Brass Bells|Ice Planet|DIY Phazorand|Braggomat|4OscStrings|Sunset Mono Gtr|Tape Vox|PlayLO n LETitGO|P5 3-2 sync|Santiago|Classic Square|Anakeys|Velocihornet|bOOmChik|Chamber Strings|Fortunate Guy|Bandpassed|Sus4 Stack|Poly Bass|Analog Bliss|Sync Floyd Dark|PolyOddy 08|Hot Alias Chick|Suitcase Layer|Blip|SeeSaw SeeSquare|Spit 'n Spank|Toto French Horn|Colliochord|Vector Wheels 4V|Helicopters|EvoPad|Basement|Service|Small Pipes A&B|Sample Hold X 4|Hard Pad|Rubycorn Dream|Suitcase|VariClap|Opening Up|Al Arma !|Tape Saturation|N.U.N.I.|Ski Canyon Delay|Broken Wing|Rasp Bass|SizzleSaw Lead|Prophet Piano|Royal Horns|Sunrise|Stop It|CheeseIntro|Pressure Squared|Snoopy Bass|Harp Arp|Musette|SheWantsToDance|Tinny Thinny|Half Live|The Darkness|No Corn Yet|Finale|Mr. Fusion|Clean Glass Bell|Dark Fizzz Keys|2 Much Red Bull|Fiiilters|HiwayPatrolBass|Geisha|SyncGlider a/b|Clean Jim|Rezzy Neeyowng|Tricky Sweeper|Synchronizer A/B|Breaking Glass|Deep eMotion|Tutti|Waver|Squeezee|Bass Pedals|CP35|Seashore B:Wind|PW Downsweep|TriPulseAttkLd|Come Together|Drop Da Bomb|Frnknstein(Hold)|Hellabass|Mildessa|Mosquito|Eureka Pulse Mod|Saw Upsweep|Swirl|Take Off|Stretch|Condor|Box o' Morons|Hood Beat|Basic Program""".split('|')
F2="""AnalogWurlyRoids|SynClav|Brasscomp|Epic Brass|Octave Diver MW|P3 and Rezlie|Descending|Phatt Sub|Rare Peace|Red Fizzz|Lost In Thought|More Cowbell|PurityControl|TonewheelOrgan|MassiveFakePWM|Seagulls|Modular 5th|Menace|Mad Symphony|Trancesexual|Ambush|MellowBass|Rubber Rez|WelcomeBack ELP|Steel Cans|ManInTheMoon|BD|Zen Master|Pinball|Heavy Weather|80iesSynthPop|Steps|Dust Storm|Geeky Mono|Pig Pen|Fired Bassist|Direful|Upright|Solo Reed|Universe|Homeless|Flutish|Hoover Rave|Key Waves|Banana Split|Peitsche|Tube Fire|Dirt Devil Rave|noOB Brass 2pole|Blow Up|Git da funk out|Virtuously|Pipe Leslie|Double Pick Bass|Alu Tines|LowKey|Zardoz|P`08 Pulse|Carillon|Compressed|Arp Pad|Steady|Different|Thunder & Rain|Whassup ?|Layered Lead|E3Rep|Spartacus|Dial Tonez|French Horn Pad|Pickaxe Bass|Synth String Pad|Blubber 2|Chime|Cirrus|Lead Stack|Hammond Glass|Bugger|Pure Prophet|Oh Bee|Missa|Filter Chant|Sync Floyd|SilentMovie|Nebula Pad|Gemini Lead|Theremin Rookie|Forbidden Planet|Soft Dark Bite|ChirpStrings|FakeDelay|The Big Diss|Subtractive|Alien Race|Combo Organ|Percy|MightyDecent|Catweazle|73 Rubbers A&B|GX Stack|P's a Model|Ignite My Flame|Analog Vector|Real Bad Osc|Detuned Poles|Scrape Dry Rust|Pulse Shifter|Nuthin'ButFilter|Mud Acid|R2D2 & C3PO|Rubato|Skinny Phatty|Four Sided Tri|Church MW=stops|Stacker|The X-Strings|Tuned Trash Lids|iMover B=fx|73 Rubber Bites|Podpogo pop|Homeorgan|RubberpunchBass|ReversePlayback|Come In|Yump|Softie|A/D Test|Filter Test""".split('|')
T=[x[2] for x in json.load(open('/tmp/names_terris.json'))]
J=[x[2] for x in json.load(open('/tmp/names_jonas.json'))]
J=[n for n in J if n!='Basic Patch' and 'Dupe' not in n]
def clean(n):
    n=n.encode('ascii','ignore').decode().strip()
    n=re.sub(r"Prophet|P'08|P`08",'Profit',n,flags=re.I)
    n=re.sub(r'^P5 ?','Classic ',n); n=n.replace('P5 ','Classic ')
    return n.strip()
BANKS=[('F1',F1),('F2',F2),('T',T),('C',J)]
# ---------- archetypes ----------
def U(r,a,b): return a+(b-a)*r.random()
def pick(r,l): return l[int(r.random()*len(l))]
def base(r):
    return dict(Mode=0,Glide=0,Legato=1,Detune=10,Spread=U(r,30,70),Drift=U(r,25,45),BendRange=2,
        ARange=2,AWave=0,APW=50,BRange=2,BWave=0,BPW=50,BSemi=0,BFine=U(r,2,9),BKbd=1,Sync=0,ALevel=100,BLevel=U(r,60,100),Noise=0,
        PmEnv=0,PmFreqA=0,PmPwA=0,PmFilter=0,Cutoff=U(r,1500,5000),Reso=U(r,5,25),EnvAmt=U(r,20,50),KeyFollow=1,VelSens=U(r,30,60),
        FAttack=2,FDecay=U(r,200,600),FSustain=U(r,15,40),FRelease=U(r,150,400),AAttack=2,ADecay=300,ASustain=80,ARelease=U(r,120,300),
        LfoShape=0,LfoRate=U(r,4.5,6),LfoAmount=0,WheelAmount=50,WmFreqA=1,WmFreqB=1,WmPwA=0,WmPwB=0,WmFilter=0,FilterVel=U(r,10,30),FilterMode=0,EnvInvert=0,
        PhOn=0,PhRate=0.5,PhDepth=70,PhCenter=800,PhFeedback=40,PhStages=1,PhMix=50,ChOn=0,ChSpeed=0.4,ChDepth=50,ChSpread=60,ChIntensity=35,ChMix=50)
def a_bass(r,p):
    p.update(Mode=1,Detune=U(r,3,8),ARange=pick(r,[0,1,1]),BRange=pick(r,[1,1,2]),AWave=pick(r,[0,1]),APW=U(r,30,55),BWave=pick(r,[0,2]),BPW=U(r,30,55),BFine=U(r,1,5),
        Cutoff=U(r,250,700),Reso=U(r,15,45),EnvAmt=U(r,35,70),KeyFollow=pick(r,[1,2]),FAttack=1,FDecay=U(r,120,300),FSustain=U(r,5,25),FRelease=120,
        AAttack=1,ADecay=U(r,200,600),ASustain=U(r,70,95),ARelease=U(r,70,140),Glide=U(r,0,2.5),VelSens=U(r,50,80),Spread=20)
def a_lead(r,p):
    p.update(Mode=1,Detune=U(r,5,12),ARange=pick(r,[2,2,3]),BRange=pick(r,[2,2,3]),AWave=pick(r,[0,1,1]),APW=U(r,25,50),BWave=pick(r,[0,3]),BFine=U(r,4,10),
        Cutoff=U(r,1800,5500),Reso=U(r,15,40),EnvAmt=U(r,25,55),FAttack=2,FDecay=U(r,300,700),FSustain=U(r,35,65),FRelease=250,
        AAttack=2,ADecay=300,ASustain=90,ARelease=U(r,150,300),Glide=U(r,0,3.5),LfoShape=0,LfoRate=U(r,5,6.5),LfoAmount=U(r,0,6),WheelAmount=U(r,40,70),KeyFollow=2,Spread=U(r,10,40))
def a_sync(r,p):
    a_lead(r,p); p.update(Sync=1,BSemi=pick(r,[3,5,7,7,12]),BFine=0,ALevel=0,BLevel=100,Cutoff=U(r,3000,8000),Reso=U(r,10,25),EnvAmt=U(r,20,50),
        PmEnv=U(r,20,50),PmFreqA=0,WmFreqB=1,WmFreqA=0,FDecay=U(r,400,1200),FSustain=U(r,40,80))
def a_pad(r,p):
    p.update(AWave=pick(r,[0,0,1]),APW=U(r,20,45),BWave=pick(r,[0,1,2]),BPW=U(r,30,50),BFine=U(r,5,14),Spread=U(r,70,100),Drift=U(r,40,60),
        Cutoff=U(r,900,3000),Reso=U(r,5,20),EnvAmt=U(r,10,35),KeyFollow=1,FAttack=U(r,300,1500),FDecay=U(r,600,2000),FSustain=U(r,50,80),FRelease=U(r,600,1800),
        AAttack=U(r,250,1200),ADecay=500,ASustain=100,ARelease=U(r,700,2000),LfoRate=U(r,0.4,1.2),LfoAmount=U(r,2,8),
        ChOn=1,ChMix=U(r,40,60),VelSens=20)
def a_strings(r,p):
    a_pad(r,p); p.update(AWave=0,BWave=0,BFine=U(r,7,13),Cutoff=U(r,2200,4500),FAttack=U(r,150,500),AAttack=U(r,120,400),ARelease=U(r,400,900),PhOn=1 if r.random()<.3 else 0,PhMix=30)
def a_brass(r,p):
    p.update(AWave=0,BWave=pick(r,[0,0,2]),BPW=40,BFine=U(r,3,8),Cutoff=U(r,600,1200),Reso=U(r,5,20),EnvAmt=U(r,45,75),KeyFollow=1,
        FAttack=U(r,40,140),FDecay=U(r,250,500),FSustain=U(r,45,70),FRelease=U(r,150,300),AAttack=U(r,15,50),ADecay=300,ASustain=90,ARelease=U(r,120,250),
        VelSens=70,FilterVel=U(r,20,45),ChOn=1,ChMix=35)
def a_keys(r,p):
    p.update(AWave=pick(r,[1,0]),APW=U(r,25,45),BWave=pick(r,[1,1,2]),BPW=U(r,30,50),BRange=pick(r,[2,3]),BFine=U(r,1,5),Cutoff=U(r,1200,3500),Reso=U(r,5,25),EnvAmt=U(r,35,65),
        FAttack=1,FDecay=U(r,150,450),FSustain=U(r,5,25),FRelease=U(r,150,300),AAttack=1,ADecay=U(r,400,1100),ASustain=U(r,10,40),ARelease=U(r,150,350),VelSens=U(r,60,90),FilterVel=U(r,30,50),
        KeyFollow=2,Spread=U(r,25,55))
def a_organ(r,p):
    p.update(AWave=1,APW=U(r,50,50),BWave=pick(r,[1,2]),BPW=50,BRange=pick(r,[2,3,4]),BFine=U(r,0,4),BLevel=U(r,50,90),Cutoff=U(r,2500,6000),Reso=U(r,0,15),EnvAmt=0,
        FAttack=1,FSustain=100,AAttack=2,ADecay=100,ASustain=100,ARelease=U(r,50,90),VelSens=10,KeyFollow=2,LfoRate=U(r,5.5,7),LfoAmount=U(r,0,6),WmFreqA=1,WmFreqB=1,
        ChOn=1 if r.random()<.7 else 0,ChMix=40,Spread=U(r,40,70))
def a_bell(r,p):
    p.update(AWave=pick(r,[0,1]),BWave=pick(r,[1,2]),BPW=pick(r,[20,35]),ARange=pick(r,[3,3,4]),BRange=pick(r,[3,4]),BSemi=pick(r,[7,12,-5,0]),BFine=U(r,3,12),BLevel=U(r,50,90),
        Cutoff=U(r,3000,9000),Reso=U(r,10,30),EnvAmt=U(r,10,35),FAttack=1,FDecay=U(r,300,900),FSustain=0,FRelease=400,AAttack=1,ADecay=U(r,900,2200),ASustain=0,ARelease=U(r,700,1600),
        VelSens=70,KeyFollow=2,ChOn=1,ChMix=45,Spread=U(r,45,80))
def a_pluck(r,p):
    a_keys(r,p); p.update(Cutoff=U(r,700,2000),EnvAmt=U(r,45,75),FDecay=U(r,100,300),ADecay=U(r,200,500),ASustain=0,ARelease=U(r,100,200),Mode=0)
def a_fx(r,p):
    p.update(AWave=pick(r,[0,1]),BWave=pick(r,[0,2,3]),BFine=U(r,10,50),BSemi=pick(r,[0,1,-1,6,7,-5]),BRange=pick(r,[0,1,2]),ARange=pick(r,[0,1,2]),Noise=U(r,50,100),
        Cutoff=U(r,300,2500),Reso=U(r,20,60),EnvAmt=U(r,-60,60),FAttack=U(r,2,800),FDecay=U(r,300,1800),FSustain=U(r,0,30),FRelease=U(r,300,1500),
        AAttack=U(r,1,500),ADecay=U(r,400,1500),ASustain=U(r,0,40),ARelease=U(r,300,1200),LfoShape=pick(r,[1,2,3]),LfoRate=U(r,1,12),LfoAmount=U(r,20,60),
        WmFilter=1,WmFreqA=0,WmFreqB=0,PmEnv=U(r,20,60),PmFilter=1,Spread=U(r,40,90),PhOn=1 if r.random()<.5 else 0,PhMix=40)
def a_perc(r,p):
    p.update(AWave=0,BWave=pick(r,[0,2]),BFine=U(r,0,40),Noise=U(r,35,80),ARange=pick(r,[1,2,3]),BRange=pick(r,[0,1,2]),
        Cutoff=U(r,200,1500),Reso=U(r,10,45),EnvAmt=U(r,50,100),FAttack=1,FDecay=U(r,40,160),FSustain=0,FRelease=60,
        AAttack=1,ADecay=U(r,60,220),ASustain=0,ARelease=U(r,40,90),PmEnv=U(r,30,70),PmFreqA=1,VelSens=70,Spread=30)
def a_poly(r,p):
    p.update(AWave=pick(r,[0,0,1]),APW=U(r,20,50),BWave=pick(r,[0,1,2,3]),BPW=U(r,25,50),BRange=pick(r,[2,2,3]),BFine=U(r,3,10),BLevel=U(r,50,100),
        Cutoff=U(r,800,3500),Reso=U(r,8,30),EnvAmt=U(r,25,60),FAttack=U(r,1,40),FDecay=U(r,250,900),FSustain=U(r,20,60),FRelease=U(r,200,500),
        AAttack=U(r,1,20),ADecay=300,ASustain=U(r,70,100),ARelease=U(r,200,450),LfoShape=pick(r,[0,0,2]),LfoRate=U(r,3,7),LfoAmount=U(r,0,6),
        ChOn=1 if r.random()<.5 else 0,ChMix=U(r,30,55),PhOn=1 if r.random()<.15 else 0)
RULES=[ # first match wins (order matters)
 (r'organ|pipe|harmoni|musette|reed|flut|church|hammond|combo|tonewheel|homeorgan|pulse shifter|pipes|accordion|calliope',a_organ),
 (r'perc|cowbell|snare|beat|\bbd\b|boom|chik|clap|drum|hat\b|kick|conga|tom\b|bongo|d&b|chopper|punch|bomb',a_perc),
 (r'bell|chime|carillon|glass|marimba|mallet|toy|crystal|vibra|tines|tubular|ringer|kalimba|steel|cans|lids|gong',a_bell),
 (r'bass|sub\b|basement|low\b|lo drone|pedals|hellabass|thud|drone|deep & hard|bassist|funk|groove|phatt',a_bass),
 (r'sync',a_sync),
 (r'brass|horn|trumpet|tutti|fanfare|hornet|trombone|royal',a_brass),
 (r'string|cello|ensemble|symphony|violin|orchestra|machine',a_strings),
 (r'pad|voice|vox|choir|angelic|ambient|nebula|dream|universe|bliss|sunrise|sunset|cirrus|moon|ice|float|lullaby|mood|drift|digalog|warm|soft|mellow|evopad|waver|spartacus|missa|chant|zen|rare peace|forbidden|silent|film|under water|swirl|stretch',a_pad),
 (r'piano|clav|rhodes|wurly|key|vibe|harpsi|wurl|cp35|e3rep|suitcase|rubber|rubb|ep\b',a_keys),
 (r'pluck|pizz|pick|gtr|guitar|harp|mono gtr|banjo|pinball|blip|steps|arp|seq|repeat|dial|computer|8-?bit|4-?bit|jaw|stepped|laser|robo',a_pluck),
 (r'lead|solo|theremin|whistle|mono|square|saw|scream|neeyow|slither|gemini|stack|tri\b|pulse|octave|nails|malibu|sweeping|trekie|speak|talk|simply|mini',a_lead),
 (r'alien|chaos|storm|thunder|rain|wind|seagull|seashore|helicopt|noise|crash|mosquito|break|aliens|saturation|r2d2|industrial|scrape|rust|dust|trash|useless|wacky|space|take off|condor|ambush|menace|direful|darkness|dirt|hoover|rave|real bad|spit|fizzz|filter|nuthin|test|catweazle|blow|fire|funky',a_fx),
]
def arche(name):
    n=name.lower()
    for pat,fn in RULES:
        if re.search(pat,n): return fn
    return a_poly
def gen(name,tag):
    r=random.Random(int(hashlib.md5((tag+name).encode()).hexdigest()[:8],16))
    p=base(r); fn=arche(name); fn(r,p)
    p['Glide']=min(float(p['Glide']),4.0)
    return p,fn.__name__[2:]
ORDER=['Volume','Mode','Glide','Legato','Detune','Spread','BendRange','Drift','ARange','AWave','APW','BRange','BWave','BPW','BSemi','BFine','BKbd','Sync','ALevel','BLevel','Noise',
 'PmEnv','PmFreqA','PmPwA','PmFilter','Cutoff','Reso','EnvAmt','KeyFollow','VelSens','FAttack','FDecay','FSustain','FRelease','AAttack','ADecay','ASustain','ARelease',
 'LfoShape','LfoRate','LfoAmount','WheelAmount','WmFreqA','WmFreqB','WmPwA','WmPwB','WmFilter','FilterVel','FilterMode','EnvInvert','PhOn','PhRate','PhDepth','PhCenter','PhFeedback','PhStages','PhMix','ChOn','ChSpeed','ChDepth','ChSpread','ChIntensity','ChMix']
def main(out,vols=None):
    lines=['// generated by druid_tools/gen_presets.py: names only come from the factory list; every sound is original','']
    cats={}; k=0; seen=set(); index=[]
    for tag,names in BANKS:
        for i,n in enumerate(names):
            cn=clean(n)
            if cn=='Basic Program': cn='Basic Patch'
            nm='%s%03d %s'%(tag+'-' if tag else '',i+1,cn)
            nm=nm[:31]
            p,cat=gen(cn,tag)
            if cn=='Basic Patch': p=None
            cats[cat]=cats.get(cat,0)+1
            if p is None:
                lines.append('        program("%s", {});'%nm.replace('"','\\"')); index.append((nm,'basic')); k+=1; continue
            p['Volume']=(vols or {}).get(nm,-6.0)
            items=[]
            for key in ORDER:
                v=p[key]; items.append('{k%s, %.1ff}'%(key,float(v)))
            lines.append('        program("%s", {%s});'%(nm.replace('"','\\"'),', '.join(items))); index.append((nm,cat)); k+=1
    open(out,'w').write('\n'.join(lines)+'\n'); json.dump(index,open('/tmp/druid_index.json','w'))
    print(k,'presets',cats)
if __name__=='__main__':
    vols=json.load(open(sys.argv[2])) if len(sys.argv)>2 else None
    main(sys.argv[1],vols)
