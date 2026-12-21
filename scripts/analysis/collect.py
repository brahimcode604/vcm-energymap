import glob, os, pandas as pd
rows=[]
for f in glob.glob(os.path.expanduser("~/AI-Projects/results_remote/vcmrs/SFUHW/*/qp*/evaluation/summary.csv")):
    d=pd.read_csv(f); parts=f.split("/")
    d["seq"]=parts[-4]; rows.append(d)
df=pd.concat(rows).sort_values(["seq","qp"])
cols=[c for c in ["seq","qp","avg_bpp","end_accuracy","encode","decode","nn_task"] if c in df.columns]
print(df[cols].to_string(index=False))
df[cols].to_csv(os.path.expanduser("~/AI-Projects/resultats.csv"),index=False)
