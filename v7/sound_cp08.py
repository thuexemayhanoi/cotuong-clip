"""CP08: Foley nguyên bản theo chất liệu, đúng 48 kHz; không trộn giọng vào hiệu ứng."""
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from v6.sfx import SR, bp, lp

from klib.brand_intro import STORM_FRAMES, STRIKES  # số đo mở đầu chỉ đặt ở một nơi

FPS = 30
BLOCK = SR // FPS


def unit(x):
    x = np.asarray(x, dtype=np.float64)
    return x / max(1e-8, float(np.max(np.abs(x))))


def taper(n, ms=18):
    t = np.arange(n) / SR
    return np.minimum(1, t / (ms / 1000)) * np.minimum(1, np.maximum(0, (n-1-np.arange(n)) / (SR * ms / 1000)))


def thunder(seed=8173):
    """Giông mở trận: gió nổi, hai tiếng sét đúng khung STRIKES, sấm rền nối nhau, tắt hẳn trước khi MC nói."""
    n = STORM_FRAMES * BLOCK
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    wind = unit(bp(rng.standard_normal(n), 120, 1100)) * np.sin(np.pi * np.minimum(1, t / t[-1])) ** 1.3
    out = np.stack([.060 * wind, .052 * np.roll(wind, 700)], axis=1)
    for k, (frame, level, side) in enumerate(zip(STRIKES, (.86, 1.0), (.82, 1.18), strict=True)):
        a = frame * BLOCK
        u = t[:n - a]
        noise = rng.standard_normal(len(u))
        # Tiếng sét xé gắt, rồi thân sấm và đuôi rền. Tầng giữa nghe được cả bằng loa điện thoại.
        crack = unit(bp(noise, 450, 9000)) * np.exp(-u * 20) * np.minimum(1, u * 1700)
        rip = unit(bp(rng.standard_normal(len(u)), 900, 6000)) * np.exp(-u * 9) * (rng.random(len(u)) > .55) * np.minimum(1, u * 900)
        tail = unit(bp(noise, 32, 270)) * (1 - np.exp(-u * 36)) * np.exp(-u * 1.9)
        roll = unit(bp(rng.standard_normal(len(u)), 60, 620)) * (1 - np.exp(-u * 9)) * np.exp(-u * 1.5) * (.7 + .3 * np.sin(2 * np.pi * 3.1 * u + k))
        body = np.sin(2 * np.pi * np.cumsum(58 + 45 * np.exp(-u * 6)) / SR) * (1 - np.exp(-u * 28)) * np.exp(-u * 3.4)
        event = level * (.95 * crack + .22 * rip + 1.05 * tail + .42 * roll + .23 * body)
        out[a:, 0] += event * (2 - side)
        out[a:, 1] += event * side
        for ch, delay, gain in ((0, .07, .14), (1, .095, .20)):
            d = int(delay * SR)
            out[a + d:, ch] += lp(event[:-d], 1500) * gain
    out *= taper(n, 45)[:, None]
    fade = int(.55 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.6
    return (.80 * unit(np.tanh(1.15 * unit(out) * 1.4))).astype(np.float32)


def material_hit(kind, seed):
    """Tiếng chạm khác chất liệu: lưỡi kiếm, cán kích/giáo, bánh xe, đất, đá."""
    modes = {
        'blade': (0.55,(790, 1579, 2370, 3519, 5213), (16,23,8,13,29), (1300,9800), .36),
        'shield': (0.48,(126, 248, 462, 779, 1300),(16,21,28,34,49),(260,4800),.60),
        'hoof': (0.26,(87,149,280,526),(24,39,52,65),(280,5100),.70),
        'wheel': (0.62,(81,123,225,416,721),(7,13,17,30,41),(180,3500),.65),
        'earth': (0.70,(64,110,174,333),(7,14,21,25),(120,2500),.85),
        'stone': (0.80,(50,83,151,284,493),(6,10,16,28,38),(110,6800),.90),
    }
    seconds, freqs, damp, band, bass = modes[kind]
    n=int(seconds*SR); t=np.arange(n)/SR; rng=np.random.default_rng(seed)
    # Các tần số không phải bội số hoàn chỉnh. Tiếng kim loại bớt cao đều như chuông.
    modes_sum=np.zeros(n)
    for i,(f,d) in enumerate(zip(freqs,damp)):
        hz=f*rng.uniform(.96,1.04)
        modes_sum += np.sin(2*np.pi*hz*t + rng.uniform(0,.18))*np.exp(-d*t)/(1+.52*i)
    trans=unit(bp(rng.normal(size=n),*band))*np.exp(-t*(55 if kind=='blade' else 38))
    thud=np.sin(2*np.pi*np.cumsum(68+68*np.exp(-t*28))/SR)*np.exp(-t*16)
    x=.67*modes_sum+.86*trans+bass*.67*thud
    if kind in ('stone','earth','wheel','hoof'):
        for j, delay in enumerate(rng.uniform(.026,min(seconds*.75,.32),5)):
            i=int(delay*SR); m=min(n-i,int(.045*SR)); tt=np.arange(m)/SR
            x[i:i+m] += (.15/(1+.2*j))*unit(bp(rng.normal(size=m),700,4600))*np.exp(-tt*90)
    return unit(x*np.minimum(1,t*1250)*taper(n,8))


def hoof_run(seed, gait):
    patterns={'walk':(0,.24,.48,.72),'run':(0,.10,.31,.46),'gallop':(0,.075,.15,.265,.38,.47)}
    out=np.zeros(SR); rng=np.random.default_rng(seed)
    for j,at in enumerate(patterns[gait]):
        i=round((at+(0 if j==0 else rng.uniform(-.013,.013)))*SR)
        y=material_hit('hoof',seed+j*37)[:SR-i]
        out[i:i+len(y)] += y*rng.uniform(.65,1.0)
    return unit(out)


def rope_snap(seed):
    n=int(.33*SR);t=np.arange(n)/SR;rng=np.random.default_rng(seed)
    noise=unit(bp(rng.normal(size=n),900,7200))
    return unit((noise*np.exp(-t*31)+.73*np.sin(2*np.pi*(340*t-155*t*t))*np.exp(-t*13))*np.minimum(1,t*1400)*taper(n,8))


def air_pass(seed, seconds=.32):
    n=max(32,round(seconds*SR));t=np.linspace(0,1,n);rng=np.random.default_rng(seed)
    noise=unit(bp(rng.normal(size=n),320,4400)); noise2=unit(bp(rng.normal(size=n),800,7600))
    return unit((.86*noise+.15*noise2)*np.sin(np.pi*t)**1.6)


def voice_duck(voice):
    """Nhường khoảng 9–13 dB khi lời nổi; không đổi nguồn giọng."""
    voice=np.asarray(voice)
    if voice.ndim != 1:
        raise ValueError('voice mono')
    if not len(voice):
        return voice
    env=uniform_filter1d(maximum_filter1d(np.abs(voice),size=min(len(voice),7200)),size=min(len(voice),3600))
    return 1-.73*np.clip(env/.12,0,1)


def pan_add(bus, x, at, gain, pan=0.0):
    """Thời điểm cue theo mẫu tuyệt đối, equal-power pan [−1,1]."""
    at=int(at)
    if at < 0 or at>=len(bus): return
    n=min(len(x),len(bus)-at)
    if n<=0:return
    p=np.linspace(*pan,n) if isinstance(pan,tuple) else np.full(n,pan)
    a=(np.clip(p,-1,1)+1)*np.pi/4
    bus[at:at+n]+=gain*np.asarray(x[:n])[:,None]*np.column_stack((np.cos(a),np.sin(a)))


def movable(c):
    from engine import board
    piece=board(c['before'])[c['move'][:2]].lower()
    return {'h':'n','e':'b'}.get(piece,piece)


def long_move_bus(c, total, frame):
    """Foley stereo cho nước thật của phim dài V5/CP09. Không phát âm giao chiến cho nhánh biến."""
    from v6 import sfx
    bus=np.zeros((total,2),np.float64)
    if not c.get('move') or c.get('kind')!='main':return bus
    t=movable(c); seed=6301+frame*13; hit=16*BLOCK
    if t in 'nr':
        pan_add(bus,hoof_run(seed,'gallop' if c['capture'] else 'walk'),0,.19,(-.55,.12))
        if t=='r':pan_add(bus,material_hit('wheel',seed+8),0,.16,(-.45,.15))
    elif t=='b':
        pan_add(bus,material_hit('earth',seed),2*BLOCK,.17,-.35)
        pan_add(bus,material_hit('earth',seed+7),11*BLOCK,.23,-.1)
    elif t=='c' and c['capture']:
        pan_add(bus,rope_snap(seed),round(hit*.375),.20,-.60)
        pan_add(bus,air_pass(seed+1,.21),round(hit*.375),.17,(-.60,.55))
    else:
        pan_add(bus,sfx.footsteps(.42,seed,4.3),0,.11,(-.35,.12))
    if c['capture']:
        kind={'k':'blade','a':'blade','p':'shield','n':'blade','r':'wheel','b':'earth','c':'stone'}[t]
        if t in 'kapn':pan_add(bus,air_pass(seed+10,.19),max(0,hit-6*BLOCK),.13,(-.45,.25))
        pan_add(bus,material_hit(kind,seed+2),hit,.42 if t=='c' else .31,.30)
        pan_add(bus,material_hit('earth' if t in 'brc' else 'shield',seed+3),hit+5*BLOCK,.16,.40)
    else:
        pan_add(bus,material_hit('shield',seed+2),hit,.17,.12)
    return bus


def match_effects(c, total, frame, vocal, storm=False):
    """Cùng hàm cho V5/score và mẫu QA. `frame` tính từ đầu ván; giông chỉ ở khung 0 của cảnh giới thiệu."""
    if len(vocal)!=total:raise ValueError('Sai số mẫu giọng/bus')
    from .battle_sound import battle_bus, is_battle, room_for_voice
    if is_battle(c):                       # nước ăn quân: tiếng trận đầy đủ, chủ kênh duyệt 22/12/2026
        return battle_bus(c,total,frame)*room_for_voice(vocal)[:,None]
    out=long_move_bus(c,total,frame)
    if storm:
        n=STORM_FRAMES*BLOCK
        if frame!=0 or c.get('move') or c.get('ply')!=0 or total<n:
            raise ValueError('Giông phải nằm ngay đầu cảnh giới thiệu ván')
        if np.any(vocal[:n]):
            raise ValueError('MC không được nói khi đang giông')
        out[:n]+=.80*thunder()
    return out*voice_duck(vocal)[:,None]
