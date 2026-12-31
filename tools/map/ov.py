import duckdb,sys,time
c=duckdb.connect();c.execute("load httpfs;load spatial;set s3_region='us-west-2';set http_timeout=120000;set threads=8;set memory_limit='5GB'")
try:c.execute("set ca_cert_file='/root/.ccr/ca-bundle.crt'")
except Exception as e:print(str(e)[:120])
R='s3://overturemaps-us-west-2/release/2026-12-16.0'
def get(th,ty,cols,box,out,w=''):
    t=time.time();x0,y0,x1,y1=box
    c.execute(f"copy (select {cols},ST_AsWKB(geometry) g,bbox.xmin x0,bbox.ymin y0 from read_parquet('{R}/theme={th}/type={ty}/*') where bbox.xmin<{x1} and bbox.xmax>{x0} and bbox.ymin<{y1} and bbox.ymax>{y0} {w}) to '{out}' (format parquet,compression zstd)")
    print(out,c.execute(f"select count(*) from '{out}'").fetchone(),round(time.time()-t),'s',flush=True)
BD=(88.0,20.55,92.7,26.65);KP=(90.05,21.78,90.40,22.13)
