"""Flat editorial illustrations for the 25 November review spread."""


PAPER = "#fff9ed"
NAVY = "#172c59"
SEA = "#12658d"
BLUE = "#2a80c5"
TEAL = "#087e6f"
GREEN = "#249b63"
RUST = "#bd2844"
GOLD = "#ffd15c"
OCHRE = "#a55112"
MUTED = "#435e72"


class Plate:
    """Draw one feature in its own local coordinates."""

    def __init__(self, page, x, y):
        self.page = page
        self.x = x
        self.y = y

    def rect(self, x, y, w, h, color):
        self.page.rect(self.x + x, self.y + y, w, h, color)

    def points(self, points):
        return [(self.x + x, self.y + y) for x, y in points]

    def line(self, points, color, width=1):
        self.page.line(self.points(points), color, width)

    def polygon(self, points, color):
        self.page.polygon(self.points(points), color)

    def dot(self, x, y, r, color, outline=None):
        self.page.dot(self.x + x, self.y + y, r, color, outline)

    def text(self, x, y, message, face, size, color=PAPER, **kwargs):
        self.page.text(self.x + x, self.y + y, message, face, size, color, **kwargs)

    def tag(self, x, y, w, text, color=NAVY, *, h=16, size=11, ink=PAPER):
        self.rect(x, y, w, h, color)
        self.text(x + w / 2, y + h / 2, text, "date", size, ink, anchor="mm", width=w - 6)


def tariff(p):
    p.rect(0, 0, 320, 103, "#bceaf0")
    p.rect(0, 70, 320, 33, "#4699c7")
    p.rect(207, 0, 113, 103, "#d9f1f4")
    p.line([(207, 10), (207, 93)], "#91c7d3", 1.1)
    p.tag(10, 9, 111, "SECTION 301 PROPOSALS", NAVY, size=10.5)
    p.polygon([(8, 62), (184, 62), (201, 67), (184, 84), (24, 84)], NAVY)
    p.line([(16, 66), (191, 66)], GOLD, 1.5)
    p.rect(24, 49, 26, 13, "#ffebac")
    p.rect(31, 53, 9, 4, SEA)
    p.rect(33, 43, 5, 6, RUST)
    for row, col, tone in (
        (0, 0, "#0d9b87"), (0, 1, "#e34c60"), (0, 2, "#eba52e"), (0, 3, "#3974d0"),
        (1, 1, "#30ae9f"), (1, 2, "#da7745"), (1, 3, "#7956c5"),
    ):
        x, y = 55 + col * 31, 48 - row * 16
        p.rect(x, y, 29, 14, tone)
        for i in (5, 11, 17, 23):
            p.line([(x + i, y + 3), (x + i, y + 11)], "#fbe1ad", .7)
    p.tag(10, 81, 125, "14 ECONOMIES NAMED", "#00686d", h=17, size=12)
    p.text(215, 9, "SELECTED RATES", "mono", 8.5, NAVY)
    p.line([(267, 26), (267, 76)], "#80b2be", .7)
    for i, (label, value) in enumerate((("EU", 15), ("China", 20), ("Vietnam", 35))):
        y = 28 + i * 17
        p.text(215, y, label, "strong", 10.5, NAVY)
        p.rect(267, y + 3, 19 * value / 35, 5.5, RUST if i == 2 else TEAL)
        p.text(313, y, f"{value}%", "strong", 11, NAVY, anchor="rt")
    p.text(215, 87, "TERMS APPLY", "mono", 8, MUTED)


