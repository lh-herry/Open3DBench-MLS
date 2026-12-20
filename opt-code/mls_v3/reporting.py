"""Generate an honest partial or final report from hash-checked checkpoints."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
from legacy import conservative, samples, sha256, submission_hashes, tns_noise


def load(path):return json.loads(Path(path).read_text())


def report(work):
    work=Path(work);r=load(work/'study.json');rows=[];details=[]
    for case in r['case_order']:
        bp=work/'cases'/case/'baseline/search.json'
        if bp.exists():
            b=load(bp);base=b['states'][b['baseline']]
            if samples(base):rows.append(dict(case=case,arm='baseline',**conservative(samples(base)),gain_ns=0,
                     repeats=len(samples(base)),noise_ns=tns_noise(samples(base)),new_candidates=0,status='measured'))
        for item in r['experiment_matrix']:
            if item['case']!=case:continue
            p=work/'cases'/case/item['arm']/'search.json'
            if not p.exists():continue
            s=load(p);states=s['states'];baseline=states[s['baseline']];winner=states.get(s.get('winner'))
            counts=Counter(st['status'] for st in states.values() if st['id'] in s['new_candidates'])
            rankings=[load(x) for x in (p.parent/'rankings').glob('*.json')]
            d=dict(case=case,arm=item['arm'],status=s['status'],budget=item['budget'],
                attempted=len(s['new_candidates']),official=sum(bool(samples(states[k])) for k in s['new_candidates']),
                failures=counts['failed'],failure_rate=counts['failed']/max(1,len(s['new_candidates'])),
                productive_nets=[q['productive_nets'] for q in rankings],
                scanned_nets=[q['scanned_nets'] for q in rankings],
                coverage=[q['coverage'] for q in rankings],
                rejection_reasons=dict(Counter(reason for k in s['new_candidates'] for reason in states[k].get('baseline_assessment',{}).get('reasons',[]))),
                grt_seconds=sum(states[k].get('grt_runtime_seconds',0) for k in s['new_candidates']),
                official_seconds=sum(run.get('runtime_seconds',0) for st in states.values() for run in st.get('official_runs',[]) if not run.get('cache_hit')),
                planner_seconds=sum(q.get('runtime_seconds',0) for q in rankings),
                stage_wall_seconds=max(0,s.get('finished_unix',datetime.now().timestamp())-s['created_unix']),
                stop_reason=s.get('stop_reason'),code_epochs=s.get('code_epochs'),
                verified_winner=bool(winner and (not winner['operations'] or winner.get('final_repeats',0)>=2)))
            details.append(d)
            if winner:
                metrics=conservative(samples(winner));baseline_best=max(m['tns_ns'] for m in samples(baseline))
                if submission_hashes(s['published'])!=winner['artifacts']:raise ValueError('Published report artifact hash differs')
                rows.append(dict(case=case,arm=item['arm'],**metrics,gain_ns=metrics['tns_ns']-baseline_best,
                       repeats=len(samples(winner)),noise_ns=tns_noise(samples(winner)),new_candidates=len(s['new_candidates']),
                       status=s['status'],published=s['published'],winner=winner['id'],modified_nets=[p['net'] for p in winner['operations']],
                       verified=d['verified_winner']))
    text = ['# MLS v3 measurements', '', f"Study status — {r['status']} ({r['stage']})", '',
            '| Design | Run | TNS (ns) | Gain (ns) | WNS (ns) | DRC | Wirelength (µm) | Samples |',
            '|---|---|---:|---:|---:|---:|---:|---:|']
    for x in rows:
        text.append(f"| {x['case']} | {x['arm']} | {x['tns_ns']:.2f} | {x['gain_ns']:+.2f} | "
                    f"{x['wns_ns']:.5f} | {x['drc']} | {x['drt_wirelength_um']:.2f} | {x['repeats']} |")
    text += ['', 'Gain compares the worst measured TNS of the selected state with the best baseline TNS.', '',
             '| Design | Run | Status | Evaluated / budget | Failed | Wall time (min) |',
             '|---|---|---|---:|---:|---:|']
    for d in details:
        text.append(f"| {d['case']} | {d['arm']} | {d['status']} | {d['official']} / {d['budget']} | "
                    f"{d['failures']} | {d['stage_wall_seconds']/60:.1f} |")
    output = work/'report.md'
    temporary = output.with_suffix('.md.tmp')
    temporary.write_text('\n'.join(text)+'\n',encoding='utf8')
    temporary.replace(output)
    from legacy import save
    save(work/'report.json',dict(status=r['status'],rows=rows,details=details,source_sha256=sha256(work/'study.json'),markdown=str(output),markdown_sha256=sha256(output)))
    return str(output)
