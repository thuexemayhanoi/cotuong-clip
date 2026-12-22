import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from . import sound_cp08 as s
from klib import brand_intro as B
from klib.storm_intro import eligible, enabled, overlay_board
from .plan import game


def test_thunder_strikes_with_the_lightning_and_ends():
    a=s.thunder();n=B.STORM_FRAMES*s.BLOCK
    assert a.shape==(n+2*s.SR,2)==(240000,2)
    assert np.isfinite(a).all() and 0.70<np.max(np.abs(a))<=0.81
    assert not np.array_equal(a[:,0],a[:,1]) and np.all(a[[0,-1]]==0)
    rms=lambda x:float(np.sqrt(np.mean(x**2)))
    for strike in B.STRIKES:                       # tiếng sét nổ đúng khung có tia sét
        at=strike*s.BLOCK
        assert rms(a[at:at+4800])>2.2*rms(a[at-4800:at])
    assert rms(a[n:n+4800])<.12*rms(a[B.STRIKES[1]*s.BLOCK:][:4800])   # chỉ còn rền xa khi MC bắt đầu nói
    assert rms(a[-4800:])<.002


def test_thunder_is_heard_on_a_phone():
    """Loa điện thoại gần như không phát được dưới 400 Hz. Bản tổng hợp cũ dồn hết xuống dưới đó nên nghe yếu."""
    m=s.thunder().mean(axis=1);power=np.abs(np.fft.rfft(m))**2;hz=np.fft.rfftfreq(len(m),1/s.SR)
    assert power[(hz>400)&(hz<4000)].sum()>.25*power.sum()
    side=s.thunder()@np.array([.5,-.5])
    assert np.sqrt(np.mean(side**2))<.7*np.sqrt(np.mean(m**2))      # gộp một kênh không mất tiếng


def test_changed_thunder_file_is_refused(tmp_path, monkeypatch):
    import pytest
    bad=tmp_path/'x.flac';bad.write_bytes(s.THUNDER.read_bytes()+b'0')
    monkeypatch.setattr(s,'THUNDER',bad);s.thunder.cache_clear()
    try:
        with pytest.raises(ValueError,match='không phải bản đã duyệt'):s.thunder()
    finally:
        s.thunder.cache_clear()


def test_storm_only_on_first_match_opening():
    plan={'format':'long','players':['Đỏ','Đen']}
    scene={'ply':0,'move':'','kind':'main'}
    assert [f for f in range(200) if eligible(plan,scene,f)]==list(range(B.STORM_FRAMES))
    assert not eligible({'format':'short','players':['Đỏ','Đen']},scene,12)
    assert not eligible(plan,{**scene,'move':'h2e2'},12)
    assert not eligible(plan,{**scene,'kind':'variation'},12)
    assert not enabled(plan,scene,15)
    assert enabled({**plan,"sound_profile":"CP08"},scene,15)


def test_overlay_outside_board_exact_and_restores():
    src=Image.new('RGB',(1920,1080),(100,164,125))
    storm=overlay_board(src,30)
    a,b=np.asarray(src),np.asarray(storm)
    assert np.array_equal(a[:,:540],b[:,:540]) and np.array_equal(a[:,1380:],b[:,1380:])
    assert np.array_equal(a[932:,:,:],b[932:,:,:])
    assert np.mean(b[2:932,540:1380])<np.mean(a[2:932,540:1380])*.30   # trời đen phủ kín bàn
    for f in (0,B.STORM_FRAMES-1,B.STORM_FRAMES):
        assert np.array_equal(a,np.asarray(overlay_board(src,f)))
    assert np.array_equal(b,np.asarray(overlay_board(src,30)))


def test_lightning_crosses_the_whole_board_without_strobing():
    src=Image.new('RGB',(1920,1080),(100,164,125))
    light=[]
    for f in range(B.STORM_FRAMES):
        board=np.asarray(overlay_board(src,f),float)[2:932,540:1380].mean(2)
        light.append(board.mean())
        if f in B.STRIKES:
            assert (board.max(0)>205).mean()>.95   # tia sét rạch suốt bề ngang bàn
    peaks=[f for f in range(12,66) if light[f]>light[f-1]+8]
    assert peaks==list(B.STRIKES) and min(np.diff(peaks))>=30   # tối đa một chớp mỗi giây


