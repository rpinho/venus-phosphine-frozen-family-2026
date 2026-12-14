"""List downloadable files for the MOUS via ALMA DataLink (astroquery get_data_info), expand nested tarballs."""
import sys
from astroquery.alma import Alma
out = sys.argv[1]
alma = Alma(); alma.archive_url = "https://almascience.eso.org"
t = alma.get_data_info('uid://A001/X13b3/X1f', expand_tarfiles=True)
print(t.colnames)
t.write(out + "/datalink_X1f.ecsv", overwrite=True, format='ascii.ecsv')
tot=0
for r in t:
    sz = r['content_length']
    tot += sz if sz else 0
    print(f"{sz/1e6 if sz else -1:12.1f} MB  {r['semantics']:<20} {r['access_url']}")
print("total MB", tot/1e6)
