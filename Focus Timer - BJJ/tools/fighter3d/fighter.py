"""
FightFocus 3D fighter, filmed as pixel art (Route B test).

The body is described with simple math shapes (capsules, ellipsoids) that melt
together. For every pixel we look straight into the scene, find the first
surface, and paint it with a small fixed palette plus a dark outline.
Poses are just joint positions; elbows and knees are solved automatically.

Units: 1 unit = 25 pixels. x = screen right, y = up, z = toward the viewer.
"""
import numpy as np

W, H, PX = 128, 160, 24.0
FLOOR_ROW = 156

RAMPS = {  # light -> dark
    "gi": ["#fcfcff", "#d5dff6", "#a3b6e3", "#6a7fbb"],
    "skin": ["#fba63c", "#f38f1c", "#bd6410", "#7d3e0b"],
    "belt": ["#2f62e8", "#1f4fd1", "#173fa8", "#102c78"],
    "hair": ["#8a8c96", "#4b4c56", "#26262d", "#0e0e12"],
}
RAMPS = {k: np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in v]) for k, v in RAMPS.items()}
INK = np.array([8, 8, 14])
v3 = lambda *a: np.array(a, float)
unit = lambda v: v / (np.linalg.norm(v) + 1e-9)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


class Cone:
    """Capsule with a different radius at each end."""
    def __init__(s, a, b, ra, rb):
        s.a, s.ab, s.ra, s.rb = a, b - a, ra, rb
        s.l2 = s.ab @ s.ab + 1e-9

    def t(s, p):
        return np.clip((p - s.a) @ s.ab / s.l2, 0, 1)

    def d(s, p):
        t = s.t(p)
        return np.linalg.norm(p - s.a - t[:, None] * s.ab, axis=1) - (s.ra + (s.rb - s.ra) * t)


class Ell:
    """Ellipsoid in a rotated frame (rows of R are its right/up/forward axes)."""
    def __init__(s, c, r, R=np.eye(3)):
        s.c, s.r, s.R = c, v3(*r), R

    def d(s, p):
        q = (p - s.c) @ s.R.T
        k0 = np.linalg.norm(q / s.r, axis=1)
        k1 = np.linalg.norm(q / s.r ** 2, axis=1)
        return k0 * (k0 - 1) / (k1 + 1e-6)


class Part:
    def __init__(s, name, mat, prims, k=0.12, folds=()):
        s.name, s.mat, s.prims, s.k, s.folds = name, mat, prims, k, folds

    def d(s, p):
        out = s.prims[0].d(p)
        for q in s.prims[1:]:
            out = smin(out, q.d(p), s.k)
        return out


def frame(up, right):
    up = unit(up); f = unit(np.cross(right, up)); return np.stack([np.cross(up, f), up, f])


def rot(yaw=0, pitch=0, roll=0):
    """Rows = right/up/forward. pitch>0 looks down."""
    cy, sy, cp, sp, cr, sr = [f(a) for a in (yaw, pitch, roll) for f in (np.cos, np.sin)]
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    P = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    Z = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return (Y @ P @ Z).T


def ik(a, c, l1, l2, pole):
    """Where the elbow/knee goes. Pulls the hand/foot in if out of reach."""
    v = c - a; dist = np.linalg.norm(v); n = v / (dist + 1e-9)
    dist = min(dist, (l1 + l2) * 0.995); c = a + n * dist
    x = (l1 ** 2 - l2 ** 2 + dist ** 2) / (2 * dist)
    h = np.sqrt(max(l1 ** 2 - x ** 2, 0))
    side = unit(pole - n * (pole @ n))
    return a + n * x + side * h, c


HAIR = []
_r = np.random.RandomState(4)
for i in range(30):                                   # crown spikes
    a = i * 2.39996; e = 0.12 + 1.25 * (i / 30)
    d = v3(np.cos(a) * np.cos(e), np.sin(e), np.sin(a) * np.cos(e) - .12)
    HAIR.append((d, unit(d + v3(.18, .28, 0) + _r.normal(0, .17, 3)), .36 + .14 * _r.rand(), .21))
for x in (-.52, -.34, -.16, .03, .21, .38, .54):       # fringe
    HAIR.append((v3(x * 1.15, .74, .70), unit(v3(x * .7 + .15, -1, .42)), .27 + .13 * _r.rand(), .15))
