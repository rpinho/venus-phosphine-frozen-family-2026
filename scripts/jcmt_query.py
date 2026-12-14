"""Query CADC CAOM2 TAP for JCMT Venus observations in June 2017 near 266.9 GHz."""
import sys, pyvo
TAP = "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus"
svc = pyvo.dal.TAPService(TAP)
q = sys.argv[1] if len(sys.argv) > 1 else """
SELECT o.observationID, o.proposal_id, o.target_name, o.instrument_name, o.type, o.intent,
       p.productID, p.calibrationLevel, p.dataProductType, p.time_bounds_lower, p.time_exposure,
       p.energy_bounds_lower, p.energy_bounds_upper, p.energy_restwav, p.dataRelease, p.publisherID
FROM caom2.Observation o JOIN caom2.Plane p ON o.obsID = p.obsID
WHERE o.collection = 'JCMT' AND lower(o.target_name) LIKE '%venus%'
  AND p.time_bounds_lower BETWEEN 57900 AND 57950
ORDER BY p.time_bounds_lower
"""
r = svc.search(q, maxrec=5000).to_table()
import astropy
r.write(sys.stdout, format="ascii.fixed_width", delimiter="|") if len(r) < 400 else print(len(r))
