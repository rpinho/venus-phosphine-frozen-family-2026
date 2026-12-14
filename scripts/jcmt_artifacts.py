"""List CAOM2 artifacts for JCMT proposal S16BP007 (all targets), save to data/jcmt/artifacts_query.csv."""
import sys, pyvo
TAP = "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus"
Q = """
SELECT o.observationID, o.target_name, o.instrument_name, o.intent, p.productID, p.calibrationLevel,
       p.time_bounds_lower, p.dataRelease, a.uri, a.productType, a.contentType, a.contentLength, a.contentChecksum
FROM caom2.Observation o JOIN caom2.Plane p ON o.obsID = p.obsID JOIN caom2.Artifact a ON a.planeID = p.planeID
WHERE o.collection = 'JCMT' AND o.proposal_id = 'S16BP007'
ORDER BY p.time_bounds_lower, a.uri
"""
t = pyvo.dal.TAPService(TAP).search(Q, maxrec=20000).to_table()
t.write(sys.argv[1], format="csv", overwrite=True)
print(len(t), "artifacts")
