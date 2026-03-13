import json, re

pubscale_android = json.load(open(r'D:/AoneCopilot/积分墙/long_text_5022d258-a8a7-429c-9aef-6317e2886f87.txt', 'r', encoding='utf-8'))
pubscale_ios = json.load(open(r'D:/AoneCopilot/积分墙/long_text_1410e5d1-5555-4c82-abed-bd9c65b17cf9.txt', 'r', encoding='utf-8'))
torox_data = json.load(open(r'D:/AoneCopilot/积分墙/torox_offer.txt', 'r', encoding='utf-8'))
adscend_data = json.load(open(r'D:/AoneCopilot/积分墙/adscend.txt', 'r', encoding='utf-8'))

SEA = {'MY','SG','TH','VN','PH','ID'}
SEA_LIST = sorted(SEA)
GKW = ['game','gaming','puzzle','casino','slots','poker','rummy','solitaire','match','quest','adventure','rpg','strategy','battle','war','hero','kingdom','empire','farm','merge','idle','tycoon','racing','shoot','craft','block','ball','card','dice','bingo','trivia','word','candy','bubble','jewel','dragon','monster','zombie','tower','defense','clash','royal','legend','saga','crush','blast','pop','run','jump','fish','cook','blossom','sort','mahjong','chess','sudoku','crossword','arcade','survival','dungeon','ludo','domino','tile','color','stack','bounce','tap','spin','lucky','fortune','treasure','pirate','ninja','knight','warrior','magic','witch','fairy','pet','zoo','aquarium','drift','speed','soccer','football','basketball','cricket','sport','sniper','gun','strike','combat','fight','okey','tongits','pusoy','jackpot','roulette','blackjack','slot','madout','shooter','fps','mew','grumbl','bouncy','jigsaw','mystical','kawaii','piano','tiles','music','rhythm','frenzy','heist','explorer','miner','fiesta','wizard','goblin','gnome','cruiser','roller','scoop','dash','jam','worm','arrow','maze','pinata','treehouse','fishing','jelly','avalon','crusade','conquest','flame','frost','king','queen','prince','princess']
GPK = ['game','games','gaming','puzzle','casino','entertainment','fun','arcade','sport','braingames']
SKW = ['survey','surveys','poll','polls','opinion','isay','ipsos']
SEP = {'com.appkarma.app','com.mintkarma.karmaburst','com.prograd.app','com.quickcash.earnmoney','com.roaster.earn.easy','com.moneytune.easy','com.rupiyo.realmoney.rewardsapp','com.viewcoins','tap.coin.make.money.online.take.surveys','com.xworld.free.welfare.game.app.io'}

def classify(name, sid, desc, vert=''):
    c = f"{name} {desc} {sid} {vert}".lower()
    if sid.lower() in SEP: return 'Survey'
    if 'gaming' in vert.lower(): return 'Game'
    for k in GKW:
        if re.search(r'\b'+re.escape(k), c): return 'Game'
    for k in GPK:
        if k in sid.lower().split('.'): return 'Game'
    for k in SKW:
        if k in c: return 'Survey'
    return 'App'

def get_region(geo):
    if not geo: return 'global'
    hu = 'US' in geo; hs = any(c in SEA for c in geo)
    if hu and hs: return 'both'
    if hu: return 'us'
    if hs: return 'sea'
    return 'other'

unified = []
for o in pubscale_android.get('offers', []):
    dr = o.get('desc',{}).get('raw','') if isinstance(o.get('desc'),dict) else ''
    unified.append({'source':'PubScale','id':o.get('id',''),'name':o.get('name','').strip(),'pkg':o.get('s_id',''),'os':'android','off_type':o.get('off_type',''),'payout':o.get('pyt',{}).get('amt',0),'countries':o.get('geo_tgt',{}).get('include',[]),'icon':o.get('crtvs',{}).get('ic_url',''),'desc':dr,'category':classify(o.get('name',''),o.get('s_id',''),dr),'goals':[{'ord':g.get('ord',i+1),'title':g.get('ttl',''),'value':g.get('gl_val',''),'instruction':g.get('instr',''),'payout':g.get('pyt',{}).get('amt',0),'reward':g.get('inapp_pyt',{}).get('amt',0),'reward_cur':g.get('inapp_pyt',{}).get('cur','Cash')} for i,g in enumerate(o.get('gls',[]))]})
for o in pubscale_ios.get('offers', []):
    dr = o.get('desc',{}).get('raw','') if isinstance(o.get('desc'),dict) else ''
    unified.append({'source':'PubScale','id':o.get('id',''),'name':o.get('name','').strip(),'pkg':o.get('s_id',''),'os':'ios','off_type':o.get('off_type',''),'payout':o.get('pyt',{}).get('amt',0),'countries':o.get('geo_tgt',{}).get('include',[]),'icon':o.get('crtvs',{}).get('ic_url',''),'desc':dr,'category':classify(o.get('name',''),o.get('s_id',''),dr),'goals':[{'ord':g.get('ord',i+1),'title':g.get('ttl',''),'value':g.get('gl_val',''),'instruction':g.get('instr',''),'payout':g.get('pyt',{}).get('amt',0),'reward':g.get('inapp_pyt',{}).get('amt',0),'reward_cur':g.get('inapp_pyt',{}).get('cur','Cash')} for i,g in enumerate(o.get('gls',[]))]})
for o in torox_data.get('response',{}).get('offers',[]):
    dev = o.get('device','').lower()
    ost = 'ios' if ('iphone' in dev or 'ipad' in dev) else 'android'
    vs = ' '.join(v.get('vertical_name','') for v in o.get('verticals',[]))
    pk = o.get('package_id',''); nm = o.get('offer_name','').strip(); ds = o.get('offer_desc','')
    pt = o.get('payout_type','').upper(); ot = pt if pt else 'CPA'
    goals = []
    for i,ev in enumerate(o.get('events',[])):
        ep = 0
        try: ep = float(ev.get('payout',0))
        except: pass
        goals.append({'ord':i+1,'title':ev.get('event_name',''),'value':'','instruction':ev.get('call_to_action','') or ev.get('event_name',''),'payout':ep,'reward':round(ep*1000),'reward_cur':'Cash'})
    tp = 0
    try: tp = float(o.get('payout',0))
    except: pass
    unified.append({'source':'Torox','id':o.get('offer_id',''),'name':nm,'pkg':pk,'os':ost,'off_type':ot,'payout':tp,'countries':o.get('countries',[]),'icon':o.get('image_url',''),'desc':ds,'category':classify(nm,pk,ds,vs),'goals':goals})