def station(p):
    p.rect(0, 0, 320, 103, "#202a70")
    p.polygon([(0, 103), (0, 97), (44, 87), (98, 82), (164, 81), (222, 86), (276, 94),
               (320, 101), (320, 103)], "#328cdb")
    p.line([(3, 96), (44, 87), (98, 82), (164, 81), (222, 86), (276, 94)], "#96ddf8", 1.4)
    for x, y in ((17, 19), (38, 40), (56, 10), (98, 21), (124, 13), (189, 17), (258, 60), (290, 77), (304, 55)):
        p.dot(x, y, .8, "#b1c9f7")
    p.tag(177, 8, 135, "FIRST FOREIGN VISITOR", "#c52952", size=11.5)
    for segment in (
        ((43, 61), (50, 65)), ((56, 68), (63, 71)), ((69, 73), (76, 75)),
        ((83, 76), (90, 78)), ((98, 78), (105, 79)), ((113, 79), (120, 79)),
        ((128, 79), (135, 78)), ((143, 78), (150, 76)), ((155, 75), (161, 74)),
    ):
        p.line(segment, "#f4cf80", 1.1)
    p.polygon([(21, 63), (37, 56), (42, 62), (27, 71)], "#d5edfa")
    p.polygon([(37, 56), (43, 56), (46, 59), (42, 62)], GOLD)
    p.rect(28, 60, 6, 4, SEA)
    p.line([(89, 48), (242, 48)], "#a8c7ed", 3)
    for x in (88, 204):
        p.rect(x, 34, 34, 26, "#3277d6")
        for dx in (7, 14, 21, 28):
            p.line([(x + dx, 36), (x + dx, 58)], "#79bee8", .8)
        p.line([(x + 2, 47), (x + 32, 47)], "#93cceb", .8)
    p.rect(125, 39, 72, 18, "#e8edf0")
    p.rect(153, 27, 17, 42, "#c3d9df")
    p.rect(157, 29, 9, 38, "#edf2ec")
    p.dot(161.5, 47.5, 12, PAPER, "#92b0c3")
    p.rect(148, 60, 27, 9, "#d5e4e5")
    p.polygon([(155, 69), (168, 69), (170, 76), (153, 76)], "#adced1")
    p.line([(162, 75), (163, 79), (175, 79), (175, 74)], "#e8be65", 1)
    p.tag(10, 81, 127, "DOCKED 03:56 UTC", "#12345f", h=17, size=12)
    p.text(244, 38, "TIANGONG", "mono", 10, PAPER)
    p.text(286, 65, "SHENZHOU-24", "mono", 9, "#cddfdf", anchor="rt")


def cairo(p):
    p.rect(0, 0, 320, 103, "#b7dff6")
    p.polygon([(0, 68), (48, 46), (85, 61), (121, 40), (160, 61), (203, 51), (260, 66),
               (320, 48), (320, 103), (0, 103)], "#f2cc87")
    for x, h in ((10, 16), (33, 21), (60, 12), (84, 17), (114, 12), (245, 18), (273, 25), (299, 15)):
        p.rect(x, 73 - h, 19, h, "#d9a569")
        p.rect(x + 4, 77 - h, 5, 4, "#fbe6b7")
    p.polygon([(0, 95), (320, 72), (320, 103), (0, 103)], "#455974")
    p.line([(8, 98), (310, 80)], "#f3dcad", 1.2)
    for x, y, r, tone in ((172, 51, 12, "#59516c"), (183, 40, 14, "#4c5069"),
                          (199, 32, 13, "#455675"), (216, 25, 13, "#536685"), (233, 22, 10, "#667b91")):
        p.dot(x, y, r, tone)
    p.polygon([(115, 63), (177, 58), (189, 74), (181, 79), (123, 83), (111, 75)], "#ffe4a6")
    p.polygon([(82, 70), (94, 62), (110, 63), (113, 80), (91, 84), (80, 80)], "#e68c5d")
    p.polygon([(84, 73), (95, 65), (103, 67), (105, 72), (91, 75)], "#4b6578")
    p.line([(119, 75), (182, 70)], "#c4503f", 3)
    for x, y in ((105, 61), (132, 60), (165, 57)):
        p.dot(x, y, 6, "#3a4350")
        p.dot(x, y, 2, "#8c9293")
    p.polygon([(171, 75), (163, 63), (167, 55), (174, 62), (178, 50), (186, 60),
               (189, 57), (192, 69), (186, 76)], "#ef6835")
    p.polygon([(175, 74), (174, 63), (181, 69), (184, 62), (189, 70), (186, 75)], GOLD)
    p.tag(9, 9, 104, "WARAQ RING ROAD", NAVY, size=11)
    p.tag(193, 82, 119, "AT LEAST 31 KILLED", RUST, h=16, size=12)


def kospi(p):
    p.rect(0, 0, 188, 48, "#30265c")
    for y in (11, 22, 33):
        p.line([(7, y), (101, y)], "#62518a", .7)
    p.line([(12, 13), (91, 35)], "#ff8b98", 2.3)
    p.dot(12, 13, 2.4, PAPER)
    p.dot(91, 35, 3.1, "#ff8b98")
    p.line([(89, 29), (93, 36), (85, 38)], "#ff8b98", 1.4)
    p.tag(105, 5, 76, "KOSPI", "#474fbc", h=14, size=10)
    p.text(142, 33, "−6.16%", "date", 23, "#ffadad", anchor="mm")


