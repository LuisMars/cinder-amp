import asyncio
from playwright.async_api import async_playwright as P
R="document.getElementById('stat').textContent=='Ready'"
async def main():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--autoplay-policy=no-user-gesture-required','--use-file-for-fake-audio-capture=../web/di_chug.wav'])
    g=await b.new_page(viewport={'width':1100,'height':900});g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print('C',m.text[:150]) if m.type=='error' else None)
    q=lambda s:g.evaluate(s)
    await g.goto('http://localhost:8123/');await g.wait_for_function(R,timeout=120000);await g.wait_for_timeout(5000);await g.screenshot(path='s1.png',full_page=True)
    n=await q("PRESETS.length");o=[]
    for i in range(n):
        await g.click('#preset');await g.click('#a%d'%i) if i else None;await g.wait_for_timeout(150);o.append((await g.inner_text('#preset'))[:16]+str(await q("document.querySelectorAll('#knobs label').length"))+'/'+str(await q("document.querySelectorAll('#bay button').length")))
    print(o)
    await g.click('#preset');await g.click('#a0');await g.wait_for_timeout(300);await g.wait_for_function(R,timeout=120000);await g.click('#play');await g.wait_for_timeout(300)
    await g.click('#sb');await g.wait_for_timeout(300);await g.wait_for_function(R,timeout=120000);print(await g.inner_text('#abn'),await g.inner_text('#preset'))
    import time;t=time.time();await g.click('#sa');await g.wait_for_timeout(160);await g.wait_for_function(R);print('AB back',round(time.time()-t,2),await g.inner_text('#play'),await g.inner_text('#abn'))
    await g.click('#ref');await g.wait_for_timeout(400);await g.wait_for_function(R,timeout=60000);print('ref',await q("document.getElementById('ref').getAttribute('aria-pressed')"),await g.inner_text('#play'));await g.click('#ref');await g.wait_for_timeout(300);await g.wait_for_function(R,timeout=60000)
    await g.fill('#mud','8');await g.wait_for_timeout(400);await g.wait_for_function(R,timeout=60000);print('mud',await g.inner_text('#mudv'));await g.click('#mix');await g.wait_for_timeout(300);await g.wait_for_function(R,timeout=60000);await g.click('#mix')
    await g.fill('#rm','6');await g.wait_for_timeout(300);await g.wait_for_function(R,timeout=60000)
    await g.click('#s0');await g.click('#v3');print('V1',await g.inner_text('#s0'),await g.inner_text('#note'));await g.click('#pw');await g.click('#v-KT88');await g.click('#x-t');await g.wait_for_timeout(300);await g.wait_for_function(R,timeout=60000);print((await g.inner_text('#pw')).split('\n'),await q("document.querySelectorAll('#knobs label').length"));await g.wait_for_timeout(3000);await g.screenshot(path='s3.png',full_page=True)
    for _ in range(3):await g.click('#undo')
    print('undo3',await g.inner_text('#preset'))
    await g.click('#cb');await g.set_input_files('#irf','../web/c212.wav');await g.wait_for_timeout(500);print('cab',await g.inner_text('#cb'));await g.click('#undo')
    await g.click('#st-saw');await g.wait_for_timeout(300);await g.wait_for_function(R,timeout=60000);print('knobs',await q("document.querySelectorAll('#knobs label').length"));await g.click('#st-gate');await g.click('#undo');await g.click('#undo');print('undo',await g.inner_text('#preset'))
    await g.wait_for_timeout(300);await g.evaluate("window.__k=0");await g.click('#live');await g.wait_for_timeout(1500);print(await g.inner_text('#lst'));await g.fill('#k-Gain','8') if await g.query_selector('#k-Gain') else None;await g.wait_for_timeout(500);print('meter',await q("document.getElementById('mtr').style.width"));await g.click('#live')
    await g.set_viewport_size({'width':390,'height':844});await g.wait_for_timeout(4000);print('w',await q("document.documentElement.scrollWidth"));await g.screenshot(path='s2.png',full_page=True)
    await b.close()
asyncio.run(main())
