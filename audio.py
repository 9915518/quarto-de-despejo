"""Áudio sintetizado pelo próprio código (sem arquivos externos e sem numpy).

Efeitos curtos e discretos + duas músicas ambiente lentas (jogo e encerramento).
Se o computador não tiver placa de som, o jogo roda normalmente em silêncio.
"""
import array
import math
import random

import pygame

RATE = 22050
_TAB = [math.sin(math.tau * i / 4096) for i in range(4096)]


def _sine(f, t):
    return _TAB[int(f * t * 4096) & 4095]


def _tone(freq, dur, vol=.5, decay=6.0, f2=None, noise=0.0, attack=.004, harm=0.0):
    """Nota curta com envelope exponencial; f2 faz uma varredura de frequência."""
    n = int(RATE * dur)
    out = []
    ph = 0.0
    rnd = random.Random(7)
    for i in range(n):
        t = i / RATE
        f = freq if f2 is None else freq + (f2 - freq) * (i / n)
        ph += f / RATE
        v = _TAB[int(ph * 4096) & 4095]
        if harm:
            v += harm * _TAB[int(ph * 8192) & 4095]
        if noise:
            v += noise * (rnd.random() * 2 - 1)
        env = min(1.0, t / attack) * math.exp(-decay * t)
        out.append(v * env * vol)
    return out


def _mix_into(dst, src, offset=0):
    for i, v in enumerate(src):
        j = offset + i
        if j < len(dst):
            dst[j] += v
        else:
            dst.append(v)


def _seq(notes, gap=0.0, **kw):
    out = []
    for f, d in notes:
        _mix_into(out, _tone(f, d, **kw), len(out))
        out.extend([0.0] * int(RATE * gap))
    return out


def _pad(notes, length_s, vol):
    """Acorde suave (senoides com ataque e saída lentos) para a música."""
    n = int(RATE * length_s)
    incs = [f / RATE * 4096 for f in notes]
    out = [0.0] * n
    ph = [0.0] * len(incs)
    for i in range(n):
        t = i / RATE
        env = min(1.0, t / 1.1, (length_s - t) / 1.1)
        if env <= 0:
            continue
        s = 0.0
        for k, inc in enumerate(incs):
            ph[k] += inc
            s += _TAB[int(ph[k]) & 4095]
        out[i] = s * env * vol / len(incs)
    return out


def _music(chords, melody, chord_len=4.0, bass_vol=.5):
    total = chord_len * len(chords)
    N = int(RATE * total)
    buf = [0.0] * N
    for ci, notes in enumerate(chords):
        seg = _pad(notes, chord_len + 1.6, .55)
        start = int(ci * chord_len * RATE)
        for i, v in enumerate(seg):
            buf[(start + i) % N] += v
        # baixo lento (nota fundamental, uma oitava abaixo)
        bass = _tone(notes[0] / 2, chord_len, vol=bass_vol * .35, decay=.5, attack=.05)
        for i, v in enumerate(bass):
            buf[(start + i) % N] += v
    for t0, f, d in melody:
        pl = _tone(f, d, vol=.30, decay=1.9, attack=.01, harm=.18)
        start = int(t0 * RATE)
        for i, v in enumerate(pl):
            buf[(start + i) % N] += v
    return buf