def ebola(p):
    p.rect(0, 0, 188, 48, "#c9efdf")
    p.rect(8, 15, 40, 25, "#13876b")
    p.polygon([(5, 16), (27, 5), (52, 16)], "#006e61")
    p.rect(14, 22, 11, 11, PAPER)
    p.rect(18, 24, 3, 7, RUST)
    p.rect(16, 26, 7, 3, RUST)
    p.rect(33, 24, 8, 16, "#95d7b9")
    p.line([(54, 26), (83, 26), (77, 20)], OCHRE, 2)
    p.line([(83, 26), (77, 32)], OCHRE, 2)
    for x in (94, 109):
        p.dot(x, 16, 3.5, TEAL)
        p.line([(x, 22), (x, 32), (x - 4, 39)], TEAL, 3)
        p.line([(x, 30), (x + 4, 39)], TEAL, 2.5)
    p.tag(117, 24, 66, "STAFF LEAVE", "#006951", h=16, size=9.5)


def pact(p):
    p.rect(0, 0, 188, 48, "#bce9f4")
    p.polygon([(5, 21), (16, 13), (31, 14), (40, 6), (44, 14), (53, 22), (52, 32),
               (42, 41), (27, 35), (16, 36), (7, 31)], "#6150b8")
    p.line([(43, 30), (63, 23), (126, 23), (149, 14)], "#1379a4", 1.5)
    for x, y, a in ((143, 12, 11), (158, 18, 9), (170, 20, 7), (177, 26, 6)):
        p.line([(x, y), (x + a, y + 3)], GREEN, 3.3)
    p.rect(75, 5, 33, 33, PAPER)
    p.line([(81, 14), (101, 14)], "#98a5a7", 1)
    p.line([(81, 19), (99, 19)], "#98a5a7", 1)
    p.line([(81, 27), (86, 31), (98, 24)], TEAL, 1.7)
    p.tag(106, 30, 77, "NO FOREIGN BASES", "#006974", h=14, size=9)


def finance(p):
    p.rect(0, 0, 188, 48, "#e4d9fa")
    p.rect(8, 12, 34, 25, "#6555bf")
    p.rect(16, 17, 18, 15, "#d2c7f1")
    for x in (14, 21, 28, 35):
        p.line([(x, 8), (x, 12)], "#5e4cb5", 1.6)
        p.line([(x, 37), (x, 40)], "#5e4cb5", 1.6)
    p.line([(46, 23), (63, 23), (58, 18)], "#5c43b3", 2)
    p.line([(63, 23), (58, 28)], "#5c43b3", 2)
    p.dot(74, 23, 7, "#6042ba")
    p.line([(74, 23), (91, 12), (103, 12)], "#6f52b7", 1.3)
    p.line([(74, 23), (91, 35), (103, 35)], "#6f52b7", 1.3)
    p.dot(103, 12, 2.7, TEAL)
    p.dot(103, 35, 2.7, TEAL)
    p.tag(111, 7, 70, "€50B GOAL", "#6432ac", h=29, size=16)


def mine(p):
    p.rect(0, 0, 188, 48, "#ffe7b3")
    p.polygon([(0, 25), (39, 16), (58, 17), (77, 28), (99, 22), (140, 12), (188, 21),
               (188, 48), (0, 48)], "#ba8251")
    p.polygon([(0, 37), (41, 28), (75, 34), (99, 29), (142, 23), (188, 30),
               (188, 48), (0, 48)], "#915433")
    p.rect(52, 16, 10, 25, "#4d3e47")
    p.rect(57, 34, 61, 8, "#4d3e47")
    p.polygon([(54, 32), (64, 33), (66, 37), (117, 36), (117, 42), (54, 42)], "#53bdde")
    p.line([(51, 15), (55, 11), (61, 11), (65, 15)], NAVY, 1.7)
    p.tag(72, 5, 110, "17 FEARED TRAPPED", "#90451f", h=16, size=11)


