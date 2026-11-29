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
LDS=[("Sync Lead Soft",LD(b=(8,'saw',50,7,0),sync=1,lv=(0,100),cut=1800,res=12,ea=30,fe=(30,600,50,250),dl=dict(t=380,fb=25,mix=16))),
 ("Flute",LD(b=(4,'tri',50,0,0),lv=(100,30),a=(8,'sp',50),noise=4,cut=2200,res=5,ea=20,ae=(40,300,85,150),lfo=('tri',5,700,0),wheel=(60,'fa'),dl=dict(t=330,fb=20,mix=15))),
 ("Vox Humana",LD(a=(8,'pls',25),b=(8,'saw',50,0,4),lv=(100,50),cut=1500,res=40,ea=30,fe=(6,500,45,250),glide=2)),
 ("Warm Solo",LD(b=(8,'saw',50,0,9),cut=1600,res=10,glide=2.5)),
 ("Solo Strings",LD(b=(8,'saw',50,0,9),cut=2600,res=6,ea=15,ae=(100,300,90,350),fe=(120,500,70,300))),
 ("Cello",LD(a=(16,'saw',50),b=(8,'saw',50,0,6),cut=1200,res=10,fe=(110,500,70,300),ae=(90,300,90,350))),
 ("Oboe",LD(a=(8,'pls',20),b=(8,'saw',50,0,3),lv=(100,50),cut=1500,res=38,ae=(25,300,90,150))),
 ("Whistle",LD(a=(4,'sp',50),b=(4,'tri',50,0,0),lv=(100,30),cut=5000,res=0,ea=0,ae=(30,300,90,200),glide=3,wheel=(80,'fa','fb'))),
 ("Mellow Lead",LD(b=(8,'tri',50,0,5),lv=(100,50),cut=1300,res=8,ea=25,fe=(8,400,60,250),dl=dict(t=360,fb=25,mix=18))),
 ("PWM Lead",LD(a=(8,'pls',50),b=(8,'tri',50,0,0),lv=(100,0),lfo=('tri',1.2,0,0),wheel=(40,'pa'),cut=3000)),
 ("Poly-Mod Soft",LD(b=(4,'tri',50,0,0),lv=(100,40),pm=(0,40,1,0,0),cut=3000,res=12,dl=dict(t=330,fb=28,mix=18))),
 ("Breath Lead",LD(b=(8,'tri',50,0,0),lv=(100,40),noise=8,cut=1800,res=15,ea=25,fe=(40,400,60,200),ae=(35,300,90,200)))]
LDB=[("Sync Lead",LD(b=(8,'saw',50,7,0),sync=1,lv=(0,100),cut=4500,res=20,ea=45,fe=(3,700,40,250),dl=dict(t=380,fb=30,mix=20))),
 ("Sync Sweep",LD(b=(4,'saw',50,0,0),sync=1,lv=(0,100),pm=(0,0,0,0,0),cut=5000,res=25,ea=45,fe=(3,900,35,300),dl=dict(t=380,fb=30,mix=20))),
 ("Screamer",LD(sync=1,b=(4,'saw',50,0,0),lv=(0,100),cut=7000,res=35,ea=30,fe=(2,600,60,250),dl=dict(t=330,fb=30,mix=20))),
 ("Fat Unison",LD(det=20,spr=90,cut=3200,res=18,lfo=('tri',5.5,500,0),dl=dict(t=380,fb=28,mix=18))),
 ("Pop Lead",LD(a=(8,'pls',30),b=(8,'saw',50,0,6),cut=2800,res=25,ea=50,fe=(2,300,35,200),glide=1,dl=dict(div='1/8',fb=30,mix=18))),
 ("Sci-Fi Lead",LD(b=(4,'saw',50,0,0),sync=1,lv=(0,100),pm=(60,0,1,0,0),cut=3000,res=30,fe=(3,700,35,300),ph=(0.4,60,1000,55,6,40),dl=dict(t=400,fb=40,mix=25))),
 ("Zap Lead",LD(sync=1,b=(8,'saw',50,0,0),lv=(0,100),pm=(100,0,1,0,0),cut=5000,res=25,fe=(1,250,30,200),ae=(1,300,85,200))),
 ("Hard Pulse",LD(a=(8,'pls',20),b=(8,'pls',30,0,8),cut=5000,res=25,lfo=('tri',0.8,0,0),wheel=(40,'pa','fa'))),
 ("Bright Saw",LD(cut=6000,res=12,ea=30,dl=dict(t=360,fb=28,mix=18))),
 ("Octave Lead",LD(b=(4,'saw',50,0,4),cut=5500,res=18,dl=dict(div='1/8',fb=30,mix=18))),
 ("Unison Stack",LD(det=30,spr=100,b=(8,'saw',50,0,8),cut=5500,res=15,dl=dict(t=380,fb=28,mix=18))),
 ("Cross Mod Lead",LD(a=(8,'saw',50),b=(4,'tri',50,0,0),lv=(100,40),pm=(0,40,1,0,0),cut=3800,res=15,dl=dict(t=330,fb=28,mix=18)))]