class Audio:
    def __init__(self):
        self.ok = False
        self.muted = False
        self.sfx = {}
        self.music = {}
        self.cur = None
        self.chan = None
        try:
            try:      # força 22050 Hz mono (os sons são sintetizados nessa taxa)
                pygame.mixer.init(RATE, -16, 1, 512, allowedchanges=0)
            except TypeError:
                pygame.mixer.pre_init(RATE, -16, 1, 512)
                pygame.mixer.init()
            info = pygame.mixer.get_init()
            if not info or info[1] != -16:
                return
            self.rate, _, self.channels = info
            pygame.mixer.set_num_channels(12)
            pygame.mixer.set_reserved(1)
            self.chan = pygame.mixer.Channel(0)
            self.ok = True
        except Exception:
            self.ok = False
            return
        self._build_sfx()

    # -- construção ------------------------------------------------------
    def _snd(self, samples, vol=.5):
        peak = max(1e-6, max(abs(v) for v in samples))
        k = 32000 * min(1.0, .98 / peak) if peak > 1 else 32000
        a = array.array('h')
        for v in samples:
            iv = int(max(-1.0, min(1.0, v)) * 32000)
            a.append(iv)
            if self.channels == 2:
                a.append(iv)
        s = pygame.mixer.Sound(buffer=a.tobytes())
        s.set_volume(vol)
        return s

    def _build_sfx(self):
        try:
            s = self.sfx
            s['paper'] = self._snd(_seq([(740, .05), (988, .07)], vol=.30, decay=22, noise=.10), .45)
            s['can'] = self._snd(_mix_pair(_tone(1318, .26, .30, 14), _tone(2093, .18, .16, 20),
                                           _tone(3100, .10, .08, 30)), .5)
            s['jump'] = self._snd(_tone(210, .13, .32, 7, f2=340, harm=.2), .40)
            s['land'] = self._snd(_tone(120, .06, .30, 25, noise=.05), .30)
            s['hurt'] = self._snd(_mix_pair(_tone(260, .30, .34, 6, f2=110), _tone(90, .22, .25, 12, noise=.35)), .55)
            s['stomp'] = self._snd(_tone(170, .10, .38, 16, f2=70, noise=.08), .5)
            s['page'] = self._snd(_seq([(440, .24), (523, .24), (659, .24), (880, .55)], gap=-0.0,
                                       vol=.28, decay=3.2, harm=.25), .6)
            s['checkpoint'] = self._snd(_seq([(392, .14), (587, .30)], vol=.28, decay=5, harm=.2), .5)
            s['select'] = self._snd(_tone(520, .04, .25, 30), .35)
            s['confirm'] = self._snd(_seq([(523, .08), (784, .16)], vol=.28, decay=9), .45)
            s['fall'] = self._snd(_tone(400, .35, .30, 5, f2=90), .45)
            s['done'] = self._snd(_seq([(392, .3), (494, .3), (587, .3), (784, .9)], vol=.26, decay=2.6, harm=.2), .6)
        except Exception:
            self.ok = False

    def _build_music(self, kind):
        if kind in self.music:
            return self.music[kind]
        if kind == 'day':
            chords = [(110.0, 164.8, 220.0, 261.6), (87.3, 130.8, 220.0, 261.6),
                      (130.8, 196.0, 261.6, 329.6), (82.4, 123.5, 164.8, 196.0)]
            mel = [(.6, 659.3, 2.0), (2.6, 587.3, 1.4), (4.2, 523.3, 2.4), (8.4, 440.0, 2.0),
                   (10.4, 523.3, 1.4), (12.4, 587.3, 2.4), (14.6, 493.9, 1.8)]
        else:
            chords = [(73.4, 146.8, 220.0, 370.0), (61.7, 123.5, 185.0, 293.7),
                      (98.0, 146.8, 246.9, 293.7), (110.0, 164.8, 220.0, 277.2)]
            mel = [(1.0, 740.0, 2.6), (4.4, 659.3, 2.0), (8.2, 587.3, 3.0), (12.2, 554.4, 3.0)]
        snd = self._snd(_music(chords, mel, 4.0 if kind == 'day' else 5.0), 1.0)
        self.music[kind] = snd
        return snd

    def prebuild(self, kind):
        """Gera a música antecipadamente (chamado atrás de uma tela de carregamento)."""
        if self.ok:
            try:
                self._build_music(kind)
            except Exception:
                pass

    # -- uso ---------------------------------------------------------------
    def play(self, name):
        if self.ok and not self.muted and name in self.sfx:
            self.sfx[name].play()

    def play_music(self, kind):
        if not self.ok or kind == self.cur:
            return
        try:
            snd = self._build_music(kind)
            self.cur = kind
            self.chan.set_volume(0.0 if self.muted else .42)
            self.chan.play(snd, loops=-1, fade_ms=1500)
        except Exception:
            pass

    def stop_music(self, ms=800):
        if self.ok and self.chan:
            self.chan.fadeout(ms)
        self.cur = None

    def toggle_mute(self):
        self.muted = not self.muted
        if self.ok and self.chan:
            self.chan.set_volume(0.0 if self.muted else .42)
        return self.muted


def _mix_pair(*parts):
    out = []
    for p in parts:
        _mix_into(out, p, 0)
    return out
