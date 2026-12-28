"""From repo root, run python -m analysis.linkage.new_mexico after florida_batch.
Public snapshot is a statewide review ledger, not a Stanford-selected list.
Read IDs as strings. Consult basis and notes before using a descriptive field.
Annual assumptions are conditional on operation, not actual cohort exposure.
"""
import pandas as pd
from .el_paso import O, S, read

URL = {
    "sf": "https://ramirezthomas.sfps.info/o/rte/article/1792518",
    "cielo": "https://www.sfps.info/o/cces/",
    "sal": "https://www.sfps.info/o/ses",
    "ecra": "https://web.ped.nm.gov/wp-content/uploads/2025/01/SIT-M-BOY-El-Camino-Real-ES.pdf#page=1",
    "ecra2": "https://ecra.sfps.info/",
    "kearny": "https://core-docs.s3.amazonaws.com/documents/asset/uploaded_file/1714541/2018_SFPS_School_Information_Booklet_Final_Pdf.pdf#page=10",
    "gadsden": "https://www.nmlegis.gov/handouts/ALESC%20092717%20Item%208%20h%20-%20Gadsden%20Independent%20School%20District%20-%20WIDA%20ACCESS%202.0%20Assessment.pdf#page=5",
    "central": "https://web.ped.nm.gov/wp-content/uploads/2025/01/Central-Consolidated-TESR-SY20-21.pdf#page=69",
    "apache": "https://web.ped.nm.gov/wp-content/uploads/2024/12/BMEP-Recognition-Awards-for-Schools-Spring-2024.pdf#page=3",
    "dem": "https://columbus.demingps.org/",
    "torres": "https://rst.demingps.org/school_info/principal",
    "lc": "https://core-docs.s3.us-east-1.amazonaws.com/documents/asset/uploaded_file/2256/LCPS/3806022/Regular_Session_12-12-2023-STAFF-RCC6BiDRG_2305843009216045844_.pdf#page=56",
    "east": "https://webapp.cal.org/DualLanguage/DLDetails.aspx?id=109",
    "pad": "https://web.ped.nm.gov/wp-content/uploads/2025/04/NM_CS_Profile_Los_Padillas_BRIEF.pdf#page=7",
    "alamosa": "https://alamosa.aps.edu/our-school/dual-language",
    "sanchez": "https://gisccs.aps.edu/our-school/academics",
    "dolores": "https://web.ped.nm.gov/wp-content/uploads/2025/05/2025-BMEP-Awards.pdf#page=4",
    "navajo": "https://navajo.aps.edu/our-school",
    "wherry": "https://wherry.aps.edu/contact-us",
    "chavez": "https://reginaldchavez.aps.edu/our-school/programs",
    "adobe": "https://web.ped.nm.gov/wp-content/uploads/2025/01/Adobe-Acres-Elementary.pdf#page=6",
    "cdha": "https://www.aps.edu/about-us/board/documents/charter-schools-documents/christine-duncan-heritage-academy-2025-final-renewal-application#page=25",
    "nmis": "https://www.nmis.org/bilingual-immersion/",
    "nmis2": "https://web.ped.nm.gov/wp-content/uploads/2025/05/2025-BMEP-Awards.pdf#page=16",
    "raices": "https://www.raicesdelsaber.org/academics",
    "raices2": "https://web.ped.nm.gov/wp-content/uploads/2025/01/Raices-del-Saber-Xinachtli-Community-School-Contract-2024-2029.pdf#page=9",
    "taos": "https://teredovalpage.com/wp-content/uploads/2014/11/somos-taosenos.pdf#page=24",
    "wida": "https://web.ped.nm.gov/wp-content/uploads/2025/08/DL-Project_Phase-I-Report_FINAL_Accessible-7-31-25.pdf#page=24"
}

