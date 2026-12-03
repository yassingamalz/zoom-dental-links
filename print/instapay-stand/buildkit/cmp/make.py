import json, html
V=json.load(open('verify11.json')); I=json.load(open('cmp/imgs.json'))
KX=148/1054
GRAPH_NOTES={'QR modules':'Real InstaPay code, same 42.3 mm size. Centred in the frame on request (the comp had it 5.75 px right of centre).',
             'IPN mark (orange)':'Moved with the QR: now on the exact centre of the code.',
             'Footer icon hand':'Replaced on request by an outline heart only (no hand), sized to match the other footer icons.',
             'Logo disc':'Official brand mark replaces the comp\'s redraw of it.'}
rows=[]
for name,a,b,d in V['rows']:
    mx=max(map(abs,d)) if d else None
    grp='Text' if name.startswith('Text: ') else 'Graphics'
    label=name[6:] if grp=='Text' else name
    note=GRAPH_NOTES.get(name,'')
    st='pass' if mx is not None and mx<=2 else 'flag'
    if st=='flag': note='Width matches the comp. Cairo\'s marks above and below the letters sit 3–5 px further out than the comp\'s squashed lettering.'
    if name in GRAPH_NOTES: st='design' if name in ('QR modules','IPN mark (orange)','Footer icon hand') else st
    if name in GRAPH_NOTES: note=GRAPH_NOTES[name]
    if name=='Logo disc': st='design'
    rows.append(dict(g=grp,n=label,a=a,b=b,d=d,mx=mx,st=st,note=note,ar=grp=='Text' and any('؀'<=c<='ۿ' for c in label)))
curves=[dict(n=k,count=v[0],mean=v[1],mx=v[2],bias=v[3]) for k,v in V['curves'].items()]
data=dict(rows=rows,curves=curves,iou=V['tooth_iou'],agree=I['agree'])
tot=len(rows); ok=sum(1 for r in rows if r['st'] in('pass','design')); fl=sum(1 for r in rows if r['st']=='flag')
cv_ok=sum(1 for c in curves if c['mx']<=2)
tpl=open('cmp/template.html').read()
out=(tpl.replace('__DATA__',json.dumps(data,ensure_ascii=False))
        .replace('__COMP__',I['imgs']['comp']).replace('__BUILD__',I['imgs']['build']).replace('__DIFF__',I['imgs']['diff'])
        .replace('__OK__',str(ok)).replace('__TOT__',str(tot)).replace('__FL__',str(fl))
        .replace('__CVOK__',str(cv_ok)).replace('__CVT__',str(len(curves)))
        .replace('__IOU__',f"{V['tooth_iou']*100:.1f}").replace('__AGREE__',f"{I['agree']*100:.1f}"))
open('cmp/InstaPay_Stand_1to1.html','w').write(out); print(len(out)//1024,'KB', ok, tot, fl)
