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
F = dict(pop=pop, tick=tick, clack=clack, thunk=thunk, whoosh=whoosh, slide=slide, slice=slice_, buzz=buzz, rattle=rattle,
    snap=clack, ding=lambda: ring([1318.5, 2637, 1975.5], 1.2, 4))
fx = np.zeros(N+SR*2)
for name, t, g in json.load(open(b+'sfx.json')):
    x = ring([[523.25, 587.33, 659.25, 783.99, 1046.5][int(name[4])]]*1+[2093], .6, 7) if name.startswith('note') else F[name]()
    x = x/np.abs(x).max()*g; i = max(0, int(t*SR)); x = x[:len(fx)-i]; fx[i:i+len(x)] += x
fx = fx[:N]
# music: plucked arpeggio; bar length divides the video exactly so the Short loops
mus = np.zeros(N+SR*3); bars = round(D/2.2); step = D/bars/8; mid = lambda m: 440*2**((m-69)/12)
ch = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
for k in range(bars*8):
    c = ch[(k//8) % 4]
    for on, m, g, d, q in [(k % 8 in (0, 2, 3, 5, 6), c[[0, 0, 2, 3, 0, 1, 2, 0][k % 8]]+12, .5, .5, 9), (k % 8 in (0, 3, 6), c[0]-12, .9, .5, 6)]:
        if on:
            t = T(d); f = mid(m); x = (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t*8)+.12*np.sin(8*np.pi*f*t)*np.exp(-t*20))*np.exp(-t*q)*np.minimum(1, t*400)*g
            i = int(k*step*SR); mus[i:i+len(x)] += x
    if k % 4 == 2: x = bp(noise(.05), 5000, 12000)*np.exp(-T(.05)*80)*.25; i = int(k*step*SR); mus[i:i+len(x)] += x
mus[:SR*3] += mus[N:N+SR*3]; mus = mus[:N]
env = np.convolve(np.abs(v[::480]), np.ones(18)/18, 'same'); env = np.interp(np.arange(N), np.arange(len(env))*480, env)
duck = 1-.45*np.clip(env/.05, 0, 1)
m = v/np.abs(v).max()*.85 + fx*.26*(1-.25*np.clip(env/.05, 0, 1)) + mus/np.abs(mus).max()*.17*duck
sf.write(b+'mix.wav', np.tanh(m*1.05)*.92, SR)
