"""让网页桌宠自己演动画，截图，试打断，乱点。用法见 README。"""
import argparse, functools, http.server, io, json, os, random, threading
from PIL import Image
from playwright.sync_api import sync_playwright


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Pet:
    def __init__(self, browser, cfg, port, hour=12):
        self.cfg, self.errors, self.failed = cfg, [], []
        w, h = cfg.get('viewport', [480, 340])
        self.ctx = browser.new_context(viewport=dict(width=w, height=h), device_scale_factor=2)
        self.page = self.ctx.new_page()
        self.page.on('pageerror', lambda e: self.errors.append(str(e)))
        base = f'http://127.0.0.1:{port}/'
        self.page.on('response', lambda r: self.failed.append(r.url) if r.status >= 400 and r.url.startswith(base) else None)
        self.page.clock.install(time='2027-01-20T12:00:00')
        self.page.goto(base + cfg['page'].format(hour=hour))
        self.page.wait_for_timeout(1500)
        self.page.clock.pause_at('2027-01-20T12:10:00')
        self.step(0.3)

    def js(self, code):
        return self.page.evaluate('() => (' + code + ')')

    def step(self, seconds):
        self.page.clock.run_for(int(seconds * 1000))

    def state(self):
        return self.js(self.cfg['state'])

    def at(self, x, y):
        """像素坐标换成页面坐标"""
        r = self.js("(() => { const c = document.querySelector('%s').getBoundingClientRect(); return [c.x, c.y, c.width, c.height]; })()" % self.cfg['canvas'])
        w, h = self.cfg['size']
        return r[0] + (x + .5) * r[2] / w, r[1] + (y + .5) * r[3] / h

    def shot(self, box, scale):
        x0, y0, x1, y1 = box
        a, b = self.at(x0 - .5, y0 - .5), self.at(x1 - .5, y1 - .5)
        png = self.page.screenshot(clip=dict(x=a[0], y=a[1], width=b[0] - a[0], height=b[1] - a[1]))
        return Image.open(io.BytesIO(png)).convert('RGB').resize(((x1 - x0) * scale, (y1 - y0) * scale), 0)

    def close(self):
        self.ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('config')
    ap.add_argument('mode', choices=['frames', 'drag', 'chain', 'random', 'load'])
    ap.add_argument('args', nargs='*')
    ap.add_argument('--hour', type=int, default=12)
    ap.add_argument('--before', help='演之前先跑的 JS')
    ap.add_argument('--box', help='只截这一块，像素坐标 x0,y0,x1,y1')
    ap.add_argument('--scale', type=int, default=4)
    ap.add_argument('--cols', type=int, default=6)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--out', default='check.png')
    o = ap.parse_args()

    cfg = json.load(open(o.config, encoding='utf-8'))
    root = os.path.join(os.path.dirname(os.path.abspath(o.config)), cfg['root'])
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    acts = cfg['actions']

    with sync_playwright() as p:
        browser = p.chromium.launch()

        def new():
            pet = Pet(browser, cfg, srv.server_address[1], o.hour)
            if o.before:
                pet.js(o.before)
            return pet

        if o.mode == 'load':
            pet = new()
            print('缺的图', pet.js(cfg['images']) if cfg.get('images') else '没写 images，没查')

        elif o.mode == 'frames':
            pet, times = new(), [float(t) for t in o.args[1].split(',')]
            box = [int(v) for v in o.box.split(',')] if o.box else [0, 0] + cfg['size']
            pet.js(acts[o.args[0]])
            now, shots = 0, []
            for t in times:
                pet.step(t - now)
                now = t
                shots.append(pet.shot(box, o.scale))
            w, h = shots[0].size
            sheet = Image.new('RGB', (min(len(shots), o.cols) * (w + 3), -(-len(shots) // o.cols) * (h + 3)))
            for i, im in enumerate(shots):
                sheet.paste(im, (i % o.cols * (w + 3), i // o.cols * (h + 3)))
            sheet.save(o.out)
            print('存到', o.out, '最后状态', pet.state())

        elif o.mode == 'chain':
            pet, last = new(), None
            pet.js(acts[o.args[0]])
            for i in range(int(o.args[1]) + 1):
                s = pet.state()
                if s != last:
                    print(f'{i:>5} 秒', s, flush=True)
                    last = s
                pet.step(1)

        elif o.mode == 'drag':
            names = o.args or list(acts)
            for name in names:
                for t in (1, 5, 9):
                    pet = new()
                    pet.js(acts[name])
                    pet.step(t)
                    before = pet.state()
                    x, y = pet.js(cfg['pet'])
                    pet.page.mouse.move(*pet.at(x, y))
                    pet.page.mouse.down()
                    pet.step(.1)
                    pet.page.mouse.move(*pet.at(x + 4, y - 24), steps=6)
                    pet.step(.6)
                    held = pet.state()
                    pet.page.mouse.up()
                    pet.step(4)
                    print(name, f'{t} 秒', '演着', before, '拎着', held, '放下后', pet.state(), '报错', pet.errors, flush=True)
                    pet.close()
            pet = new()

        else:
            pet = new()
            random.seed(o.seed)
            w, h = cfg['size']
            for _ in range(int(o.args[0]) if o.args else 100):
                if random.random() < .25:
                    pet.js(random.choice(list(acts.values())))
                else:
                    pet.page.mouse.move(*pet.at(random.randint(3, w - 4), random.randint(3, h - 4)))
                    pet.page.mouse.down()
                    if random.random() < .4:
                        pet.page.mouse.move(*pet.at(random.randint(3, w - 4), random.randint(3, h - 4)), steps=3)
                    pet.step(.06)
                    pet.page.mouse.up()
                pet.step(random.choice([.2, .5, 1, 3]))
            pet.step(120)
            print('停下两分钟后', pet.state())

        print('报错', pet.errors or '没有', '加载失败', pet.failed or '没有')
        pet.close()
        browser.close()


if __name__ == '__main__':
    main()
