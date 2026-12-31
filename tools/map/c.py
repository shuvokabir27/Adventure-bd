from ov import *
print(c.execute(f"describe select * from read_parquet('{R}/theme=places/type=place/*') limit 1").fetchall())
