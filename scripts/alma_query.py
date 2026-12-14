"""Query ALMA ObsCore TAP for project 2018.A.00023.S; write obscore table + datalink file list."""
import sys, json
from astroquery.alma import Alma
out = sys.argv[1]
alma = Alma()
alma.archive_url = "https://almascience.eso.org"
q = "SELECT * FROM ivoa.obscore WHERE proposal_id = '2018.A.00023.S'"
res = alma.query_tap(q).to_table()
print(len(res), "rows")
cols = ['member_ous_uid','group_ous_uid','obs_id','target_name','t_min','t_exptime','frequency','em_min','em_max','spectral_resolution','velocity_resolution','frequency_support','band_list','antenna_arrays','s_resolution','data_rights','obs_release_date','qa2_passed','scan_intent','pol_states','cont_sensitivity_bandwidth','sensitivity_10kms']
for r in res:
    print('----')
    for c in cols:
        if c in res.colnames: print(f"  {c}: {r[c]}")
res.write(out + "/obscore_2018.A.00023.S.ecsv", overwrite=True, format='ascii.ecsv')
