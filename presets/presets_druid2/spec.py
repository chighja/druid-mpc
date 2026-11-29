FEET={32:0,16:1,8:2,4:3,2:4}
AW={'saw':0,'pls':1,'sp':2}; BW={'saw':0,'tri':1,'pls':2,'st':3}
KF={'off':0,'half':1,'full':2}; LFO={'tri':0,'saw':1,'sqr':2,'rnd':3}
DIV=['1/64','1/32T','1/32','1/16T','1/16','1/8T','1/16D','1/8','1/4T','1/8D','1/4','1/2T','1/4D','1/2','1/2D','1/1','2/1']
STG={2:0,4:1,6:2,8:3,12:4}
def mk(mode='poly',glide=0,legato=1,det=10,spr=50,drift=35,
       a=(8,'saw',50),b=(8,'saw',50,0,5),bkbd=1,blow=0,sync=0,lv=(100,0),noise=0,
       pm=(0,0,0,0,0),cut=3000,res=20,ea=40,kf='half',vel=40,
       fe=(5,400,30,300),ae=(3,300,80,250),lfo=('tri',5,0,0),wheel=(50,'fa','fb'),
       bend=2,eq=None,ph=None,ch=None,dl=None,vol=-6):
    assert glide<=4,glide
    d={'kVolume':vol,'kMode':1 if mode=='uni' else 0,'kGlide':glide,'kLegato':legato,'kDetune':det,'kSpread':spr,'kBendRange':bend,'kDrift':drift,
       'kARange':FEET[a[0]],'kAWave':AW[a[1]],'kAPW':a[2],
       'kBRange':FEET[b[0]],'kBWave':BW[b[1]],'kBPW':b[2],'kBSemi':b[3],'kBFine':b[4],
       'kBKbd':bkbd,'kBLow':blow,'kSync':sync,'kALevel':lv[0],'kBLevel':lv[1],'kNoise':noise,
       'kPmEnv':pm[0],'kPmB':pm[1],'kPmFreqA':pm[2],'kPmPwA':pm[3],'kPmFilter':pm[4],
       'kCutoff':cut,'kReso':res,'kEnvAmt':ea,'kKeyFollow':KF[kf],'kVelSens':vel}
    for k,v in zip(('kFAttack','kFDecay','kFSustain','kFRelease'),fe): d[k]=v
    for k,v in zip(('kAAttack','kADecay','kASustain','kARelease'),ae): d[k]=v
    d['kLfoShape']=LFO[lfo[0]]; d['kLfoRate']=lfo[1]; d['kLfoDelay']=lfo[2]; d['kLfoAmount']=lfo[3]
    d['kWheelAmount']=wheel[0]
    for key,k in (('fa','kWmFreqA'),('fb','kWmFreqB'),('pa','kWmPwA'),('pb','kWmPwB'),('f','kWmFilter')): d[k]=1 if key in wheel[1:] else 0
    if eq:
        d['kEqOn']=1
        lf=eq.get('lf',(200,0)); mf=eq.get('mf',(1000,1,0)); hf=eq.get('hf',(6000,0))
        d.update(kEqLowFreq=lf[0],kEqLowGain=lf[1],kEqMidFreq=mf[0],kEqMidQ=mf[1],kEqMidGain=mf[2],kEqHighFreq=hf[0],kEqHighGain=hf[1],kEqOutput=eq.get('out',0))
    if ph: d.update(kPhOn=1,kPhRate=ph[0],kPhDepth=ph[1],kPhCenter=ph[2],kPhFeedback=ph[3],kPhStages=STG[ph[4]],kPhMix=ph[5])
    if ch: d.update(kChOn=1,kChSpeed=ch[0],kChDepth=ch[1],kChSpread=ch[2],kChIntensity=ch[3],kChMix=ch[4])
    if dl:
        d['kDlOn']=1
        if 'div' in dl: d['kDlSync']=1; d['kDlDiv']=DIV.index(dl['div'])
        else: d['kDlTime']=dl.get('t',350)
        d.update(kDlFeedback=dl.get('fb',35),kDlMix=dl.get('mix',30),kDlHpf=dl.get('hpf',100),kDlWidth=dl.get('wid',50),
                 kDlDamp=dl.get('damp',8000),kDlReso=dl.get('reso',0),kDlResoFreq=dl.get('rf',1000),kDlRatio=dl.get('ratio',0))
    return d
