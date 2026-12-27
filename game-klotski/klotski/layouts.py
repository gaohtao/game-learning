"""传统华容道开局。字符约定见 board.parse_layout。

开局名称沿用常见叫法。棋盘按经典棋子规则排列，并已验证可以解开。
"""

from __future__ import annotations

from klotski.board import State, parse_layout

RAW_LAYOUTS: list[tuple[str, tuple[str, ...]]] = [
    ("横刀立马", ("ACCB", "ACCB", "DGGE", "D12E", "3..4")),
    ("指挥若定", ("CCAB", "CCAB", "DGGE", "D12E", "3..4")),
    ("将拥曹营", ("ACCB", "ACCB", "1GG2", "D34E", "D..E")),
    ("齐头并进", ("ABCC", "ABCC", "DEGG", "DE12", "3..4")),
    ("兵分三路", ("1CC2", "ACCB", "AGGB", "D34E", "D..E")),
    ("雨声淅沥", ("ACCB", "ACCB", "DGG1", "DE23", ".E.4")),
    ("左右布兵", ("ACCB", "ACCB", "1GG2", "3D4E", ".D.E")),
    ("桃花园中", ("ACCB", "ACCB", "DGG1", "D2E3", "4.E.")),
    ("一路进军", ("CCAB", "CCAB", "1GG2", "D34E", "D..E")),
    ("一路顺风", ("ACC1", "ACC2", "3GGB", "4DEB", ".DE.")),
    ("围而不歼", ("ACCB", "ACCB", "DGG1", "D23E", "4..E")),
    ("捷足先登", ("12CC", "34CC", "GGAB", "DEAB", "DE..")),
    ("插翅难飞", ("CC12", "CCAB", "GGAB", "D34E", "D..E")),
    ("守口如瓶", ("ACCB", "ACCB", "1GG2", "D3E4", "D.E.")),
    ("层层设防", ("ACCB", "ACCB", "DGGE", "D12E", "3.4.")),
    ("水泄不通", ("CC12", "CCAB", "GGAB", "DE34", "DE..")),
    ("四路进兵", ("A1CC", "A2CC", "DGGB", "D3EB", "4.E.")),
    ("入地无门", ("ACCB", "ACCB", "DGG1", "DE23", "4E..")),
    ("勇闯五关", ("CCAB", "CCAB", "GGDE", "12DE", "3..4")),
    ("屯兵东路", ("ACC1", "ACC2", "BGG3", "BDE4", ".DE.")),
]


def load_layouts() -> list[tuple[str, State]]:
    return [(name, parse_layout(name, lines)) for name, lines in RAW_LAYOUTS]


LAYOUTS = load_layouts()
LAYOUT_COUNT = len(LAYOUTS)
