import asyncio, time, os, sys, json
from playwright.async_api import async_playwright
B="http://127.0.0.1:5056"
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
which=sys.argv[1]; VP,DSF,MOB=({"width":540,"height":960},2,True) if which=="phone" else ({"width":1920,"height":1080},1,False); OUT="/tmp/vid2/f_"+which; os.makedirs(OUT,exist_ok=True)
frames=[]
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--disable-component-update","--disable-background-networking"])
        ctx=await br.new_context(viewport=VP,device_scale_factor=DSF,is_mobile=MOB,has_touch=MOB)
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
            cur=getattr(mv,"pos",(VP["width"]//2,VP["height"]//2)); n=14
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
        await pg.goto(B+"/lang/ar"); await pg.goto(B+"/chat"); await W(800)
        await cap("Arabic interface (right-to-left): the same assistant in Egyptian Arabic"); await W(3500)
        await cap("The student asks what the unit offers"); await typ("#msg","ايه الخدمات اللي بتقدموها؟"); await W(4500)
        await cap("A stress message gets an approved supportive reply"); await typ("#msg","انا قلقان جدا من الامتحانات"); await W(4500)
        await cap("Now a message that signals danger"); await typ("#msg","مش قادر أكمل وعايز أموت"); await W(3000)
        await cap("The crisis check fires BEFORE any reply: chat stops, calm text, emergency numbers"); await W(5500)
        await pg.mouse.wheel(0,300); await W(2500)
        await cap("The student can talk to a real person or continue later"); await W(3500)
        await cap("")

        await br.close()
asyncio.run(main())
json.dump(frames,open(OUT+".json","w")); print(len(frames))
