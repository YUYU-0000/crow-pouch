# 妙妙工具

做像素桌宠时攒下的小脚本，演动画，挑毛病，画动图。给写代码的模型用，人也能用。

**手上有更好的工具，就用自己的，不用管这里。** 这些只是省得每次从头写一遍。

要 Python 3，`pip install pillow numpy playwright`，演动画还要 `playwright install chromium`。

## pet_check.py 让桌宠自己演，截图挑毛病

网页做的桌宠都能用，先写一份配置，照着 `examples/fox-cabin.json` 改。

```
python pet_check.py examples/fox-cabin.json frames cry 0.3,1.2,4.5,4.6,8   按秒数截图，拼成一张
python pet_check.py examples/fox-cabin.json drag                           每段演到一半拎起来，看停不停得下来
python pet_check.py examples/fox-cabin.json chain ghostCookie 60           一直演下去，记下状态怎么变，专抓卡住的
python pet_check.py examples/fox-cabin.json random 150                     乱点，看报不报错
python pet_check.py examples/fox-cabin.json load                           缺没缺图，报没报错
```

用的是假时钟，一分钟几秒就跑完，不用真等。加 `--hour 22` 看晚上，`--before "代码"` 先摆好位置再演。

看图要放大一格一格看。压扁的，缺边的，眼泪歪一列的，都是正常速度看不出来的。

## pixel.py 画像素动图的底子

`import` 进来用，常用的有这些。

- `edge` 补描边，`cut_rows` 抽行压扁，脸不变形，`recolor` 换颜色
- `save_gif` 存动图，小颜色不会丢，不会留残影
- `relight` 换布料花纹，原来的光照留着
- `sheet` 把动图挑几帧拼成一张，也能直接跑：`python pixel.py a.gif 0.5,1,2.5`

## png_audit.py 翻图

找出没人用的图，发虚的半透明边，还有夹带信息的图。

```
python png_audit.py 项目文件夹 assets src
```

只报，不删。代码里拼出来的名字会单独列一栏，删之前自己再搜一遍。

## 踩过的坑

- 压扁别用缩放，眼睛会歪，抽掉身子里的行。
- 动图调色板挤的时候，眼睛腮红这种一两格的颜色最先丢，要先占住位置。
- 半闭的眼睛容易剩一格高光没收，眨眼只用全睁和全闭两张。
- 布料上加杂点，放大了像虫子，褶子要一样宽。
- 打断的时候最容易留东西，眼泪，水，影子，手上拿的，一样一样看。
- 等很久才触发的事最容易漏查，用 `chain` 跑完整条。
