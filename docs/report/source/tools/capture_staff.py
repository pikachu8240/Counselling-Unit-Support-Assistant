"""Seeds a little demo traffic (3 bookings, a crisis count) and captures chat-booked + STAFF screenshots into tools/raw/.
  Delete instance/bookings.xlsx first for a clean dashboard. Same requirements as capture_public.py."""
import asyncio
from playwright.async_api import async_playwright
import os
B=os.environ.get("APP_URL","http://127.0.0.1:5000"); O=os.path.join(os.path.dirname(os.path.abspath(__file__)),"raw")+os.sep
os.makedirs(O,exist_ok=True)
CHROME=os.environ.get("CHROME_PATH","/usr/bin/google-chrome")
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
        async def newpage(w=1280,h=800,s=1.5,**kw):
            return await (await br.new_context(viewport={"width":w,"height":h},device_scale_factor=s,**kw)).new_page()
        # seed traffic
        msgs=["I'm worried about my midterm exam","what are your opening hours","I feel stressed and can't sleep","thanks","where is the unit located","I am so stressed about finals","hello"]
        for k in range(3):
            pg=await newpage(); await pg.goto(B+"/lang/en"); await pg.goto(B+"/chat")
            for m in msgs[k*2:k*2+3]:
                await pg.fill("#msg",m); await pg.press("#msg","Enter"); await pg.wait_for_timeout(500)
            await pg.fill("#msg","I want to book a session"); await pg.press("#msg","Enter"); await pg.wait_for_selector("#booking:not([hidden])",timeout=15000)
            ds=await pg.query_selector_all(".cal-d:not(.off)"); await ds[k].evaluate("e=>e.click()")
            for n in ["time","method"]:
                r=await pg.query_selector_all(f"#booking input[name={n}]"); await r[k].evaluate("e=>e.click()")
            await pg.fill("#contact",["01012345678","01123456789","student@example.com"][k] if k<2 else "student@example.com")
            await pg.click("#booking button[type=submit]"); await pg.wait_for_timeout(800)
            if k==0:
                await pg.screenshot(path=O+"chat_booked.png")
            await pg.close()
        pg=await newpage(); await pg.goto(B+"/lang/en"); await pg.goto(B+"/chat")
        await pg.fill("#msg","I don't want to live anymore"); await pg.press("#msg","Enter"); await pg.wait_for_timeout(1000); await pg.close()
        s=await newpage(); await s.goto(B+"/lang/en"); await s.goto(B+"/staff/login"); await s.screenshot(path=O+"staff_login.png")
        await s.fill("input[name=username]","staff"); await s.fill("input[name=password]","change-me-now"); await s.press("input[name=password]","Enter"); await s.wait_for_timeout(1000)
        await s.screenshot(path=O+"staff_dash.png",full_page=True)
        await s.goto(B+"/staff/try"); ta=await s.query_selector("input[name=message]")
        await ta.fill("I feel like nobody would notice if I disappeared"); await ta.press("Enter"); await s.wait_for_timeout(1000)
        await s.screenshot(path=O+"staff_try.png",full_page=True)
        await s.goto(B+"/staff/evaluation"); await s.screenshot(path=O+"staff_eval.png",full_page=True)
        await br.close()
asyncio.run(main())
