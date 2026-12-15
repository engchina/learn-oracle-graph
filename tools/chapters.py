"""図の注記の指定を集める（design/04「注記」）。tools/annotate.py が読みます。

指定は章ごとの JSON（tools/annotations/chNN.json）に書きます。位置は注記前の画像
（1568x1177）のピクセルで、boxes の順が本文の操作の順（①②③）です。
書き方は tools/annotate.py の先頭を見てください。
"""
import glob
import json
import os

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "annotations")

ANNOTATIONS = {}
for _path in sorted(glob.glob(os.path.join(_DIR, "ch*.json"))):
    with open(_path, encoding="utf-8") as _f:
        ANNOTATIONS.update(json.load(_f))