# Adscend offers
for o in adscend_data.get('offers', []):
    ts = o.get('target_system', 0)
    ost = 'android' if ts == 40 else ('ios' if ts == 50 else 'web')
    pk = ''
    nm = (o.get('adwall_name', '') or o.get('name', '')).strip()
    ds = o.get('adwall_description', '') or o.get('description', '')
    # Icon from creatives array
    ic = ''
    creatives = o.get('creatives', [])
    if creatives:
        ic = creatives[0].get('url', '') or creatives[0].get('original_icon_url', '')
    if ic and ic.startswith('//'): ic = 'https:' + ic
    tp = 0
    try: tp = float(o.get('payout', 0))
    except: pass
    # Countries
    countries = o.get('countries', [])
    goals = []
    for i, ev in enumerate(o.get('events', [])):
        ep = 0
        try: ep = float(ev.get('event_revenue', 0))
        except: pass
        goals.append({'ord': i + 1, 'title': ev.get('event_description', ev.get('event_name', '')).strip(),
                       'value': '', 'instruction': ev.get('event_description', '').strip(),
                       'payout': ep, 'reward': 0, 'reward_cur': ''})
    unified.append({'source': 'Adscend', 'id': str(o.get('offer_id', '')), 'name': nm, 'pkg': pk, 'os': ost,
                    'off_type': 'CPA', 'payout': tp, 'countries': countries, 'icon': ic, 'desc': ds,
                    'category': classify(nm, pk, ds), 'goals': goals})

print(f"PubScale Android: {len(pubscale_android.get('offers',[]))}")
print(f"PubScale iOS: {len(pubscale_ios.get('offers',[]))}")
print(f"Torox: {len(torox_data.get('response',{}).get('offers',[]))}")
print(f"Adscend: {len(adscend_data.get('offers',[]))}")
print(f"Total unified: {len(unified)}")

apps = {}
for o in unified:
    key = (o['name'], o['os']); region = get_region(o['countries'])
    if key not in apps:
        apps[key] = {'name':o['name'],'pkg':o['pkg'],'os':o['os'],'category':o['category'],'icon':o['icon'],
                     'us':{'offers':0,'payout':0},'sea':{'offers':0,'payout':0},'other':{'offers':0,'payout':0},
                     'country_payout':{},'raw_offers':[]}
    apps[key]['raw_offers'].append({'id':o['id'],'source':o['source'],'off_type':o['off_type'],'payout':o['payout'],
                                    'countries':o['countries'] if o['countries'] else ['Global'],'region':region,'goals':o['goals']})
    regs = []
    if region in ('both','global'): regs = ['us','sea']
    elif region in ('us','sea'): regs = [region]
    elif region == 'other': regs = ['other']
    for r in regs:
        apps[key][r]['offers'] += 1; apps[key][r]['payout'] += o['payout']
    # Per-country payout aggregation
    countries = o['countries'] if o['countries'] else ['Global']
    for cc in countries:
        if cc not in apps[key]['country_payout']:
            apps[key]['country_payout'][cc] = 0
        apps[key]['country_payout'][cc] += o['payout']

result = []
for key, app in apps.items():
    usp = round(app['us']['payout'],4); seap = round(app['sea']['payout'],4); otp = round(app['other']['payout'],4)
    if usp == 0 and seap == 0 and otp == 0: continue
    sources = list(set(ro['source'] for ro in app['raw_offers']))
    pu=ps=tu=ts=po=to=au=asea=ao=0
    for ro in app['raw_offers']:
        r=ro['region']; p=ro['payout']
        iu=r in ('us','both','global'); isea=r in ('sea','both','global'); iot=r=='other'
        if ro['source']=='PubScale':
            if iu: pu+=p
            if isea: ps+=p
            if iot: po+=p
        elif ro['source']=='Adscend':
            if iu: au+=p
            if isea: asea+=p
            if iot: ao+=p
        else:
            if iu: tu+=p
            if isea: ts+=p
            if iot: to+=p
    # Build per-country dict (rounded)
    cp = {c: round(v, 4) for c, v in app['country_payout'].items() if v > 0}
    # Count how many SEA countries this app covers
    sea_cc = sum(1 for c in cp if c in SEA)
    sea_cc = max(sea_cc, 1)  # avoid division by zero
    # SEA average = total SEA payout / number of SEA countries covered
    sea_avg = round(seap / sea_cc, 4) if seap > 0 else 0
    ps_sea_avg = round(ps / sea_cc, 4) if ps > 0 else 0
    tx_sea_avg = round(ts / sea_cc, 4) if ts > 0 else 0
    ad_sea_avg = round(asea / sea_cc, 4) if asea > 0 else 0
    result.append({'name':app['name'],'pkg':app['pkg'],'os':app['os'],'category':app['category'],'icon':app['icon'],
                   'sources':sources,'us_payout':usp,'sea_payout':seap,'other_payout':otp,
                   'sea_avg':sea_avg,'sea_cc':sea_cc,
                   'pubscale_us':round(pu,4),'pubscale_sea':round(ps,4),'pubscale_other':round(po,4),
                   'pubscale_sea_avg':ps_sea_avg,
                   'torox_us':round(tu,4),'torox_sea':round(ts,4),'torox_other':round(to,4),
                   'torox_sea_avg':tx_sea_avg,
                   'adscend_us':round(au,4),'adscend_sea':round(asea,4),'adscend_other':round(ao,4),
                   'adscend_sea_avg':ad_sea_avg,
                   'total_payout':round(usp+seap+otp,4),'cp':cp,'raw_offers':app['raw_offers']})
result.sort(key=lambda x:-(x['us_payout']+x['sea_payout']+x['other_payout']))

uo=[a for a in result if a['us_payout']>0 and a['sea_payout']==0]
so=[a for a in result if a['sea_payout']>0 and a['us_payout']==0]
bo=[a for a in result if a['us_payout']>0 and a['sea_payout']>0]
oto=[a for a in result if a['other_payout']>0]
summary={'total_apps':len(result),'us_only_count':len(uo),'sea_only_count':len(so),'both_count':len(bo),'other_count':len(oto),
         'us_total_payout':round(sum(a['us_payout'] for a in result),2),
         'sea_total_payout':round(sum(a['sea_payout'] for a in result),2),
         'other_total_payout':round(sum(a['other_payout'] for a in result),2),
         'category_stats':{},'source_stats':{}}
for a in result:
    cat=a['category']
    if cat not in summary['category_stats']: summary['category_stats'][cat]={'count':0,'us_payout':0,'sea_payout':0,'other_payout':0}
    summary['category_stats'][cat]['count']+=1; summary['category_stats'][cat]['us_payout']+=a['us_payout']; summary['category_stats'][cat]['sea_payout']+=a['sea_payout']; summary['category_stats'][cat]['other_payout']+=a['other_payout']
    for src in a['sources']:
        if src not in summary['source_stats']: summary['source_stats'][src]={'count':0,'total_payout':0}
        summary['source_stats'][src]['count']+=1; summary['source_stats'][src]['total_payout']+=a['total_payout']
for c in summary['category_stats']:
    summary['category_stats'][c]['us_payout']=round(summary['category_stats'][c]['us_payout'],2)
    summary['category_stats'][c]['sea_payout']=round(summary['category_stats'][c]['sea_payout'],2)
    summary['category_stats'][c]['other_payout']=round(summary['category_stats'][c]['other_payout'],2)
for s in summary['source_stats']: summary['source_stats'][s]['total_payout']=round(summary['source_stats'][s]['total_payout'],2)

djson = json.dumps({'summary':summary,'apps':result}, ensure_ascii=False)
print(f"\nApps: {len(result)}, US only: {len(uo)}, SEA only: {len(so)}, Both: {len(bo)}, Other: {len(oto)}")
print(f"US: ${summary['us_total_payout']}, SEA: ${summary['sea_total_payout']}, Other: ${summary['other_total_payout']}")
print(f"Sources: {summary['source_stats']}")