CH=(0.4,45,70,35,45); CH2=(0.7,35,80,40,40)
SAW=dict(a=(8,'saw',50),b=(8,'saw',50,0,6),lv=(100,80))
def LD(**k): return mk(**{**dict(mode='uni',glide=1.5,det=8,a=(8,'saw',50),b=(8,'saw',50,0,6),lv=(100,70),cut=3000,res=20,ea=35,fe=(4,400,50,250),ae=(3,300,85,200),lfo=('tri',5.5,400,0),wheel=(40,'fa','fb'),vel=45),**k})
def BS(**k): return mk(**{**dict(mode='uni',det=4,a=(16,'saw',50),b=(16,'saw',50,0,5),lv=(100,80),cut=600,res=20,ea=55,kf='half',vel=50,fe=(2,300,15,150),ae=(2,250,85,100),legato=0,spr=10,drift=20),**k})
def BRS(**k): return mk(**{**dict(a=(8,'saw',50),b=(8,'saw',50,0,7),lv=(100,80),cut=1200,res=12,ea=45,fe=(60,500,55,200),ae=(40,300,90,180),vel=50,ch=CH),**k})
def PAD(**k): return mk(**{**dict(a=(8,'saw',50),b=(8,'saw',50,0,9),lv=(100,85),cut=1800,res=15,ea=25,kf='full',fe=(700,900,60,900),ae=(600,500,85,1200),spr=90,ch=CH2),**k})
def SYN(**k): return mk(**{**dict(a=(8,'saw',50),b=(8,'saw',50,0,8),lv=(100,85),cut=2800,res=22,ea=40,fe=(5,500,40,300),ae=(4,400,80,300),ch=CH),**k})
def KEY(**k): return mk(**{**dict(a=(8,'pls',40),b=(8,'tri',50,0,4),lv=(100,40),cut=1800,res=8,ea=45,kf='full',fe=(1,400,10,250),ae=(1,900,0,250),vel=65,ch=CH),**k})
def PLK(**k): return mk(**{**dict(a=(8,'pls',35),b=(8,'saw',50,0,6),lv=(100,70),cut=900,res=22,ea=65,kf='full',fe=(1,220,5,140),ae=(1,350,10,150),vel=60,ch=CH),**k})
def MOT(**k): return mk(**{**dict(a=(8,'saw',50),b=(8,'saw',50,0,8),lv=(100,80),cut=1400,res=35,ea=20,fe=(10,500,60,300),ae=(8,400,85,400),ch=CH),**k})
LDS=[("Poly-Mod Whistle",LD(a=(4,'sp',50),b=(4,'tri',50,0,0),lv=(100,40),pm=(0,25,1,0,0),cut=4200,res=5,ea=10,ae=(40,300,90,200),glide=3,wheel=(70,'fa'))),
 ("Cheesy Solo",LD(b=(8,'saw',50,0,8),lv=(100,100),cut=2000,res=12,ea=35,fe=(120,500,60,250),lfo=('tri',5.2,600,12),glide=1.5,ch=CH)),
 ("Pulse Width Lead",LD(a=(8,'pls',50),b=(8,'saw',50,0,5),lv=(100,35),lfo=('tri',1.6,0,0),wheel=(60,'pa'),pm=(0,0,0,35,0),cut=2400,res=15,ea=30)),
 ("Hollow Reed",LD(a=(8,'pls',12),b=(8,'tri',50,0,3),lv=(100,60),cut=1400,res=35,ea=25,ae=(30,300,90,200))),
 ("Wheel Mod Solo",LD(b=(8,'saw',50,0,6),wheel=(100,'fa','f'),cut=2200,res=22,ea=30,lfo=('tri',5.5,300,30))),
 ("Soft Sync Glide",LD(b=(8,'saw',50,5,0),sync=1,lv=(0,100),cut=1600,res=10,ea=25,fe=(40,600,50,250),glide=2.5)),
 ("Bowed Lead",LD(b=(8,'saw',50,0,7),cut=2000,res=8,ea=20,ae=(120,300,90,350),fe=(150,500,70,300),lfo=('tri',5.6,800,18))),
 ("Pan Flute",LD(a=(8,'sp',50),b=(4,'tri',50,0,0),lv=(100,30),noise=6,cut=2600,res=5,ea=15,ae=(25,250,85,150),dl=dict(t=320,fb=18,mix=14))),
 ("Melancholy Lead",LD(a=(8,'sp',50),b=(8,'saw',50,0,4),lv=(70,100),cut=1100,res=18,ea=30,fe=(20,500,40,250),dl=dict(div='1/4',fb=28,mix=20))),
 ("Voice Box",LD(a=(8,'pls',20),b=(8,'pls',30,0,5),lv=(100,70),cut=1300,res=45,ea=30,fe=(10,400,45,200),glide=1)),
 ("Sine Lead",LD(a=(8,'sp',50),b=(8,'tri',50,0,0),lv=(60,100),cut=3000,res=0,ea=5,ae=(10,300,90,200))),
 ("Slow Attack Solo",LD(b=(8,'saw',50,0,9),cut=1800,res=10,ea=20,fe=(200,500,60,300),ae=(150,300,90,400)))]
