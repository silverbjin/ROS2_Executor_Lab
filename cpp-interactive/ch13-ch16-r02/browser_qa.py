from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
import sys, os
p=Path(sys.argv[1]).resolve()
student=sys.argv[2]=='student'
checks={}; errors=[]; requests=[]
with sync_playwright() as sp:
 b=sp.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 print('browser',b.version,flush=True)
 ctx=b.new_context(offline=True,viewport={'width':1440,'height':900})
 page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
 page.goto(p.as_uri()); assert page.locator('#concepts button').count()==93; checks['local_file_offline_load']='PASS'
 page.locator('#cq').fill('람다');assert page.locator('#concepts button').count()==2;page.locator('#concepts button').first.click()
 page.locator('#chapter').select_option('13');page.locator('#repo').select_option('S');page.locator('#fq').fill('sensor_pub.cpp');assert page.locator('#files button').count()==1;page.locator('#files button').first.click()
 selected=page.locator('#code .hit').count();assert selected>0;assert page.locator('#paths a').count()==1;checks['search_filters_path_links']='PASS'
 page.locator('#code .hit .num').first.click();assert page.locator('#at button').count()>0;page.locator('#at button').first.click();checks['line_to_concepts']='PASS'
 page.locator('#back').click();page.locator('#fq').fill('sensor_pub.cpp');page.locator('#ranges button').last.click()
 assert page.locator('#code .hit').first.get_attribute('data-line')=='86'
 assert page.evaluate('''()=>{const e=document.querySelector('#code'),h=e.querySelector('.hit');return e.scrollTop>0&&h.getBoundingClientRect().top>=e.getBoundingClientRect().top-1&&h.getBoundingClientRect().top<e.getBoundingClientRect().bottom}''')
 checks['click_highlight_auto_scroll']='PASS'
 page.locator('#prev').click();assert page.locator('#code .hit').first.get_attribute('data-line')=='61';page.locator('#next').click();assert page.locator('#code .hit').first.get_attribute('data-line')=='86';checks['previous_next']='PASS'
 page.locator('#fq').fill('no-such-file-zzz');assert page.locator('#files button').count()==0;assert page.locator('#code .empty').count()==1;page.locator('#back').click();checks['empty_reset']='PASS'
 # Every concept and every original rendered; all embedded byte data and every mapped range tested in JS.
 result=page.evaluate('''()=>{let all=0,rangeCount=0,concepts=0,files=0;for(const [id,f] of Object.entries(D.files)){const lines=textLines(id);if(lines.length!==f.lines)throw Error(id);files++}for(let x of D.concepts){c=x;fid=x.rows[0]?.[0]||null;ri=0;show();if(x.rows.length?!document.querySelector('#code .hit'):!document.querySelector('#code .empty'))throw Error(x.id);concepts++;for(let [id,rs] of x.rows){all++;for(let [a,b] of rs){if(a<1||b>textLines(id).length||a>b)throw Error(x.id+id);rangeCount++}}}for(let id of Object.keys(D.files)){c=D.concepts.find(x=>x.rows.some(r=>r[0]===id));fid=id;ri=0;show();let rows=document.querySelectorAll('#code .line');if(rows.length!==D.files[id].lines||!document.querySelector('#code .hit'))throw Error(id);let i=0;for(let row of rows){if(row.lastChild.textContent!==textLines(id)[i++])throw Error(id+' content')}}return {concepts,files,all,rangeCount}}''')
 assert result==({'concepts':93,'files':144,'all':4372,'rangeCount':21581} ),result;checks['all_concepts_sources_render_and_ranges']='PASS'
 page.locator('#back').click();page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth');checks['mobile_no_page_overflow']='PASS'
 assert len(errors)==0,errors;assert all(x.startswith('file:') for x in requests),requests;checks['no_js_errors_no_external_requests']='PASS'
 print(json.dumps({'checks':checks,'coverage':result,'errors':errors,'requests_count':len(requests),'browser':b.version},ensure_ascii=False),flush=True)
 b.close()
