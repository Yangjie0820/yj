import math
from PIL import Image, ImageDraw

SS = 4
OUT = (26, 19, 22, 255)
OW = 1.7

SKIN      = (243, 205, 176, 255)
SKIN_DK   = (214, 163, 133, 255)
HAIR      = (23, 20, 26, 255)
HAIR_HI   = (63, 56, 70, 255)
SUIT      = (26, 25, 33, 255)
SUIT_DK   = (16, 15, 21, 255)
SUIT_HI   = (47, 45, 58, 255)
SHIRT     = (248, 243, 234, 255)
TIE       = (12, 12, 17, 255)
RED       = (219, 41, 58, 255)
RED_DK    = (158, 20, 36, 255)
GLOVE     = (20, 19, 24, 255)
GLASS     = (11, 11, 15, 255)
LENS      = (55, 70, 92, 255)
SILVER    = (208, 216, 227, 255)
SILVER_DK = (138, 148, 163, 255)


class Person:
    def __init__(self, w, h, height=205.0, pad=2.0):
        self.W, self.H, self.Hc, self.pad = w, h, height, pad
        self.img = Image.new("RGBA", (int(w * SS), int(h * SS)), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        H = height
        self.head_r  = 0.175 * H
        self.head_y  = 0.822 * H
        self.neck_y  = 0.690 * H
        self.sh_y    = 0.665 * H
        self.sh_w    = 0.145 * H
        self.hip_y   = 0.400 * H
        self.hip_w   = 0.078 * H
        self.hem_y   = 0.235 * H
        self.thigh   = 0.200 * H
        self.shin    = 0.178 * H
        self.upper   = 0.160 * H
        self.fore    = 0.150 * H
        self.root_dx = 0.0
        self.root_dy = 0.0
        self.body_rot = 0.0
        self.lean = 0.0

    def P(self, x, y):
        x += self.root_dx
        y += self.root_dy
        return ((self.W / 2 + x) * SS, (self.H - self.pad - y) * SS)

    def poly(self, pts, fill, ow=OW):
        p = [self.P(x, y) for x, y in pts]
        self.d.polygon(p, fill=fill)
        self.d.line(p + [p[0]], fill=OUT, width=max(1, int(ow * SS)), joint="curve")

    def limb(self, a, b, w, fill, ow=OW):
        A, B = self.P(*a), self.P(*b)
        r = w / 2.0 * SS
        self.d.line([A, B], fill=OUT, width=max(1, int((w + 2 * ow) * SS)))
        for c in (A, B):
            self.d.ellipse([c[0]-r-ow*SS, c[1]-r-ow*SS, c[0]+r+ow*SS, c[1]+r+ow*SS], fill=OUT)
        self.d.line([A, B], fill=fill, width=max(1, int(w * SS)))
        for c in (A, B):
            self.d.ellipse([c[0]-r, c[1]-r, c[0]+r, c[1]+r], fill=fill)

    def joint(self, p, ang, ln):
        a = math.radians(ang)
        return (p[0] + ln * math.sin(a), p[1] - ln * math.cos(a))

    def shoulder(self, side):
        off = math.sin(math.radians(self.lean)) * (self.sh_y - self.hip_y)
        return (off + side * self.sh_w, self.sh_y)

    def head_center(self):
        off = math.sin(math.radians(self.lean)) * (self.head_y - self.hip_y)
        return (off, self.head_y)

    def arm_points(self, side, sh_ang, el_ang):
        sh = self.shoulder(side)
        el = self.joint(sh, sh_ang, self.upper)
        wr = self.joint(el, el_ang, self.fore)
        return sh, el, wr

    def leg_points(self, side, hip_ang, knee_ang):
        hip = (side * self.hip_w, self.hip_y)
        kn = self.joint(hip, hip_ang, self.thigh)
        an = self.joint(kn, knee_ang, self.shin)
        return hip, kn, an

    def draw_leg(self, side, hip_ang, knee_ang):
        hip, kn, an = self.leg_points(side, hip_ang, knee_ang)
        self.limb(hip, kn, 0.100 * self.Hc, (39, 38, 50, 255))
        self.limb(kn, an, 0.088 * self.Hc, (31, 30, 41, 255))
        toe = (an[0] + 0.040 * self.Hc, an[1] + 0.008 * self.Hc)
        self.poly([(an[0]-0.024*self.Hc, an[1]+0.012*self.Hc), toe,
                   (toe[0]+0.004*self.Hc, toe[1]-0.030*self.Hc),
                   (an[0]+0.002*self.Hc, an[1]-0.030*self.Hc)], (17, 16, 21, 255))

    def coat_back(self, flare=0.0, lift=0.0):
        H = self.Hc
        sw = self.sh_w
        hem = self.hem_y + lift
        back = [(-sw*1.08, self.sh_y+0.01*H), (sw*1.08, self.sh_y+0.01*H),
                (sw*1.30+flare*0.16*H, hem+0.03*H), (0, hem-0.05*H),
                (-sw*1.30-flare*0.16*H, hem+0.03*H)]
        self.poly(back, SUIT_DK)
        red = [(-sw*0.86-flare*0.10*H, hem+0.055*H), (0, hem-0.005*H),
               (sw*0.86+flare*0.10*H, hem+0.055*H), (sw*0.6, hem+0.10*H), (0, hem+0.07*H),
               (-sw*0.6, hem+0.10*H)]
        self.poly(red, RED_DK, ow=OW*0.7)

    def draw_coat_front(self, flare=0.0, lift=0.0, open_amt=1.0):
        H = self.Hc
        sw = self.sh_w
        hem = self.hem_y + lift
        off = math.sin(math.radians(self.lean)) * (self.sh_y - self.hip_y)
        #  + 
        self.poly([(-0.075*H+off, self.sh_y-0.01*H), (0.075*H+off, self.sh_y-0.01*H),
                   (0.062*H, self.hip_y+0.02*H), (-0.062*H, self.hip_y+0.02*H)], SHIRT)
        tie_top = (off, self.sh_y - 0.012*H)
        self.poly([(tie_top[0]-0.019*H, tie_top[1]+0.005*H), (tie_top[0]+0.019*H, tie_top[1]+0.005*H),
                   (tie_top[0]+0.012*H, tie_top[1]-0.060*H), (tie_top[0]-0.012*H, tie_top[1]-0.060*H)], TIE)
        self.poly([(tie_top[0]-0.013*H, tie_top[1]-0.070*H), (tie_top[0]+0.013*H, tie_top[1]-0.070*H),
                   (tie_top[0]+0.021*H, tie_top[1]-0.130*H), (tie_top[0], tie_top[1]-0.160*H),
                   (tie_top[0]-0.021*H, tie_top[1]-0.130*H)], TIE)
        # 
        for k in range(2):
            cy = tie_top[1] - 0.105*H - k*0.035*H
            self.d.ellipse([self.P(off-0.004*H, cy+0.004*H)[0], self.P(off-0.004*H, cy+0.004*H)[1],
                            self.P(off+0.004*H, cy-0.004*H)[0], self.P(off+0.004*H, cy-0.004*H)[1]],
                           fill=OUT)
        for s in (-1, 1):
            inner_sh = s * 0.028 * H
            inner_waist = s * (0.042 + 0.022*open_amt) * H
            inner_hem = s * (0.075 + 0.055*open_amt) * H
            outer_sh = s * sw * 1.04 + off
            outer_hem = s * (sw*1.34 + flare*0.16*H)
            pts = [(outer_sh, self.sh_y+0.012*H), (inner_sh+off, self.sh_y+0.012*H),
                   (inner_waist+off, self.hip_y-0.02*H), (inner_hem, hem+0.005*H),
                   (outer_hem, hem+0.035*H)]
            self.poly(pts, SUIT)
            lin = [(inner_waist+off*0.5, self.hip_y-0.010*H),
                   (inner_hem, hem+0.005*H), (inner_hem - s*0.038*H, hem+0.022*H),
                   (inner_waist - s*0.024*H + off*0.5, self.hip_y-0.030*H)]
            self.poly(lin, RED, ow=OW*0.6)
            # 
            self.poly([(inner_hem, hem+0.010*H), (outer_hem, hem+0.040*H),
                       (outer_hem - s*0.006*H, hem+0.058*H), (inner_hem, hem+0.026*H)],
                      RED_DK, ow=OW*0.5)
            # 
            lap = [(s*0.026*H+off, self.neck_y+0.005*H), (s*0.112*H+off, self.sh_y-0.012*H),
                   (s*0.036*H+off, self.sh_y+0.052*H), (s*0.008*H+off, self.neck_y-0.018*H)]
            self.poly(lap, SUIT_HI, ow=OW*0.8)
        # 
        self.poly([(-0.070*H, self.hip_y+0.012*H), (0.070*H, self.hip_y+0.012*H),
                   (0.070*H, self.hip_y-0.010*H), (-0.070*H, self.hip_y-0.010*H)], SUIT_DK, ow=OW*0.7)

    def draw_neck_head(self, face='front', head_tilt=0.0):
        H = self.Hc
        hr = self.head_r
        hx, hy = self.head_center()
        # 
        self.limb((hx, self.neck_y-0.01*H), (hx, self.neck_y+0.022*H), 0.048*H, SKIN_DK)
        self.d.ellipse([self.P(hx-hr, hy+hr*1.02)[0], self.P(hx-hr, hy+hr*1.02)[1],
                        self.P(hx+hr, hy-hr*1.02)[0], self.P(hx+hr, hy-hr*1.02)[1]],
                       fill=SKIN, outline=OUT, width=int(OW*SS))
        # 
        self.d.arc([self.P(hx-hr*0.70, hy+hr*0.52)[0], self.P(hx-hr*0.70, hy+hr*0.52)[1],
                    self.P(hx+hr*0.70, hy-hr*0.30)[0], self.P(hx+hr*0.70, hy-hr*0.30)[1]],
                   205, 335, fill=SKIN_DK, width=int(1.5*SS))
        # 
        for s in (-1, 1):
            self.d.ellipse([self.P(hx+s*hr*0.98-0.012*H, hy+0.010*H)[0], self.P(hx+s*hr*0.98-0.012*H, hy+0.010*H)[1],
                            self.P(hx+s*hr*0.98+0.012*H, hy-0.030*H)[0], self.P(hx+s*hr*0.98+0.012*H, hy-0.030*H)[1]],
                           fill=SKIN, outline=OUT, width=int(1.2*SS))
        # ?+ 
        r = hr
        hair_pts = [
            (hx-r*1.02, hy-r*0.10), (hx-r*1.12, hy+r*0.40), (hx-r*0.95, hy+r*0.72),
            (hx-r*1.18, hy+r*1.02), (hx-r*0.80, hy+r*0.95), (hx-r*0.58, hy+r*1.30),
            (hx-r*0.28, hy+r*1.00), (hx-r*0.05, hy+r*1.42), (hx+r*0.18, hy+r*1.02),
            (hx+r*0.48, hy+r*1.32), (hx+r*0.55, hy+r*0.90), (hx+r*0.95, hy+r*1.10),
            (hx+r*0.90, hy+r*0.55), (hx+r*1.10, hy+r*0.25), (hx+r*1.02, hy-r*0.10),
            (hx+r*0.86, hy+r*0.10), (hx+r*0.70, hy+r*0.02), (hx+r*0.55, hy+r*0.16),
            (hx+r*0.30, hy+r*0.06), (hx+r*0.05, hy+r*0.20), (hx-r*0.25, hy+r*0.08),
            (hx-r*0.52, hy+r*0.20), (hx-r*0.78, hy+r*0.02), (hx-r*0.92, hy+r*0.12),
        ]
        self.poly(hair_pts, HAIR, ow=OW*1.15)
        # 
        for a, b in [((-0.55, 0.85), (-0.15, 1.10)), ((0.10, 1.00), (0.40, 1.15))]:
            self.d.line([self.P(hx+a[0]*r, hy+a[1]*r), self.P(hx+b[0]*r, hy+b[1]*r)],
                        fill=HAIR_HI, width=int(1.4*SS))
        # 
        self.draw_glasses(hx, hy, hr)
        self.d.line([self.P(hx+hr*0.10, hy-hr*0.20), self.P(hx+hr*0.14, hy-hr*0.30)],
                    fill=SKIN_DK, width=int(1.4*SS))
        self.d.line([self.P(hx+hr*0.02, hy-hr*0.50), self.P(hx+hr*0.34, hy-hr*0.55),
                     self.P(hx+hr*0.46, hy-hr*0.64)], fill=OUT, width=int(2.1*SS), joint="curve")

    def draw_glasses(self, hx, hy, hr):
        gw, gh, gap = hr*0.80, hr*0.52, hr*0.075
        for s in (-1, 1):
            cx = hx + s*(gw/2+gap)
            self.d.rounded_rectangle(
                [self.P(cx-gw/2, hy+gh/2)[0], self.P(cx-gw/2, hy+gh/2)[1],
                 self.P(cx+gw/2, hy-gh/2)[0], self.P(cx+gw/2, hy-gh/2)[1]],
                radius=5*SS, fill=GLASS, outline=OUT, width=int(1.2*SS))
            self.d.line([self.P(cx-gw*0.26, hy+gh*0.28), self.P(cx+gw*0.02, hy-gh*0.30)],
                        fill=LENS, width=int(3.2*SS))
        self.d.line([self.P(hx-gap, hy), self.P(hx+gap, hy)], fill=GLASS, width=int(3.2*SS))
        for s in (-1, 1):
            self.d.line([self.P(hx+s*(gw+gap), hy+gh*0.12), self.P(hx+s*hr*1.04, hy+gh*0.26)],
                        fill=GLASS, width=int(2.8*SS))

    def draw_hand(self, p, ang=0.0, r=0.034, cuff=False):
        H = self.Hc
        if cuff:
            a = math.radians(ang)
            d = (math.sin(a), -math.cos(a))
            c0 = (p[0] - d[0]*0.016*H, p[1] - d[1]*0.016*H)
            self.limb(c0, p, 0.058*H, SHIRT, ow=OW*0.8)
        rr = r * H
        self.d.ellipse([self.P(p[0]-rr, p[1]+rr)[0], self.P(p[0]-rr, p[1]+rr)[1],
                        self.P(p[0]+rr, p[1]-rr)[0], self.P(p[0]+rr, p[1]-rr)[1]],
                       fill=GLOVE, outline=OUT, width=int(1.5*SS))

    def draw_mic(self, hand, ang=-20):
        H = self.Hc
        a = math.radians(ang)
        d = (math.sin(a), -math.cos(a))
        base = (hand[0] - d[0]*0.008*H, hand[1] - d[1]*0.008*H)
        top  = (base[0] + d[0]*0.100*H, base[1] + d[1]*0.100*H)
        self.limb(base, top, 0.028*H, (23,23,29,255))
        hr = 0.032*H
        hc = (top[0] + d[0]*hr*0.5, top[1] + d[1]*hr*0.5)
        self.d.ellipse([self.P(hc[0]-hr, hc[1]+hr)[0], self.P(hc[0]-hr, hc[1]+hr)[1],
                        self.P(hc[0]+hr, hc[1]-hr)[0], self.P(hc[0]+hr, hc[1]-hr)[1]],
                       fill=SILVER, outline=OUT, width=int(1.5*SS))
        for k in (-0.45, 0.0, 0.45):
            self.d.line([self.P(hc[0]-hr*0.82, hc[1]+k*hr), self.P(hc[0]+hr*0.82, hc[1]+k*hr)],
                        fill=SILVER_DK, width=int(1.1*SS))
        for k in (-0.45, 0.0, 0.45):
            self.d.line([self.P(hc[0]+k*hr, hc[1]-hr*0.82), self.P(hc[0]+k*hr, hc[1]+hr*0.82)],
                        fill=SILVER_DK, width=int(1.1*SS))


    def draw_can(self, hand, ang=0):
        H = self.Hc
        cx, cy = hand[0] + 0.035*H, hand[1] + 0.015*H
        w, h = 0.105*H, 0.080*H
        self.d.rounded_rectangle([self.P(cx-w/2, cy+h/2)[0], self.P(cx-w/2, cy+h/2)[1],
                                  self.P(cx+w/2, cy-h/2)[0], self.P(cx+w/2, cy-h/2)[1]],
                                 radius=5*SS, fill=(226,228,233,255), outline=OUT, width=int(1.4*SS))
        self.limb((cx+w/2, cy+h*0.12), (cx+w*1.05, cy+h*0.20), 0.020*H, (214,218,225,255))
        tip = (cx+w*1.05, cy+h*0.20)
        r = 0.011*H
        self.d.ellipse([self.P(tip[0]-r, tip[1]+r)[0], self.P(tip[0]-r, tip[1]+r)[1],
                        self.P(tip[0]+r, tip[1]-r)[0], self.P(tip[0]+r, tip[1]-r)[1]],
                       fill=(238,241,245,255), outline=OUT, width=int(1.2*SS))
        self.d.arc([self.P(cx-w*0.34, cy+h*0.50)[0], self.P(cx-w*0.34, cy+h*0.50)[1],
                    self.P(cx+w*0.34, cy-h*0.05)[0], self.P(cx+w*0.34, cy-h*0.05)[1]],
                   195, 345, fill=OUT, width=int(2.0*SS))
        self.d.line([self.P(cx-w*0.28, cy+h*0.28), self.P(cx+w*0.18, cy+h*0.28)],
                    fill=(250,251,253,255), width=int(1.6*SS))

    def draw_drops(self, hand):
        H = self.Hc
        for k, (dx, dy, r) in enumerate([(0.02, -0.01, 0.012), (0.05, -0.03, 0.009), (0.07, 0.00, 0.007)]):
            c = (hand[0] + dx*H, hand[1] + dy*H)
            self.d.ellipse([self.P(c[0]-r*H, c[1]+r*H)[0], self.P(c[0]-r*H, c[1]+r*H)[1],
                            self.P(c[0]+r*H, c[1]-r*H)[0], self.P(c[0]+r*H, c[1]-r*H)[1]],
                           fill=(96,196,240,255), outline=(40,120,180,255), width=int(1.0*SS))

    def draw(self, pose):
        self.lean = pose.get('lean', 0)
        self.body_rot = pose.get('rot', 0)
        self.root_dx = pose.get('dx', 0)
        self.root_dy = pose.get('dy', 0)
        flare = pose.get('flare', 0)
        lift = pose.get('lift', 0)
        self.coat_back(flare, lift)
        self.draw_leg(-1, *pose.get('leg_l', (5, 2)))
        self.draw_leg(1, *pose.get('leg_r', (-5, -2)))
        self.draw_coat_front(flare, lift, pose.get('open', 1.0))
        self.draw_neck_head(pose.get('face', 'front'), pose.get('head_tilt', 0))
        # 鎵嬭噦鐢诲湪澶翠箣鍚庯細涓捐捣鏃舵墜鎵嶄笉浼氳棌杩涘ご鍙戦噷
        shl, ell, wrl = self.arm_points(-1, *pose.get('arm_l', (10, 8)))
        self.limb(shl, ell, 0.068*self.Hc, SUIT_HI)
        self.limb(ell, wrl, 0.062*self.Hc, SUIT_HI)
        angl = math.degrees(math.atan2(wrl[0]-ell[0], -(wrl[1]-ell[1])))
        self.draw_hand(wrl, angl, 0.031, cuff=False)
        shr, elr, wrr = self.arm_points(1, *pose.get('arm_r', (-7, 18)))
        self.limb(shr, elr, 0.068*self.Hc, SUIT)
        self.limb(elr, wrr, 0.062*self.Hc, SUIT)
        angr = math.degrees(math.atan2(wrr[0]-elr[0], -(wrr[1]-elr[1])))
        self.draw_hand(wrr, angr, 0.031, cuff=False)
        if pose.get('mic', True):
            self.draw_mic(wrr, pose.get('mic_ang', -20))
        if pose.get('can'):
            self.draw_can(wrr, pose.get('can_ang', 0))
        if pose.get('drops'):
            self.draw_drops(wrr)

    def save(self, path):
        self.img.resize((self.W, self.H), Image.LANCZOS).save(path)