LDB=[("Sync Scream",LD(b=(8,'saw',50,9,0),sync=1,lv=(0,100),pm=(60,0,0,0,1),cut=6500,res=30,ea=40,fe=(2,800,40,250),dl=dict(t=380,fb=30,mix=20))),
 ("Sync Wheel Sweep",LD(b=(4,'saw',50,0,0),sync=1,lv=(0,100),wheel=(100,'fb'),cut=5500,res=20,ea=30,fe=(3,700,40,250))),
 ("Poly-Mod Zap",LD(sync=1,b=(8,'saw',50,0,0),lv=(0,100),pm=(100,0,1,0,0),cut=5200,res=25,fe=(1,250,30,200),ae=(1,300,85,200))),
 ("Bright Unison Solo",LD(det=14,spr=80,cut=5000,res=14,ea=30,lfo=('tri',5.5,500,10),dl=dict(t=360,fb=26,mix=16))),
 ("Chorus Lead",LD(b=(8,'saw',50,0,12),cut=4200,res=16,ea=35,ch=CH2,dl=dict(div='1/8',fb=28,mix=16))),
 ("Square Wave Cut",LD(a=(8,'pls',50),b=(8,'pls',50,0,5),lv=(100,100),cut=4000,res=20,ea=35,fe=(3,350,40,200))),
 ("Fifth Sync",LD(b=(8,'saw',50,7,0),sync=1,lv=(0,100),cut=4200,res=20,ea=35,fe=(3,600,40,250),dl=dict(t=380,fb=28,mix=18))),
 ("Metal Lead",LD(a=(8,'saw',50),b=(8,'saw',50,6,0),pm=(0,60,1,0,0),lv=(100,100),cut=4500,res=25,ea=35)),
 ("Octave Pulse Solo",LD(a=(8,'pls',30),b=(4,'pls',40,0,4),lv=(100,70),cut=3800,res=18,ea=35)),
 ("Lead Echo",LD(cut=4000,res=18,ea=35,dl=dict(div='1/4D',fb=45,mix=30))),
 ("Stadium Solo",LD(det=18,spr=90,b=(8,'saw',50,0,9),cut=3800,res=20,ea=40,lfo=('tri',5.5,700,14),dl=dict(t=400,fb=35,mix=22),ch=CH2)),
 ("Space Sync",LD(b=(4,'saw',50,0,0),sync=1,lv=(0,100),pm=(0,50,0,0,1),cut=3200,res=30,ea=40,fe=(3,900,30,400),ph=(0.3,60,900,55,6,40),dl=dict(t=450,fb=45,mix=28)))]
