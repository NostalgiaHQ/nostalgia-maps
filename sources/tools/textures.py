"""All textures of the maps. Colours follow photos of Siauliai; nothing is copied from a photo or from another game."""
import os, sys
import numpy as np
from texlib import *

T = {}
RED, CREAM, WHITE = '#8f3a2c', '#e0d2ae', '#e9e7df'


def ground():
    T['pv_grey'] = bricks(128, 128, 16, 32, '#a3a39f', '#7c7b76', 11, vary=.05, bevel=.08, hue='#b0aca2')
    T['pv_greydk'] = bricks(128, 128, 16, 16, '#75746f', '#55534e', 12, vary=.09, bevel=.1, shift=0)
    T['pv_red'] = herring(128, 128, 8, '#9a4a38', '#6a3a2f', 13, hue='#7f3a33')
    T['pv_slab'] = bricks(128, 128, 64, 64, '#a9a498', '#77736a', 14, vary=.05, gap=2, shift=0, bevel=.07, rough=.05)
    T['pv_slabwarm'] = bricks(128, 128, 32, 64, '#c0a67c', '#8d7753', 15, vary=.07, bevel=.1, rough=.06, hue='#b2946a')
    y, x = np.mgrid[0:128, 0:128]
    cob = bricks(128, 128, 16, 16, '#8c8578', '#4f4a42', 16, vary=.14, gap=2, bevel=.1, hue='#756a5d')
    r = np.hypot(((x + (y // 16 % 2) * 8) % 16) - 8.5, y % 16 - 8.5)
    T['pv_cobble'] = cob * (1.12 - .05 * np.clip(r - 3, 0, 6))[..., None]
    a = flat(128, 128, '#4b4c4e')
    a = tint(a, noise(128, 128, .25, 17), .1)
    T['rd_asphalt'] = tint(a, noise(128, 128, 1.5, 18), .06)
    b = T['rd_asphalt'].copy()
    m = np.zeros((128, 128)); m[:, 8:24] = m[:, 40:56] = m[:, 72:88] = m[:, 104:120] = 1
    T['rd_cross'] = mix(b, flat(128, 128, '#d8d6cc'), m * (.72 + .15 * noise(128, 128, .6, 19)))
    g = flat(128, 128, '#4c6431')
    g = tint(g, noise(128, 128, 1.2, 20), .12)
    g = tint(g, noise(128, 128, .2, 21, aniso=(.5, 1)), .17)
    T['gr_grass'] = mix(g, flat(128, 128, '#6d7a3a'), np.clip(noise(128, 128, 1.3, 22) * .3, 0, .5))
    leaf = T['gr_grass'].copy()
    r = np.random.default_rng(5)
    for _ in range(420):
        px, py = r.integers(0, 128, 2)
        c = rgb(['#c98a2b', '#a8611f', '#d7aa3f', '#8c4a1d'][r.integers(4)])
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            leaf[(py + dy) % 128, (px + dx) % 128] = c * r.uniform(.8, 1.1)
    T['gr_leaves'] = leaf
    d = plaster(128, 128, '#8a7453', 23, .12, .1)
    T['gr_dirt'] = d
    gv = tint(flat(128, 128, '#85796a'), noise(128, 128, .05, 24), .2)
    T['gr_gravel'] = tint(gv, noise(128, 128, .9, 25), .08)
    T['cb_kerb'] = bricks(32, 128, 32, 64, '#98968e', '#6b6963', 26, vary=.04, shift=0, bevel=.1)
    T['cb_step'] = bricks(32, 128, 16, 128, '#aca79b', '#7b776c', 27, vary=.03, shift=0, bevel=.2)
    dr = Canvas(flat(32, 32, '#2f3032'))
    for i in range(4):
        dr.rect(i * 8 + 2, 3, i * 8 + 6, 29, '#111214')
    dr.rect(0, 0, 32, 2, '#55575a'); dr.rect(0, 30, 32, 32, '#1b1c1d')
    T['pv_drain'] = dr.done()


def walls():
    for k, c in dict(cream=CREAM, beige='#c9b48c', orange='#bb6438', salmon='#c98468', yellow='#d9a83c', white=WHITE, grey='#a29d93',
                     brown='#6d5446', sand='#cda873', ochre='#c08a4a', teal='#4f8582', rose='#b9796a').items():
        T['pl_' + k] = plaster(128, 128, c, sum(map(ord, k)), .05, .035)
    T['bk_red'] = bricks(128, 128, 8, 16, '#8e4634', '#8f8376', 31, hue='#6e352b', vary=.12)
    T['bk_dark'] = bricks(128, 128, 8, 16, '#5d4038', '#4a433d', 32, hue='#70483c', vary=.14)
    T['bk_yellow'] = bricks(128, 128, 8, 16, '#c0a36c', '#9a9284', 33, hue='#ad8a54', vary=.08)
    s = bricks(128, 128, 32, 64, '#cba873', '#96784c', 34, vary=.07, bevel=.12, rough=.07, hue='#bd9560')
    T['st_sand'] = tint(s, noise(128, 128, 1.1, 35), .05)
    T['st_sandsm'] = bricks(128, 128, 16, 32, '#c6a26c', '#927448', 36, vary=.08, hue='#b58c58')
    T['st_plinth'] = bricks(64, 128, 32, 64, '#857c70', '#595248', 37, vary=.07, bevel=.15)
    T['st_granite'] = tint(tint(flat(64, 64, '#6f5a55'), noise(64, 64, .1, 38), .14), noise(64, 64, .9, 39), .06)
    c = plaster(128, 128, '#9c9a93', 40, .09, .05); c[::64] *= .75; c[1::64] *= 1.08; c[:, ::128] *= .75
    T['co_panel'] = c
    T['co_plain'] = plaster(128, 128, '#8f8d86', 41, .08, .05)
    for k, col in dict(trimw='#efece2', trims='#dcbf8e', trimg='#8c8a84').items():
        p = plaster(32, 64, col, 42 + len(k), .03, .02)
        sh = np.ones(32); sh[:3] = 1.1; sh[3:5] = .7; sh[5:14] = 1; sh[14:16] = .8; sh[16:28] = .95; sh[28:] = .68
        T['tr_' + k] = p * sh[:, None, None]
    y = np.arange(64)[:, None]; x = np.arange(64)[None, :]
    for k, c1 in dict(red='#a6452c', redold='#8c4632', slate='#4d4f55').items():
        ly = y % 16; lx = (x + (y // 16 % 2) * 8) % 16
        sh = .72 + .42 * np.sin(np.pi * (lx + .5) / 16) * (.65 + .35 * ly / 16)
        sh = np.where(ly == 0, sh * .55, sh)
        a = tint(flat(64, 64, c1) * sh[..., None], noise(64, 64, .7, 50), .07)
        T['rf_' + k] = a
    m = tint(flat(64, 64, '#6c7478'), noise(64, 64, 1.1, 51), .05); m[:, :2] *= 1.25; m[:, 2:5] *= .6; m[:, 32:34] *= 1.2; m[:, 34:36] *= .7
    T['rf_metal'] = m
    T['rf_tar'] = tint(tint(flat(64, 64, '#3c3b3a'), noise(64, 64, .2, 52), .12), noise(64, 64, 1.2, 53), .1)


def window(cv, x, y, w, h, frame='#f1efe8', lit=None, seed=0, sill=True, trim=None, cross=True, arch=False, curtain='#e8e2d2'):
    if trim:
        cv.rect(x - 5, y - 7, x + w + 5, y + h + 2, trim)
        cv.rect(x - 7, y - 10, x + w + 7, y - 6, trim); cv.rect(x - 7, y - 6, x + w + 7, y - 4.5, '#000000', .25)
    cv.rect(x - 1.5, y - 1.5, x + w + 1.5, y + h + 1.5, '#000000', .35)
    if arch:
        cv.oval(x - 1, y - w / 2 - 1, x + w + 1, y + w / 2 + 1, '#000000', .35); cv.oval(x, y - w / 2, x + w, y + w / 2, '#38495a')
        cv.line([(x + w / 2, y - w / 2), (x + w / 2, y)], frame, 2)
    cv.rect(x, y, x + w, y + h, frame)
    n = 2 if w > 24 else 1
    pw = (w - 3 * (n + 1)) / n
    for i in range(n):
        px = x + 3 + i * (pw + 3)
        glass(cv, px, y + 3, px + pw, y + h - 3, seed * 7 + i, lit=lit, curtain=curtain if (seed + i) % 3 else None)
        if cross:
            cv.rect(px, y + h * .3, px + pw, y + h * .3 + 2.4, frame)
    cv.rect(x, y, x + w, y + 3, '#000000', .28); cv.rect(x, y, x + 2, y + h, '#000000', .2)
    if sill:
        cv.rect(x - 5, y + h, x + w + 5, y + h + 4, '#d8d5ca'); cv.rect(x - 5, y + h + 4, x + w + 5, y + h + 7, '#000000', .32)


def facades():
    """One picture is two window bays and one storey: 256x192 pixels, drawn at scale 2/3 in the maps."""
    def fac(name, wall, trim=None, band=None, lit=(), frame='#f1efe8', pil=None, w=52, h=92, seed=1, arch=False):
        base = plaster(192, 256, wall, seed * 9, .05, .03)
        cv = Canvas(base)
        if band:
            cv.rect(0, 184, 256, 192, band); cv.rect(0, 182, 256, 184, '#ffffff', .25); cv.rect(0, 190, 256, 192, '#000000', .3)
        if pil:
            for x in (0, 128):
                cv.rect(x - 9, 0, x + 9, 192, pil); cv.rect(x + 9, 0, x + 11, 192, '#000000', .22)
            cv.rect(247, 0, 256, 192, pil)
        for i in (0, 1):
            window(cv, 64 + 128 * i - w / 2, 44, w, h, frame, '#ffcf7a' if i in lit else None, seed + i, trim=trim, arch=arch)
        T[name] = np.clip(cv.done() * (1 + .03 * noise(192, 256, .4, seed)[..., None]), 0, 1)
    fac('fc_cream', CREAM, seed=1); fac('fc_cream2', CREAM, '#efe6cf', '#cdbb90', seed=2)
    fac('fc_beige', '#c9b48c', None, '#b39e77', seed=3, w=60)
    fac('fc_orange', '#bb6438', '#dfc9a6', '#d9c09a', seed=4); fac('fc_salmon', '#c98468', None, '#a7654d', seed=5, w=76, h=72)
    fac('fc_yellow', '#d9a83c', '#efe0b4', None, seed=6); fac('fc_white', WHITE, None, '#cfccc2', seed=7)
    fac('fc_grey', '#a8a399', None, None, pil='#b9b4a9', seed=8, h=100); fac('fc_brown', '#6d5446', '#8a6f5e', None, seed=9)
    fac('fc_rose', '#b9796a', '#e6cfae', '#e0c69f', seed=10); fac('fc_brick', '#8e4634', '#d8cbb4', '#d8cbb4', seed=11)
    T['fc_brick'] = np.where((np.abs(T['fc_brick'] - rgb('#8e4634')).sum(-1) < .33)[..., None], np.tile(T['bk_red'], (2, 2, 1))[:192], T['fc_brick'])
    fac('fc_creamlit', CREAM, lit=(0,), seed=12); fac('fc_orangelit', '#bb6438', '#dfc9a6', '#d9c09a', lit=(1,), seed=13)
    fac('fc_beigelit', '#c9b48c', None, '#b39e77', lit=(0, 1), seed=14, w=60)
    fac('fc_sand', '#cda873', '#e2c798', None, seed=15, frame='#3f6e6b', w=44); fac('fc_sandarch', '#cda873', None, None, seed=16, frame='#3f6e6b', w=44, h=80, arch=True)
    fac('fc_sandlit', '#cda873', '#e2c798', None, lit=(1,), seed=17, frame='#3f6e6b', w=44); fac('fc_ochre', '#c08a4a', '#dcb98a', '#a87338', seed=18, frame='#5b3a25')
    # Blocks of flats with loggias, as on Tilzes street
    b = np.tile(T['bk_yellow'], (2, 2, 1))[:192]; cv = Canvas(b)
    for i in (0, 1):
        x = 128 * i; cv.rect(x + 6, 20, x + 78, 184, '#1f2226'); glass(cv, x + 10, 24, x + 74, 120, i + 3)
        for k in range(1, 4): cv.rect(x + 10 + 16 * k - 1, 24, x + 10 + 16 * k + 1, 120, '#d9d5c8')
        cv.rect(x + 4, 118, x + 80, 176, ['#cf9f3a', '#b9b2a0'][i])
        for k in range(10): cv.rect(x + 4 + k * 7.6, 118, x + 5.4 + k * 7.6, 176, '#000000', .25)
        cv.rect(x + 2, 176, x + 82, 184, '#a5a196'); window(cv, x + 92, 50, 28, 68, seed=i)
    T['fc_flats'] = cv.done()
    # White cathedral
    w = plaster(128, 128, '#eceae2', 61, .03, .025); T['ch_white'] = w
    cv = Canvas(plaster(192, 128, '#eceae2', 62, .03, .025)); cv.rect(38, 60, 90, 160, '#000000', .18); cv.oval(38, 34, 90, 86, '#000000', .18)
    cv.rect(44, 62, 84, 156, '#3a4450'); cv.oval(44, 42, 84, 82, '#3a4450'); cv.line([(64, 42), (64, 156)], '#d5d2c6', 2)
    for yy in (84, 108, 132): cv.line([(44, yy), (84, yy)], '#d5d2c6', 2)
    cv.rect(36, 156, 92, 161, '#d6d3c8'); T['ch_window'] = cv.done()
    cv = Canvas(plaster(64, 128, '#eceae2', 63, .03, .02)); cv.rect(0, 0, 128, 7, '#f6f4ec'); cv.rect(0, 7, 128, 10, '#000000', .3)
    for i in range(4):
        cv.rect(i * 32 + 6, 30, i * 32 + 26, 64, '#000000', .16); cv.oval(i * 32 + 6, 20, i * 32 + 26, 40, '#000000', .16)
        cv.rect(i * 32 + 9, 32, i * 32 + 26, 64, '#eceae2'); cv.oval(i * 32 + 9, 23, i * 32 + 26, 40, '#eceae2')
    T['ch_frieze'] = cv.done()
    cv = Canvas(plaster(128, 128, '#eceae2', 64, .03, .02)); cv.rect(44, 46, 84, 110, '#25282c'); cv.oval(44, 26, 84, 66, '#25282c')
    cv.rect(0, 0, 128, 5, '#f8f6ef'); cv.rect(0, 5, 128, 8, '#000000', .3)
    for k in range(5): cv.line([(46, 52 + k * 11), (82, 56 + k * 11)], '#55504a', 2.5)
    T['ch_belfry'] = cv.done()
    T['ch_spire'] = tint(flat(64, 64, '#4a3c39'), noise(64, 64, .9, 65, aniso=(.3, 1)), .1)


SHOPS = dict(kavine=('KAVINĖ', '#3a2b22', '#f0d9a8'), vaist=('VAISTINĖ', '#1f5c3c', '#f2f5ee'), knyg=('KNYGOS', '#27405e', '#f0e6c8'),
             duona=('DUONA', '#8a5a23', '#fff1cf'), gele=('GĖLĖS', '#6e2a4d', '#ffe3ef'), batai=('BATAI', '#26282b', '#e6e3da'), muz=('MUZIEJUS', '#b9ad90', '#2b2722'))


def shops():
    """Ground floors: 256x192 pixels, drawn at scale 3/4 (192 x 144 units)."""
    def shop(name, sign, col, ink, wall, night, seed, door=True):
        r = np.random.default_rng(seed)
        cv = Canvas(plaster(192, 256, wall, seed, .05, .03))
        cv.rect(0, 172, 256, 192, '#6b605a'); cv.rect(0, 171, 256, 173, '#ffffff', .2)
        cv.rect(10, 34, 246, 174, '#1d1f22')
        panes = [(14, 92), (96, 158), (162, 242)] if door else [(14, 124), (130, 242)]
        for i, (a, b) in enumerate(panes):
            isdoor = door and i == 1
            bot = 186 if isdoor else 158
            glass(cv, a, 40, b, bot, seed + i, '#8e9ba3', '#2b2825', lit='#ffc66b' if night else None)
            if not isdoor:
                for k in range(5):
                    x = r.uniform(a + 6, b - 14); hh = r.uniform(14, 52)
                    cv.rect(x, 158 - hh, x + r.uniform(8, 16), 158, ['#b04a3a', '#d8b25a', '#e9e2d2', '#4d6f86', '#50683f'][r.integers(5)], .75 if night else .5)
                cv.rect(a, 120, b, 122, '#000000', .3)
            else:
                mid = (a + b) / 2
                for q in (a + 1, mid - 1.5, b - 4): cv.rect(q, 40, q + 3, bot, '#33363a')
                cv.rect(mid - 7, 104, mid - 4, 132, '#c9c6bd'); cv.rect(mid + 5, 104, mid + 8, 132, '#c9c6bd'); cv.rect(a, 62, b, 65, '#33363a')
        cv.rect(6, 6, 250, 34, col); cv.rect(6, 34, 250, 38, '#000000', .4); cv.rect(6, 6, 250, 7.5, '#ffffff', .25)
        cv.text(128, 20.5, sign, ink, 21)
        T[name] = cv.done()
    walls = ['#c9b48c', '#bb9a78', '#a29d93', '#cbb592', '#b98a74', '#a8a399', '#c9c2b2']
    for i, (k, (s, c, n)) in enumerate(SHOPS.items()):
        shop('sh_' + k, s, c, n, walls[i], False, 70 + i); shop('sn_' + k, s, c, n, walls[i], True, 70 + i)
    for k, wall in dict(cream=CREAM, orange='#a9583a', grey='#8f8a80', sand='#c49e69').items():
        cv = Canvas(plaster(192, 256, wall, len(k) + 90, .06, .035)); cv.rect(0, 156, 256, 192, '#74685e'); cv.rect(0, 155, 256, 157, '#ffffff', .2)
        window(cv, 30, 54, 62, 84, '#e9e5d8', seed=3); window(cv, 158, 54, 62, 84, '#e9e5d8', seed=4)
        for x in range(0, 256, 128): cv.rect(x, 0, x + 1.2, 156, '#000000', .18)
        T['gf_' + k] = cv.done()
    # A white public building over a plinth, and its plain ground floor
    def door(name, wall, leaf, w=128, h=192, glassy=True):
        cv = Canvas(flat(h, w, leaf)); cv.rect(0, 0, w, 6, '#000000', .35); cv.rect(0, 0, 5, h, '#000000', .3); cv.rect(w - 5, 0, w, h, '#000000', .3)
        for i in (0, 1):
            a = 8 + i * (w / 2 - 6); b = a + w / 2 - 14
            for y0, y1 in ((14, 84), (92, 128), (136, h - 10)):
                cv.rect(a, y0, b, y1, '#000000', .22); cv.rect(a + 2, y0 + 2, b, y1, '#ffffff', .1); cv.rect(a + 3, y0 + 3, b - 3, y1 - 3, leaf)
            if glassy: glass(cv, a + 5, 18, b - 5, 80, i + 9)
        cv.rect(w / 2 - 1, 6, w / 2 + 1, h, '#000000', .6); cv.oval(w / 2 - 9, 104, w / 2 - 4, 109, '#d8b04a'); cv.oval(w / 2 + 4, 104, w / 2 + 9, 109, '#d8b04a')
        T[name] = np.clip(cv.done() * (1 + .07 * noise(h, w, .6, 93, aniso=(.1, 1))[..., None]), 0, 1)
    door('dr_wood', '', '#6a4327'); door('dr_teal', '', '#2f6f6c', glassy=False); door('dr_green', '', '#38533f'); door('dr_dark', '', '#3a2a24', glassy=False)


def objects():
    def crate(name, c, dark, mark=None, seed=100):
        g = noise(128, 128, 1.1, seed, aniso=(1, .08)); img = tint(flat(128, 128, c), g, .09)
        for y in range(0, 128, 18): img[y:y + 1] *= .5
        cv = Canvas(img)
        cv.poly([(14, 104), (104, 14), (114, 24), (24, 114)], dark); cv.line([(14, 104), (104, 14)], '#000000', 1.3, .5); cv.line([(24, 114), (114, 24)], '#000000', 1.3, .5)
        for a in ((0, 0, 128, 15), (0, 113, 128, 128), (0, 0, 15, 128), (113, 0, 128, 128)): cv.rect(*a, dark)
        cv.rect(15, 15, 113, 17, '#000000', .45); cv.rect(15, 15, 17, 113, '#000000', .45); cv.rect(0, 0, 128, 1.5, '#ffffff', .25); cv.rect(0, 126.5, 128, 128, '#000000', .4)
        for x in (7, 64, 121):
            for y in (7, 121): cv.oval(x - 1.7, y - 1.7, x + 1.7, y + 1.7, '#2a2018')
        if mark: cv.fit(64, 64, 84, mark, '#20160e', 22)
        im = cv.done(); T[name] = np.clip(tint(im, noise(128, 128, .6, seed + 1, aniso=(1, .15)), .07), 0, 1)
    crate('bx_crate', '#a67c48', '#8a6336'); crate('bx_crate16', '#a67c48', '#7f5b31', '1.6', 103); crate('bx_green', '#6c7748', '#525c36', None, 105)
    wd = tint(flat(128, 128, '#7d5a37'), noise(128, 128, 1.1, 110, aniso=(1, .06)), .11); wd[::16] *= .45; wd[1::16] *= 1.15; T['wd_plank'] = wd
    dk = tint(flat(64, 64, '#4a3324'), noise(64, 64, 1, 111, aniso=(1, .08)), .12); T['wd_dark'] = dk
    def ribs(name, c, s=16, seed=120):
        x = np.arange(128) % s; sh = np.interp(x, [0, s * .2, s * .5, s * .7, s], [.72, 1.12, 1.0, .68, .72])
        a = tint(flat(128, 128, c) * sh[None, :, None], noise(128, 128, 1.1, seed), .06); rust = np.clip(noise(128, 128, 1.2, seed + 1, aniso=(.3, 1)) - 1.3, 0, 1)
        T[name] = mix(a, flat(128, 128, '#6b3b22'), rust)
    ribs('mt_blue', '#3c6380'); ribs('mt_rust', '#8b4a2c', seed=124); ribs('mt_green', '#3f6a52', seed=127); ribs('mt_grey', '#85888a', seed=129)
    T['mt_dark'] = tint(flat(64, 64, '#33363a'), noise(64, 64, .9, 131), .09); T['mt_black'] = tint(flat(32, 32, '#1b1c1e'), noise(32, 32, .5, 132), .1)
    T['mt_bronze'] = mix(tint(flat(64, 64, '#6a5233'), noise(64, 64, .9, 133), .2), flat(64, 64, '#4f7a68'), np.clip(noise(64, 64, 1, 134) * .25, 0, .5))
    T['mt_gold'] = tint(flat(32, 32, '#d2a437'), noise(32, 32, .8, 135), .14)
    cv = Canvas(flat(128, 64, '#4d6b45')); 
    for i in range(64): cv.rect(i, 0, i + 1, 128, '#000000', abs(i - 26) / 64 * .75)
    for y in (4, 42, 84, 120): cv.rect(0, y, 64, y + 3, '#ffffff', .16); cv.rect(0, y + 3, 64, y + 5, '#000000', .3)
    T['br_green'] = np.clip(tint(cv.done(), noise(128, 64, 1, 136), .07), 0, 1)
    # LAN cafe
    cv = Canvas(flat(64, 64, '#c8c2ae')); cv.rect(3, 3, 61, 50, '#a39d8a'); cv.rect(6, 6, 58, 47, '#0c130d')
    for i, t in enumerate(('] connect', 'de_nostalgia', 'CT 15  T 14', 'READY_')): cv.text(9, 12 + i * 9, t, '#7dff7a', 6.6, anchor='lm')
    cv.oval(52, 54, 56, 58, '#4bd05a'); cv.rect(10, 55, 34, 57, '#8c8674'); T['pc_screen'] = cv.done()
    T['pc_case'] = tint(flat(32, 32, '#c4bda7'), noise(32, 32, .8, 140), .04)
    cv = Canvas(flat(64, 64, '#c8c2ae')); cv.rect(6, 6, 58, 47, '#263a18')
    cv.rect(6, 6, 58, 26, '#9fb4bf'); cv.rect(6, 26, 58, 47, '#b99559'); cv.poly([(22, 26), (30, 14), (44, 14), (48, 26)], '#c9a66c'); cv.rect(34, 18, 40, 26, '#3c2c1c')
    cv.rect(31.3, 22, 31.9, 30, '#48ff48'); cv.rect(28, 25.7, 35.3, 26.3, '#48ff48'); cv.poly([(38, 47), (44, 36), (49, 40), (49, 47)], '#33373a'); cv.text(9, 44, '100', '#ffb000', 5, anchor='lm'); T['pc_game'] = cv.done()
    cv = Canvas(flat(64, 256, '#101725')); cv.fit(128, 34, 226, 'NOSTALGIA', '#ff7ab8', 46); cv.blur(2.2); cv.fit(128, 34, 226, 'NOSTALGIA', '#ffe3f2', 46); T['sg_neon'] = cv.done()
    cv = Canvas(flat(64, 128, '#101725')); cv.fit(64, 24, 110, 'INTERNETO', '#59e3ff', 20); cv.fit(64, 46, 110, 'KAVINĖ 24h', '#59e3ff', 20); cv.blur(1.4); cv.fit(64, 24, 110, 'INTERNETO', '#e9fdff', 20); cv.fit(64, 46, 110, 'KAVINĖ 24h', '#e9fdff', 20); T['sg_cafe'] = cv.done()
    def plate(name, t, w=128, h=32, c='#1f3f7a', ink='#ffffff', size=20):
        cv = Canvas(flat(h, w, ink)); cv.rect(2, 2, w - 2, h - 2, c); cv.fit(w / 2, h / 2 + .5, w - 14, t, ink, size, FONT_NARROW); T[name] = cv.done()
    plate('sg_vilniaus', 'VILNIAUS G.'); plate('sg_tilzes', 'TILŽĖS G.'); plate('sg_varpo', 'VARPO G.'); plate('sg_vasario', 'VASARIO 16-OSIOS G.'); plate('sg_ausros', 'AUŠROS AL.')
    plate('sg_depo', 'DEPO', 128, 48, '#3d4a3a', '#e8dfc4', 34); plate('sg_aikste', 'PRISIKĖLIMO AIKŠTĖ', 256, 32, '#6b4a2a', '#f3e6c4', 22)
    for k, t, c in (('a', 'A', '#b3392c'), ('b', 'B', '#b3392c')):
        cv = Canvas(plaster(128, 128, '#c9bda2', 150 + ord(k), .05, .04)); cv.oval(18, 18, 110, 110, c, .88); cv.oval(28, 28, 100, 100, '#c9bda2', .95); cv.text(64, 66, t, c, 64)
        im = cv.done(); T['sg_site' + k] = mix(im, plaster(128, 128, '#c9bda2', 151, .05, .04), np.clip(noise(128, 128, .8, 152) * .5 - .3, 0, .8))
    for k, a, b in (('red', '#b8392e', '#ece5d4'), ('blue', '#35618a', '#ece5d4'), ('orng', '#e2912c', '#f0b85c')):
        x = np.arange(64) // 16 % 2; T['aw_' + k] = np.where(x[None, :, None] == 0, rgb(a), rgb(b)) * np.linspace(1.05, .85, 64)[:, None, None]
    cv = Canvas(flat(128, 128, '#3b2a1d')); cv.rect(6, 6, 122, 122, '#d8b98a'); cv.oval(12, 12, 116, 116, '#2c2118'); cv.oval(16, 16, 112, 112, '#e2c592')
    for i in range(12):
        an = i * np.pi / 6; cv.line([(64 + 38 * np.sin(an), 64 - 38 * np.cos(an)), (64 + 45 * np.sin(an), 64 - 45 * np.cos(an))], '#2c2118', 4)
    cv.line([(64, 64), (64 - 20, 64 - 18)], '#2c2118', 5); cv.line([(64, 64), (64 + 12, 64 - 36)], '#2c2118', 3.4); T['ob_clock'] = cv.done()
    # Cars: a side, a front and a back, for a body of 176 x 72 x 56
    for k, c in dict(red='#8d2a24', white='#d5d4cd', blue='#2f4f74').items():
        T['cr_' + k] = tint(flat(32, 32, c), noise(32, 32, 1.1, 160), .03)
    cv = Canvas(flat(32, 128, '#20242a')); glass(cv, 4, 3, 124, 30, 5, '#a9bfcc', '#2e3a44'); cv.rect(60, 0, 66, 32, '#17191b'); T['cr_glass'] = cv.done()
    cv = Canvas(flat(32, 64, '#26282b')); cv.rect(3, 8, 17, 22, '#f3efd8'); cv.rect(47, 8, 61, 22, '#f3efd8'); cv.rect(20, 10, 44, 20, '#101113'); cv.rect(21, 23, 43, 31, '#e8e6dc'); cv.text(32, 27, 'LTU 016', '#16181a', 7, FONT_NARROW); T['cr_front'] = cv.done()
    cv = Canvas(flat(32, 32, '#141516')); cv.oval(1, 1, 31, 31, '#1b1c1d'); cv.oval(7, 7, 25, 25, '#9a9c9e'); cv.oval(13, 13, 19, 19, '#4d4f52'); T['cr_wheel'] = cv.done()
    w = flat(128, 128, '#3e6e7c'); w = tint(w, noise(128, 128, 1.6, 170), .13); T['!water'] = mix(w, flat(128, 128, '#a9cfd2'), np.clip(noise(128, 128, 1, 171) - 1.1, 0, .6))
    T['lt_warm'] = flat(32, 32, '#ffe2a6'); T['lt_white'] = flat(32, 32, '#f4f6ff'); T['lt_pink'] = flat(32, 32, '#ff9ccb')
    T['gl_dark'] = T['cr_glass'] * .9
    cv = Canvas(flat(192, 128, '#2a2d30'))
    for i in range(4):
        for j in range(6): glass(cv, 3 + i * 31.5, 3 + j * 31.5, 31 + i * 31.5, 31 + j * 31.5, i * 7 + j, '#b9c6c4', '#4f6260')
    T['gl_factory'] = cv.done()
    tr = tint(flat(64, 128, '#3b3a38'), noise(64, 128, .8, 180), .08); tr[20:24] = tr[40:44] = rgb('#a09b93'); T['ob_rail'] = tr


def see_through():
    def leafs(name, palette, seed, n=3600, size=256):
        """A round crown made of many small leaves, darker at the bottom and inside."""
        r = np.random.default_rng(seed); cv = Image.new('RGBA', (size * 2, size * 2)); d = ImageDraw.Draw(cv); m = size
        d.rectangle([m - 11, m * 1.5, m + 11, m * 2], fill=(74, 58, 44, 255)); d.rectangle([m + 3, m * 1.5, m + 11, m * 2], fill=(52, 40, 31, 255))
        for a in np.linspace(-.9, .9, 7): d.line([(m, m * 1.62), (m + np.sin(a) * m * .5, m * 1.5 - np.cos(a) * m * .6)], fill=(66, 52, 40, 255), width=7)
        blobs = [(m + np.clip(r.normal(0, .3), -.55, .55) * m * .95, m * .82 + np.clip(r.normal(0, .3), -.52, .52) * m, r.uniform(.17, .33) * m) for _ in range(26)]
        pts = []
        for _ in range(n):
            bx, by, br = blobs[r.integers(len(blobs))]; an, q = r.uniform(0, 6.28), br * r.random() ** .5
            x, y = bx + np.cos(an) * q, by + np.sin(an) * q
            if 8 < x < size * 2 - 8 and 8 < y < m * 1.7: pts.append((x, y, (x - bx) * -.3 + (by - y) * .9, br))
        for x, y, up, br in pts:
            c = rgb(palette[r.integers(len(palette))]) * (1 + .38 * up / br) * (1.08 - .34 * y / (m * 1.7)) * r.uniform(.82, 1.14); s = r.uniform(5, 10); a = r.uniform(0, 3.14)
            q = [(x + np.cos(a) * s, y + np.sin(a) * s), (x + np.cos(a + 1.57) * s * .55, y + np.sin(a + 1.57) * s * .55), (x - np.cos(a) * s, y - np.sin(a) * s), (x - np.cos(a + 1.57) * s * .55, y - np.sin(a + 1.57) * s * .55)]
            d.polygon(q, fill=hexc(c) + (255,))
        a = np.asarray(cv.resize((size, size), Image.BOX)).astype(float) / 255; T[name] = (a[..., :3] / np.maximum(a[..., 3:], .01), a[..., 3] < .5)
    leafs('{tr_green', ['#4c7030', '#5d8238', '#3c5c28', '#6f9142'], 1); leafs('{tr_gold', ['#d39a2c', '#b9731f', '#e0b244', '#9c5a1c', '#8a8a34'], 2); leafs('{tr_dark', ['#3c5a2e', '#47682f', '#2f4a26'], 3)
    cv = Image.new('RGBA', (256, 512)); d = ImageDraw.Draw(cv); r = np.random.default_rng(9); d.rectangle([120, 440, 136, 512], fill=(70, 52, 38, 255))
    for i in range(2600):
        t = r.random() ** .75; y = 10 + t * 460; w = (8 + t * 108) * (.72 + .28 * ((t * 11) % 1)); x = 128 + r.uniform(-1, 1) * w; c = rgb(['#2c4a3a', '#37594a', '#243d30', '#48695c'][r.integers(4)]) * r.uniform(.8, 1.15) * (1.1 - .3 * abs(x - 100) / 128)
        d.line([(x, y), (x + (x - 128) * .1 + r.uniform(-4, 4), y + r.uniform(8, 20))], fill=hexc(c) + (255,), width=4)
    a = np.asarray(cv.resize((128, 256), Image.BOX)).astype(float) / 255; T['{tr_fir'] = (a[..., :3] / np.maximum(a[..., 3:], .01), a[..., 3] < .5)
    def holes(name, h, w, draw, c='#25282b'):
        im = Image.new('L', (w * 4, h * 4)); d = ImageDraw.Draw(im); draw(d); k = np.asarray(im.resize((w, h), Image.BOX)).astype(float) / 255
        T[name] = (tint(flat(h, w, c), noise(h, w, .7, 190), .1), k < .5)
    def rail(d):
        d.rectangle([0, 4, 256, 19], fill=255); d.rectangle([0, 228, 256, 243], fill=255)
        for x in range(0, 256, 32): d.rectangle([x + 12, 4, x + 19, 243], fill=255)
    holes('{rl_bars', 64, 64, rail)
    def orn(d):
        rail(d)
        for x in (0, 128): d.ellipse([x + 22, 84, x + 106, 168], outline=255, width=7)
    holes('{rl_orn', 64, 64, orn)
    def mesh(d):
        for k in range(-256, 512, 32): d.line([(k, 0), (k + 256, 256)], fill=255, width=5); d.line([(k + 256, 0), (k, 256)], fill=255, width=5)
    holes('{fn_mesh', 64, 64, mesh, '#8a8d8f')
    def grid(d):
        for k in range(0, 256, 64): d.rectangle([k, 0, k + 9, 256], fill=255); d.rectangle([0, k, 256, k + 9], fill=255)
    holes('{fn_grid', 64, 64, grid, '#2c3033')
    im = Image.new('RGBA', (512, 128)); d = ImageDraw.Draw(im); x = np.arange(512); y = 14 + 84 * (1 - (np.abs(x - 256) / 256) ** 2); d.line(list(zip(x.tolist(), y.tolist())), fill=(38, 34, 30, 255), width=5)
    for i in range(8, 512, 28): yy = float(y[i]); d.ellipse([i - 9, yy - 3, i + 9, yy + 15], fill=(255, 224, 150, 255))
    a = np.asarray(im.resize((256, 64), Image.BOX)).astype(float) / 255; T['{lt_string'] = (a[..., :3] / np.maximum(a[..., 3:], .01), a[..., 3] < .45)
    im = Image.new('RGBA', (512, 512)); d = ImageDraw.Draw(im); r = np.random.default_rng(12)
    for s in range(26):
        x, y = r.uniform(0, 512), 0.; L = r.uniform(140, 500)
        while y < L:
            x += r.normal(0, 5); y += 7
            for _ in range(3):
                px, py = x + r.normal(0, 13), y + r.normal(0, 7); k = r.uniform(5, 10)
                for ox in (-512, 0, 512): d.ellipse([px - k + ox, py - k * .7, px + k + ox, py + k * .7], fill=hexc(rgb(['#4a6b2c', '#3a5724', '#5f8035', '#7d8f3c'][r.integers(4)]) * r.uniform(.8, 1.15)) + (255,))
    a = np.asarray(im.resize((256, 256), Image.BOX)).astype(float) / 255; T['{pl_ivy'] = (a[..., :3] / np.maximum(a[..., 3:], .01), a[..., 3] < .5)


def special():
    for n, c in (('sky', '#5fa8e0'), ('aaatrigger', '#ffa000'), ('null', '#40ff40'), ('clip', '#ff40ff'), ('origin', '#00ffff'), ('hint', '#ffff00'), ('skip', '#ffff80'), ('black_hidden', '#000000')): T[n] = flat(32, 32, c)


def main(out):
    for f in (ground, walls, facades, shops, objects, see_through, special): f()
    for n in [n for n in T if n.startswith('fc_')]: T['fl' + n[2:]] = np.asarray(Image.fromarray((np.clip(T[n], 0, 1) * 255).astype('uint8')).resize((192, 144), Image.LANCZOS)).astype(float) / 255
    write_wad(out, T)
    return T


if __name__ == '__main__':
    out = sys.argv[1]; main(out); print(len(T), 'textures', os.path.getsize(out) // 1024, 'KB')
    if len(sys.argv) > 2:
        im = Image.new('RGB', (1560, 1500), '#335'); x = y = rowh = 0
        for n, t in T.items():
            a = t[0] if isinstance(t, tuple) else t
            p = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))
            if isinstance(t, tuple): p = Image.composite(Image.new('RGB', p.size, '#6a88a8'), p, Image.fromarray((t[1] * 255).astype('uint8')))
            p.thumbnail((170, 170)); 
            if x + p.width > 1560: x, y, rowh = 0, y + rowh + 12, 0
            im.paste(p, (x, y)); ImageDraw.Draw(im).text((x, y + p.height), n[:16], fill='white'); x += max(p.width, 60) + 4; rowh = max(rowh, p.height)
        im.save(sys.argv[2])