# Build HTML
parts = []
parts.append('<!DOCTYPE html>')
parts.append('<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">')
parts.append('<title>Offer Wall Dashboard</title>')
parts.append('<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></' + 'script>')
parts.append('<style>')
parts.append('*{margin:0;padding:0;box-sizing:border-box}')
parts.append('body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh}')
parts.append('.header{background:linear-gradient(135deg,#1e293b,#0f172a);padding:24px 32px;border-bottom:1px solid #334155}')
parts.append('.header h1{font-size:24px;font-weight:700;color:#f8fafc}')
parts.append('.header p{color:#94a3b8;margin-top:4px;font-size:14px}')
parts.append('.summary-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:16px;padding:24px 32px}')
parts.append('.card{background:#1e293b;border-radius:12px;padding:20px;border:1px solid #334155}')
parts.append('.card-label{font-size:12px;color:#94a3b8;text-transform:uppercase;letter-spacing:.5px}')
parts.append('.card-value{font-size:24px;font-weight:700;margin-top:4px}')
parts.append('.card-value.us{color:#60a5fa}.card-value.sea{color:#34d399}.card-value.both{color:#fbbf24}.card-value.ot{color:#c084fc}')
parts.append('.card-sub{font-size:12px;color:#64748b;margin-top:4px}')
parts.append('.charts-row{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:0 32px 24px}')
parts.append('.chart-box{background:#1e293b;border-radius:12px;padding:20px;border:1px solid #334155}')
parts.append('.chart-box h3{font-size:14px;color:#94a3b8;margin-bottom:12px}')
parts.append('.controls{padding:0 32px 16px;display:flex;gap:12px;flex-wrap:wrap;align-items:center}')
parts.append('.controls label{font-size:13px;color:#94a3b8}')
parts.append('.fb{padding:8px 16px;border-radius:8px;border:1px solid #475569;background:#1e293b;color:#e2e8f0;cursor:pointer;font-size:13px;transition:all .2s}')
parts.append('.fb:hover{border-color:#60a5fa}.fb.active{background:#3b82f6;border-color:#3b82f6;color:#fff}')
parts.append('.controls input{background:#1e293b;color:#e2e8f0;border:1px solid #475569;border-radius:8px;padding:8px 12px;font-size:13px;outline:none}')
parts.append('.controls input:focus{border-color:#60a5fa}')
parts.append('.tc{padding:0 32px 32px;overflow-x:auto}')
parts.append('table{width:100%;border-collapse:collapse;font-size:13px}')
parts.append('thead th{background:#1e293b;color:#94a3b8;padding:12px 8px;text-align:left;border-bottom:2px solid #334155;position:sticky;top:0;cursor:pointer;user-select:none;white-space:nowrap;font-size:11px;z-index:2}')
parts.append('thead th:hover{color:#e2e8f0}')
parts.append('thead th .sa{margin-left:4px;font-size:10px}')
parts.append('tbody tr.ar{border-bottom:1px solid #1e293b;transition:background .15s;cursor:pointer}')
parts.append('tbody tr.ar:hover{background:#1e293b}')
parts.append('tbody td{padding:10px 8px;white-space:nowrap}')
parts.append('.ac{display:flex;align-items:center;gap:8px}')
parts.append('.ai{width:28px;height:28px;border-radius:6px;object-fit:cover;background:#334155}')
parts.append('.an{font-weight:500;color:#f1f5f9;max-width:200px;overflow:hidden;text-overflow:ellipsis}')
parts.append('.ea{color:#64748b;font-size:12px;margin-right:2px;transition:transform .2s;display:inline-block}')
parts.append('.ea.open{transform:rotate(90deg)}')
parts.append('.badge{display:inline-block;padding:2px 8px;border-radius:4px;font-size:11px;font-weight:600}')
parts.append('.bg{background:#7c3aed20;color:#a78bfa}.ba{background:#3b82f620;color:#60a5fa}.bs{background:#f59e0b20;color:#fbbf24}')
parts.append('.band{background:#22c55e20;color:#4ade80}.bios{background:#64748b20;color:#94a3b8}.bweb{background:#8b5cf620;color:#c4b5fd}')
parts.append('.bps{background:#06b6d420;color:#22d3ee}.btx{background:#f4364520;color:#fb7185}.bad{background:#f9731620;color:#fb923c}')
parts.append('.pv{font-weight:600;text-align:right}')
parts.append('.pv.us{color:#60a5fa}.pv.sea{color:#34d399}.pv.ps{color:#22d3ee}.pv.tx{color:#fb7185}.pv.ad{color:#fb923c}.pv.ot{color:#c084fc}')
parts.append('.pd{color:#475569}')
parts.append('.es{text-align:center;padding:40px;color:#64748b}')
parts.append('.dr{display:none}.dr.open{display:table-row}')
parts.append('.dc{padding:0 10px 16px;background:#0f172a}')
parts.append('.dp{background:#1e293b;border-radius:10px;padding:16px;border:1px solid #334155}')
parts.append('.os{margin-bottom:12px}')
parts.append('.oh{display:flex;align-items:center;gap:8px;margin-bottom:8px;padding-bottom:6px;border-bottom:1px solid #334155;flex-wrap:wrap}')
parts.append('.oh .ot{font-weight:600;font-size:12px}')
parts.append('.oh .oi{color:#64748b;font-size:11px}')
parts.append('.oh .oc{color:#94a3b8;font-size:11px;margin-left:auto}')
parts.append('.oh .op{color:#fbbf24;font-weight:700;font-size:13px}')
parts.append('.gt{width:100%;border-collapse:collapse;font-size:12px;margin-top:4px}')
parts.append('.gt th{background:#0f172a;color:#64748b;padding:6px 10px;text-align:left;font-weight:500;font-size:11px}')
parts.append('.gt td{padding:8px 10px;border-bottom:1px solid #0f172a;color:#cbd5e1;vertical-align:top}')
parts.append('.gt tr:last-child td{border-bottom:none}')
parts.append('.gtt{font-weight:600;color:#f1f5f9}')
parts.append('.gp{color:#34d399;font-weight:600}')
parts.append('.gr{color:#fbbf24;font-size:11px}')
parts.append('.go{color:#64748b;font-weight:700;width:30px;text-align:center}')
parts.append('.rb{font-size:10px;padding:1px 6px;border-radius:3px;font-weight:600}')
parts.append('.rus{background:#3b82f620;color:#60a5fa}.rsea{background:#10b98120;color:#34d399}')
parts.append('.rgl{background:#fbbf2420;color:#fbbf24}.rbo{background:#a78bfa20;color:#a78bfa}.rot{background:#c084fc20;color:#c084fc}')
parts.append('.ng{color:#64748b;font-style:italic;padding:8px 0}')
parts.append('.sb{display:flex;gap:4px}')
parts.append('.cp{border-left:2px solid #06b6d440}.ct{border-left:2px solid #f4364540}.cad{border-left:2px solid #f9731640}.cto{border-left:2px solid #33415580}.coth{border-left:2px solid #c084fc40}')
parts.append('.tb{display:flex;gap:0;margin-bottom:12px;border-bottom:2px solid #334155}')
parts.append('.tbtn{padding:8px 20px;font-size:13px;font-weight:600;color:#64748b;background:transparent;border:none;cursor:pointer;border-bottom:2px solid transparent;margin-bottom:-2px;transition:all .2s}')
parts.append('.tbtn:hover{color:#e2e8f0}')
parts.append('.tbtn.at{color:#f8fafc;border-bottom-color:#3b82f6}')
parts.append('.tbtn.tps.at{border-bottom-color:#22d3ee;color:#22d3ee}')
parts.append('.tbtn.ttx.at{border-bottom-color:#fb7185;color:#fb7185}')
parts.append('.tbtn.tad.at{border-bottom-color:#fb923c;color:#fb923c}')
parts.append('.tcon{display:none}.tcon.atc{display:block}')
parts.append('.ops{display:flex;gap:16px;margin-bottom:8px;padding:8px 12px;background:#0f172a;border-radius:6px;font-size:12px}')
parts.append('.ops span{color:#94a3b8}.ops b{color:#fbbf24}')
parts.append('.dh{display:flex;align-items:center;gap:10px;margin-bottom:12px;padding-bottom:8px;border-bottom:1px solid #334155}')
parts.append('.dh-name{font-weight:700;color:#f1f5f9;font-size:14px}')
parts.append('.dh-pkg{color:#64748b;font-size:12px;font-family:monospace}')
# Country detail styles
parts.append('.cd-section{margin-bottom:12px;padding:10px;background:#0f172a;border-radius:8px}')
parts.append('.cd-title{font-size:12px;font-weight:600;color:#94a3b8;margin-bottom:8px}')
parts.append('.cd-grid{display:flex;flex-wrap:wrap;gap:6px}')
parts.append('.cd-item{background:#1e293b;border:1px solid #334155;border-radius:6px;padding:4px 10px;font-size:11px;display:flex;gap:6px;align-items:center}')
parts.append('.cd-cc{font-weight:700;color:#e2e8f0;min-width:24px}.cd-val{color:#34d399;font-weight:600}')
parts.append('.cd-us .cd-val{color:#60a5fa}.cd-ot .cd-val{color:#c084fc}')
parts.append('.cd-scroll{max-height:120px;overflow-y:auto;padding-right:4px}')
parts.append('.cd-scroll::-webkit-scrollbar{width:4px}.cd-scroll::-webkit-scrollbar-thumb{background:#475569;border-radius:2px}')
# Pagination styles
parts.append('.pager{display:flex;align-items:center;justify-content:center;gap:8px;padding:16px 32px;flex-wrap:wrap}')
parts.append('.pg-btn{padding:6px 14px;border-radius:6px;border:1px solid #475569;background:#1e293b;color:#e2e8f0;cursor:pointer;font-size:13px;transition:all .2s}')
parts.append('.pg-btn:hover{border-color:#60a5fa}.pg-btn.active{background:#3b82f6;border-color:#3b82f6;color:#fff}')
parts.append('.pg-btn:disabled{opacity:.4;cursor:default}')
parts.append('.pg-info{color:#94a3b8;font-size:13px}')
parts.append('@media(max-width:768px){.charts-row{grid-template-columns:1fr}.summary-cards{grid-template-columns:repeat(2,1fr)}.controls{flex-direction:column;align-items:stretch}}')
parts.append('</style></head><body>')
parts.append('<div class="header"><h1>Offer Wall Dashboard &mdash; PubScale + Torox + Adscend</h1>')
parts.append('<p>US / SEA / Other Payout &middot; click row to expand details &middot; per-country breakdown inside</p></div>')
parts.append('<div class="summary-cards" id="sc"></div>')
parts.append('<div class="charts-row">')
parts.append('<div class="chart-box"><h3>Payout by Source &amp; Region (USD)</h3><canvas id="srcChart" height="200"></canvas></div>')
parts.append('<div class="chart-box"><h3>PubScale vs Torox US Payout (scatter)</h3><canvas id="scChart" height="200"></canvas></div>')
parts.append('</div>')
parts.append('<div class="controls">')
parts.append('<label>Category:</label><div style="display:flex;gap:6px">')
parts.append('<button class="fb active" onclick="sf(\'category\',\'all\',this)">All</button>')
parts.append('<button class="fb" onclick="sf(\'category\',\'Game\',this)">Game</button>')
parts.append('<button class="fb" onclick="sf(\'category\',\'App\',this)">App</button>')
parts.append('<button class="fb" onclick="sf(\'category\',\'Survey\',this)">Survey</button></div>')
parts.append('<label>Platform:</label><div style="display:flex;gap:6px">')
parts.append('<button class="fb active" onclick="sf(\'os\',\'all\',this)">All</button>')
parts.append('<button class="fb" onclick="sf(\'os\',\'android\',this)">Android</button>')
parts.append('<button class="fb" onclick="sf(\'os\',\'ios\',this)">iOS</button>')
parts.append('<button class="fb" onclick="sf(\'os\',\'web\',this)">Web</button></div>')
parts.append('<label>Source:</label><div style="display:flex;gap:6px">')
parts.append('<button class="fb active" onclick="sf(\'source\',\'all\',this)">All</button>')
parts.append('<button class="fb" onclick="sf(\'source\',\'PubScale\',this)">PubScale</button>')
parts.append('<button class="fb" onclick="sf(\'source\',\'Torox\',this)">Torox</button>')
parts.append('<button class="fb" onclick="sf(\'source\',\'Adscend\',this)">Adscend</button>')
parts.append('<button class="fb" onclick="sf(\'source\',\'multi\',this)">Multi-Src</button></div>')
parts.append('<label>Country:</label><div style="display:flex;gap:6px;flex-wrap:wrap" id="cf">')
parts.append('<button class="fb active" onclick="tcf(\'all\',this)">All</button>')
parts.append('<button class="fb" onclick="tcf(\'US\',this)">US</button>')
parts.append('<button class="fb" onclick="tcf(\'ID\',this)">ID</button>')
parts.append('<button class="fb" onclick="tcf(\'MY\',this)">MY</button>')
parts.append('<button class="fb" onclick="tcf(\'PH\',this)">PH</button>')
parts.append('<button class="fb" onclick="tcf(\'SG\',this)">SG</button>')
parts.append('<button class="fb" onclick="tcf(\'TH\',this)">TH</button>')
parts.append('<button class="fb" onclick="tcf(\'VN\',this)">VN</button>')
parts.append('<button class="fb" onclick="tcf(\'BR\',this)">BR</button>')
parts.append('<button class="fb" onclick="tcf(\'Other\',this)">Other</button></div>')
parts.append('<input type="text" id="si" placeholder="Search..." oninput="af()" style="min-width:180px">')
parts.append('</div>')
parts.append('<div class="tc"><table><thead><tr>')
parts.append('<th onclick="st(\'name\')">App <span class="sa" id="s-name"></span></th>')
parts.append('<th onclick="st(\'category\')">Cat <span class="sa" id="s-category"></span></th>')
parts.append('<th onclick="st(\'os\')">OS <span class="sa" id="s-os"></span></th>')
parts.append('<th class="cp" onclick="st(\'pubscale_us\')">PS US <span class="sa" id="s-pubscale_us"></span></th>')
parts.append('<th onclick="st(\'pubscale_sea_avg\')">PS SEA Avg <span class="sa" id="s-pubscale_sea_avg"></span></th>')
parts.append('<th class="ct" onclick="st(\'torox_us\')">TX US <span class="sa" id="s-torox_us"></span></th>')
parts.append('<th onclick="st(\'torox_sea_avg\')">TX SEA Avg <span class="sa" id="s-torox_sea_avg"></span></th>')
parts.append('<th class="cad" onclick="st(\'adscend_us\')">AD US <span class="sa" id="s-adscend_us"></span></th>')
parts.append('<th onclick="st(\'adscend_sea_avg\')">AD SEA Avg <span class="sa" id="s-adscend_sea_avg"></span></th>')
parts.append('<th class="cto" onclick="st(\'us_payout\')">US Tot <span class="sa" id="s-us_payout"></span></th>')
parts.append('<th onclick="st(\'sea_avg\')">SEA Avg <span class="sa" id="s-sea_avg"></span></th>')
parts.append('<th class="coth" onclick="st(\'other_payout\')">Other <span class="sa" id="s-other_payout"></span></th>')
parts.append('<th onclick="st(\'total_payout\')">Total <span class="sa" id="s-total_payout"></span></th>')
parts.append('<th>Src</th>')
parts.append('</tr></thead><tbody id="tb"></tbody></table>')
parts.append('<div class="es" id="emp" style="display:none">No matching data</div>')
parts.append('<div id="fs" style="padding:12px 0 0;font-size:13px;color:#94a3b8;display:flex;gap:20px;flex-wrap:wrap"></div>')
parts.append('</div>')
parts.append('<div class="pager" id="pager"></div>')

