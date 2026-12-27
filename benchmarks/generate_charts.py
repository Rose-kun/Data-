"""Generate dependency-free SVG charts from benchmark CSV."""
import csv, statistics, math
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    grouped=defaultdict(list)
    with (ROOT/'results/csv/benchmarks.csv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f): grouped[(r['operation'],r['candidate'],r['scenario'],int(r['size']))].append(float(r['elapsed']))
    for operation in sorted({k[0] for k in grouped}):
        scenarios=sorted({k[2] for k in grouped if k[0]==operation}); sizes=sorted({k[3] for k in grouped if k[0]==operation})
        W,H=980,570; left,bottom,top=90,460,65; plotw,ploth=820,360
        vals=[statistics.median(v) for k,v in grouped.items() if k[0]==operation]; vmax=max(vals)*1.2 if vals else 1; vmin=min(vals)*.8 if vals else .000001
        lo,hi=math.log10(vmin),math.log10(vmax)
        colors={'avl':'#146c94','sorted_array':'#f08a24','heap_selection':'#146c94','full_sort':'#f08a24'}
        op_label={'date_range':'Rango de fechas','top_k':'Top K por monto'}[operation]
        scenario_label={'selective_window':'Ventana selectiva','broad_window':'Ventana amplia','small_k':'K pequeño','large_k':'K grande'}
        candidate_label={'avl':'Árbol AVL','sorted_array':'Arreglo ordenado','heap_selection':'Selección con heap','full_sort':'Ordenamiento completo'}
        parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="white"/>',f'<text x="490" y="34" text-anchor="middle" font-family="Arial" font-size="22" font-weight="bold">{op_label}: tiempo mediano</text>']
        for tick in range(5):
            y=bottom-tick*ploth/4; val=10**(lo+(hi-lo)*tick/4)
            parts.append(f'<line x1="{left}" y1="{y}" x2="{left+plotw}" y2="{y}" stroke="#ddd"/><text x="{left-10}" y="{y+5}" text-anchor="end" font-family="Arial" font-size="12">{val:.4g}s</text>')
        groupw=plotw/max(1,len(sizes)); barw=max(8,min(28,groupw/(max(2,len(scenarios)*2+1))))
        for si,size in enumerate(sizes):
            cx=left+groupw*(si+.5)
            parts.append(f'<text x="{cx}" y="{bottom+24}" text-anchor="middle" font-family="Arial" font-size="13">{size:,}</text>')
            offset=0
            for scenario in scenarios:
                candidates=sorted({k[1] for k in grouped if k[0]==operation and k[2]==scenario})
                for candidate in candidates:
                    vv=grouped.get((operation,candidate,scenario,size))
                    if not vv: offset+=barw; continue
                    value=statistics.median(vv); bh=ploth*(math.log10(value)-lo)/(hi-lo); x=cx-groupw/2+offset+barw*.2
                    parts.append(f'<rect x="{x}" y="{bottom-bh}" width="{barw*.8}" height="{bh}" fill="{colors.get(candidate,"#777")}"/>')
                    offset+=barw
        parts += [f'<text x="490" y="520" text-anchor="middle" font-family="Arial" font-size="14">Tamaño de datos (n)</text>',f'<text transform="translate(22 270) rotate(-90)" text-anchor="middle" font-family="Arial" font-size="14">Tiempo por consulta (segundos, escala logarítmica)</text>']
        for i,(label,color) in enumerate([(f'{s} - {c}',colors.get(c,'#777')) for s in scenarios for c in sorted({k[1] for k in grouped if k[0]==operation and k[2]==s})]):
            x=100+(i%4)*210; y=550+(i//4)*0
            scenario,candidate=label.split(' - ')
            parts.append(f'<rect x="{x}" y="{y-12}" width="12" height="12" fill="{color}"/><text x="{x+18}" y="{y}" font-family="Arial" font-size="11">{scenario_label[scenario]} - {candidate_label[candidate]}</text>')
        parts.append('</svg>'); dest=ROOT/'results/charts'/f'{operation}.svg'; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(''.join(parts),encoding='utf-8'); print(dest)
if __name__=='__main__': main()