BSS=[("Pop Bass 83",BS(a=(16,'pls',45),b=(16,'saw',50,0,5),lv=(100,80),cut=450,res=25,ea=60,fe=(1,220,10,120),ae=(1,220,70,100))),
 ("Tight Saw Bass",BS(a=(16,'saw',50),b=(16,'saw',50,0,4),cut=520,res=18,ea=55,fe=(1,200,10,110))),
 ("Fat Unison Low",BS(a=(32,'saw',50),b=(16,'saw',50,0,6),det=10,spr=40,cut=600,res=15,ea=45)),
 ("Sync Growl",BS(b=(16,'saw',50,5,0),sync=1,lv=(0,100),pm=(0,0,0,0,0),cut=500,res=35,ea=65,fe=(1,260,15,140))),
 ("Pulse Width Bass",BS(a=(16,'pls',50),b=(16,'pls',30,0,5),lfo=('tri',1.2,0,0),pm=(0,0,0,40,0),cut=700,res=12,ea=40)),
 ("Rubber Band",BS(a=(16,'saw',50),b=(16,'tri',50,0,0),pm=(40,0,1,0,0),cut=380,res=45,ea=70,fe=(2,260,15,120))),
 ("Sub Pulse",BS(a=(32,'pls',50),b=(32,'tri',50,0,0),cut=300,res=5,ea=20,ae=(3,300,90,150))),
 ("Clank Bass",BS(a=(16,'pls',25),b=(16,'saw',50,7,0),cut=650,res=28,ea=70,fe=(1,150,5,90),ae=(1,180,45,90),eq=dict(mf=(1100,1.1,3)))),
 ("Low Brass Bass",BS(a=(16,'saw',50),b=(16,'saw',50,0,8),cut=500,res=10,ea=50,fe=(30,400,60,160),ae=(20,300,90,150))),
 ("Square Sequence",BS(a=(16,'pls',50),b=(16,'pls',50,0,5),cut=800,res=22,ea=60,fe=(1,160,5,100),ae=(1,200,60,90))),
 ("Hollow Bass",BS(a=(16,'pls',15),b=(16,'tri',50,0,0),cut=550,res=30,ea=45)),
 ("Poly Low Chords",mk(a=(16,'saw',50),b=(16,'saw',50,0,7),lv=(100,80),cut=700,res=15,ea=40,fe=(3,300,25,150),ae=(2,250,85,150),ch=CH))]