def rainfall(p):
    p.rect(0, 0, 188, 48, "#c0edf8")
    p.polygon([(0, 35), (24, 22), (40, 25), (63, 16), (92, 35), (113, 30), (145, 34),
               (188, 30), (188, 48), (0, 48)], "#47a0ac")
    p.polygon([(0, 40), (34, 33), (57, 34), (88, 28), (113, 35), (135, 32), (188, 38),
               (188, 48), (0, 48)], "#317ab7")
    for x, y in ((9, 8), (22, 12), (36, 8), (52, 11), (69, 6), (78, 17), (94, 9)):
        p.line([(x + 4, y), (x, y + 8)], BLUE, 1.5)
    p.rect(26, 27, 19, 12, PAPER)
    p.polygon([(22, 28), (36, 19), (49, 28)], "#b45743")
    p.rect(32, 31, 5, 7, "#758497")
    p.tag(107, 7, 74, "28 DEATHS", "#126782", h=23, size=17)


def wages(p):
    p.rect(0, 0, 188, 48, "#f9d9c6")
    p.polygon([(7, 35), (7, 15), (22, 24), (22, 14), (38, 24), (38, 17), (58, 24),
               (58, 35)], TEAL)
    for x in (10, 24, 40):
        p.rect(x + 1, 27, 9, 5, "#9fd6b8")
    p.rect(66, 14, 30, 5, "#a8544b")
    p.rect(89, 17, 9, 16, "#a8544b")
    p.rect(65, 33, 35, 4, "#a8544b")
    p.line([(69, 18), (69, 30)], NAVY, 1.3)
    p.line([(69, 30), (80, 33), (93, 33)], "#ef9a61", 1.8)
    p.tag(108, 6, 74, "Tk17,000", RUST, h=23, size=19)
    p.text(145, 32, "MINIMUM", "mono", 8.5, OCHRE, anchor="mt")


def asteroid(p):
    p.rect(0, 0, 188, 48, "#282863")
    for x, y in ((9, 11), (23, 39), (39, 7), (94, 9), (176, 10), (177, 39)):
        p.dot(x, y, .8, "#a3b9d1")
    p.polygon([(38, 34), (42, 18), (52, 11), (68, 9), (80, 18), (87, 30), (74, 40),
               (52, 43)], "#9b89c8")
    p.polygon([(43, 21), (52, 11), (68, 9), (80, 18), (75, 24), (60, 17)], "#cbbce4")
    p.dot(68, 25, 7, "#7265a6", GOLD)
    p.line([(68, 25), (101, 16), (113, 16)], GOLD, 1.3)
    p.rect(17, 22, 12, 9, "#dee2e4")
    p.rect(8, 24, 7, 5, "#529fdb")
    p.rect(31, 24, 7, 5, "#529fdb")
    p.tag(108, 18, 73, "IMPACT CRATER", "#6842a0", h=22, size=11.5)


def energy(p):
    p.rect(0, 0, 188, 48, "#ffe7b5")
    p.polygon([(11, 19), (37, 5), (63, 19)], "#ae6a2a")
    p.rect(15, 19, 44, 22, "#e1a34d")
    p.rect(24, 24, 9, 8, "#fff0b9")
    p.rect(42, 24, 8, 17, "#8d5a36")
    p.line([(79, 34), (79, 11), (73, 17)], RUST, 2)
    p.line([(79, 11), (85, 17)], RUST, 2)
    p.tag(90, 7, 91, "JAN CAP +26%", "#a45213", h=24, size=15)
    p.text(135, 34, "£2,166 / YEAR", "mono", 8.5, NAVY, anchor="mt")


def hormuz(p):
    p.rect(0, 0, 188, 48, "#8dd4e7")
    p.polygon([(0, 0), (188, 0), (188, 13), (139, 10), (107, 20), (74, 14), (42, 9),
               (0, 14)], "#eac28a")
    p.polygon([(0, 37), (41, 33), (70, 35), (100, 24), (124, 29), (151, 40), (188, 37),
               (188, 48), (0, 48)], "#f8d9a4")
    for x, y in ((20, 24), (50, 23)):
        p.polygon([(x, y), (x + 21, y), (x + 17, y + 5), (x + 3, y + 5)], "#28678b")
        p.rect(x + 4, y - 3, 8, 3, PAPER)
    p.line([(77, 24), (94, 22), (106, 24)], "#dce8e6", 1.1)
    p.tag(111, 20, 70, "IRAN CLAIM", RUST, h=19, size=13)
