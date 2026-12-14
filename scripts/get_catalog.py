"""Fetch catalog lines 265.5-268.5 GHz for PH3, SO2, SO, HDO, H2O, CO, OCS, 34SO2, SO2 v2=1 from JPL/CDMS."""
import astropy.units as u
from astroquery.jplspec import JPLSpec
from astroquery.linelists.cdms import CDMS
import sys
lo,hi=265.0*u.GHz,268.6*u.GHz
out=open('catalog/lines_265_268.tsv','w'); out.write('source\tspecies\tfreq_MHz\terr_MHz\tlgint\tElow_cm\tqn\n')
for mol in ['PH3','SO2','SO','HDO','H2O','CO','OCS','34SO2','SO2 v2=1','33SO2','SO18O','HCl','H2S']:
    for name,svc in [('JPL',JPLSpec),('CDMS',CDMS)]:
        try:
            t=svc.query_lines(lo,hi,molecule=mol if name=='JPL' else mol,get_query_payload=False)
        except Exception as e:
            print(name,mol,'ERR',str(e)[:80]); continue
        if t is None or len(t)==0: print(name,mol,0); continue
        print(name,mol,len(t))
        for r in t:
            qn=' '.join(str(r[c]) for c in t.colnames if c.startswith('QN') or c in ('Ju','Ku','vu','Jl','Kl','vl'))
            out.write(f"{name}\t{r['name'] if 'name' in t.colnames else mol}\t{r['FREQ']}\t{r['ERR']}\t{r['LGINT']}\t{r['ELO']}\t{qn}\n")