def test_variation_foley_does_not_leak():
    scene=game('LD01')[1][14]
    x=s.long_move_bus(scene,s.SR*3,0)
    y=s.long_move_bus({**scene,'kind':'variation'},s.SR*3,0)
    assert np.max(np.abs(x))>0.1 and not np.array_equal(x[:,0],x[:,1])
    assert not np.any(y)


def test_materials_and_steps_have_distinct_spectrum_and_time():
    kinds=['blade','shield','hoof','wheel','earth','stone']
    x=[s.material_hit(k,19) for k in kinds]
    centroids=[]
    for a in x:
        assert np.isfinite(a).all() and 0.95<np.max(abs(a))<=1.00001
        spec=abs(np.fft.rfft(a))**2;f=np.fft.rfftfreq(len(a),1/s.SR)
        centroids.append(float(np.sum(f*spec)/np.sum(spec)))
    assert len({round(c) for c in centroids})==len(kinds)
    assert not np.array_equal(s.hoof_run(7,'walk'),s.hoof_run(7,'gallop'))
    assert np.array_equal(s.hoof_run(7,'gallop'),s.hoof_run(7,'gallop'))


def test_duck_keeps_voice_priority():
    voice=np.zeros(2*s.SR); voice[s.SR//2:s.SR]=.20
    d=s.voice_duck(voice)
    assert math.isclose(d[s.SR//4],1.0,abs_tol=1e-5)
    assert d[3*s.SR//4]<.30
    assert .26<=d.min()<=.28


def test_storm_tail_gives_way_to_the_voice():
    import pytest
    c={'ply':0,'move':'','kind':'main'}
    vocal=np.zeros(s.SR*5)
    a=s.match_effects(c,len(vocal),0,vocal,True)
    assert np.max(np.abs(a[:s.SR*3]))>.3
    tail=a[s.SR*3:];loud=lambda x:float(np.sqrt(np.mean(x**2)))
    assert np.any(tail) and np.all(a[-1]==0)
    speech=vocal.copy();speech[s.SR*3:]=.2
    assert loud(s.match_effects(c,len(vocal),0,speech,True)[s.SR*3+7200:])<.32*loud(tail[7200:])
    assert not np.any(s.match_effects(c,len(vocal),180,vocal,False))
    with pytest.raises(ValueError,match='Giông'):
        s.match_effects(c,len(vocal),180,vocal,True)
    talk=vocal.copy();talk[s.SR]=.2
    with pytest.raises(ValueError,match='MC không được nói'):
        s.match_effects(c,len(vocal),0,talk,True)


def test_production_long_sound_sets_profile_and_stereo(tmp_path, monkeypatch):
    """Tập giả 4 giây: chạy mixer thật, chỉ bỏ giới hạn thời lượng phát hành 15 phút."""
    from klib import score, studio
    from scipy.io import wavfile
    from copy import deepcopy
    intro=game("LD01")[1][0]
    c={'before':intro['before'],'after':intro['before'],'move':'','capture':None,
       'check':False,'kind':'main','ply':0,'text':'','theme':'A','tone':'A','role':'story'}
    plan={'format':'long','players':['Đỏ','Đen'],'style':'A','scenes':[dict(c,slot=120)]}
    original=score.require
    def require_fixture(ok,why):
        if isinstance(why,tuple) and why[0]=='Thời lượng':
            return
        original(ok,why)
    monkeypatch.setattr(score,'require',require_fixture)
    path=tmp_path/'score.wav'
    score.mix(plan,path)
    hz,a=wavfile.read(path)
    # 10 giây intro kênh, 3 giây giông, rồi tới phần giới thiệu ván.
    assert hz==s.SR and a.shape==(14*s.SR,2) and np.any(a[:,0]!=a[:,1])
    assert plan['sound_profile']=='CP08' and plan['brand_intro']['frames']==300
    assert [f for f in range(600) if enabled(plan,plan['scenes'][0],f)]==list(range(300,390))
    plain=deepcopy(plan);plain.pop('style');plain.pop('sound_profile');plain.pop('brand_intro')
    monkeypatch.setattr(studio,'require',require_fixture)
    studio.sound(plain,tmp_path/'plain.wav')
    hz,a=wavfile.read(tmp_path/'plain.wav')
    assert hz==s.SR and a.ndim==2 and a.shape[1]==2 and plain['sound_profile']=='CP08' and plain['scenes'][0]['from_frame']==300