def process(q, sites, conf):
    out = q.copy()
    nm = q[(q.state=='NM') & (q.year=='inventory')].set_index('site_id',verify_integrity=True)
    assert nm.school_id.is_unique
    log = {}
    def select(district, name):
        z = nm[(nm.district==district) & nm.school.isin([name,name+' Elementary School'])]
        assert len(z)==1,(district,name,len(z))
        return z.index[0]

    def record(i, refs, notes, a='', d='', p='', basis='campus', annual=True):
        assert i not in log
        m = out.site_id.eq(i)
        assert m.sum()==5 and out.loc[m,'event_hold'].eq('False').all()
        if not annual:
            m &= out.year.eq('inventory')
        for field,value in [('allocation',a),('delivery',d),('population',p)]:
            if not value:
                continue
            assert out.loc[m,field].eq('').all() and out.loc[m,field+'_method'].eq('unknown').all(),(i,field)
            out.loc[m,field]=value
            out.loc[m,field+'_method']='continuity_'+basis
            out.loc[m & out.year.eq('inventory'),field+'_method']=basis
        log[i]=[a,d,p,basis,'inventory_only' if not annual else 'conditional_continuity',
                ' | '.join(URL[r] if r in URL else r for r in refs.split()),notes]

    for name,code in [('Berino','BE'),('Chaparral','CES'),('Desert Trail','DT'),
                      ('North Valley','NV'),('Riverside','RS'),('Vado','VE'),('Yucca Heights','YH')]:
        i=select('Gadsden',name)
        assert 'K' in sites.at[i,'programme_grade_scopes']
        assert 'DL' in set(conf.loc[conf.site_id.eq(i),'reported_model_label'])
        record(i,'gadsden',f'2017 district slides 4–6. {code} mapped by campus initials and later state DL listing. K–6 model explicit. Strand inferred from aggregate English-only enrollment across the eight hosts, not verified individually.',
               '50/50','strand','two_way','district_inference')
    for name in ['Sunrise','Anthony','Loma Linda']:
        record(select('Gadsden',name),'gadsden','Transitional in 2017, later DL evidence. No verified change date or new ratio.','',basis='hold',annual=False)
    for name in ['Newcomb','Eva B. Stokely']:
        i=select('Central',name)
        assert sites.at[i,'reported_instruction_languages']=='Navajo'
        record(i,'central','District 2020–21 report p.69 identifies Navajo DL model. State 2024–25 roster anchors these campuses. Second site began in 2021–22. No individual start inferred.',a='90/10',basis='district_inference')
    record(select('Farmington','Apache'),'apache','2024 state recognition, K cohort and Diné/English schedule. Upper grade scope differs across sources.',a='50/50')
    record(select('Deming','Columbus'),'dem','School explicitly identifies equal English and Spanish model.',a='50/50')
    record(select('Deming','Ruben S. Torres'),'torres','Principal distinguishes English-only and dual programs.',d='strand')
    record(select('Taos','Enos Garcia'),'taos','2014 principal account pp.23–24 specifies K ratio, two classrooms and language groups. Old evidence, recheck for changes.',
           '90/10','strand','two_way','historical_description')
    record(select('','Taos International Charter School'),'source-6a5b1e06e76b52789f0efdfe5765054b','Registry feature 109 specifies K–3 only. Later heritage program separate.',a='50/50',basis='registry_note')
    record(select('','Raices del Saber Xinachtli Community School'),'raices raices2','K two-way model. Whole school inferred from the 2024–29 charter educational program.',
           '90/10','whole_school','two_way','charter_inference')
    sf='Santa Fe'
    record(select(sf,'Cesar Chavez'),'sf cielo','Cielo Azul at same 6251 Jaguar Drive as CCD 350237000759. Both tracks described. Two-way in 2024. Date of ratio unverified.',
           '50/50','strand','two_way','address_link')
    record(select(sf,'El Camino Real Academy Community'),'sf ecra ecra2','2024 district and state agree on K and two-way. District describes whole school, campus says most participate. Hold delivery.',
           a='80/20',p='two_way',basis='dated_policy')
    record(select(sf,'Salazar'),'sal','Campus explicitly names K–6 strand.',d='strand')
    record(select(sf,'R.M. Sweeney'),'sf','2024 district specifies equal split and identifies El Camino Real as only whole school. Strand inferred.',
           '50/50','strand',basis='district_inference')
    record(select(sf,'Ramirez Thomas'),'sf','2024 K–3 strand expanding. Spanish heritage population supports provisional one-way classification. Do not infer earlier grade reach.',
           '50/50','strand','one_way','population_inference')
    record(select(sf,'Kearny'),'sf kearny','2018 bilingual strand but 2024 district describes heritage instruction. Hold pending program history.',basis='hold',annual=False)
    ab='Albuquerque'
    record(select(ab,'George I. Sanchez Charter'),'sanchez','4050 118th SW matches CCD 350006001114 despite registry name. Site gives equal split.',a='50/50')
    record(select(ab,'Navajo'),'navajo','Campus model label only. Do not infer partner language from school name.',a='90/10')
    record(select(ab,'Dolores Gonzales'),'dolores','State award profile specifies equal instruction K–5. No explicit count of participating classes.',a='50/50')
    record(select(ab,'Wherry'),'wherry','Staff directory explicitly labels dual language strand.',d='strand')
    record(select(ab,'Reginald Chavez'),'chavez','K–5 strand in campus history. State heritage label discrepancy requires operation review.',d='strand',basis='historical_description')
    record(select(ab,'Adobe Acres'),'adobe','State school assessment identifies dual and English strands.',d='strand')
    record(select(ab,'Alamosa'),'alamosa','Campus describes separate English Plus and DL placements.',d='strand')
    record(select(ab,'Los Padillas'),'pad','State profile explicitly includes all pupils in every grade.',d='whole_school')
    record(select(ab,'Christine Duncan Heritage Academy Charter School'),'cdha','2025 renewal p.25 reports 50/50 to 90/10 during renewal term. Effective year unknown.',
           a='90/10',basis='transition',annual=False)
    record(select(ab,'New Mexico International School'),'nmis nmis2','Schoolwide charter immersion inferred from curriculum and all-student goal. Spanish range 80–90% in K. No point estimate.',d='whole_school',basis='charter_inference')
    record(select('Las Cruces','East Picacho'),'lc east','CAL program title identifies two-way. District reports multiple allocations. No checkbox inferred.',p='two_way',basis='directory_title')
    for i,t in nm.iterrows():
        if i not in log:
            if t.district=='Las Cruces':
                record(i,'lc','District reports 50/50 and 90/10 in fall 2023. No campus mapping recovered in bulk.',basis='district_screen',annual=False)
            else:
                record(i,'wida','Registry and statewide screen only. Aggregate ratios not assigned. No individual clearance.',basis='registry_screen',annual=False)
    out['A']=out.allocation.ne('')
    out['D']=out.delivery.isin(['strand','whole_school'])
    out['both']=out.A & out.D
    out['all_three']=out.both & out.population.isin(['one_way','two_way'])
    ledger=pd.DataFrame.from_dict(log,orient='index',columns=['add_allocation','add_delivery','add_population','basis','scope','references','notes'])
    ledger=nm[['school_id','district','school','allocation','delivery','population']].join(ledger).join(sites[['programme_grade_scopes']])
    ledger['no_listed_K']=~ledger.programme_grade_scopes.str.contains('K')
    for k in ['allocation','delivery','population']:
        ledger['missing_'+k]=ledger[k].eq('') & ledger['add_'+k].eq('')
    return out,ledger.reset_index()

if __name__=='__main__':
    q=read(O/'florida_models.csv')
    out,log=process(q,read(O/'instructional_evidence.csv').set_index('site_id',verify_integrity=True),
                    read('data/curated/program_history/program_configurations.csv'))
    assert not out.duplicated(['site_id','year']).any()
    assert not out[out.event_hold=='True'].both.any()
    linked=read(O/'continuity_comparison.csv').school_id
    for t in [q,out]:
        inv=t[(t.year=='inventory')&t.school_id.isin(linked)].copy()
        for g in [inv[inv.state=='NM'],inv]:
            f=pd.DataFrame({k:g[k].astype(str).eq('True') for k in ['A','D','both','all_three']}).groupby(g.school_id).max()
            print(len(f),f.sum().to_dict(),'neither',sum(~f.A & ~f.D))
    log.to_csv(S/'new_mexico.csv',index=False)
    out.to_csv(O/'nm_models.csv',index=False)
