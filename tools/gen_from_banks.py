#!/usr/bin/env python3
"""Druid presets from sysex program banks: raw 384-byte programs go into patches.inc (loaded as-is by the plugin);
presets.inc holds Druid-control values derived from each program so the knobs show a sensible position."""
import re, json, sys, math
U='/mnt/user-data/uploads/'
SRC=[('F1',U+'Prophet_08_Programs+ReadMe/Prophet_08_Programs_v1.0.syx',0),('F2',U+'Prophet_08_Programs+ReadMe/Prophet_08_Programs_v1.0.syx',1),
     ('T',U+'6e929251-Terris_P8_bank1.syx',0),('C',U+'78dc2572-Jonas_Sjostrom_P8_Prophet5_patches.syx',0)]
# key order = engine PTAB (patch_tab.h)
tab=open('/home/claude/sd88me/mpc-vst-profit8/src/patch_tab.h').read()
KEYS=[m.group(1) for m in re.finditer(r'\{"([a-z0-9_]*)", *-?\d+, *-?\d+, *-?\d+, *"\w+"\}',tab)]
IDX={k:i for i,k in enumerate(KEYS) if k}
def unpack(b):
    o=bytearray()
    for i in range(0,len(b),8):
        m=b[i]
        for j in range(1,8):
            if i+j<len(b): o.append((b[i+j]&0x7f)|(((m>>(j-1))&1)<<7))
    return bytes(o)
def progs(path,bank):
    d=open(path,'rb').read(); out={}; i=0
    while i<len(d):
        if d[i]!=0xF0: i+=1; continue
        e=d.index(0xF7,i)
        if d[i+3]==2 and e-i==6+439 and (d[i+4]&1)==bank: out[d[i+5]&127]=unpack(d[i+6:e])[:384]
        i=e+1
    return out
def clean(n):
    n=n.encode('ascii','ignore').decode().strip()
    n=re.sub(r"Prophet|P'08|P`08",'Profit',n,flags=re.I); n=re.sub(r'^P5 ?','Classic ',n)
    return n.strip()
ENV=[(0,0),(50,500),(55,700),(60,1000),(67,1700),(73,2400),(76,2700),(80,3100),(117,10700),(127,14500)]
def env_ms(v):
    for i in range(1,len(ENV)):
        if v<=ENV[i][0]: a,b=ENV[i-1],ENV[i]; return a[1]+(v-a[0])*(b[1]-a[1])/(b[0]-a[0])
    return 14500
LB=[(0,.0333),(1,.04),(13,.16),(14,.18),(15,.2),(16,.23),(17,.26),(18,.3),(19,.35),(20,.4),(30,.9),(31,1.0),(38,1.35),(39,1.45),(42,1.6),(43,1.7),(46,2.0),(76,5.0),(86,7.0),(87,7.3),(88,7.6),(89,7.7)]
def lfo_hz(v):
    if v>=90: return 8.1757989*2**((v-90)/12)
    for i in range(1,len(LB)):
        if v<=LB[i][0]: a,b=LB[i-1],LB[i]; return a[1]+(v-a[0])*(b[1]-a[1])/(b[0]-a[0])
    return 7.7