PDS=[("Cheese Strings",PAD(cut=3800,res=4,ea=10,fe=(250,600,70,400),ae=(260,400,90,500),ch=CH2)),
 ("Pulse Width Strings",PAD(a=(8,'pls',50),b=(8,'pls',50,0,8),lfo=('tri',0.6,0,0),pm=(0,0,0,30,0),cut=3000,res=6,ea=10,ae=(300,400,90,600))),
 ("Choir Aahs",PAD(a=(8,'pls',30),b=(8,'tri',50,0,6),cut=1100,res=32,ea=10,ph=(0.2,40,900,30,4,25))),
 ("Poly-Mod Bells Pad",PAD(a=(8,'sp',50),b=(2,'tri',50,0,3),pm=(0,30,1,0,0),lv=(100,30),cut=5500,res=10,ea=10,ae=(500,500,80,1600),dl=dict(div='1/8D',fb=40,mix=25))),
 ("Slow Filter Sweep",PAD(res=40,lfo=('tri',0.08,0,0),wheel=(60,'f'),cut=1400,ea=45,fe=(1200,1200,40,1200),ae=(900,500,85,1600))),
 ("Sync Drift Pad",PAD(b=(8,'saw',50,7,0),sync=1,lv=(0,100),lfo=('tri',0.3,0,0),pm=(0,40,0,0,1),cut=2200,res=15,ea=25)),
 ("Dark Brass Pad",PAD(a=(16,'saw',50),b=(8,'saw',50,0,6),cut=900,res=8,ea=40,fe=(500,800,60,700),ae=(450,500,85,900))),
 ("Glass Sheen",PAD(a=(8,'sp',50),b=(2,'tri',50,0,5),lv=(100,35),cut=7000,res=10,ea=5,ae=(900,500,85,2200),dl=dict(t=620,fb=50,mix=32))),
 ("Dream Wash",PAD(b=(8,'saw',50,12,0),cut=1100,res=25,ea=25,fe=(1500,1500,60,1500),ae=(1400,500,85,2800),ph=(0.1,70,600,60,8,45),dl=dict(t=700,fb=55,mix=35,damp=4500))),
 ("Haunted Pad",PAD(a=(8,'pls',20),b=(8,'tri',50,6,0),lfo=('rnd',0.4,0,25),cut=1500,res=38,ea=20,ae=(1000,600,85,2000),dl=dict(t=550,fb=45,mix=28))),
 ("Warm Poly Pad",PAD(cut=1700,res=10,ea=20,ae=(500,500,85,1100))),
 ("Eerie Tone Pad",PAD(a=(8,'sp',50),b=(8,'tri',50,0,0),lv=(70,70),cut=2800,res=20,ea=10,ae=(1200,500,85,2200),lfo=('tri',4.5,1500,18)))]
SYS=[("Hit & Hold Poly",SYN(cut=2600,res=18,ea=45,fe=(3,500,30,250))),
 ("Poly Saw Stack",SYN(det=20,spr=100,b=(8,'saw',50,0,12),cut=3400,res=14)),
 ("Poly Pulse Sweep",SYN(a=(8,'pls',40),b=(8,'pls',50,0,7),lfo=('tri',0.8,0,0),pm=(0,0,0,35,0),cut=2400,res=16)),
 ("Sync Poly Chords",SYN(b=(8,'saw',50,7,0),sync=1,lv=(0,100),cut=3200,res=18,ea=30,fe=(4,700,40,300))),
 ("Poly-Mod Gongs",SYN(a=(8,'sp',50),b=(8,'tri',50,5,0),pm=(70,60,1,0,0),lv=(100,70),cut=3000,res=12,ea=30,ae=(1,1200,30,900))),
 ("Wheel Poly",SYN(wheel=(80,'fa','fb'),lfo=('tri',5.5,0,0),cut=2800,res=20)),
 ("Hollow Polysynth",SYN(a=(8,'pls',10),b=(8,'tri',50,0,6),lv=(100,70),cut=1800,res=32,ph=(0.3,50,900,40,4,30))),
 ("Analog Stab Chord",SYN(cut=1300,res=20,ea=70,fe=(2,250,10,140),ae=(2,300,30,150),vel=60,eq=dict(mf=(2200,1.0,2)))),
 ("Unison Beast",SYN(mode='uni',det=35,spr=100,b=(8,'saw',50,0,10),cut=3200,res=20,ea=35,dl=dict(t=380,fb=26,mix=16))),
 ("Noise Burst Synth",SYN(lv=(100,60),noise=25,cut=2400,res=35,ea=60,fe=(1,300,20,200),ae=(1,350,50,250))),
 ("Poly Ensemble",SYN(b=(8,'saw',50,0,10),cut=3000,res=8,ea=15,fe=(180,600,70,400),ae=(160,400,90,500),spr=100,ch=CH2)),
 ("Soft Triangle Poly",SYN(a=(8,'sp',50),b=(8,'tri',50,0,6),lv=(100,70),cut=2400,res=10,ea=25))]
