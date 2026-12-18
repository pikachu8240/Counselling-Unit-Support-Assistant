import asyncio, time, os, sys, json
from playwright.async_api import async_playwright
B="http://127.0.0.1:5055"
INJECT="""
(()=>{ if(window.__demo) return; window.__demo=1;
 const d=document.createElement('div'); d.id='__cur';
 d.style.cssText='position:fixed;z-index:2147483647;width:26px;height:26px;border-radius:50%;background:rgba(255,190,0,.55);border:3px solid #b45309;pointer-events:none;left:-50px;top:-50px;transform:translate(-50%,-50%);transition:left .05s,top .05s';
 const c=document.createElement('div'); c.id='__cap';
 c.style.cssText='position:fixed;z-index:2147483646;left:50%;bottom:26px;transform:translateX(-50%);background:rgba(20,40,30,.92);color:#fff;font:600 26px/1.3 Segoe UI,Arial,sans-serif;padding:12px 28px;border-radius:14px;display:none;max-width:80%;text-align:center';
 const add=()=>{document.body.appendChild(d);document.body.appendChild(c)};
 if(document.body)add(); else addEventListener('DOMContentLoaded',add);
 addEventListener('mousemove',e=>{d.style.left=e.clientX+'px';d.style.top=e.clientY+'px'},true);
 window.__cap=t=>{c.textContent=t;c.style.display=t?'block':'none'};
})();"""
which=sys.argv[1]; OUT="/tmp/vid/f_"+which; os.makedirs(OUT,exist_ok=True)
frames=[]
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--disable-component-update","--disable-background-networking"])
        ctx=await br.new_context(viewport={"width":1920,"height":1080},device_scale_factor=1)
        await ctx.add_init_script(INJECT)
        pg=await ctx.new_page()
        await pg.goto(B+"/"); await pg.screenshot(type="jpeg",timeout=90000); t0=time.time()
        async def snap():
            f=f"{OUT}/{len(frames):05d}.jpg"; t=time.time()-t0
            await pg.screenshot(path=f,type="jpeg",quality=85,timeout=20000); frames.append((f,t))
        async def hold(ms):
            end=time.time()+ms/1000
            while time.time()<end: await snap()
        class W_:
            pass
        async def cap(t):
            await pg.evaluate("t=>window.__cap&&window.__cap(t)",t)
        async def mv(sel,nth=0):
            el=pg.locator(sel).nth(nth); await el.scroll_into_view_if_needed()
            bb=await el.bounding_box(); x=bb["x"]+bb["width"]/2; y=bb["y"]+bb["height"]/2
            cur=getattr(mv,"pos",(960,540)); n=14
            for k in range(1,n+1):
                await pg.mouse.move(cur[0]+(x-cur[0])*k/n,cur[1]+(y-cur[1])*k/n); await snap()
            mv.pos=(x,y); await hold(200)
        async def clk(sel,nth=0):
            await mv(sel,nth); await pg.mouse.down(); await pg.mouse.up(); await hold(500)
        async def typ(sel,t,enter=True):
            await clk(sel)
            for ch in t: await pg.keyboard.type(ch); await snap()
            await hold(300)
            if enter: await pg.keyboard.press("Enter")
        async def wheel(d):
            for k in range(6): await pg.mouse.wheel(0,d/6); await snap()
        class PGW:
            pass
        async def W(ms): await hold(ms)
        pg.wait_for_timeout=lambda ms: hold(ms)
        async def typ_raw(t):
            for ch in t: await pg.keyboard.type(ch); await snap()
        await pg.goto(B+"/lang/en"); await pg.goto(B+"/")
        await pg.evaluate("localStorage.setItem('theme','light')"); await pg.reload(); await W(600)
        await cap("The student opens the site: no sign-up, no name. The red emergency bar is always visible."); await W(4000)
        await wheel(450); await W(2200); await wheel(-450); await W(900)
        await cap("Language and theme can be switched at any time (Arabic is right-to-left)")
        await clk("a[href^='/lang/']"); await W(2200); await clk("a[href^='/lang/']"); await W(1500)
        await cap("The student starts the chat")
        await clk("a[href='/chat'],a.btn.primary"); await W(1800)
        await cap("Quick buttons or free text: first, a question about the unit")
        await typ("#msg","what services does the unit offer?"); await W(4500)
        await cap("Every message is checked for crisis first, then answered from approved text")
        await typ("#msg","I feel anxious before my exams"); await W(4500)
        await cap("The student decides to book a session")
        await typ("#msg","I want to book a session"); await pg.wait_for_selector("#booking:not([hidden])"); await W(2500)
        await cap("Step 1: pick a day on the calendar (working days only)")
        await clk(".cal-d:not(.off)",3); await W(2000)
        await cap("Step 2: pick a time")
        await clk("#booking input[name=time] + span",1); await W(1800)
        await cap("Step 3: pick how the unit should contact you: only the matching box appears")
        await clk("#booking input[name=method] + span",0); await W(2500)
        await cap("Phone number is validated (Egyptian mobile format)")
        await clk("#contact"); await typ_raw("12345"); await W(500)
        await clk("#booking button[type=submit]"); await W(2800)
        await pg.fill("#contact",""); await typ_raw("01012345678"); await W(1200)
        await cap("Confirm: no name is asked, nothing else is kept")
        await clk("#booking button[type=submit]"); await W(5500)
        await cap("The assistant returns a booking ID; the unit will call at the chosen time"); await W(3500)
        await cap("If the student rates the answer only a yes or no is stored")
        await W(2500)
        await cap("Leaving: the student closes the page. Nothing from the chat remains."); await W(3500)
        await cap("")

        await br.close()
asyncio.run(main())
json.dump(frames,open(OUT+".json","w")); print(len(frames))