# JavaScript
sea_list_json = json.dumps(SEA_LIST)
js_lines = []
js_lines.append('var D=' + djson + ';')
js_lines.append('var A=D.apps,S=D.summary;')
js_lines.append('var SEA_CODES=' + sea_list_json + ';')
js_lines.append('var F={category:"all",os:"all",source:"all"},CF=new Set(["all"]),sk="total_payout",sd=-1,ex=new Set();')
js_lines.append('var PAGE_SIZE=200,curPage=0,filteredApps=[];')
js_lines.append('')
js_lines.append('function esc(s){return (s||"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/\'/g,"&#39;");}')
js_lines.append('')
js_lines.append('function rs(){')
js_lines.append('var c=document.getElementById("sc"),ss=S.source_stats||{},p=ss.PubScale||{},t=ss.Torox||{},ad=ss.Adscend||{};')
js_lines.append('c.innerHTML="<div class=\\"card\\"><div class=\\"card-label\\">Total Apps</div><div class=\\"card-value both\\">"+S.total_apps+"</div><div class=\\"card-sub\\">US "+S.us_only_count+" \\u00b7 SEA "+S.sea_only_count+" \\u00b7 Both "+S.both_count+"</div></div>"')
js_lines.append('+"<div class=\\"card\\"><div class=\\"card-label\\">US Payout</div><div class=\\"card-value us\\">$"+S.us_total_payout.toLocaleString()+"</div></div>"')
js_lines.append('+"<div class=\\"card\\"><div class=\\"card-label\\">SEA Payout</div><div class=\\"card-value sea\\">$"+S.sea_total_payout.toLocaleString()+"</div></div>"')
js_lines.append('+"<div class=\\"card\\"><div class=\\"card-label\\">Other Payout</div><div class=\\"card-value ot\\">$"+S.other_total_payout.toLocaleString()+"</div></div>"')
js_lines.append('+"<div class=\\"card\\"><div class=\\"card-label\\">PubScale</div><div class=\\"card-value\\" style=\\"color:#22d3ee;font-size:18px\\">"+(p.count||0)+" apps \\u00b7 $"+(p.total_payout||0).toLocaleString()+"</div></div>"')
js_lines.append('+"<div class=\\"card\\"><div class=\\"card-label\\">Torox</div><div class=\\"card-value\\" style=\\"color:#fb7185;font-size:18px\\">"+(t.count||0)+" apps \\u00b7 $"+(t.total_payout||0).toLocaleString()+"</div></div>"')
js_lines.append('+"<div class=\\"card\\"><div class=\\"card-label\\">Adscend</div><div class=\\"card-value\\" style=\\"color:#fb923c;font-size:18px\\">"+(ad.count||0)+" apps \\u00b7 $"+(ad.total_payout||0).toLocaleString()+"</div></div>";}')
js_lines.append('')
js_lines.append('function td(gi){var d=document.getElementById("d-"+gi),a=document.getElementById("a-"+gi);if(!d)return;if(ex.has(gi)){ex.delete(gi);d.classList.remove("open");if(a)a.classList.remove("open")}else{ex.add(gi);d.classList.add("open");if(a)a.classList.add("open")}}')
js_lines.append('')
js_lines.append('function stab(evt,uid,tab){evt.stopPropagation();var p=evt.target.parentElement;p.querySelectorAll(".tbtn").forEach(function(b){b.classList.remove("at")});evt.target.classList.add("at");var pn=p.parentElement;pn.querySelectorAll(".tcon").forEach(function(c){c.classList.remove("atc")});var tg=document.getElementById(uid+"-"+tab);if(tg)tg.classList.add("atc");}')
js_lines.append('')
js_lines.append('function rbdg(r){var l={us:"US",sea:"SEA",global:"Global",both:"US+SEA",other:"Other"};return "<span class=\\"rb r"+r+"\\">"+(l[r]||r)+"</span>";}')
js_lines.append('function sbdg(s){return "<span class=\\"badge "+(s==="Torox"?"btx":s==="Adscend"?"bad":"bps")+"\\">"+s+"</span>";}')
js_lines.append('')
js_lines.append('function rgh(offer){')
js_lines.append('if(!offer.goals||offer.goals.length===0)return "<div class=\\"ng\\">No Goals</div>";')
js_lines.append('var h="<table class=\\"gt\\"><thead><tr><th>#</th><th>Goal</th><th>Payout</th><th>Reward</th></tr></thead><tbody>";')
js_lines.append('var sorted=offer.goals.slice().sort(function(a,b){return a.ord-b.ord});')
js_lines.append('for(var gi=0;gi<sorted.length;gi++){var g=sorted[gi];h+="<tr><td class=\\"go\\">"+g.ord+"</td><td class=\\"gtt\\">"+esc(g.title||"-")+"</td><td class=\\"gp\\">$"+g.payout.toFixed(2)+"</td><td class=\\"gr\\">"+g.reward+" "+g.reward_cur+"</td></tr>";}')
js_lines.append('return h+"</tbody></table>";}')
js_lines.append('')
js_lines.append('function rofs(offers){')
js_lines.append('if(!offers||offers.length===0)return "<div class=\\"ng\\">No Offers</div>";')
js_lines.append('var h="";')
js_lines.append('for(var oi=0;oi<offers.length;oi++){var o=offers[oi];')
js_lines.append('var tgp=o.goals?o.goals.reduce(function(s,g){return s+g.payout},0):0;')
js_lines.append('h+="<div class=\\"os\\"><div class=\\"oh\\">"+rbdg(o.region)+" <span class=\\"ot badge ba\\">"+o.off_type+"</span><span class=\\"oi\\">ID: "+o.id+"</span><span class=\\"oc\\">"+o.countries.join(", ")+"</span><span class=\\"op\\">$"+o.payout.toFixed(2)+"</span></div>";')
js_lines.append('h+="<div class=\\"ops\\"><span>Offer Payout: <b>$"+o.payout.toFixed(2)+"</b></span><span>Goals Total: <b>$"+tgp.toFixed(2)+"</b></span><span>Goals: <b>"+(o.goals?o.goals.length:0)+"</b></span></div>";')
js_lines.append('h+=rgh(o)+"</div>";}')
js_lines.append('return h;}')
js_lines.append('')
# Country detail rendering
js_lines.append('function rcpd(app){')
js_lines.append('var cp=app.cp||{};var keys=Object.keys(cp);if(keys.length===0)return "";')
js_lines.append('var usItems=[],seaItems=[],otItems=[];')
js_lines.append('for(var ki=0;ki<keys.length;ki++){var cc=keys[ki],v=cp[cc];')
js_lines.append('var item="<div class=\\"cd-item"+("US"===cc?" cd-us":SEA_CODES.indexOf(cc)>=0?"":" cd-ot")+"\\">"')
js_lines.append('+"<span class=\\"cd-cc\\">"+cc+"</span><span class=\\"cd-val\\">$"+v.toFixed(2)+"</span></div>";')
js_lines.append('if(cc==="US")usItems.push(item);')
js_lines.append('else if(SEA_CODES.indexOf(cc)>=0)seaItems.push(item);')
js_lines.append('else otItems.push(item);}')
js_lines.append('var h="<div class=\\"cd-section\\">";')
js_lines.append('h+="<div class=\\"cd-title\\">Per-Country Payout Breakdown</div>";')
js_lines.append('if(usItems.length>0)h+="<div style=\\"margin-bottom:6px;font-size:11px;color:#60a5fa;font-weight:600\\">US</div><div class=\\"cd-grid\\">"+usItems.join("")+"</div>";')
js_lines.append('if(seaItems.length>0)h+="<div style=\\"margin:6px 0;font-size:11px;color:#34d399;font-weight:600\\">SEA</div><div class=\\"cd-grid\\">"+seaItems.sort().join("")+"</div>";')
js_lines.append('if(otItems.length>0)h+="<div style=\\"margin:6px 0;font-size:11px;color:#c084fc;font-weight:600\\">Other ("+otItems.length+" countries)</div><div class=\\"cd-scroll\\"><div class=\\"cd-grid\\">"+otItems.sort().join("")+"</div></div>";')
js_lines.append('return h+"</div>";}')
js_lines.append('')
js_lines.append('function rdp(app,idx){')
js_lines.append('if(!app.raw_offers||app.raw_offers.length===0)return "<div class=\\"ng\\">No data</div>";')
js_lines.append('var osBdg=app.os==="ios"?"<span class=\\"badge bios\\">iOS</span>":app.os==="web"?"<span class=\\"badge bweb\\">Web</span>":"<span class=\\"badge band\\">Android</span>";')
js_lines.append('var hdr="<div class=\\"dh\\"><span class=\\"dh-name\\">"+esc(app.name)+"</span>"+osBdg+"<span class=\\"dh-pkg\\">"+esc(app.pkg||"")+"</span></div>";')
js_lines.append('var psO=app.raw_offers.filter(function(o){return o.source==="PubScale"}),txO=app.raw_offers.filter(function(o){return o.source==="Torox"}),adO=app.raw_offers.filter(function(o){return o.source==="Adscend"});')
js_lines.append('var srcCount=(psO.length>0?1:0)+(txO.length>0?1:0)+(adO.length>0?1:0);')
js_lines.append('if(srcCount<=1)return hdr+rcpd(app)+rofs(app.raw_offers);')
js_lines.append('var uid="t-"+idx,first=true;')
js_lines.append('var h=hdr+"<div class=\\"tb\\">";')
js_lines.append('if(psO.length>0){h+="<button class=\\"tbtn tps"+(first?" at":"")+"\\" onclick=\\"stab(event,\'"+uid+"\',\'ps\')\\">PubScale ("+psO.length+")</button>";first=false;}')
js_lines.append('if(txO.length>0){h+="<button class=\\"tbtn ttx"+(first?" at":"")+"\\" onclick=\\"stab(event,\'"+uid+"\',\'tx\')\\">Torox ("+txO.length+")</button>";first=false;}')
js_lines.append('if(adO.length>0){h+="<button class=\\"tbtn tad"+(first?" at":"")+"\\" onclick=\\"stab(event,\'"+uid+"\',\'ad\')\\">Adscend ("+adO.length+")</button>";first=false;}')
js_lines.append('h+="</div>";')
js_lines.append('h+=rcpd(app);')
js_lines.append('var firstTab=true;')
js_lines.append('if(psO.length>0){h+="<div id=\\""+uid+"-ps\\" class=\\"tcon"+(firstTab?" atc":"")+"\\">"+rofs(psO)+"</div>";firstTab=false;}')
js_lines.append('if(txO.length>0){h+="<div id=\\""+uid+"-tx\\" class=\\"tcon"+(firstTab?" atc":"")+"\\">"+rofs(txO)+"</div>";firstTab=false;}')
js_lines.append('if(adO.length>0){h+="<div id=\\""+uid+"-ad\\" class=\\"tcon"+(firstTab?" atc":"")+"\\">"+rofs(adO)+"</div>";firstTab=false;}')
js_lines.append('return h;}')
js_lines.append('')
js_lines.append('function fp(v){return v>0?"$"+v.toFixed(2):"<span class=\\"pd\\">-</span>";}')
js_lines.append('')
# Render table with pagination
js_lines.append('function rt(apps,page){')
js_lines.append('var tb=document.getElementById("tb"),emp=document.getElementById("emp");')
js_lines.append('if(apps.length===0){tb.innerHTML="";emp.style.display="block";rpg(0,0);return;}')
js_lines.append('emp.style.display="none";')
js_lines.append('var start=page*PAGE_SIZE,end=Math.min(start+PAGE_SIZE,apps.length);')
js_lines.append('var h="";')
js_lines.append('for(var i=start;i<end;i++){var a=apps[i];')
js_lines.append('var cc=a.category==="Game"?"bg":a.category==="Survey"?"bs":"ba";')
js_lines.append('var oc=a.os==="ios"?"bios":a.os==="web"?"bweb":"band";')
js_lines.append('var ic=a.icon?"<img class=\\"ai\\" src=\\""+esc(a.icon)+"\\" onerror=\\"this.hidden=1\\">":" ";')
js_lines.append('var io=ex.has(i),sb=(a.sources||[]).map(sbdg).join(" ");')
js_lines.append('var pu=a.pubscale_us||0,pse=a.pubscale_sea_avg||0,tu=a.torox_us||0,tse=a.torox_sea_avg||0,adu=a.adscend_us||0,adse=a.adscend_sea_avg||0,otp=a.other_payout||0;')
js_lines.append('var sn=esc(a.name);')
js_lines.append('h+="<tr class=\\"ar\\" onclick=\\"td("+i+")\\">";')
js_lines.append('h+="<td><div class=\\"ac\\"><span class=\\"ea "+(io?"open":"")+"\\" id=\\"a-"+i+"\\">&#9654;</span>"+ic+"<span class=\\"an\\" title=\\""+sn+"\\">"+sn+"</span></div></td>";')
js_lines.append('h+="<td><span class=\\"badge "+cc+"\\">"+a.category+"</span></td>";')
js_lines.append('h+="<td><span class=\\"badge "+oc+"\\">"+a.os+"</span></td>";')
js_lines.append('h+="<td class=\\"cp\\"><span class=\\"pv ps\\">"+fp(pu)+"</span></td>";')
js_lines.append('h+="<td><span class=\\"pv ps\\">"+fp(pse)+"</span></td>";')
js_lines.append('h+="<td class=\\"ct\\"><span class=\\"pv tx\\">"+fp(tu)+"</span></td>";')
js_lines.append('h+="<td><span class=\\"pv tx\\">"+fp(tse)+"</span></td>";')
js_lines.append('h+="<td class=\\"cad\\"><span class=\\"pv ad\\">"+fp(adu)+"</span></td>";')
js_lines.append('h+="<td><span class=\\"pv ad\\">"+fp(adse)+"</span></td>";')
js_lines.append('h+="<td class=\\"cto\\"><span class=\\"pv us\\">"+fp(a.us_payout)+"</span></td>";')
js_lines.append('h+="<td><span class=\\"pv sea\\">"+fp(a.sea_avg)+"</span></td>";')
js_lines.append('h+="<td class=\\"coth\\"><span class=\\"pv ot\\">"+fp(otp)+"</span></td>";')
js_lines.append('h+="<td><span class=\\"pv both\\">$"+a.total_payout.toFixed(2)+"</span></td>";')
js_lines.append('h+="<td><div class=\\"sb\\">"+sb+"</div></td></tr>";')
js_lines.append('h+="<tr class=\\"dr "+(io?"open":"")+"\\" id=\\"d-"+i+"\\"><td colspan=\\"14\\" class=\\"dc\\"><div class=\\"dp\\">"+rdp(a,i)+"</div></td></tr>";}')
js_lines.append('tb.innerHTML=h;')
js_lines.append('rpg(apps.length,page);}')
js_lines.append('')
# Pagination renderer
js_lines.append('function rpg(total,page){')
js_lines.append('var el=document.getElementById("pager");')
js_lines.append('var pages=Math.ceil(total/PAGE_SIZE);')
js_lines.append('if(pages<=1){el.innerHTML="";return;}')
js_lines.append('var h="<button class=\\"pg-btn\\" onclick=\\"gp(0)\\" "+(page===0?"disabled":"")+">&#171; First</button>";')
js_lines.append('h+="<button class=\\"pg-btn\\" onclick=\\"gp("+(page-1)+")\\" "+(page===0?"disabled":"")+">&#8249; Prev</button>";')
js_lines.append('var startP=Math.max(0,page-3),endP=Math.min(pages,page+4);')
js_lines.append('if(startP>0)h+="<span class=\\"pg-info\\">...</span>";')
js_lines.append('for(var pi=startP;pi<endP;pi++){h+="<button class=\\"pg-btn "+(pi===page?"active":"")+"\\" onclick=\\"gp("+pi+")\\">"+(pi+1)+"</button>";}')
js_lines.append('if(endP<pages)h+="<span class=\\"pg-info\\">...</span>";')
js_lines.append('h+="<button class=\\"pg-btn\\" onclick=\\"gp("+(page+1)+")\\" "+(page>=pages-1?"disabled":"")+">Next &#8250;</button>";')
js_lines.append('h+="<button class=\\"pg-btn\\" onclick=\\"gp("+(pages-1)+")\\" "+(page>=pages-1?"disabled":"")+">Last &#187;</button>";')
js_lines.append('h+="<span class=\\"pg-info\\">"+(page*PAGE_SIZE+1)+"-"+Math.min((page+1)*PAGE_SIZE,total)+" of "+total+"</span>";')
js_lines.append('el.innerHTML=h;}')
js_lines.append('')
js_lines.append('function gp(p){curPage=p;ex.clear();rt(filteredApps,curPage);window.scrollTo({top:document.querySelector(".tc").offsetTop-10,behavior:"smooth"});}')
js_lines.append('')
js_lines.append('function sf(type,val,btn){F[type]=val;btn.parentElement.querySelectorAll(".fb").forEach(function(b){b.classList.remove("active")});btn.classList.add("active");ex.clear();curPage=0;af();}')
js_lines.append('function tcf(val,btn){')
js_lines.append('if(val==="all"){CF.clear();CF.add("all");var bs=document.getElementById("cf").querySelectorAll(".fb");bs.forEach(function(b){b.classList.remove("active")});btn.classList.add("active");}')
js_lines.append('else{CF.delete("all");document.getElementById("cf").querySelector(".fb").classList.remove("active");')
js_lines.append('if(CF.has(val)){CF.delete(val);btn.classList.remove("active");}else{CF.add(val);btn.classList.add("active");}')
js_lines.append('if(CF.size===0){CF.add("all");document.getElementById("cf").querySelector(".fb").classList.add("active");}}')
js_lines.append('ex.clear();curPage=0;af();}')
js_lines.append('')
js_lines.append('function af(){')
js_lines.append('var s=document.getElementById("si").value.toLowerCase();')
js_lines.append('var f=A.filter(function(a){')
js_lines.append('if(F.category!=="all"&&a.category!==F.category)return false;')
js_lines.append('if(F.os!=="all"&&a.os!==F.os)return false;')
js_lines.append('if(!CF.has("all")){var cp=a.cp||{};var allMatch=true;CF.forEach(function(cc){if(!allMatch)return;if(cc==="Other"){var found=false;var ks=Object.keys(cp);for(var ki=0;ki<ks.length;ki++){if(ks[ki]!=="US"&&SEA_CODES.indexOf(ks[ki])<0){found=true;break;}}if(!found)allMatch=false;}else if(!(cp[cc]>0))allMatch=false;});if(!allMatch)return false;}')
js_lines.append('if(F.source==="multi"&&(a.sources||[]).length<2)return false;')
js_lines.append('if(F.source!=="all"&&F.source!=="multi"&&(a.sources||[]).indexOf(F.source)<0)return false;')
js_lines.append('if(s&&a.name.toLowerCase().indexOf(s)<0&&(a.pkg||"").toLowerCase().indexOf(s)<0)return false;')
js_lines.append('return true;});')
js_lines.append('filteredApps=dosort(f);rt(filteredApps,curPage);rfs(filteredApps);}')
js_lines.append('')
js_lines.append('function rfs(apps){')
js_lines.append('var el=document.getElementById("fs");')
js_lines.append('var to=0,tg=0,tpu=0,tpsa=0,ttu=0,ttsa=0,tadu=0,tadsa=0,tot=0,seaCnt=0;')
js_lines.append('for(var i=0;i<apps.length;i++){var a=apps[i];tpu+=(a.pubscale_us||0);tpsa+=(a.pubscale_sea_avg||0);ttu+=(a.torox_us||0);ttsa+=(a.torox_sea_avg||0);tadu+=(a.adscend_us||0);tadsa+=(a.adscend_sea_avg||0);tot+=(a.other_payout||0);if(a.sea_avg>0)seaCnt++;if(a.raw_offers){to+=a.raw_offers.length;for(var j=0;j<a.raw_offers.length;j++){if(a.raw_offers[j].goals)tg+=a.raw_offers[j].goals.length;}}}')
js_lines.append('var avgPsa=seaCnt>0?(tpsa/seaCnt):0,avgTsa=seaCnt>0?(ttsa/seaCnt):0,avgAdsa=seaCnt>0?(tadsa/seaCnt):0;')
js_lines.append('el.innerHTML="<span>Apps: <b style=\\"color:#f8fafc\\">"+apps.length+"</b></span>"')
js_lines.append('+"<span>Offers: <b style=\\"color:#fbbf24\\">"+to+"</b></span>"')
js_lines.append('+"<span>Goals: <b style=\\"color:#34d399\\">"+tg+"</b></span>"')
js_lines.append('+"<span>PS US: <b style=\\"color:#22d3ee\\">$"+tpu.toFixed(0)+"</b></span>"')
js_lines.append('+"<span>PS SEA Avg: <b style=\\"color:#22d3ee\\">$"+avgPsa.toFixed(2)+"</b></span>"')
js_lines.append('+"<span>TX US: <b style=\\"color:#fb7185\\">$"+ttu.toFixed(0)+"</b></span>"')
js_lines.append('+"<span>TX SEA Avg: <b style=\\"color:#fb7185\\">$"+avgTsa.toFixed(2)+"</b></span>"')
js_lines.append('+"<span>AD US: <b style=\\"color:#fb923c\\">$"+tadu.toFixed(0)+"</b></span>"')
js_lines.append('+"<span>AD SEA Avg: <b style=\\"color:#fb923c\\">$"+avgAdsa.toFixed(2)+"</b></span>"')
js_lines.append('+"<span>Other: <b style=\\"color:#c084fc\\">$"+tot.toFixed(0)+"</b></span>";}')
js_lines.append('')
js_lines.append('function dosort(apps){return apps.slice().sort(function(a,b){var va,vb;')
js_lines.append('if(sk==="name"){va=a.name.toLowerCase();vb=b.name.toLowerCase();return sd*va.localeCompare(vb);}')
js_lines.append('if(sk==="category"||sk==="os"){va=a[sk];vb=b[sk];return sd*va.localeCompare(vb);}')
js_lines.append('va=a[sk]||0;vb=b[sk]||0;return sd*(va-vb);});}')
js_lines.append('')
js_lines.append('function st(key){if(sk===key)sd*=-1;else{sk=key;sd=-1;}')
js_lines.append('document.querySelectorAll(".sa").forEach(function(el){el.textContent=""});')
js_lines.append('var ar=document.getElementById("s-"+key);if(ar)ar.textContent=sd===1?"\\u25B2":"\\u25BC";curPage=0;af();}')
js_lines.append('')
js_lines.append('function rc1(){var ctx=document.getElementById("srcChart").getContext("2d");')
js_lines.append('var pu=A.reduce(function(s,a){return s+(a.pubscale_us||0)},0),ps=A.reduce(function(s,a){return s+(a.pubscale_sea||0)},0),po=A.reduce(function(s,a){return s+(a.pubscale_other||0)},0);')
js_lines.append('var tu=A.reduce(function(s,a){return s+(a.torox_us||0)},0),ts=A.reduce(function(s,a){return s+(a.torox_sea||0)},0),to=A.reduce(function(s,a){return s+(a.torox_other||0)},0);')
js_lines.append('var adu=A.reduce(function(s,a){return s+(a.adscend_us||0)},0),ads=A.reduce(function(s,a){return s+(a.adscend_sea||0)},0),ado=A.reduce(function(s,a){return s+(a.adscend_other||0)},0);')
js_lines.append('new Chart(ctx,{type:"bar",data:{labels:["PubScale","Torox","Adscend"],datasets:[{label:"US",data:[pu,tu,adu],backgroundColor:"#3b82f6",borderRadius:6},{label:"SEA",data:[ps,ts,ads],backgroundColor:"#10b981",borderRadius:6},{label:"Other",data:[po,to,ado],backgroundColor:"#c084fc",borderRadius:6}]},options:{responsive:true,plugins:{legend:{labels:{color:"#94a3b8"}}},scales:{x:{ticks:{color:"#94a3b8"},grid:{color:"#1e293b"}},y:{ticks:{color:"#94a3b8",callback:function(v){return "$"+v}},grid:{color:"#1e293b"}}}}});}')
js_lines.append('')
js_lines.append('function rc2(){var ctx=document.getElementById("scChart").getContext("2d");')
js_lines.append('var bs=A.filter(function(a){return(a.pubscale_us||0)>0&&(a.torox_us||0)>0});')
js_lines.append('var gd=bs.filter(function(a){return a.category==="Game"}).map(function(a){return{x:a.pubscale_us,y:a.torox_us,name:a.name}});')
js_lines.append('var ad=bs.filter(function(a){return a.category==="App"}).map(function(a){return{x:a.pubscale_us,y:a.torox_us,name:a.name}});')
js_lines.append('var sd2=bs.filter(function(a){return a.category==="Survey"}).map(function(a){return{x:a.pubscale_us,y:a.torox_us,name:a.name}});')
js_lines.append('var mv=Math.max.apply(null,bs.map(function(a){return Math.max(a.pubscale_us||0,a.torox_us||0)}));if(!mv||mv<10)mv=10;')
js_lines.append('new Chart(ctx,{type:"scatter",data:{datasets:[{label:"Game",data:gd,backgroundColor:"#a78bfa",pointRadius:6},{label:"App",data:ad,backgroundColor:"#60a5fa",pointRadius:6},{label:"Survey",data:sd2,backgroundColor:"#fbbf24",pointRadius:6},{label:"PS=TX",data:[{x:0,y:0},{x:mv,y:mv}],type:"line",borderColor:"#475569",borderDash:[5,5],pointRadius:0,borderWidth:1}]},options:{responsive:true,plugins:{legend:{labels:{color:"#94a3b8"}},tooltip:{callbacks:{label:function(ctx){var d=ctx.raw;if(d.name)return d.name+": PS $"+d.x.toFixed(2)+" / TX $"+d.y.toFixed(2);return ""}}}},scales:{x:{title:{display:true,text:"PubScale US ($)",color:"#94a3b8"},ticks:{color:"#94a3b8",callback:function(v){return "$"+v}},grid:{color:"#1e293b"}},y:{title:{display:true,text:"Torox US ($)",color:"#94a3b8"},ticks:{color:"#94a3b8",callback:function(v){return "$"+v}},grid:{color:"#1e293b"}}}}});}')
js_lines.append('')
js_lines.append('rs();rc1();rc2();st("total_payout");')

parts.append('<script>')
parts.append('\n'.join(js_lines))
parts.append('</' + 'script>')
parts.append('</body></html>')

html_output = '\n'.join(parts)

with open(r'D:/AoneCopilot/积分墙/dashboard.html', 'w', encoding='utf-8') as f:
    f.write(html_output)
print("\nDashboard written to dashboard.html")
