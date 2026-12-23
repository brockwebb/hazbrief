"""Prints hazbrief_pitch.html to hazbrief_pitch.pdf with headless Chrome. Run it in this folder: python render.py [CHROME]."""
import asyncio, sys
from pathlib import Path
CHROME = sys.argv[1] if len(sys.argv) > 1 else "/usr/bin/google-chrome"
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
        pg=await b.new_page(viewport={"width":1340,"height":760})
        await pg.goto(Path("hazbrief_pitch.html").resolve().as_uri()); await pg.wait_for_timeout(800)
        await pg.pdf(path="hazbrief_pitch.pdf",width="13.333in",height="7.5in",print_background=True,prefer_css_page_size=True)
        ov=await pg.evaluate("[...document.querySelectorAll('.s')].map((s,i)=>[i+1,s.scrollHeight,s.scrollWidth])")
        print(ov)
        els=await pg.query_selector_all(".s")
        for i,e in enumerate(els): await e.screenshot(path=f"s{i+1:02d}.png")
        await b.close()
asyncio.run(main())