BSS=[("Prophet Bass",BS()),("Fat Bass",BS(a=(32,'saw',50),b=(16,'saw',50,0,5),cut=700)),("Pulse Bass",BS(a=(16,'pls',35),b=(16,'pls',45,0,6),cut=900,res=15)),
 ("Sub Bass",BS(a=(32,'sp',50),b=(32,'tri',50,0,0),cut=350,res=5,ea=25,fe=(2,300,30,150),ae=(4,300,90,150))),
 ("Pluck Bass",BS(cut=450,res=25,ea=65,fe=(1,180,0,100),ae=(1,300,40,120))),
 ("Funk Bass",BS(a=(16,'pls',40),b=(16,'saw',50,0,0),cut=400,res=35,ea=80,fe=(1,140,5,90),ae=(1,200,55,100),eq=dict(mf=(900,1.2,3)))),
 ("Sync Bass",BS(b=(16,'saw',50,7,0),sync=1,lv=(0,100),cut=600,res=30,ea=60,fe=(1,260,10,140))),
 ("Square Bass",BS(a=(16,'pls',50),b=(16,'pls',50,0,6),cut=600,res=10,ea=40)),
 ("Wobble Bass",BS(cut=450,res=35,ea=20,lfo=('tri',3.5,0,60),wheel=(100,'f'),ae=(2,250,90,120))),
 ("Acid Bass",BS(a=(16,'saw',50),b=(16,'saw',50,0,0),lv=(100,0),cut=350,res=70,ea=75,fe=(1,200,10,120),glide=3)),
 ("Growl Bass",BS(b=(16,'saw',50,0,25),lv=(100,100),pm=(0,40,0,0,1),cut=500,res=30,ea=60,fe=(2,350,25,150))),
 ("Poly Bass",mk(a=(16,'saw',50),b=(16,'saw',50,0,6),lv=(100,80),cut=650,res=22,ea=60,fe=(2,300,15,150),ae=(2,250,85,100),ch=CH))]
PDS=[("Warm Pad",PAD()),("Sweep Pad",PAD(lfo=('tri',0.12,0,0),wheel=(50,'f'),res=35,ph=(0.15,60,800,50,6,40))),
 ("Prophet Strings",PAD(cut=3500,res=5,ea=10,fe=(300,600,70,400),ae=(280,400,90,500))),
 ("Slow Strings",PAD(cut=3500,res=5,ea=10,fe=(800,600,70,800),ae=(900,400,90,900))),
 ("Choir",PAD(a=(8,'pls',30),b=(8,'tri',50,0,6),lv=(100,70),cut=1100,res=30,ea=10,ph=(0.2,40,900,30,4,25))),
 ("Glass Pad",PAD(b=(2,'tri',50,0,5),lv=(100,30),cut=6000,res=12,ea=10,kf='full',dl=dict(div='1/8D',fb=40,mix=25))),
 ("Space Pad",PAD(a=(16,'saw',50),b=(8,'saw',50,12,0),cut=1300,res=18,fe=(1200,1500,60,1500),ae=(1100,600,85,2500),ph=(0.08,70,600,60,8,50),dl=dict(t=700,fb=55,mix=35,damp=4500))),
 ("Dark Pad",PAD(a=(16,'saw',50),b=(8,'tri',50,0,6),cut=700,res=10,ea=15,kf='half',ae=(800,500,85,1500))),
 ("Evolving Pad",PAD(a=(8,'pls',40),pm=(0,40,0,1,0),lfo=('tri',0.18,0,0),cut=1600,res=25,fe=(900,1200,60,1000),ae=(800,600,85,1500),dl=dict(t=500,fb=40,mix=25))),
 ("Air Pad",PAD(b=(8,'tri',50,0,9),noise=6,cut=4500,res=8,ea=10,ae=(700,500,85,1600),dl=dict(t=540,fb=40,mix=25))),
 ("Sync Pad",PAD(b=(4,'saw',50,0,0),sync=1,lv=(30,100),cut=2500,res=15,lfo=('tri',0.25,0,20))),
 ("Unison Pad",PAD(mode='uni',det=22,cut=2000))]
