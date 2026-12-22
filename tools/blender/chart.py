"""色卡：材质表里挑一批做成球，校颜色用（不进游戏）"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

ROWS = ['plaster_aubergine plaster_lilac plaster_cream plaster_pink plaster_mint plaster_butter plaster_sky plaster_coral',
        'roof_sage roof_aubergine roof_terracotta roof_teal stone_cream timber_raw timber_aubergine wood_raw',
        'paint_aubergine paint_lilac paint_cream paint_red paint_pink paint_mint paint_teal paint_yellow',
        'plush_aubergine plush_leaf plush_tomato plush_corn plush_cream cord_brown canvas_red canvas_cream',
        'metal_gold metal_iron metal_steel crystal_purple crystal_pink glass_window rock_violet leaf_hedge', 'rock_warm ground_soil bloom_lavender bloom_pink leaf_lime leaf_dark timber_honey paver_lilac']


@asset('chart', group='misc', moving=True, ao=0)
def chart():
    for j, row in enumerate(ROWS):
        for i, m in enumerate(row.split()):
            with at(i * 1.1, 0, 6 - j * 1.1):
                sphere(.5, m, 28, 18)
                box((-.5, .3, -.5), (.5, .5, .5), m, .04)


main()
