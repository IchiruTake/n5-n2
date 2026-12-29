import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[1]/'common'))
from paths import OUT, CHROME
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        for w, h, name in [(1400, 900, 'desk'), (900, 1100, 'tab'), (390, 860, 'ph')]:
            pg = await b.new_page(viewport={'width': w, 'height': h})
            await pg.goto((OUT['G']/'index.html').as_uri()); await pg.wait_for_timeout(1500)
            await pg.evaluate("document.getElementById('s8-2').scrollIntoView()"); await pg.wait_for_timeout(600)
            await pg.screenshot(path=f'{OUT["G"].as_posix()}/{name}_a.png')
            if name != 'desk':
                await pg.click('#b-toc'); await pg.wait_for_timeout(400)
                await pg.screenshot(path=f'{OUT["G"].as_posix()}/{name}_toc.png')
                await pg.click('#scrim', position={'x': w - 10, 'y': 400}); await pg.wait_for_timeout(300)
            await pg.click('#b-th'); await pg.evaluate("document.getElementById('s0-3').scrollIntoView()"); await pg.wait_for_timeout(500)
            await pg.screenshot(path=f'{OUT["G"].as_posix()}/{name}_dark.png')
            print(name, await pg.evaluate("document.documentElement.scrollWidth"))
        pg = await b.new_page(); await pg.goto((OUT['G']/'index.html').as_uri()); await pg.wait_for_timeout(1500)
        await pg.pdf(path=str(OUT['G']/'shot-book.pdf'), prefer_css_page_size=True, print_background=True)
        await b.close()
asyncio.run(main())
