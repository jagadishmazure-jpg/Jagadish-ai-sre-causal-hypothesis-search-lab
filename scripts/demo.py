import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from causal_hypothesis_search.core import fictional_incident,search
h,e=fictional_incident()
print("Fictional NorthHarvest incident: checkout latency (symptom at checkout-api)")
for i,r in enumerate(search(h,e),1):
    print(f"{i}. [{r.status}] {r.hypothesis.name} ({r.hypothesis.service}, {r.hypothesis.hops_from_symptom} hops) score {r.score}")
    for reason in r.reasons: print(f"   - {reason}")
