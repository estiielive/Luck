"""Synthesises the sound effects + a soft music bed, ducks them under the voice, writes build/mix.wav."""
import sys, json, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
b = sys.argv[1] + '/build/'; SR = 48000; rng = np.random.default_rng(3)
v, sr = sf.read(b+'voice.wav'); v = resample_poly(v, SR//sr, 1); D = json.load(open(b+'timing.json'))['duration']
N = int(D*SR); v = np.pad(v, (0, max(0, N-len(v))))[:N]
T = lambda d: np.arange(int(d*SR))/SR
bp = lambda x, a, c: sosfilt(butter(2, [a, c], 'band', fs=SR, output='sos'), x)
noise = lambda d: rng.standard_normal(int(d*SR))
def ring(fs, d, k): t = T(d); return sum(np.sin(2*np.pi*f*t)*np.exp(-t*k*(1+i*.5))/(i+1) for i, f in enumerate(fs))
def pop(): t = T(.12); return np.sin(2*np.pi*(420*t+2600*t*t))*np.exp(-t*30)
def tick(): return ring([3100, 5200], .06, 90) + .4*bp(noise(.06), 2000, 8000)*np.exp(-T(.06)*120)
def clack(): return ring([1450, 2700, 4100], .16, 45) + .6*bp(noise(.16), 800, 5000)*np.exp(-T(.16)*70)
def thunk(): t = T(.3); return 1.3*np.sin(2*np.pi*(95*t-60*t*t))*np.exp(-t*14) + .5*np.pad(clack(), (0, len(t)-int(.16*SR)))
def whoosh(): t = T(.45); return 1.2*bp(noise(.45), 350, 2200)*np.sin(np.pi*t/.45)**2
def slide(): t = T(1.0); return bp(noise(1.0), 1200, 4200)*np.sin(np.pi*t)**1.5*(.6+.4*np.sign(np.sin(2*np.pi*24*t)))*.6
def slice_(): t = T(.7); return bp(noise(.7), 2500, 9000)*np.exp(-t*7)*.8 + ring([2300, 3700, 5900], .7, 7)*.35
def buzz(): t = T(.38); return np.tanh(3*np.sin(2*np.pi*110*t))*(np.minimum(1, (.38-t)*20))*.4*((t < .15) | (t > .2))
def rattle():
    o = np.zeros(int(.6*SR)); c = clack()
    for i in range(6): j = int(i*.09*SR); o[j:j+len(c)] += c[:len(o)-j]*(.6+.4*rng.random())
    return o
def boom(): t = T(.7); return 1.4*np.sin(2*np.pi*(70*t+18*(1-np.exp(-t*18))))*np.exp(-t*5.5) + .5*bp(noise(.7), 60, 900)*np.exp(-t*12)
def womp():
    o = np.zeros(int(.75*SR)); ph = 0
    for i, f in enumerate((233, 208, 175)):
        d = .18 if i < 2 else .38; t = T(d); fr = f*(1-.10*(t/d)*(i == 2))*(1+.02*np.sin(2*np.pi*7*t)); x = np.tanh(1.8*np.sin(2*np.pi*np.cumsum(fr)/SR))*np.minimum(1, t*80)*np.minimum(1, (d-t)*30); j = int(i*.185*SR); o[j:j+len(x)] += x[:len(o)-j]
    return o
def splash(): t = T(.8); return bp(noise(.8), 500, 7000)*np.exp(-t*6)*np.minimum(1, t*60)
def water(): t = T(1.5); return bp(noise(1.5), 300, 2600)*(.7+.3*np.sin(2*np.pi*9*t))*np.minimum(1, t*8)*np.minimum(1, (1.5-t)*5)
def spray(): t = T(1.0); return bp(noise(1.0), 1800, 9000)*np.minimum(1, t*20)*np.minimum(1, (1-t)*6)
def gurgle():
    o = np.zeros(int(1.0*SR))
    for i in range(13): t = T(.09); f = 170+rng.random()*260; x = np.sin(2*np.pi*(f*t+1400*t*t))*np.sin(np.pi*t/.09)**2; j = int((i*.068+rng.random()*.02)*SR); o[j:j+len(x)] += x[:len(o)-j]*(.6+.4*rng.random())
    return o
def zap(): t = T(.35); return np.tanh(2*np.sin(2*np.pi*(1900*t-2300*t*t)+3*np.sin(2*np.pi*70*t)))*np.exp(-t*7)*.6
def beep(): t = T(.13); return np.sign(np.sin(2*np.pi*1245*t))*.5*np.minimum(1, (.13-t)*60)
def creak(): t = T(.8); return bp(np.sign(np.sin(2*np.pi*np.cumsum(70+45*np.sin(2*np.pi*1.7*t))/SR)), 500, 2600)*np.sin(np.pi*t/.8)
def riser(): t = T(.9); return bp(noise(.9), 700, 6000)*(t/.9)**2.5 + .3*np.sin(2*np.pi*(200*t+500*t*t))*(t/.9)**2
def screech(): t = T(.8); return (np.sin(2*np.pi*(2300*t-300*t*t))+.7*np.sin(2*np.pi*(3170*t-500*t*t)))*(.7+.3*np.sin(2*np.pi*31*t))*np.exp(-t*2)*np.minimum(1, t*40)+.6*bp(noise(.8), 2000, 8000)*np.exp(-t*3)
def rip(): t = T(.3); return bp(noise(.3), 900, 7000)*(.5+.5*np.sign(np.sin(2*np.pi*(60+120*t)*t)))*np.minimum(1, (.3-t)*12)
def crash():
    o = np.zeros(int(.9*SR)); 
    for i in range(9): x = ring([600+rng.random()*2600, 1500+rng.random()*3500], .3, 16); j = int(rng.random()**2*.5*SR); o[j:j+len(x)] += x[:len(o)-j]*rng.random()
    b_ = boom(); o[:len(b_)] += b_; return o
def zipp(): t = T(.4); return bp(noise(.4), 1500, 8000)*(.5+.5*np.sign(np.sin(2*np.pi*(70*t+130*t*t))))*np.sin(np.pi*t/.4)**.5
F = dict(boom=boom, womp=womp, splash=splash, water=water, spray=spray, gurgle=gurgle, zap=zap, beep=beep, creak=creak, riser=riser, screech=screech, rip=rip, crash=crash, zip=zipp, pop=pop, tick=tick, clack=clack, thunk=thunk, whoosh=whoosh, slide=slide, slice=slice_, buzz=buzz, rattle=rattle,
    snap=clack, ding=lambda: ring([1318.5, 2637, 1975.5], 1.2, 4))
fx = np.zeros(N+SR*2)
for name, t, g in (json.load(open(b+'sfx.json')) if len(sys.argv) < 3 else []):
    x = ring([[523.25, 587.33, 659.25, 783.99, 1046.5][int(name[4])]]*1+[2093], .6, 7) if name.startswith('note') else F[name]()
    x = x/np.abs(x).max()*g; i = max(0, int(t*SR)); x = x[:len(fx)-i]; fx[i:i+len(x)] += x
fx = fx[:N]
# music: bouncy bass + plucks + kick/snap/hat, ~118 bpm, stretched so the bars divide the video exactly (it loops)
import zlib
seed = zlib.crc32(sys.argv[1].rstrip('/').encode()); mus = np.zeros(N+SR*3); bars = round(D/2.034); step = D/bars/16; key = seed % 5 - 2; mid = lambda m: 440*2**((m+key-69)/12)
ch = [[[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]], [[52, 59, 64, 67], [48, 55, 60, 64], [50, 57, 62, 66], [47, 54, 59, 62]], [[57, 60, 64, 67], [50, 57, 60, 65], [52, 56, 59, 64], [57, 60, 64, 69]]][seed % 3]
def put(x, k, g): i = int(k*step*SR); mus[i:i+len(x)] += x*g
kick = lambda: (lambda t: np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*35))))*np.exp(-t*11))(T(.3))
for bar in range(bars):
    c = ch[bar % 4]; o = bar*16; full = bar > 0
    for k in (0, 6, 8) + ((14,) if bar % 2 else ()): put(kick(), o+k, 1.15)
    for k in (4, 12): put(bp(noise(.14), 900, 5000)*np.exp(-T(.14)*32), o+k, .8)
    for k in range(0, 16, 2 if full else 4): put(bp(noise(.05), 6500, 14000)*np.exp(-T(.05)*(90 if k % 4 else 55)), o+k, .22)
    for k, m, d in ((0, 0, .28), (3, 0, .14), (6, 12, .14), (8, 0, .22), (11, 7, .14), (14, 12, .12)): t = T(d+.05); f = mid(c[0]-24+m); put(np.tanh(2.2*np.sin(2*np.pi*f*t)+.7*np.sin(4*np.pi*f*t))*np.minimum(1, t*300)*np.minimum(1, (d+.05-t)*40), o+k, .42)
    for k, n in ((2, 1), (3, 2), (6, 3), (10, 2), (11, 3), (14, 1)): t = T(.3); f = mid(c[n]+12); put((np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-t*12)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*20))*np.exp(-t*13)*np.minimum(1, t*500), o+k, .4)
mus[:SR*3] += mus[N:N+SR*3]; mus = mus[:N]
if len(sys.argv) > 2 and sys.argv[2] == 'music': sf.write(b+'music.wav', mus/np.abs(mus).max()*.8, SR); sys.exit()
env = np.convolve(np.abs(v[::480]), np.ones(18)/18, 'same'); env = np.interp(np.arange(N), np.arange(len(env))*480, env)
duck = 1-.45*np.clip(env/.05, 0, 1)
m = v/np.abs(v).max()*.85 + fx*.34*(1-.25*np.clip(env/.05, 0, 1)) + mus/np.abs(mus).max()*.24*duck
sf.write(b+'mix.wav', np.tanh(m*1.05)*.92, SR)