def clamp(x,a,b): return max(a,min(b,x))
def derive(p):
    g=lambda k:p[IDX[k]]
    d={}
    s1=g('osc1_freq')-24; r1=clamp(round(s1/12)+2,0,4)
    d['ARange']=r1
    sh=g('osc1_shape'); d['AWave']=0 if sh<4 else 1; d['APW']=clamp((sh-4)/0.99,5,95) if sh>=4 else 50
    s2=g('osc2_freq')-24; r2=clamp(round(s2/12)+2,0,4); d['BRange']=r2; d['BSemi']=clamp(s2-12*(r2-2),-12,12)
    d['BFine']=clamp(g('osc2_fine')-50,-100,100)
    sh=g('osc2_shape'); d['BWave']=0 if sh==1 else 1 if sh==2 else 3 if sh==3 else 2; d['BPW']=clamp((sh-4)/0.99,5,95) if sh>=4 else 50
    d['BKbd']=g('osc2_key'); d['Sync']=g('sync')
    m=g('osc_mix')
    if m<=63: d['ALevel']=100; d['BLevel']=100*m/(127-m)
    else: d['BLevel']=100; d['ALevel']=100*(127-m)/m
    d['Noise']=g('noise')/1.27; d['Drift']=g('slop')*20; d['Spread']=g('spread')/1.27; d['BendRange']=g('bend_range')
    d['Mode']=1 if g('unison') else 0; d['Legato']=1 if g('glide_mode') in(1,3) else 0
    d['Glide']=min(4.0,g('osc1_glide')/14.0)
    d['Cutoff']=clamp(16.351598*2**(g('lpf_freq')/12),20,18000); d['Reso']=g('lpf_res')/1.27
    k=g('lpf_key'); d['KeyFollow']=0 if k<16 else 1 if k<48 else 2
    d['FilterMode']=0 if g('poles') else 1
    e=(g('fenv_amt')-127)/55.8*100; d['EnvAmt']=clamp(e,-100,100)
    d['FilterVel']=g('fenv_vel')/1.27; d['VelSens']=g('vca_vel')/1.27
    for pre,key in (('F','fenv'),('A','aenv')):
        for nm,k2 in (('Attack','a'),('Decay','d'),('Release','r')): d[pre+nm]=clamp(env_ms(g(key+'_'+k2)),1,5000)
        d[pre+'Sustain']=g(key+'_s')/1.27
    d['LfoShape']={0:0,1:1,2:1,3:2,4:3}.get(g('lfo1_shape'),0); d['LfoRate']=clamp(lfo_hz(g('lfo1_freq')),0.1,30)
    d['LfoAmount']=g('lfo1_amt')/0.635
    return d
ORDER=['Volume','Mode','Glide','Legato','Detune','Spread','BendRange','Drift','ARange','AWave','APW','BRange','BWave','BPW','BSemi','BFine','BKbd','Sync','ALevel','BLevel','Noise',
 'PmEnv','PmFreqA','PmPwA','PmFilter','Cutoff','Reso','EnvAmt','KeyFollow','VelSens','FAttack','FDecay','FSustain','FRelease','AAttack','ADecay','ASustain','ARelease',
 'LfoShape','LfoRate','LfoAmount','WheelAmount','WmFreqA','WmFreqB','WmPwA','WmPwB','WmFilter','FilterVel','FilterMode','EnvInvert']
NAME_AT=184
SEED=int(__import__('os').environ.get('SEED','3'))
def main(outdir,vols=None):
    pres=[]; raws=[]; index=[]
    for tag,path,bank in SRC:
        P=progs(path,bank)
        for n in sorted(P):
            raw=bytearray(P[n]); nm=clean(raw[NAME_AT:NAME_AT+16].decode('latin1'))
            if tag=='C' and (nm=='Basic Patch' or 'Dupe' in nm): continue
            if not nm: nm='Program'
            full=('%s-%03d %s'%(tag,n+1,nm))[:31]
            # a self-oscillating filter with both oscillators off needs a tiny excitation in this engine
            if raw[IDX['osc1_shape']]==0 and raw[IDX['osc2_shape']]==0 and raw[IDX['lpf_res']]>=90: raw[IDX['noise']]=max(raw[IDX['noise']],SEED)
            raw=bytes(raw); d=derive(raw); d['Volume']=(vols or {}).get(full,-6.0)
            d.setdefault('Detune',10); d.setdefault('WheelAmount',50)
            for k in('PmEnv','PmFreqA','PmPwA','PmFilter','WmPwA','WmPwB','WmFilter','EnvInvert'): d.setdefault(k,0)
            d.setdefault('WmFreqA',1); d.setdefault('WmFreqB',1)
            items=', '.join('{k%s, %.1ff}'%(k,float(d[k])) for k in ORDER)
            pres.append('        program("%s", {%s});'%(full.replace('"','\\"'),items)); raws.append(raw); index.append(full)
    open(outdir+'/presets.inc','w').write('// generated by tools/gen_from_banks.py\n'+'\n'.join(pres)+'\n')
    body=',\n'.join('    {'+','.join(str(b) for b in r)+'}' for r in raws)
    open(outdir+'/patches.inc','w').write('// generated by tools/gen_from_banks.py: the original 384-byte programs\nstatic const int kNumRaw = %d;\nstatic const uint8_t kRaw[%d][384] = {\n%s\n};\n'%(len(raws),len(raws),body))
    json.dump(index,open('/tmp/druid_index2.json','w')); print(len(raws),'programs')
if __name__=='__main__':
    main(sys.argv[1], json.load(open(sys.argv[2])) if len(sys.argv)>2 else None)
