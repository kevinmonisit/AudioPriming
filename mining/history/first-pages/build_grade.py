import json,os
c=[{k:x[k] for k in('id','item','mean','en','note','scene','ear','text')} for x in json.load(open('cards.json'))]
open('grade/index.html','w').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'grade_page.html')).read().replace('/*DATA*/',json.dumps(c,ensure_ascii=False).replace('<','\\u003c')))
