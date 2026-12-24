"""Fetch reference metadata from Crossref by DOI, so no citation is typed from memory."""
import json, time, urllib.parse, urllib.request
DOIS = """10.1016/j.jbiomech.2010.02.003 10.1016/j.jbiomech.2010.11.007 10.1016/j.jbiomech.2011.12.027
10.1016/0167-2789(93)90009-P 10.1016/j.jbiomech.2012.05.039 10.1016/j.gaitpost.2012.05.016
10.1177/1545968313491004 10.1155/2015/402596 10.1016/j.jbiomech.2016.03.019 10.1371/journal.pone.0158623
10.1016/j.jamda.2024.105107 10.1371/journal.pone.0197091 10.1016/j.jbiomech.2014.10.006
10.1016/j.gaitpost.2018.03.011 10.1016/j.gaitpost.2017.12.016 10.1038/s44360-026-00096-z""".split()
out = {}
for d in DOIS:
    m = json.load(urllib.request.urlopen("https://api.crossref.org/works/" + urllib.parse.quote(d), timeout=40))["message"]
    out[d] = dict(authors=[f'{a.get("family","")} {"".join(w[0] for w in a.get("given","").replace("-"," ").split())}' for a in m.get("author", [])],
                  title=m["title"][0], journal=(m.get("short-container-title") or m.get("container-title") or [""])[0],
                  year=m["issued"]["date-parts"][0][0], volume=m.get("volume", ""), page=m.get("page") or m.get("article-number", ""))
    time.sleep(0.3)
json.dump(out, open("refs.json", "w"), indent=1)
for d, r in out.items(): print(d, "|", r["authors"][0], len(r["authors"]), r["year"], r["journal"], r["volume"], r["page"], "|", r["title"][:70])
