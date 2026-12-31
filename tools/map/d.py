from ov import *
T=lambda *a:get(*a)
T('places','place','id,names.primary nm,names.common cm,basic_category cat,confidence',KP,'kp_place.parquet')
T('divisions','division','id,subtype,class,names.primary nm,names.common cm',KP,'kp_div.parquet')