KYS=[("Electric Piano Mk",KEY(a=(8,'sp',50),b=(2,'tri',50,0,1),lv=(100,25),pm=(0,8,1,0,0),cut=3000,res=5,ea=25,fe=(1,500,15,300),ae=(1,1800,0,300),vel=70,lfo=('tri',4.5,0,12))),
 ("Clav Pulse",KEY(a=(8,'pls',18),b=(8,'pls',25,0,3),lv=(100,70),cut=1400,res=20,ea=60,fe=(1,150,10,90),ae=(1,300,45,100),vel=70,eq=dict(hf=(4500,2)),ch=None)),
 ("Pipe Organ",KEY(a=(8,'pls',50),b=(4,'pls',50,0,0),lv=(100,70),cut=5000,res=0,ea=0,fe=(2,200,100,100),ae=(8,100,100,100),vel=10,ch=None)),
 ("Harpsi Pluck",KEY(a=(8,'pls',15),b=(4,'pls',20,0,2),lv=(100,60),cut=2800,res=10,ea=55,fe=(1,150,10,80),ae=(1,600,0,120),eq=dict(hf=(5000,2)),vol=-9,ch=None)),
 ("Tine Bell",KEY(a=(8,'sp',50),b=(2,'tri',50,7,0),pm=(0,22,1,0,0),lv=(100,55),cut=6500,res=6,ea=5,fe=(1,500,20,400),ae=(1,2200,0,1500))),
 ("Vibe Tremolo",KEY(a=(8,'sp',50),b=(2,'tri',50,0,0),lv=(100,35),cut=3500,res=5,ea=20,ae=(1,2000,0,900),lfo=('tri',5.5,0,30))),
 ("Bright Honky",KEY(a=(8,'pls',30),b=(8,'pls',40,0,9),lv=(100,70),cut=3200,res=8,ea=45,fe=(1,500,10,200),ae=(1,1200,0,250),vel=70)),
 ("Poly Marimba",KEY(a=(8,'sp',50),b=(4,'pls',50,0,0),lv=(100,30),cut=1600,res=5,ea=40,fe=(1,250,5,120),ae=(1,700,0,200),vel=70,ch=None)),
 ("Soft Rhodes-ish",KEY(b=(8,'saw',50,0,4),lv=(100,35),cut=1400,res=5,ea=30,fe=(2,600,20,300),ae=(2,1600,0,350),vel=60,dl=dict(t=300,fb=18,mix=12))),
 ("Lofi Keys",KEY(a=(8,'pls',40),b=(8,'tri',50,0,12),lv=(100,40),cut=1100,res=8,ea=30,ae=(2,1400,0,300),drift=70)),
 ("Chime Keys",KEY(a=(8,'sp',50),b=(2,'tri',50,0,0),lv=(100,50),cut=6500,res=8,ea=10,ae=(1,1400,0,500),dl=dict(div='1/8D',fb=30,mix=20))),
 ("Pad Piano",KEY(a=(8,'pls',35),b=(8,'saw',50,0,6),lv=(100,45),cut=1600,res=6,ea=40,ae=(2,1800,10,500),vel=70))]
