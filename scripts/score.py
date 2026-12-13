#!/usr/bin/env python3
"""New score v4: dizi lead + pipa tremolo + guzheng arpeggio + taiko/cymbal.
Cinematic Chinese orchestra feel, beat-aligned to cuts."""
import numpy as np, wave

SR = 48000

def lowpass(x, k=80):
    return np.convolve(x, np.ones(k)/k, mode="same")

def synth(path, dur, cut_times):
    n = int(SR*dur); t = np.arange(n)/SR
    mix = np.zeros((n,2)); rng = np.random.default_rng(7)
    # strings pad, D major pentatonic progression
    chords = [(73.42,110.,146.83,220.),(98.,146.83,196.,293.66),
              (61.74,92.5,123.47,185.),(110.,164.81,220.,329.63)]
    seg = dur/4
    for ci,ch in enumerate(chords):
        i0,i1 = int(ci*seg*SR), int(min(dur,(ci+1)*seg+1.0)*SR)
        tt = np.arange(i1-i0)/SR
        env = np.minimum(1,tt/1.0)*np.minimum(1,np.maximum(0,(len(tt)/SR-tt)/1.0))
        pad = np.zeros(len(tt))
        for f0 in ch:
            for det in (-5,0,5):
                pad += (2/np.pi)*np.arcsin(np.sin(2*np.pi*f0*(1+det*1e-4)*tt))
        pad = lowpass(pad,200)*env*0.045
        mix[i0:i1,0]+=pad; mix[i0:i1,1]+=pad*0.95
    # taiko + cymbal on cuts
    for k,ct in enumerate(cut_times):
        i0=int(ct*SR); dl=int(0.5*SR); tt=np.arange(dl)/SR
        drum=0.7*np.sin(2*np.pi*(95-45*tt/0.5)*tt)*np.exp(-tt*9)
        drum+=0.14*rng.normal(0,1,dl)*np.exp(-tt*30)
        s=mix[i0:i0+dl]; s[:,0]+=drum[:len(s)]; s[:,1]+=drum[:len(s)]
        if k%4==0:
            cl=int(0.9*SR); tt=np.arange(cl)/SR
            cym=lowpass(rng.normal(0,1,cl),3)*np.exp(-tt*6)*0.10
            s=mix[i0:i0+cl]; s[:,0]+=cym[:len(s)]*0.8; s[:,1]+=cym[:len(s)]
    # guzheng arpeggio 16ths
    scale=[293.66,329.63,369.99,440.,493.88,587.33,659.25,739.99,880.,987.77]
    pat=[0,2,4,5,7,5,4,2,0,2,4,7,8,7,5,4]
    step=0.24; idx=0; tt0=0.0
    while tt0 < dur-0.3:
        f0=scale[pat[idx%len(pat)]]; i0=int(tt0*SR)
        length=int(0.9*SR); buf=rng.normal(0,1,int(SR/f0)); out=np.zeros(length); p=0
        for j in range(length):
            cur=buf[p]; buf[p]=0.996*0.5*(cur+buf[(p+1)%len(buf)]); out[j]=cur; p=(p+1)%len(buf)
        out=lowpass(out,20)*0.10
        pan=-0.25+0.5*((idx%8)/7)
        s=mix[i0:i0+length]; s[:,0]+=out[:len(s)]*(1-pan); s[:,1]+=out[:len(s)]*(1+pan)
        idx+=1; tt0+=step
    # dizi lead phrases
    phrases=[(0.2,587.33,1.6),(2.0,739.99,1.2),(3.4,659.25,1.6),(5.2,880.,1.4),
             (6.8,739.99,1.8),(8.8,587.33,1.4),(10.4,493.88,1.6),(12.2,587.33,2.2),
             (14.6,880.,1.6),(16.4,739.99,2.4)]
    for t0,f0,dl_s in phrases:
        if t0>=dur-0.5: continue
        dl_s=min(dl_s,dur-t0)
        i0=int(t0*SR); length=int(dl_s*SR); tt=np.arange(length)/SR
        vib=1+0.008*np.sin(2*np.pi*5.5*tt)*np.minimum(1,tt/0.4)
        ph=2*np.pi*f0*np.cumsum(vib)/SR
        tone=np.sin(ph)+0.28*np.sin(2*ph)+0.08*np.sin(3*ph)
        tone+=0.05*rng.normal(0,1,length)*np.exp(-tt*2)  # breath
        env=np.minimum(1,tt/0.18)*np.minimum(1,np.maximum(0,(dl_s-tt)/0.4))
        tone=lowpass(tone,30)*env*0.11
        s=mix[i0:i0+length]; s[:,0]+=tone[:len(s)]; s[:,1]+=tone[:len(s)]*0.9
    # closing bell
    i0=int(max(0,dur-1.8)*SR); tt=np.arange(n-i0)/SR
    bell=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*d) for f,a,d in
             [(587.33,0.20,1.2),(880.,0.11,1.8),(1174.66,0.06,2.4)])
    mix[i0:,0]+=bell; mix[i0:,1]+=bell
    # reverb + master
    ir_len=int(1.8*SR)
    ir=rng.normal(0,1,ir_len)*np.exp(-np.arange(ir_len)/(0.45*SR)); ir=lowpass(ir,60)
    wet=np.stack([np.convolve(mix[:,c],ir)[:n] for c in range(2)],axis=1)
    wet/=(np.abs(wet).max()+1e-9)
    mix=mix+wet*0.16
    fade=np.minimum(1,np.minimum(t/0.4,(dur-t)/1.0))
    mix*=fade[:,None]
    mix=np.tanh(mix*1.6)*0.89
    pcm=(mix*32767).astype(np.int16)
    with wave.open(path,"wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
