from pathlib import Path
import sys,re,os
from playwright.sync_api import sync_playwright
import json,collections
html=Path(sys.argv[1]); D=json.loads(re.search(r'<script id="dataset" type="application/json">(.*?)</script>',html.read_text(),re.S)[1]);url=html.resolve().as_uri();Path('qa').mkdir(exist_ok=True)
rows=[];errors=[];external=[];extra={}
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox'])
 ctx=browser.new_context(viewport={'width':1440,'height':1000},offline=True,accept_downloads=True);page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
 page.goto(url);page.wait_for_selector('#next')
 for i,s in enumerate(D['simulations']):
  for j,c in enumerate(s['cases']):
   r={'id':s['id'],'case':j,'status':'PASS'}
   try:
    page.locator(f'[data-sim="{i}"]').evaluate("e=>e.click()")
    if j:page.locator('#mut').evaluate("e=>e.click()")
    assert page.locator('h1').inner_text()==s['title']
    page.locator('#predict').fill(c['answer'])
    for k,t in enumerate(c['steps']):
     page.locator('#next').evaluate("e=>e.click()")
     assert int(page.locator('.line.current').get_attribute('data-line'))==t['line']
     assert page.locator('.stategrid').inner_text().strip()
     # every modeled state's value appears on UI
     assert all(v in page.locator('.stategrid').inner_text() for a,v in t['state'])
    assert page.locator('#next').is_disabled()
    page.locator('#check').evaluate("e=>e.click()");assert 'PASS' in page.locator('#verdict').inner_text()
    page.locator('#prev').evaluate("e=>e.click()"); assert not page.locator('#next').is_disabled()
    for k in range(3):page.locator('#hintBtn').evaluate("e=>e.click()")
    assert c['answer'] in page.locator('#hints').inner_text()
    page.locator('#reset').evaluate("e=>e.click()");assert page.locator('.line.current').count()==0
   except Exception as e:r['status']='FAIL';r['reason']=str(e)
   rows.append(r)
 print('cases',collections.Counter(r['status'] for r in rows),flush=True)
 for i,m in enumerate(D['legacy']):
  try:
   page.locator('#tabMut').evaluate("e=>e.click()"); page.locator('#legacySelect').select_option(str(i)); page.locator('#legacyPred').fill(m['expected'] if m['expected'] is not None else 'COMPILE_FAIL');page.locator('#legacyCheck').evaluate("e=>e.click()");assert 'PASS' in page.locator('#legacyResult').inner_text()
   for j in range(3):page.locator('#legacyHint').evaluate("e=>e.click()")
   assert '정답:' in page.locator('main').inner_text(); extra[m['id']]='PASS'
  except Exception as e:extra[m['id']]='FAIL';errors.append(str(e))
 try:
  page.locator('#tabSlides').evaluate("e=>e.click()");assert page.locator('[data-slide]').count()==198
  for i in range(198):
   page.locator('[data-slide]').nth(i).evaluate('e=>e.click()');assert D['slides'][i]['id'] in page.locator('#slideDetail').inner_text()
  page.locator('#slideSearch').fill('S105');assert page.locator('[data-slide]').count()==1
  page.locator('[data-slide]').evaluate("e=>e.click()");assert 'SIM23' in page.locator('#slideDetail').inner_text()
  extra['slide_index']='PASS'
 except Exception as e:extra['slide_index']='FAIL';errors.append(str(e))
 try:
  page.locator('#tabSim').evaluate("e=>e.click()");page.locator('[data-sim="32"]').evaluate("e=>e.click()");page.locator('[data-level="advanced"]').evaluate("e=>e.click()");assert '변경 코드' in page.locator('#mut.active').inner_text()
  page.locator('[data-level="mid"]').evaluate("e=>e.click()"); assert page.locator('#base.active').count()==1
  page.locator('[data-level="basic"]').evaluate("e=>e.click()"); page.locator('#next').evaluate("e=>e.click()");page.locator('#next').evaluate("e=>e.click()");page.locator('#next').evaluate("e=>e.click()");page.locator('[data-token="auto"]').first.evaluate("e=>e.click()");assert '타입' in page.locator('#tokenExplain').inner_text()
  page.screenshot(path='qa/desktop_SIM33.png',full_page=True);extra['difficulty_token']='PASS'
 except Exception as e:extra['difficulty_token']='FAIL';errors.append(str(e))
 try:
  page.locator('#tabRecord').evaluate("e=>e.click()")
  with page.expect_download() as dl:page.locator('#exportJSON').evaluate("e=>e.click()")
  json.loads(Path(dl.value.path()).read_text())
  with page.expect_download() as dl:page.locator('#exportMD').evaluate("e=>e.click()")
  assert 'P12 학습 기록' in Path(dl.value.path()).read_text()
  page.reload();page.wait_for_selector('#tabRecord');page.locator('#tabRecord').evaluate("e=>e.click()");assert page.locator('tbody tr').count()>=101
  extra['export_and_persistence']='PASS'
 except Exception as e:extra['export_and_persistence']='FAIL';errors.append(str(e))
 try:
  page.set_viewport_size({'width':390,'height':844});page.locator('#tabSim').evaluate("e=>e.click()");page.locator('[data-sim="32"]').evaluate("e=>e.click()");page.locator('#next').evaluate("e=>e.click()");page.screenshot(path='qa/mobile_SIM33.png',full_page=True)
  assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1');extra['mobile']='PASS'
 except Exception as e:extra['mobile']='FAIL';errors.append(str(e))
 extra['offline']='PASS' if not external else 'FAIL';extra['no_pageerror']='PASS' if not errors else 'FAIL'
 browser.close()
json.dump(dict(cases=rows,extra=extra,errors=errors,external_requests=external),open('qa/browser.json','w'),ensure_ascii=False,indent=2)
print(collections.Counter(r['status'] for r in rows),collections.Counter(extra.values()),errors[:3],flush=True)

assert all(r['status']=='PASS' for r in rows) and all(v=='PASS' for v in extra.values()), (rows,extra,errors)
