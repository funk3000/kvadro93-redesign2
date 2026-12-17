import sys,asyncio,os,hashlib,urllib.request,concurrent.futures as cf
CACHE='/workspace/work/.imgcache'; os.makedirs(CACHE,exist_ok=True)
POOL=cf.ThreadPoolExecutor(16)
def fetch(u):
    k=os.path.join(CACHE,hashlib.md5(u.encode()).hexdigest())
    if os.path.exists(k):
        d=open(k,'rb').read(); ct=open(k+'.ct').read(); return d,ct
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 Chrome/124'}),timeout=20); d=r.read(); ct=r.headers.get('content-type','')
    except Exception as e:
        d=b''; ct='text/plain'
    open(k,'wb').write(d); open(k+'.ct','w').write(ct); return d,ct
async def route(rt):
    u=rt.request.url
    if 'mc.yandex' in u or 'google-analytics' in u or 'googletagmanager' in u or 'recaptcha' in u or 'yandex.ru/sprav' in u or 'rutube' in u or 'youtube' in u: return await rt.abort()
    loop=asyncio.get_event_loop(); d,ct=await loop.run_in_executor(POOL,fetch,u)
    if not d: return await rt.abort()
    await rt.fulfill(body=d,headers={'content-type':ct,'access-control-allow-origin':'*'})

from playwright.async_api import async_playwright
from PIL import Image
# usage: ss.py URL outprefix [widths comma] [maxparts]
async def main(url,out,widths,maxparts):
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in widths:
            h={1440:900,820:1180,390:844}.get(w,900)
            pg=await b.new_page(viewport={'width':w,'height':h})
            await pg.route(lambda u: not u.startswith('http://localhost'), route)
            try:
                await pg.goto(url,wait_until='load',timeout=45000)
            except Exception as e: print('goto',e)
            await pg.wait_for_timeout(1500)
            for y in range(0,20000,700):
                await pg.evaluate(f"window.scrollTo(0,{y})"); await pg.wait_for_timeout(60)
            await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(600)
            sw=await pg.evaluate("[document.documentElement.scrollWidth,innerWidth]")
            print(w,'scrollWidth',sw)
            f=f'{out}_{w}.png'
            await pg.screenshot(path=f,full_page=True)
            im=Image.open(f); H=im.height; ch=int(h*1.6)
            n=0
            for i,y in enumerate(range(0,H,ch)):
                if i>=maxparts: break
                c=im.crop((0,y,w,min(H,y+ch))).convert('RGB')
                if w>1000: c=c.resize((c.width*2//3,c.height*2//3))
                c.save(f'{out}_{w}_p{i}.jpg',quality=70); n+=1
            print(f,'h',H,'parts',n)
            await pg.close()
        await b.close()
a=sys.argv
asyncio.run(main(a[1],a[2],[int(x) for x in (a[3] if len(a)>3 else '1440,820,390').split(',')],int(a[4]) if len(a)>4 else 8))