for sgn in (-1, 1):                                   # sideburns
    HAIR.append((v3(sgn * .98, .22, .20), unit(v3(sgn * .10, -1, .1)), .30, .12))

EYE = ["KKK.....", ".KKKKK..", "...KKKKK", ".KKKKKK.", ".WWKKKW.", ".WWKKKW.", ".wWKKKW.", "..dddd.."]
MOUTH = {"calm": ["mmmmmm", ".dddd."], "grin": ["KKKKKKK", "WWWWWWW", ".rrrrr.", "..ddd.."]}
STAMP = {"K": INK, "W": [250, 250, 255], "w": [190, 205, 240], "d": RAMPS["skin"][2], "m": RAMPS["skin"][3], "r": [150, 40, 30]}


def build(pose):
    """pose -> list of Parts plus frames the painter needs."""
    P, C = pose["pelvis"], pose["chest"]
    T = frame(C - P, rot(pose.get("twist", 0))[0]); R, U, F = T
    hipR = rot(pose.get("hip", 0))[0]
    parts = []
    L = np.linalg.norm(C - P)
    parts.append(Part("torso", "gi", [
        Ell(P + U * L * .74, (.70, .52, .44), T), Ell(P + U * L * .40, (.60, .55, .42), T),
        Ell(P - U * .10, (.64, .42, .47), T), Ell(P - U * .34, (.70, .30, .52), T),
        Cone(C - R * .62 - U * .10, C + R * .62 - U * .10, .27, .27)], .22))
    neck = C + U * .12
    HR = rot(pose.get("hyaw", 0), pose.get("hpitch", 0), pose.get("hroll", 0))
    hc = pose["head"]
    parts.append(Part("neck", "skin", [Cone(neck, hc - HR[1] * .3, .24, .24)]))
    parts.append(Part("head", "skin", [
        Ell(hc, (.66, .66, .62), HR), Ell(hc - HR[1] * .36 + HR[2] * .10, (.46, .42, .48), HR),
        Ell(hc - HR[0] * .70 - HR[1] * .10, (.13, .20, .12), HR),
        Ell(hc + HR[0] * .70 - HR[1] * .10, (.13, .20, .12), HR)], .10))
    lag = pose.get("hairlag", v3(0, 0, 0))
    hair = [Ell(hc + HR[1] * .20 - HR[2] * .10, (.74, .60, .66), HR)]
    for base, d, ln, r in HAIR:
        b = hc + (base * v3(.70, .66, .64) + v3(0, .16, -.04)) @ HR
        hair.append(Cone(b, b + (d @ HR) * ln + lag * ln, r, .03))
    parts.append(Part("hair", "hair", hair, .05))

    for s, sg in (("L", -1), ("R", 1)):
        sh = C + R * sg * .66 - U * .10
        el, hand = ik(sh, pose["hand" + s], .92, .98, pose.get("elbow" + s, v3(sg, -.5, -.5)))
        fa = unit(hand - el)
        parts.append(Part("arm" + s, "gi", [Cone(sh, el, .31, .31), Cone(el, hand - fa * .20, .30, .34)], .12,
                          folds=[(sh, el, 1), (el, hand, 2)]))
        op = pose.get("open" + s, 0)
        palm = hand + fa * .06
        pr = [Ell(palm, (.27, .26, .25)), Cone(hand - fa * .3, palm, .15, .16)]
        side = unit(np.cross(fa, v3(0, 0, 1)) + v3(1e-3, 0, 0))
        if op > .4:
            for j, o in enumerate((-.16, -.055, .055, .16)):
                pr.append(Cone(palm + side * o, palm + side * o * 2.1 + fa * .44 + v3(0, 0, .10), .09, .075))
            pr.append(Cone(palm, palm - side * sg * .30 * np.sign(side[0] + 1e-6) + fa * .10, .08, .06))
        else:
            pr.append(Ell(palm + fa * .08 + v3(0, 0, .06), (.28, .25, .24)))
        parts.append(Part("hand" + s, "skin", pr, .04))

        hp = P + hipR * sg * .34 - U * .22
        kn, an = ik(hp, pose["foot" + s] + v3(0, .32, 0), 1.02, 1.02, pose.get("knee" + s, v3(sg * .35, 0, 1)))
        sd = unit(an - kn)
        parts.append(Part("leg" + s, "gi", [Cone(hp, kn, .42, .37), Cone(kn, an - sd * .06, .36, .37)], .12,
                          folds=[(hp, kn, 3), (kn, an, 4)]))
        toe = unit(pose.get("toe" + s, v3(sg * .45, 0, 1)))
        heel = an + v3(0, -.17, 0); tr = unit(np.cross(v3(0, 1, 0), toe))
        ft = [Cone(an, heel, .17, .17), Cone(heel, heel + toe * .42, .17, .15)]
        ft += [Cone(heel + toe * .40 + tr * o, heel + toe * .56 + tr * o * 1.25, .075, .07) for o in (-.17, -.06, .05, .16)]
        parts.append(Part("foot" + s, "skin", ft, .05))

    bc = P + U * .20
    ring = [Cone(bc + (R * np.cos(a) * .59 + F * np.sin(a) * .43), bc + (R * np.cos(a + .42) * .59 + F * np.sin(a + .42) * .43), .115, .115)
            for a in np.arange(0, 6.28, .42)]
    parts.append(Part("belt", "belt", ring, .05))
    k = bc + F * .55
    parts.append(Part("knot", "belt", [Ell(k, (.17, .15, .13), T)]))
    sw = pose.get("tail", v3(0, 0, 0))
    for sg, ln in ((-1, .66), (1, .60)):
        m = k + R * sg * .20 - U * .22 + F * .05
        e = m + unit(v3(sg * .16, -1, .10) + sw) * ln * .7
        parts.append(Part(f"tail{sg}", "belt", [Cone(k + R * sg * .08, m, .10, .105), Cone(m, e, .105, .11)], .04))
    return parts, dict(T=T, C=C, P=P, L=L, HR=HR, hc=hc)


