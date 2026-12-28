import pandas as pd,re
def read(f):return pd.read_csv(f,dtype=str,keep_default_na=False)
p=read('../results/instructional_evidence.csv')
i=read('../results/inventory.csv')
e=p[p.school_level.eq('elementary')]
x=e.merge(i.query("achievement=='True'")[['school_id','sector','LEAID']],validate='m:1')
x=x[x.school_id.isin(x[x.label_delivery.eq('True')|x.delivery_structure.isin(['strand','whole_school'])].school_id)&~x.school_id.isin(x[x.model_evidence.eq('reported')].school_id)].copy()
r=read('data/reports/hand_coding/current/reviews.csv')
s=read('data/curated/program_history/allocation_schedules.csv')
b=read('data/curated/program_history/program_status_history.csv').merge(p[['site_id','school_id']],validate='m:1')
y=x[x.delivery_structure.isin(['strand','whole_school'])].copy()
a=y.assign(schedule_id=y.elementary_model_selected_schedule_ids.str.split(' | ',regex=False)).explode('schedule_id').merge(s,on=['schedule_id','site_id','school_id'])
k=a[a.grade_scope.str.fullmatch('K(-[1-9])?')]
from pathlib import Path
out=Path('../audit_out')
out.mkdir(exist_ok=True)
def join(v):return ' ; '.join(sorted(set(v)-{''}))
def save(d,n):d.to_csv(out/(n+'.csv'),index=False)
def models(d):
 return d.groupby('district_ids').elementary_model_labels_normalized.agg(join).to_dict()
pool=e[e.model_evidence.eq('reported')&e.district_ids.ne('')&~e.school_id.isin(x.school_id)]
district=models(pool)
lang=pool[pool.reported_instruction_languages.ne('')].groupby(['district_ids','reported_instruction_languages']).elementary_model_labels_normalized.agg(join).to_dict()
pat=r'(?i)(?:100|[1-9]0|85|75|65|95)\s*(?:%|[/：:]\s*\d{1,2}\b)|full immersion|all core (?:content|subjects)'
notes=[]
for df,fields in [(r,['notes','source_quote']),(b,['notes']),(s,['notes'])]:
 for _,t in df[df.school_id.isin(x.school_id)].iterrows():
  txt=' '.join(t[f] for f in fields);txt=re.sub(r'https?:\S+', '',txt);m=re.search(pat,txt)
  if m:notes.append(dict(school_id=t.school_id,site_id=t.get('site_id',''),record=t.get('review_id',t.get('schedule_id',t.get('status_id',''))),source=t.get('evidence_url',t.get('source_id','')),excerpt=txt[max(0,m.start()-90):m.end()+150]))
notes=pd.DataFrame(notes);save(notes,'note_leads')
future=y.merge(s,on=['school_id','site_id']).query("school_year=='2026-27' and grade_scope=='K'")
ks=k[k.model_evidence.isin(['multiple','missing_label']) & k.grade_support_status.isin(['EXPLICIT_GRADE','CAMPUS_GRADE_BAND_MODEL'])]
save(ks[['school_id','school_name','site_id','district_names','grade_scope','reported_model_label','percentage_basis','schedule_status','notes','source_id','source_locator']],'selected_K')
save(future[['school_id','school_name','site_id','district_names','reported_model_label','evidence_review_status','source_locator']],'future_K')
rows=[]
for i,g in y.groupby('school_id'):
 h=g.iloc[0];u=ks[ks.school_id==i];f=future[future.school_id==i]
 peer=district.get(h.district_ids,'')
 same=join(lang.get((h.district_ids,v),'') for v in g.reported_instruction_languages)
 if 'conflict' in set(g.model_evidence):q='conflict'
 elif g.k_model.ne('').any():q='existing K'
 elif len(u):q='qualified K'
 elif len(f):q='2026-27 K only for review'
 elif 'later_only' in set(g.model_evidence):q='later evidence'
 elif 'multiple' in set(g.model_evidence) or 'missing_label' in set(g.model_evidence):q='other label'
 elif i in set(notes.school_id):q='note lead'
 elif peer:q='district lead'
 else:q='no direct lead'
 rows.append(dict(school_id=i,state=h.state_code,district=h.district_names,lea=h.LEAID,school=h.school_name,sector=h.sector,queue=q,model=join(u.reported_model_label),future=join(f.reported_model_label),peer=peer,same_languages=same,note=i in set(notes.school_id),operation=join(g.operation_status),working='1' in set(g.in_working_cohort),evidence=join(g.model_evidence)))
d=pd.DataFrame(rows);assert len(d)==397
save(d,'schools')
for keys,n in [(['state'],'states'),(['state','district','lea'],'districts')]:
 save(d.groupby(keys+['queue']).size().unstack(fill_value=0).assign(total=lambda z:z.sum(axis=1)).sort_values('total',ascending=False).reset_index(),n)
print(d.queue.value_counts(),d.peer.ne('').sum(),d.same_languages.ne('').sum(),d.note.sum(),d.working.sum())
print(d[d.queue=='qualified K'].groupby(['district','model']).size().to_dict())
print(d[d.future!=''].groupby(['district','future']).size().to_dict())
print(d[d.peer.ne('')].groupby(['district','peer']).size().nlargest(6))
print(d[d.queue=='existing K'].model.value_counts())