MTS=[("Sample & Hold Arp",MOT(cut=1200,res=45,ea=20,lfo=('rnd',7,0,55),wheel=(50,'f'),dl=dict(div='1/8',fb=40,mix=25))),
 ("Random Pitch Bleeps",MOT(a=(8,'sp',50),b=(4,'tri',50,0,0),lv=(100,40),lfo=('rnd',9,0,0),wheel=(100,'fa'),cut=4500,res=10,ea=10,dl=dict(div='1/8D',fb=45,mix=30))),
 ("Poly-Mod Rise",MOT(b=(8,'saw',50,12,0),pm=(100,0,1,0,1),noise=10,cut=300,res=40,ea=90,fe=(2500,500,100,800),ae=(1800,300,90,900),spr=100,dl=dict(t=600,fb=45,mix=30))),
 ("PWM Shimmer",MOT(a=(8,'pls',50),b=(8,'pls',50,0,6),lfo=('tri',3.5,0,0),pm=(0,0,0,60,0),wheel=(100,'pa','pb'),cut=2600,res=20)),
 ("Wind Chimes Wash",MOT(a=(8,'sp',50),b=(2,'tri',50,0,3),lfo=('rnd',2,0,30),cut=6000,res=12,ea=10,ae=(300,800,70,1800),dl=dict(t=620,fb=55,mix=35))),
 ("Noise Storm",MOT(lv=(0,0),noise=80,cut=1400,res=55,ea=30,lfo=('rnd',0.6,0,45),fe=(1000,1000,60,1000),ae=(900,600,90,1500),spr=100,dl=dict(t=700,fb=45,mix=30))),
 ("Filter Wobble Pad",MOT(cut=1100,res=40,ea=10,lfo=('tri',2.2,0,70),wheel=(80,'f'),ch=CH2)),
 ("Sync Sweeper",MOT(b=(4,'saw',50,0,0),sync=1,lv=(0,100),lfo=('tri',0.35,0,0),wheel=(100,'fb'),cut=3500,res=15,ea=25,dl=dict(div='1/8D',fb=35,mix=22))),
 ("Sci-Fi Computer",MOT(a=(8,'sp',50),b=(4,'sqr' if False else 'pls',50,0,0),lfo=('rnd',12,0,60),wheel=(100,'f'),cut=2800,res=30,ea=20,dl=dict(div='1/16',fb=40,mix=28))),
 ("Phase Drone",MOT(a=(16,'saw',50),b=(8,'saw',50,7,0),cut=900,res=25,ea=15,ae=(2000,600,90,2500),ph=(0.12,80,700,65,8,55),spr=100)),
 ("Tremolo Strings Slow",MOT(cut=2500,res=6,ea=10,lfo=('tri',5.5,0,45),ae=(500,500,90,800),ch=CH2,spr=100))]
BRL=[("Sweep Brass",BRS(cut=900,res=12,ea=65,fe=(80,700,50,200),ae=(40,300,90,200))),
 ("Pop Horns",BRS(cut=1100,res=14,ea=60,fe=(2,200,15,120),ae=(2,230,40,130),vel=60)),
 ("Poly Brass Stab",BRS(cut=1000,res=18,ea=75,fe=(2,200,5,100),ae=(2,240,30,120),eq=dict(mf=(2400,1.0,3)))),
 ("Big Section",BRS(b=(8,'saw',50,0,12),det=16,spr=95,cut=1300,res=10,fe=(60,500,50,220),ae=(40,300,90,240),ch=CH2)),
 ("Trumpet Solo",BRS(mode='uni',a=(8,'saw',50),b=(8,'pls',30,0,4),lv=(100,50),cut=1500,res=18,ea=55,fe=(25,400,55,180),glide=1,lfo=('tri',5.5,500,14))),
 ("Trombone Slide",BRS(mode='uni',a=(8,'saw',50),b=(8,'saw',50,0,6),cut=1000,res=10,ea=50,fe=(80,500,60,220),glide=3.5,lfo=('tri',5,600,12))),
 ("French Horn Warm",BRS(b=(8,'tri',50,0,5),lv=(100,50),cut=800,res=6,ea=30,fe=(140,600,60,260),ae=(100,300,90,300))),
 ("Fall Brass",BRS(cut=1500,res=14,ea=60,fe=(15,1200,10,800),ae=(10,500,60,500))),
 ("Pulse Brass Chord",BRS(a=(8,'pls',30),b=(8,'pls',45,0,6),cut=1500,res=14,fe=(30,500,50,200),ae=(20,300,85,200),pm=(0,0,0,30,0))),
 ("Sync Brass Bite",BRS(b=(8,'saw',50,5,0),sync=1,lv=(30,100),cut=1600,res=14,ea=60,fe=(15,400,40,180),ae=(8,300,85,200))),
 ("Slow Swell Horns",BRS(cut=800,res=10,ea=55,fe=(800,900,60,500),ae=(600,300,90,600))),
 ("Low Brass Stack",BRS(a=(16,'saw',50),b=(8,'saw',50,0,6),cut=700,res=8,ea=40,fe=(70,500,55,220),ae=(50,300,90,250)))]