def render(pose):
    parts, fr = build(pose)
    tilt = .10                                       # camera looks slightly down
    ct, st = np.cos(tilt), np.sin(tilt)
    ys, xs = np.mgrid[0:H, 0:W]
    sx = (xs.ravel() + .5 - W / 2) / PX; sy = (FLOOR_ROW - ys.ravel() - .5) / PX
    dirv = v3(0, -st, -ct); upv = v3(0, ct, -st)
    o = sx[:, None] * v3(1, 0, 0) + sy[:, None] * upv - dirv * 4
    n = len(sx); t = np.zeros(n); alive = np.ones(n, bool); hit = np.zeros(n, bool)
    for _ in range(70):
        idx = np.where(alive)[0]
        if not len(idx): break
        d = np.min([q.d(o[idx] + t[idx, None] * dirv) for q in parts], axis=0)
        h = d < .006
        hit[idx[h]] = True; alive[idx[h]] = False
        t[idx] += np.where(h, 0, np.maximum(d * .85, .004))
        alive[idx[t[idx] > 9]] = False
    ii = np.where(hit)[0]; p = o[ii] + t[ii, None] * dirv
    D = np.array([q.d(p) for q in parts]); pid = D.argmin(0)
    N = np.zeros_like(p)
    for j, q in enumerate(parts):
        m = pid == j
        if m.any():
            for ax in range(3):
                e = np.zeros(3); e[ax] = .03
                N[m, ax] = q.d(p[m] + e) - q.d(p[m] - e)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    lit = N @ unit(v3(-.45, .75, .75))
    col = np.zeros((len(ii), 3), int)
    q = (p - fr["P"]) @ fr["T"].T                    # torso-local coordinates
    names = [x.name for x in parts]
    line = np.zeros(len(ii), bool)
    for j, part in enumerate(parts):
        m = pid == j
        if not m.any(): continue
        s = lit[m].copy(); mat = np.full(m.sum(), part.mat, object); pm = p[m]
        if part.mat == "gi":
            s += .06
            for a, b, seed in part.folds:            # cloth folds bunch up near the joints
                ab = b - a; h = (pm - a) @ ab / (ab @ ab); rr = pm - a - h[:, None] * ab
                near = (h > -.1) & (h < 1.1)
                s -= near * (.20 + .28 * np.abs(h - .5)) * np.maximum(0, np.sin(h * 15 + rr[:, 0] * 7 + seed * 1.7)) ** 2
        if part.name == "torso":
            x, y = q[m, 0], q[m, 1] - fr["L"]
            v = np.maximum(0, (y + .62) * .36)       # neck opening
            skin = (np.abs(x - .0) < v) & (q[m, 2] > 0)
            mat[skin] = "skin"; s[skin] -= .12
            front = q[m, 2] > 0
            e1 = np.abs(x) - v
            lap = front & (y > -.62) & (e1 > 0) & (e1 < .20)
            s[lap] += .25
            edge = front & (y > -.62) & (np.abs(e1 - .22) < .025); s[edge] -= .55
            cross = front & (y <= -.62) & (y > -1.45)
            u = x + (y + .62) * .55                  # left side wraps over the right
            s[cross & (np.abs(u + .02) < .03)] -= .9; s[cross & (np.abs(u - .20) < .025)] -= .5
            s -= front * (y < -.8) * .22 * np.maximum(0, np.sin(x * 9 - y * 11)) ** 3
        if part.mat == "hair":
            hl = (pm - fr["hc"]) @ fr["HR"].T
            s = s * .75 - .30 + .55 * (np.sin(hl[:, 0] * 17 + hl[:, 1] * 6) > .55) * (hl[:, 1] > .25) * (hl[:, 1] < .75) * (hl[:, 2] > -.2)
        if part.name == 'head': s = .30 + s * .45
        lev = np.select([s > .62, s > .30, s > -.02], [0, 1, 2], 3)
        if part.mat == "belt": lev = np.clip(lev, 0, 2)
        c = np.zeros((m.sum(), 3), int)
        for mt in set(mat): c[mat == mt] = RAMPS[mt][lev[mat == mt]]
        col[m] = c
    # ---- to image, outlines, face
    img = np.zeros((H * W, 4), np.uint8); img[ii, :3] = col; img[ii, 3] = 255
    img = img.reshape(H, W, 4)
    Z = np.full(H * W, 99.); Z[ii] = t[ii]; Z = Z.reshape(H, W)
    I = np.full(H * W, -1); I[ii] = pid; I = I.reshape(H, W)
    mats = np.array([x.mat for x in parts] + ["none"], object)
    out = img.copy()
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        Z2, I2 = np.roll(Z, (dy, dx), (0, 1)), np.roll(I, (dy, dx), (0, 1))
        if dy: I2[0 if dy > 0 else -1] = -1
        else: I2[:, 0 if dx > 0 else -1] = -1
        behind = (I != I2) & (Z > Z2 + .02) & (I2 >= 0)       # draw ink on the farther side
        gap = Z - Z2
        same = mats[I] == mats[I2]
        ink = behind & ((I < 0) | (gap > np.where(same, .16, .05)))
        out[ink] = [*INK, 255]
    hd = names.index("head")
    face = (I == hd)
    HRm, hc = fr["HR"], fr["hc"]
    def proj(l):
        w = hc + v3(*l) @ HRm
        return int(np.floor(w[0] * PX + W / 2)), int(np.floor(FLOOR_ROW - (w @ upv) * PX))
    def stamp(rows, cx, cy, flip=False):
        for r, row in enumerate(rows):
            if flip: row = row[::-1]
            for c, ch in enumerate(row):
                X, Y = cx + c, cy + r
                if ch != "." and 0 <= X < W and 0 <= Y < H and face[Y, X]: out[Y, X, :3] = STAMP[ch]
    if HRm[2] @ -dirv > .15:
        ey = EYE if not pose.get("blink") else [".......", ".......", "KK.....", "..KKKK.", "......."]
        x, y = proj((-.30, -.17, .56)); stamp(ey, x - 4, y - 4)
        x, y = proj((.30, -.17, .56)); stamp(ey, x - 3, y - 4, True)
        x, y = proj((0, -.36, .62)); stamp(["d"], x, y)
        mo = MOUTH[pose.get("mouth", "calm")]
        x, y = proj((0, -.52, .55)); stamp(mo, x - len(mo[0]) // 2, y)
    return out


# ------------------------------------------------------------------ the move
SHOOT = dict(  # low stance, hands out, right knee down
    pelvis=v3(.05, 1.28, 0), chest=v3(0, 2.62, .62), head=v3(0, 3.42, .92), hpitch=.12,
    handL=v3(-1.45, 2.05, 1.35), handR=v3(1.45, 2.05, 1.35), openL=1, openR=1,
    elbowL=v3(-1, .2, -.4), elbowR=v3(1, .2, -.4),
    footL=v3(-.62, 0, .75), footR=v3(.85, 0, -.95), kneeL=v3(-.4, .5, 1), kneeR=v3(.6, .05, .8),
    toeL=v3(-.3, 0, 1), toeR=v3(.4, 0, 1))
LOAD = dict(SHOOT, pelvis=v3(.03, 1.08, 0), chest=v3(-.05, 2.30, .75), head=v3(-.05, 3.02, 1.1), hpitch=.30,
            handL=v3(-1.15, 1.55, 1.3), handR=v3(1.15, 1.55, 1.3))
STAND = dict(
    pelvis=v3(0, 2.32, 0), chest=v3(0, 3.92, .05), head=v3(0, 4.88, .12), hpitch=0.,
    handL=v3(-1.05, 2.55, .75), handR=v3(1.05, 2.75, .8), openL=0, openR=0,
    elbowL=v3(-1, -.3, -.6), elbowR=v3(1, -.3, -.6),
    footL=v3(-.66, 0, .2), footR=v3(.66, 0, -.1), kneeL=v3(-.3, 0, 1), kneeR=v3(.3, 0, 1),
    toeL=v3(-.45, 0, 1), toeR=v3(.45, 0, 1))
WIND = dict(STAND, pelvis=v3(0, 2.16, 0), chest=v3(.06, 3.70, .12), head=v3(.08, 4.62, .22), hpitch=.12, twist=-.30, hyaw=-.12,
            handL=v3(-.72, 2.95, .85), handR=v3(.95, 2.55, .55))
FIST = dict(STAND, pelvis=v3(-.04, 2.38, 0), chest=v3(-.06, 4.00, 0), head=v3(-.14, 4.93, .08), hpitch=-.12, hroll=.07, twist=.22,
            handL=v3(-.92, 2.95, .62), handR=v3(.98, 5.72, .25), elbowR=v3(1, .1, .3), elbowL=v3(-1, -.4, -.5), mouth="grin")
OVER = dict(FIST, pelvis=v3(-.05, 2.44, 0), chest=v3(-.08, 4.10, 0), head=v3(-.18, 5.02, .06), handR=v3(1.0, 5.86, .2))
KEYS = [(0, SHOOT), (2, LOAD), (6, STAND), (8, WIND), (11, OVER), (13, FIST), (15, FIST)]
VEC = ("pelvis", "chest", "head", "handL", "handR", "footL", "footR", "elbowL", "elbowR", "kneeL", "kneeR", "toeL", "toeR")


def at(f):
    for (fa, a), (fb, b) in zip(KEYS, KEYS[1:]):
        if fa <= f <= fb:
            u = (f - fa) / (fb - fa); u = u * u * (3 - 2 * u)
            g = lambda k: a.get(k, 0.) * (1 - u) + b.get(k, 0.) * u
            out = {k: g(k) for k in VEC + ("hpitch", "hyaw", "hroll", "twist", "hip", "openL", "openR")}
            for s in "LR":                           # lift a foot while it travels
                out["foot" + s] = out["foot" + s] + v3(0, .22 * np.sin(np.pi * u) * min(1, np.linalg.norm(a["foot" + s] - b["foot" + s])), 0)
            out["mouth"] = (b if u > .5 else a).get("mouth", "calm")
            return out


def move(n=16):
    frames, prev = [], None
    tail = v3(0, 0, 0)
    for f in range(n):
        p = at(f); vel = (p["pelvis"] - prev) if prev is not None else v3(0, 0, 0); prev = p["pelvis"]
        tail = tail * .45 - vel * 1.5                # belt and hair trail behind the body
        p["tail"] = tail; p["hairlag"] = np.clip(tail * .6, -.5, .5)
        frames.append(render(p))
    return frames


if __name__ == "__main__":
    import sys, time
    from pathlib import Path
    from PIL import Image
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    t0 = time.time(); fs = move()
    Image.fromarray(np.concatenate(fs, 1)).save(out / "routeB.png", optimize=True)
    pick = [0, 2, 4, 6, 8, 10, 11, 15]
    sheet = Image.new("RGB", (4 * 384, 2 * 480), (90, 110, 150))
    for i, k in enumerate(pick):
        im = Image.fromarray(fs[k]).resize((384, 480), 0); sheet.paste(im, (i % 4 * 384, i // 4 * 480), im)
    sheet.save(out / "contact.png"); print(f"{len(fs)} frames, {time.time() - t0:.1f}s")
