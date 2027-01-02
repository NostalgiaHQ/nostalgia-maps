"""Three skies, computed: an afternoon with clouds, a dusk, and a sunset."""
import numpy as np
from texlib import noise, rgb, sky

N1, N2 = noise(1024, 1024, 1.75, 7), noise(1024, 1024, 1.3, 8)


def sample(n, u, v):
    u, v = u * 1024 % 1024, v * 1024 % 1024; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; i1, j1 = (i + 1) % 1024, (j + 1) % 1024
    return (n[j, i] * (1 - a) + n[j, i1] * a) * (1 - b) + (n[j1, i] * (1 - a) + n[j1, i1] * a) * b


def make(zen, mid, hor, sun, yaw, pitch, lit, dark, cover, glow):
    y, p = np.radians(yaw), np.radians(pitch); s = np.array([np.cos(y) * np.cos(p), np.sin(y) * np.cos(p), np.sin(p)])
    def f(d):
        z = np.clip(d[:, 2], 0, 1); a = (z ** .55)[:, None]; c = np.where(a < .5, rgb(hor) * (1 - a * 2) + rgb(mid) * a * 2, rgb(mid) * (2 - a * 2) + rgb(zen) * (a * 2 - 1)); k = np.clip(d @ s, 0, 1)
        c = c + rgb(sun) * (glow * k ** 6 * .5 + .55 * k ** 60 + 1.5 * (k > .9992))[:, None]
        u, v = d[:, 0] / (z + .12), d[:, 1] / (z + .12); n = sample(N1, u * .09, v * .09) + .32 * sample(N2, u * .21, v * .21); n2 = sample(N1, (u + s[0] * .35) * .09, (v + s[1] * .35) * .09) + .32 * sample(N2, u * .21 + .02, v * .21 + .02)
        m = np.clip((n - cover) * 1.5, 0, 1) * np.clip(z * 9, 0, 1); shade = np.clip(.5 + (n - n2) * .9 + .25 * k ** 3, 0, 1)[:, None]; cl = rgb(dark) * (1 - shade) + rgb(lit) * shade + rgb(sun) * (.35 * k ** 8)[:, None]
        c = c * (1 - m[:, None] * .93) + cl * m[:, None] * .93
        return c
    return f


SKIES = dict(siau_day=make('#3f74b4', '#7fa9d2', '#cfdbe2', '#fff3d6', 215, 42, '#ffffff', '#8f9cad', .35, .25),
             siau_dusk=make('#1f2c56', '#5a5488', '#f09a62', '#ffb066', 190, 5, '#f2a386', '#3b3a66', .5, .9),
             nost_eve=make('#3c5c94', '#c79a86', '#ffc476', '#ffd28a', 235, 28, '#ffdcae', '#8a6078', .45, .8))


def write(name, folder, size=512):
    sky(f'{folder}/{name}', size, SKIES[name])
