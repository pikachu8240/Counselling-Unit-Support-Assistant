"""Captures the PUBLIC page screenshots into tools/raw/ . Start the app first (python app.py).
  pip install playwright ; set CHROME_PATH to your Chrome/Edge executable.  Windows example:
  set CHROME_PATH=C:\Program Files\Google\Chrome\Application\chrome.exe"""
import asyncio
from playwright.async_api import async_playwright
import os
B=os.environ.get("APP_URL","http://127.0.0.1:5000"); O=os.path.join(os.path.dirname(os.path.abspath(__file__)),"raw")+os.sep
os.makedirs(O,exist_ok=True)
CHROME=os.environ.get("CHROME_PATH","/usr/bin/google-chrome")
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
        ctx=await br.new_context(viewport={"width":1280,"height":800},device_scale_factor=1.5)
        pg=await ctx.new_page()
        await pg.goto(B+"/lang/en"); 
        await pg.goto(B+"/"); await pg.evaluate("localStorage.setItem('theme','light')"); await pg.reload()
        await pg.screenshot(path=O+"home_en.png",full_page=True)
        await pg.goto(B+"/chat")
        await pg.screenshot(path=O+"chat_menu.png")
        async def say(t):
            await pg.fill("#msg",t); await pg.press("#msg","Enter"); await pg.wait_for_timeout(900)
        await say("I'm worried about my midterm exam")
        await say("when does the unit open?")
        await pg.screenshot(path=O+"chat_conv.png")
        await say("I want to book a session"); await pg.wait_for_selector("#booking:not([hidden])",timeout=15000)
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=O+"chat_booking.png")
        await pg.evaluate("document.querySelector('.cal-d:not(.off)').click()")
        for n in ["time","method"]:
            r=await pg.query_selector_all(f"#booking input[name={n}]"); await r[0].evaluate("e=>e.click()")
        await pg.fill("#contact","01012345678")
        await pg.screenshot(path=O+"chat_booking_filled.png")
        await pg.click("#booking button[type=submit]"); await pg.wait_for_timeout(1000)
        await pg.screenshot(path=O+"chat_booked.png")
        # crisis in fresh context
        pg2=await (await br.new_context(viewport={"width":1280,"height":800},device_scale_factor=1.5)).new_page()
        await pg2.goto(B+"/lang/en"); await pg2.goto(B+"/chat")
        await pg2.fill("#msg","I don't want to live anymore"); await pg2.press("#msg","Enter"); await pg2.wait_for_timeout(1200)
        await pg2.screenshot(path=O+"crisis_en.png")
        await pg2.goto(B+"/awareness"); await pg2.screenshot(path=O+"awareness_en.png",full_page=True)
        await pg2.goto(B+"/privacy"); await pg2.screenshot(path=O+"privacy_en.png",full_page=True)
        await pg2.goto(B+"/contact"); await pg2.screenshot(path=O+"contact_en.png",full_page=True)
        # mobile
        m=await (await br.new_context(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True)).new_page()
        await m.goto(B+"/lang/en"); await m.goto(B+"/chat"); await m.screenshot(path=O+"mobile_chat.png")
        # staff
        s=await (await br.new_context(viewport={"width":1280,"height":800},device_scale_factor=1.5)).new_page()
        await s.goto(B+"/lang/en"); await s.goto(B+"/staff/login")
        await s.screenshot(path=O+"staff_login.png")
        await s.fill("input[name=username]","staff"); await s.fill("input[name=password]","change-me-now")
        await s.press("input[name=password]","Enter"); await s.wait_for_timeout(1000)
        await s.screenshot(path=O+"staff_dash.png",full_page=True)
        await s.goto(B+"/staff/try")
        await s.screenshot(path=O+"staff_try0.png")
        await s.goto(B+"/staff/evaluation"); await s.screenshot(path=O+"staff_eval.png",full_page=True)
        await br.close()
asyncio.run(main())
