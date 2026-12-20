"""The logo colours. Change one here and rebuild, and every file follows."""
INK = '#141414'
CREAM = '#F7F3EB'
CHILI = '#D0290F'
HERB = '#438A26'      # the coriander in logo-chili.svg
BLUSH = None          # the cheeks in logo-chili.svg: None = the same red, or a colour of their own, such as '#E8476A'
BLUSH_OPACITY = .28   # how strong the cheeks are in the centre, from 0 (gone) to 1 (solid)
# How the cheeks fade: (distance from the centre, share of that strength). They are gone at 94% of the way, before the edge, so no outline shows.
BLUSH_FADE = [(i/16, round(max(0, 1-(i/16/.94)**2)**2.5, 3)) for i in range(17)]

# The same colours as printing inks, for the print shop PDFs: cyan, magenta, yellow and black in %.
# The reds and greens are clean three-ink mixes, so thin lines print sharp. inks.py finds a mix for any colour that is not listed here.
INKS = {
    '#141414': (0, 0, 0, 100),   '#F7F3EB': (5, 3, 6, 0),
    '#D0290F': (0, 92, 100, 12), '#E4391A': (0, 90, 100, 2),  '#A3200F': (0, 92, 100, 34), '#B8291E': (0, 94, 100, 24),
    '#438A26': (70, 0, 100, 24), '#2F6B2A': (74, 0, 100, 48), '#7CB32A': (52, 0, 100, 6),  '#178A5E': (84, 0, 72, 20), '#6C7A1F': (30, 0, 98, 52),
}
