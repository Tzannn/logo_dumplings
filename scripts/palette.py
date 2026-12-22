"""The logo colours. Change one here and rebuild, and every file follows."""
INK = '#141414'
CREAM = '#F7F3EB'
CHILI = '#D0290F'
HERB = '#7EAB16'      # the coriander in logo-chili.svg, the green of coriander_2.jpeg
DOUGH = '#FEFAF4'     # the dumpling itself in logo-chili.svg (body and arms): a warm white, like the clean middle of coloured_dumpling.jpg
TOWEL = '#FFFFFF'     # the towel on its head
SHADE = '#D88A3E'     # the soft shading in its folds and undersides: a warm peach, laid on see-through (shading.py places it)
SHADE_OPACITY = .40   # how strong the shading is where it is deepest, from 0 (none) to 1 (solid)
def mix(a, b, share):
    """Colour a with this share of colour b mixed in."""
    return '#' + ''.join(f'{int(int(a[i:i+2], 16)*(1-share) + int(b[i:i+2], 16)*share + .5):02X}' for i in (1, 3, 5))
VEIN, RIM = ('#000000', .25), ('#FFF8C8', .55)      # its veins and light rims: what is mixed into the green, and how much
BLUSH = None          # the cheeks in logo-chili.svg: None = the same red, or a colour of their own, such as '#E8476A'
BLUSH_OPACITY = .14   # how strong the cheeks are in the centre, from 0 (gone) to 1 (solid)
# How the cheeks fade: (distance from the centre, share of that strength). They are gone at 94% of the way, before the edge, so no outline shows.
BLUSH_FADE = [(i/16, round(max(0, 1-(i/16/.94)**2)**2.5, 3)) for i in range(17)]

# The same colours as printing inks, for the print shop PDFs: cyan, magenta, yellow and black in %.
# The reds and greens are clean three-ink mixes, so thin lines print sharp. inks.py finds a mix for any colour that is not listed here.
INKS = {
    '#141414': (0, 0, 0, 100),   '#F7F3EB': (5, 3, 6, 0),
    '#D0290F': (0, 92, 100, 12), '#E4391A': (0, 90, 100, 2),  '#A3200F': (0, 92, 100, 34), '#B8291E': (0, 94, 100, 24),
    '#7EAB16': (46, 0, 100, 12), '#438A26': (70, 0, 100, 24), '#2F6B2A': (74, 0, 100, 48), '#7CB32A': (52, 0, 100, 6),  '#178A5E': (84, 0, 72, 20), '#6C7A1F': (30, 0, 98, 52),
}
