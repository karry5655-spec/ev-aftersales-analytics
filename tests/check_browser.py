"""Standalone local/Pages smoke tests with browser-rendered screenshots."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

url=sys.argv[1] if len(sys.argv)>1 else Path('dashboard/index.html').resolve().as_uri()
out=Path('assets/dashboard_preview')
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    try:
        br=pw.chromium.launch(channel="chrome",headless=True)
    except Exception:
        br=pw.chromium.launch(headless=True)
    page=br.new_page(viewport={'width':1600,'height':900},device_scale_factor=1.25)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto(url,wait_until='load',timeout=75000)
    nav=page.locator('nav button')
    vals=page.locator('.value')
    def stable():
        page.wait_for_timeout(320)
        assert not errors,errors
        assert page.locator('.js-plotly-plot').count()>=1
        assert page.evaluate("document.body.scrollWidth<=window.innerWidth"),'overflow'
    for j in range(4):
        nav.nth(j).click()
        stable()
        print(j+1,vals.all_text_contents(),page.evaluate("document.body.scrollHeight"))
        if not url.startswith('http'):
            page.screenshot(path=str(out/f'0{j+1}.png'),full_page=True)
        initial=vals.first.inner_text()
        if j==0:
            assert initial=='94,046'
            page.locator('input').fill('EM')
            assert 'FS' not in page.locator('.scroll').inner_text()
            page.locator('.legendtoggle').first.click()
            page.wait_for_function("document.querySelector('.js-plotly-plot').data.some(t=>t.visible==='legendonly')",timeout=4000)
        if j==3:
            assert initial=='4,757' and vals.nth(1).inner_text()=='60'
            page.select_option('#make','TESLA')
            page.select_option('#model','MODEL Y')
            assert vals.first.inner_text()=='2,051'
            page.select_option('#my','2025')
        else:
            page.select_option('#site','EM')
            if j==0:
                assert vals.first.inner_text()=='25,192'
        page.select_option('#start','2025-06')
        page.select_option('#end','2025-12')
        stable()
        assert initial!=vals.first.inner_text()
        page.click('#reset')
        assert initial==vals.first.inner_text()
    page.set_viewport_size({'width':390,'height':844})
    for j in range(4):
        nav.nth(j).click()
        stable()
    print('PASS: 4 pages, date/site/product filters, reset, search, legend, mobile')
    br.close()

