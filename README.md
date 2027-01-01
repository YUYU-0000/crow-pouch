# 妙妙工具

## [0]简介

<0>做像素桌宠用的小脚本。手上有更好的就用自己的，不用管这里。

## [1]工具

<1>pet_check.py。让桌宠自己演动画并截图，查有没有卡住和报错。换别的桌宠，照「examples/fox-cabin.json」写一份配置。

```
python pet_check.py examples/fox-cabin.json load
python pet_check.py examples/fox-cabin.json frames cry 0.3,1.2,4.5
python pet_check.py examples/fox-cabin.json drag
python pet_check.py examples/fox-cabin.json chain ghostCookie 60
python pet_check.py examples/fox-cabin.json random 150
```

依次是查缺图，按秒数截图，演到一半拎起来，一直演下去看状态，乱点。

<2>pixel.py。画动图时引入，能补描边，压扁，换颜色，换布料花纹，存动图。

<3>png_audit.py。找没人用的图和边缘发虚的图，只报不删。

```
python png_audit.py 项目文件夹
```

## [2]安装

<1>先装 Python，再跑这两句。

```
pip install pillow numpy playwright
playwright install chromium
```
