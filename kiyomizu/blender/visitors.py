"""Five visitors, each near and far, with a walking cycle -> models/visitors.glb. The page bakes the cycle into a texture and draws them instanced.
Garments marked with tint() are pale here and dyed per person by the page.
blender -b --python visitors.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people
from people import *

SKINS, HAIRS, PALE, DIM = ['#e3b794', '#dcae88', '#eac3a2'], ['#1d1613', '#3a271c', '#4a3526', '#8c8680'], '#e2e2e2', '#b4b4b4'
torso = lambda p: (lambda k: {'hips': 1 - k, 'chest': k})(sm(.98, 1.16, p[1]))
half = lambda p: sm(-.07, .07, p[0])


def skirt(p):
    """Hem follows both legs, the waist the hips."""
    a, h, k = half(p), sm(.55, .9, p[1]), sm(.5, .3, p[1])
    return {'hips': h, 'thigh.L': (1 - h) * (1 - k) * a, 'thigh.R': (1 - h) * (1 - k) * (1 - a), 'shin.L': (1 - h) * k * a, 'shin.R': (1 - h) * k * (1 - a)}


def legs(col, shoe='#3a3029', r=1.0, bare=None):
    """Trousers, or bare legs / tights up to the height `bare`."""
    for s, S in ((-1, 'R'), (1, 'L')):
        def w(p, S=S): k = sm(.56, .44, p[1]); h = sm(.80, .92, p[1]); return {'hips': h * .6, 'thigh.' + S: (1 - k) * (1 - h * .6), 'shin.' + S: k}
        loft([((s * x, y, z), q * r, q * r * 1.06) for y, x, q, z in ((.085, .1, .056, -.01), (.3, .098, .062, -.012), (.42, .096, .064, -.004), (.52, .095, .07, .004), (.7, .09, .082, .002), (.82, .084, .09, 0), (.9, .078, .088, 0))], 12, w, col)
        people.tint(0, loft, [((s * .102, y, z), rx, rz, c) for y, rx, rz, z, c in ((0, .046, .128, .036, '#e6e2d8'), (.024, .052, .134, .036, '#e6e2d8'), (.028, .048, .13, .036, shoe), (.06, .047, .115, .026, shoe), (.1, .044, .068, -.008, shoe), (.125, .044, .058, -.012, shoe))], 12, one('foot.' + S), shoe, 2.5)


def arms(col, skin, cuff=.875, r=1.0):
    for s, S in ((-1, 'R'), (1, 'L')):
        def w(p, S=S): k = sm(1.17, 1.07, p[1]); h = sm(1.34, 1.43, p[1]); return {'chest': h * .55, 'arm.' + S: (1 - k) * (1 - h * .55), 'fore.' + S: k}
        A = lambda y: s * (.196 + (1.4 - y) * .115)
        ys = [(y, q, z, o) for y, q, z, o in ((cuff, .041, .011, 0), (1.0, .042, .004, 0), (1.1, .046, 0, 0), (1.2, .05, 0, 0), (1.3, .054, 0, .004), (1.36, .056, 0, .012), (1.4, .052, 0, .026), (1.425, .036, 0, .046), (1.436, .012, 0, .06)) if y >= cuff]
        people.tint(1, loft, [((A(y) - s * o, y, z), q * r, q * r * 1.08) for y, q, z, o in ys], 10, w, col)
        if cuff > .9: loft([((A(y), y, .008), q, q) for y, q in ((.86, .027), (1.0, .034), (1.1, .038), (cuff + .02, .04))], 8, w, skin)
        ball((A(.83), .835, .016), .028, .058, .04, one('fore.' + S), skin, 8, 6)


def top(rings, col=PALE, ex=2.3): people.tint(1, loft, [((0, y, z), rx, rz, *c) for y, rx, rz, z, *c in rings], 20, torso, col, ex)


JACKET = ((.86, .17, .12, 0), (.865, .19, .137, 0), (.98, .18, .128, 0), (1.08, .172, .122, 0), (1.18, .182, .126, .004), (1.28, .19, .13, .006), (1.35, .186, .122, .002), (1.405, .16, .104, -.004), (1.445, .105, .082, -.01), (1.5, .062, .062, -.004), (1.505, .05, .05, -.004))
SLIM = tuple((y, rx * .9, rz * .94, z) for y, rx, rz, z in JACKET)


def head(skin, hair, style):
    h = one('head')
    loft([((0, 1.46, -.006), .044, .045), ((0, 1.53, 0), .042, .044), ((0, 1.56, .006), .044, .05)], 10, lambda p: (lambda k: {'chest': 1 - k, 'head': k})(sm(1.46, 1.53, p[1])), skin)
    loft([((0, y, z), rx, rz) for y, rx, rz, z in ((1.512, .018, .02, .045), (1.522, .038, .045, .034), (1.545, .058, .068, .022), (1.58, .076, .086, .01), (1.625, .085, .097, .002), (1.675, .087, .098, 0), (1.72, .076, .086, -.002), (1.75, .045, .05, -.002))], 16, h, skin)
    ball((0, 1.612, .1), .0095, .017, .0135, h, skin, 6, 4); ball((0, 1.573, .09), .016, .0035, .005, h, '#b0604e', 6, 3)
    for s in (-1, 1): ball((s * .033, 1.632, .092), .0085, .012, .006, h, '#1c1512', 6, 4); ball((s * .034, 1.66, .0905), .016, .0035, .006, h, hair, 6, 3); ball((s * .09, 1.62, -.002), .012, .026, .018, h, skin, 6, 4);
    ball((0, 1.712, .026), .089, .038, .08, h, hair, 14, 6)                                       # fringe
    low = {'short': 1.56, 'bob': 1.5, 'long': 1.3, 'bun': 1.55}[style]; w = (lambda p: (lambda k: {'chest': 1 - k, 'head': k})(sm(1.36, 1.56, p[1])))
    back = [((0, y, -.05 - (.03 if y < 1.5 else 0)), .085, .045) for y in (low + .01, (low + 1.56) / 2)] if low < 1.54 else []
    loft([((0, low, -.06 - (.03 if low < 1.5 else 0)), .05, .025), *back, ((0, 1.6, -.034), .096, .08), ((0, 1.66, -.02), .099, .097), ((0, 1.715, -.008), .092, .102), ((0, 1.757, -.006), .062, .068), ((0, 1.77, -.006), .02, .02)], 16, w, hair)
    if style == 'bun': ball((0, 1.72, -.13), .05, .05, .05, h, hair, 10, 7)


def pack(col):
    loft([((0, y, -.195), rx, rz) for y, rx, rz in ((1.0, .1, .05), (1.015, .128, .07), (1.1, .136, .08), (1.28, .132, .076), (1.37, .118, .066), (1.41, .07, .04))], 14, one('chest'), col, 4)
    for s in (-1, 1): strap([(s * x, y, z) for x, y, z in ((.15, 1.07, 0), (.14, 1.1, .1), (.112, 1.28, .143), (.106, 1.36, .13), (.104, 1.445, 0), (.11, 1.36, -.15))], .02, .009, col)


def bag(col, side=1, y=.86):
    loft([((side * .235, y + h, .02), rx, rz) for h, rx, rz in ((-.13, .03, .1), (-.12, .045, .125), (.05, .042, .12), (.09, .03, .1))], 12, one('hips'), col, 4)
    strap([(side * .2, y + .08, .1), (side * .13, 1.1, .142), (side * .05, 1.24, .155), (-side * .03, 1.36, .142), (-side * .075, 1.43, .09), (-side * .08, 1.44, -.02), (side * .05, 1.25, -.15), (side * .2, y + .08, -.08)], .014, .007, col)


def man(k): people.tint(2, legs, DIM); top(JACKET); arms(PALE, SKINS[k]); head(SKINS[k], HAIRS[k], 'short'); pack('#3c4450')


def photographer(k):
    people.tint(2, legs, DIM, '#8a8f96'); top(JACKET); arms(PALE, SKINS[k], 1.13, 1.12); head(SKINS[k], HAIRS[k], 'short'); h = one('head')
    loft([((0, y, z), rx, rz) for y, rx, rz, z in ((1.69, .1, .108, -.004), (1.74, .096, .104, -.006), (1.785, .07, .076, -.008), (1.795, .02, .02, -.008))], 16, h, '#39424e'); ball((0, 1.7, .12), .075, .01, .07, h, '#39424e', 10, 4)
    loft([((0, y, .16), .06, .03) for y in (1.1, 1.18)], 10, one('chest'), '#26282b', 5); ball((0, 1.14, .2), .03, .03, .035, one('chest'), '#1a1b1d', 10, 5); strap([(.05, 1.18, .15), (.1, 1.4, .1), (.05, 1.47, -.06), (-.05, 1.47, -.06), (-.1, 1.4, .1), (-.05, 1.18, .15)], .01, .006, '#26282b')


def coat(k):
    legs('#3b3535', '#4a3226', .86)
    people.tint(1, loft, [((0, y, 0), rx, rz) for y, rx, rz in ((.5, .2, .16), (.51, .215, .175), (.7, .195, .155), (.88, .178, .132), (1.0, .162, .118))], 20, skirt, PALE, 2.2); top(SLIM[2:]); arms(PALE, SKINS[k], .875, .94); head(SKINS[k], HAIRS[k], 'long')
    loft([((0, y, 0), rx, rz) for y, rx, rz in ((.955, .15, .11), (.96, .178, .136), (1.01, .176, .134), (1.015, .15, .11))], 20, torso, '#4a3a34', 2.3)            # belt
    loft([((0, y, z), rx, rz) for y, rx, rz, z in ((1.43, .1, .09, 0), (1.45, .105, .1, .004), (1.49, .09, .088, .006), (1.52, .066, .07, .004))], 14, one('chest'), '#a64a3c'); bag('#7c5638', 1)


def kimono(k):
    for s, S in ((-1, 'R'), (1, 'L')):                                                            # white tabi in red-thonged sandals
        loft([((s * .07, y, z), rx, rz, c) for y, rx, rz, z, c in ((0, .046, .125, .03, '#a8402e'), (.03, .047, .127, .03, '#a8402e'), (.032, .042, .112, .028, '#f1ede4'), (.065, .042, .098, .02, '#f1ede4'), (.11, .04, .055, -.01, '#f1ede4'), (.16, .04, .045, -.012, '#f1ede4'))], 10, one('foot.' + S), '#f1ede4', 2.6)
    people.tint(1, loft, [((0, y, 0), rx, rz) for y, rx, rz in ((.1, .13, .11), (.105, .155, .135), (.3, .158, .136), (.6, .172, .142), (.85, .178, .138), (.98, .165, .126), (1.02, .158, .122))], 20, skirt, PALE, 2.3)
    top(SLIM[3:-2]); loft([((0, y, 0), rx, rz) for y, rx, rz in ((.985, .15, .12), (.99, .172, .137), (1.08, .17, .135), (1.19, .175, .138), (1.195, .15, .12))], 20, torso, '#c8963c', 2.4)        # obi
    loft([((0, y, 0), rx, rz) for y, rx, rz in ((1.075, .172, .139), (1.08, .176, .142), (1.1, .176, .142), (1.105, .172, .139))], 20, torso, '#a8322c', 2.4)
    for s in (-1, 1): ball((s * .07, 1.14, -.165), .075, .06, .035, one('chest'), '#d8a94c', 10, 6)
    ball((0, 1.14, -.18), .03, .07, .04, one('chest'), '#a8322c', 8, 5)
    for s in (-1, 1): strap([(s * .095, 1.43, -.03), (s * .075, 1.4, .07), (s * .02, 1.28, .135), (-s * .03, 1.2, .14)], .014, .008, '#f4efe4')
    arms(PALE, SKINS[k], .9, 1.05)
    for s, S in ((-1, 'R'), (1, 'L')): people.tint(1, loft, [((s * x, y, .0), rx, rz) for y, x, rx, rz in ((.62, .262, .014, .07), (.63, .262, .022, .1), (.8, .258, .026, .115), (1.0, .246, .034, .1), (1.12, .232, .044, .07))], 10, one('fore.' + S), PALE, 3)   # hanging sleeves
    head(SKINS[k], HAIRS[k], 'bun'); ball((.05, 1.755, -.1), .03, .03, .022, one('head'), '#d84a5a', 8, 5); ball((.075, 1.73, -.09), .022, .022, .018, one('head'), '#f0d8dc', 8, 5)
    loft([((-.27, y, .03), r, r) for y, r in ((.66, .02), (.665, .05), (.73, .055), (.78, .02))], 10, one('fore.R'), '#b8485a')


def casual(k): people.tint(2, legs, DIM, '#d8d4cc', .95); top(SLIM); arms(PALE, SKINS[k], .875, .96); head(SKINS[k], HAIRS[k], 'bob'); bag('#d6cbb4', -1, .84)


obs = []
for i, (f, k) in enumerate(((man, 0), (photographer, 1), (coat, 1), (kimono, 0), (casual, 2))):
    for far in (False, True): people.FAR = far; people.start(); f(k); obs.append(finish(f'v{i + 1}_{"far" if far else "near"}', False))
shade(obs)
for o in obs: bind(o)
clip('walk', 30, gait(.44, .1, .8, .03, .42, .24, lambda a: -.01 - .018 * math.sin(a) ** 2)); clip('small', 30, gait(.2, .08, .42, .02, .16, .55, lambda a: -.006 - .006 * math.sin(a) ** 2))
export('visitors', [rig, *obs], export_animations=True, export_animation_mode='NLA_TRACKS', export_skins=True)