SYS=[("Poly Synth",SYN()),("Saw Stack",SYN(b=(8,'saw',50,0,14),det=22,spr=100,cut=3500,res=15,ch=CH2)),
 ("Sync Poly",SYN(b=(4,'saw',50,0,0),sync=1,lv=(30,100),cut=3000,res=20,ea=30,fe=(4,700,40,300))),
 ("Pulse Poly",SYN(a=(8,'pls',35),b=(8,'pls',55,0,7),cut=2400,lfo=('tri',0.7,0,0),wheel=(100,'pa'))),
 ("Hollow Synth",SYN(a=(8,'pls',15),b=(8,'tri',50,0,5),lv=(100,70),cut=1800,res=30,ph=(0.3,50,900,40,4,30))),
 ("Poly-Mod Synth",SYN(a=(8,'saw',50),b=(8,'tri',50,0,0),pm=(0,30,1,0,0),cut=3000,res=15)),
 ("Space Whistle",SYN(a=(4,'sp',50),b=(2,'tri',50,0,5),lv=(100,40),cut=6000,res=5,ea=10,ae=(80,400,80,500),dl=dict(t=420,fb=35,mix=24))),
 ("Ensemble",SYN(b=(8,'saw',50,0,10),cut=3200,res=8,ea=15,fe=(200,600,70,400),ae=(180,400,90,500),spr=100)),
 ("Soft Poly",SYN(b=(8,'tri',50,0,6),lv=(100,60),cut=1500,res=10,ea=30)),
 ("80s Stab",SYN(cut=1200,res=18,ea=70,fe=(2,250,10,140),ae=(2,300,35,160),vel=60)),
 ("Unison Synth",SYN(mode='uni',det=30,spr=100,cut=3000,res=20,ea=35)),
 ("Square Poly",SYN(a=(8,'pls',50),b=(8,'pls',50,0,7),cut=2000))]
KYS=[("Clav",KEY(a=(8,'pls',18),b=(8,'pls',25,0,3),lv=(100,70),cut=1400,res=20,ea=60,fe=(1,150,10,90),ae=(1,300,45,100),vel=70,eq=dict(hf=(4500,2)),ch=None)),
 ("Electric Piano",KEY(a=(8,'sp',50),b=(2,'tri',50,0,1),lv=(100,25),pm=(0,8,1,0,0),cut=3000,res=5,ea=25,fe=(1,500,15,300),ae=(1,1800,0,300),vel=70,lfo=('tri',4.5,0,12))),
 ("Harpsichord",KEY(a=(8,'pls',15),b=(4,'pls',20,0,2),lv=(100,60),cut=2800,res=10,ea=55,fe=(1,150,10,80),ae=(1,600,0,120),eq=dict(hf=(5000,2)),vol=-9,ch=None)),
 ("Organ",KEY(a=(8,'pls',50),b=(4,'pls',50,0,0),lv=(100,70),cut=5000,res=0,ea=0,fe=(2,200,100,100),ae=(2,100,100,90),vel=10,ph=(0.8,40,1200,20,4,30))),
 ("Marimba",KEY(a=(8,'sp',50),b=(4,'pls',50,0,0),lv=(100,30),cut=1600,res=5,ea=40,fe=(1,250,5,120),ae=(1,700,0,200),vel=70,ch=None)),
 ("Vibraphone",KEY(a=(8,'sp',50),b=(2,'tri',50,0,0),lv=(100,35),cut=3500,res=5,ea=20,fe=(1,500,20,300),ae=(1,2000,0,900),lfo=('tri',5.5,0,30))),
 ("Tremolo Keys",KEY(lfo=('tri',5.5,0,40),cut=2200,fe=(2,500,30,300),ae=(2,700,60,400))),
 ("Glass Keys",KEY(a=(8,'sp',50),b=(2,'tri',50,0,0),lv=(100,50),cut=6500,res=8,ea=10,fe=(1,500,20,300),ae=(1,1400,0,500),dl=dict(div='1/8D',fb=30,mix=20))),
 ("Bell Keys",KEY(a=(8,'sp',50),b=(2,'tri',50,7,0),pm=(0,22,1,0,0),lv=(100,55),cut=7000,res=6,ea=5,fe=(1,500,20,400),ae=(1,2200,0,1500),dl=dict(div='1/4D',fb=35,mix=22))),
 ("Soft Keys",KEY(b=(8,'saw',50,0,4),lv=(100,35),cut=1400,res=5,ea=30,fe=(2,600,20,300),ae=(2,1600,0,350),vel=60,dl=dict(t=300,fb=18,mix=12))),
 ("Pluck Keys",KEY(b=(8,'saw',50,0,5),lv=(100,60),cut=1000,res=15,ea=60,fe=(1,260,15,160),ae=(1,500,30,220))),
 ("Mallet Keys",KEY(a=(8,'sp',50),b=(4,'tri',50,0,0),lv=(100,45),cut=2200,res=5,ea=40,fe=(1,250,5,150),ae=(1,700,0,200),vel=70))]
