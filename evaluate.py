"""Small retrieval evaluation; uses actual embeddings and records observed results."""
import os, json, httpx
base=os.getenv("HABITAT_URL","http://localhost:8001")
token=os.environ["HABITAT_TOKEN"]
cases=[("furnished quiet home close to metro in Chennai","Metro Nest"),("pet friendly garden balcony","Green Courtyard"),("tech park high speed internet","Tech Park Studio")]
results=[]
for query,expected in cases:
    r=httpx.post(base+"/assistant",json={"query":query},headers={"Authorization":"Bearer "+token},timeout=420);r.raise_for_status();data=r.json()
    titles=[p["title"] for p in data["sources"]]
    results.append({"query":query,"expected":expected,"hit_at_3":expected in titles,"sources":titles,"answer":data["answer"],"grounding_review":"pending human review"})
print(json.dumps({"hit_at_3":sum(r["hit_at_3"] for r in results)/len(results),"cases":results},indent=2))