PLS=[("Poly Pizz",PLK(a=(8,'saw',50),b=(8,'saw',50,0,7),cut=700,res=12,ea=60,fe=(1,160,0,100),ae=(1,300,0,120),spr=90)),
 ("Gate Pluck",PLK(cut=1300,res=20,ea=60,fe=(1,150,5,90),ae=(1,220,60,60))),
 ("Poly-Mod Pluck",PLK(a=(8,'sp',50),b=(4,'tri',50,0,0),pm=(60,50,1,0,0),lv=(100,50),cut=2000,res=12,ea=40,fe=(1,200,5,120),ae=(1,500,10,200))),
 ("Muted Harp",PLK(a=(8,'sp',50),b=(4,'tri',50,0,0),lv=(100,45),cut=3000,res=5,ea=20,fe=(1,400,10,200),ae=(1,1200,0,500),dl=dict(div='1/8D',fb=30,mix=18))),
 ("Hand Drum Pluck",PLK(a=(8,'pls',50),b=(16,'tri',50,0,0),lv=(100,70),noise=10,cut=500,res=20,ea=50,fe=(1,100,0,60),ae=(1,180,0,70))),
 ("Sync Blip",PLK(b=(8,'saw',50,7,0),sync=1,lv=(0,100),pm=(80,0,1,0,0),cut=1800,fe=(1,200,5,120),ae=(1,300,10,120))),
 ("Dub Stab",PLK(a=(8,'saw',50),b=(8,'saw',50,0,9),cut=900,res=25,ea=70,fe=(1,220,10,130),ae=(1,300,20,130),dl=dict(div='1/4D',fb=50,mix=35))),
 ("Wood Block",PLK(a=(8,'pls',50),b=(8,'tri',50,0,0),lv=(100,60),cut=700,res=18,ea=50,fe=(1,140,0,80),ae=(1,250,0,100))),
 ("Echo Marimba",PLK(a=(8,'sp',50),b=(4,'pls',50,0,0),lv=(100,35),cut=1800,res=5,ea=40,fe=(1,250,5,120),ae=(1,600,0,200),dl=dict(div='1/8',fb=40,mix=28))),
 ("Thumb Piano",PLK(a=(8,'sp',50),b=(2,'tri',50,0,0),lv=(100,40),cut=3500,res=5,ea=10,fe=(1,250,0,150),ae=(1,700,0,250),dl=dict(div='1/8',fb=30,mix=18))),
 ("Square Tick",PLK(a=(8,'pls',50),b=(8,'pls',50,0,6),cut=1100,res=15,ea=55,fe=(1,140,0,80),ae=(1,200,0,90)))]
BANKS=[("Lead Soft",LDS),("Lead Bright",LDB),("Bass",BSS),("Pad",PDS),("Synth",SYS),("Keys",KYS),("Motion",MTS),("Brass",BRL),("Pluck",PLS)]
names=[n for _,i in BANKS for n,_ in i]; assert len(set(names))==len(names),[n for n in names if names.count(n)>1]
if __name__=="__main__": print(sum(len(i) for _,i in BANKS),[len(i) for _,i in BANKS])