MTS=[("Sample & Hold",MOT(cut=1200,res=45,ea=20,lfo=('rnd',7,0,55),wheel=(50,'f'),dl=dict(div='1/8',fb=40,mix=25))),
 ("Auto Sweeper",MOT(cut=1500,res=40,ea=10,fe=(10,500,70,300),lfo=('tri',0.4,0,70),ph=(0.3,70,900,55,6,50))),
 ("Pulse Motion",MOT(a=(8,'pls',50),b=(8,'pls',50,0,5),cut=2500,res=20,lfo=('tri',2.5,0,60),wheel=(100,'pa'),ch=CH2)),
 ("Rise FX",MOT(b=(8,'saw',50,12,0),noise=15,cut=300,res=45,ea=90,fe=(2500,500,100,800),ae=(1800,300,90,900),pm=(100,0,1,0,0),spr=100,dl=dict(t=600,fb=45,mix=30))),
 ("Noise Wind",MOT(lv=(0,0),noise=70,cut=1600,res=50,ea=20,fe=(900,900,60,900),ae=(800,600,90,1400),lfo=('rnd',0.5,0,40),spr=100,dl=dict(t=700,fb=45,mix=30))),
 ("Sync Sweep Pad",MOT(b=(4,'saw',50,0,0),sync=1,lv=(0,100),cut=3500,res=15,ea=25,fe=(5,1200,30,500),dl=dict(div='1/8D',fb=35,mix=22))),
 ("Phase Motion",MOT(cut=2200,res=15,fe=(30,500,60,300),ae=(20,400,90,500),ph=(0.25,80,700,65,8,60))),
 ("Trem Pad",MOT(cut=1800,res=10,ea=15,fe=(200,600,70,400),ae=(150,400,90,600),lfo=('tri',5,0,40),ch=CH2,spr=100)),
 ("Random Pad",MOT(a=(8,'pls',40),b=(8,'saw',50,0,6),cut=1400,res=40,ea=15,lfo=('rnd',4,0,40),dl=dict(div='1/8D',fb=45,mix=28))),
 ("Slow Wash",MOT(b=(8,'saw',50,11,0),cut=1000,res=30,ea=30,fe=(1500,1500,60,1500),ae=(1200,500,85,2200),lfo=('tri',0.1,0,40),spr=100,ph=(0.1,70,600,60,8,45),dl=dict(t=650,fb=50,mix=32))),
 ("Arp Pluck Motion",MOT(a=(8,'pls',30),cut=900,res=25,ea=65,fe=(1,220,10,150),ae=(1,300,20,150),vel=60,dl=dict(div='1/8D',fb=45,mix=30)))]
