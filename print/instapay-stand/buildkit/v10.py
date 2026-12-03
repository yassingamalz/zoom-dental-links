"""v10 changes, requested by the doctor on 3 Dec 2026.
Every size is a factor on the v9 size; weights are absolute. The anchor keeps each line where
v9 had it: left edge for left-aligned lines, right edge for Arabic, centre for centred ones.
Vertical centre of each line is kept."""
import json

# key: (size factor, new weight or None, text-stroke px or None)
TEXT = {
    # logo wordmark: Questrial has only Regular, so "bolder" is a same-colour outline
    'zoom':    (1.09, None, 1.7),
    'dental':  (1.09, None, 0.75),
    # body copy beside the QR
    'lb0': (1.12, 700, None), 'lb1': (1.12, 700, None), 'lb2': (1.12, 700, None), 'lb3': (1.12, 800, None),
    'rb0': (1.12, 700, None), 'rb1': (1.12, 700, None), 'rb2': (1.12, 800, None),
    # IPA box
    'ipa_ref': (1.08, 600, None), 'powered': (1.10, 600, None),
    # footer
    **{k: (1.10, 800, None) for k in ('f0a', 'f0b', 'f1a', 'f1b', 'f2a', 'f2b', 'f3a', 'f3b')},
    **{k: (1.13, 700, None) for k in ('e0a', 'e0b', 'e1a', 'e1b', 'e2a', 'e2b', 'e3a', 'e3b')},
}
# ZOOM / DENTAL CLINIC are centred on the logo mark (x 527) instead of their v9 left edge
CENTRE_ON_LOGO = {'zoom', 'dental'}
# vertical nudges (comp px) so the bigger wordmark keeps its gap under the mark
DY = {'zoom': 1.5, 'dental': 4.5}

# IPA box: v9 was x 278.9-778.1, y 992.9-1111.1 (70.1 x 16.6 mm)
IPA_BOX = dict(x=246.0, y=984.0, w=562.0, h=132.0, r=18.0)
BOX = json.load(open('v9_boxes.json'))
DY.update({'ipa_ref': -4.8 - (992.9 - IPA_BOX['y']) * 0, 'powered': 4.6})
# InstaPay wordmark after "Powered by": (left, centre y, width) in comp px
IPA_SHIFT, POWERED_SHIFT = 23.0, 30.0
WORDMARK = (IPA_BOX['x'] + 92 + POWERED_SHIFT + 136, IPA_BOX['y'] + 80 + 26, 185.0)