BRL=[("Prophet Brass",BRS()),("Bright Brass",BRS(cut=2400,ea=55,fe=(30,450,60,180))),
 ("Soft Brass",BRS(b=(8,'tri',50,0,5),cut=1000,res=8,ea=35,fe=(120,600,60,250),ae=(90,300,90,260))),
 ("Brass Section",BRS(b=(8,'saw',50,0,10),det=14,cut=1500,res=10,fe=(50,500,55,200),ae=(35,300,90,200),spr=85,ch=CH2)),
 ("Brass Stab",BRS(cut=1000,res=15,ea=70,fe=(2,220,10,120),ae=(2,260,35,140),vel=60,eq=dict(mf=(2200,1.0,3)))),
 ("Fanfare",BRS(b=(4,'saw',50,0,4),lv=(100,50),cut=2600,res=10,fe=(10,500,70,250),ae=(6,350,90,300),dl=dict(t=380,fb=30,mix=20))),
 ("Mellow Horn",BRS(b=(8,'tri',50,0,5),lv=(100,50),cut=900,res=6,ea=30,fe=(110,500,60,250),ae=(80,300,90,300))),
 ("Swell Brass",BRS(cut=900,res=12,ea=60,fe=(700,900,60,500),ae=(500,300,90,600),dl=dict(t=450,fb=35,mix=18))),
 ("Synth Brass 2",BRS(a=(8,'pls',35),cut=1800,res=18,ea=55,fe=(25,600,45,220),ae=(15,350,85,200),lfo=('tri',5.5,0,15),dl=dict(t=320,fb=25,mix=15))),
 ("Dark Brass",BRS(a=(16,'saw',50),cut=800,res=10,ea=40,fe=(80,600,55,250),ae=(60,300,90,250),eq=dict(hf=(5000,-4)))),
 ("Unison Brass",BRS(mode='uni',det=20,spr=80,cut=1600,res=12,ea=50,fe=(40,500,55,200),ae=(25,300,90,200))),
 ("Pulse Brass",BRS(a=(8,'pls',30),b=(8,'pls',45,0,6),cut=1500,res=14,fe=(35,500,55,200),ae=(25,300,85,200),lfo=('tri',0.6,0,30),wheel=(100,'pa')))]
PLS=[("Arp Pluck",PLK(dl=dict(div='1/8D',fb=45,mix=30))),("Synth Pluck",PLK(a=(8,'saw',50),b=(8,'saw',50,0,8),lv=(100,80),fe=(1,260,10,150),ae=(1,450,20,200))),
 ("Pizzicato",PLK(a=(8,'saw',50),b=(8,'saw',50,0,7),cut=700,res=12,ea=60,fe=(1,160,0,100),ae=(1,300,0,120),spr=90)),
 ("Harp",PLK(a=(8,'sp',50),b=(4,'tri',50,0,0),lv=(100,45),cut=3500,res=5,ea=20,fe=(1,400,10,200),ae=(1,1200,0,500),dl=dict(div='1/8D',fb=30,mix=18))),
 ("Kalimba",PLK(a=(8,'sp',50),b=(2,'tri',50,0,0),lv=(100,40),pm=(0,10,1,0,0),cut=3500,res=5,ea=10,fe=(1,250,0,150),ae=(1,700,0,250),dl=dict(div='1/8',fb=30,mix=18))),
 ("Muted Pluck",PLK(a=(8,'pls',25),b=(8,'pls',35,0,4),cut=600,res=15,ea=55,fe=(1,130,0,80),ae=(1,180,0,80))),
 ("Stab Pluck",PLK(a=(8,'saw',50),b=(8,'saw',50,0,10),cut=1100,res=18,ea=70,fe=(1,200,5,120),ae=(1,260,10,120),eq=dict(mf=(2500,1.0,3)))),
 ("Pulse Pluck",PLK(a=(8,'pls',20),b=(8,'pls',40,0,6),cut=1000,fe=(1,220,5,120),ae=(1,350,10,150),lfo=('tri',1,0,30),wheel=(100,'pa'))),
 ("Wood Pluck",PLK(a=(8,'pls',50),b=(8,'tri',50,0,0),lv=(100,60),cut=700,res=18,ea=50,fe=(1,140,0,80),ae=(1,250,0,100))),
 ("Delay Pluck",PLK(cut=1000,fe=(1,220,10,140),ae=(1,300,15,150),dl=dict(div='1/8D',fb=50,mix=32))),
 ("Sync Pluck",PLK(b=(8,'saw',50,7,0),sync=1,lv=(0,100),cut=1500,fe=(1,260,5,150),ae=(1,380,10,150)))]
BANKS=[("Lead Soft",LDS),("Lead Bright",LDB),("Bass",BSS),("Pad",PDS),("Synth",SYS),("Keys",KYS),("Motion",MTS),("Brass",BRL),("Pluck",PLS)]
names=[n for _,i in BANKS for n,_ in i]; assert len(set(names))==len(names),[n for n in names if names.count(n)>1]
if __name__=="__main__": print(sum(len(i) for _,i in BANKS),[len(i) for _,i in BANKS])
