from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID\00_CONTROL\run_phase73.py")
s=p.read_text(encoding="utf-8")
old="""side=10000/math.sqrt(3); dx=1.5*side; dy=math.sqrt(3)*side
xmin,ymin,xmax,ymax=boundary_geom.bounds
hexes=[];col=0;x=xmin-2*side
while x<=xmax+2*side:
 y=ymin-2*side+(col%2)*(dy/2);row=0
 while y<=ymax+2*side:
  coords=[(x+side*math.cos(math.radians(60*k)),y+side*math.sin(math.radians(60*k))) for k in range(6)]
  pg=Polygon(coords)
  if pg.intersects(boundary_geom):
   clipped=pg.intersection(boundary_geom)
   if not clipped.is_empty and clipped.area>1:
    hexes.append({"cell_id":f"J{col:04d}_{row:04d}","geometry":clipped,"cell_area_km2":clipped.area/1e6})
  y+=dy;row+=1
 x+=dx;col+=1
grid=gpd.GeoDataFrame(hexes,crs=EA)
"""
new="""side=10000/math.sqrt(3); dx=1.5*side; dy=math.sqrt(3)*side
# Use the exact Syria Phase 04 lattice origin, extended by integer column/row steps
# so Jordan and Syria hexagons are spatially aligned across the international border.
syria_geom=countries[countries["SOVEREIGNT"].astype(str).str.casefold()=="syria"].to_crs(EA)
if len(syria_geom)!=1: raise RuntimeError("Cannot resolve Syria lattice reference boundary")
sxmin,symin,sxmax,symax=syria_geom.total_bounds
jxmin,jymin,jxmax,jymax=boundary_geom.bounds
origin_x=sxmin-2*side; origin_y=symin-2*side
col_start=math.floor((jxmin-2*side-origin_x)/dx)
col_end=math.ceil((jxmax+2*side-origin_x)/dx)
hexes=[]
for col in range(col_start,col_end+1):
 x=origin_x+col*dx
 base_y=origin_y+(col%2)*(dy/2)
 row_start=math.floor((jymin-2*side-base_y)/dy)
 row_end=math.ceil((jymax+2*side-base_y)/dy)
 for row in range(row_start,row_end+1):
  y=base_y+row*dy
  coords=[(x+side*math.cos(math.radians(60*k)),y+side*math.sin(math.radians(60*k))) for k in range(6)]
  pg=Polygon(coords)
  if pg.intersects(boundary_geom):
   clipped=pg.intersection(boundary_geom)
   if not clipped.is_empty and clipped.area>1:
    hexes.append({"cell_id":f"J{col:+06d}_{row:+06d}","geometry":clipped,"cell_area_km2":clipped.area/1e6})
grid=gpd.GeoDataFrame(hexes,crs=EA)
"""
if old not in s: raise SystemExit("Original hex grid block not found; no patch applied")
s=s.replace(old,new)
s=s.replace('"grid_definition":"10 km across-flats hexagons; side=10000/sqrt(3)m; EPSG:6933; clipped to Natural Earth Jordan polygon",','"grid_definition":"10 km across-flats hexagons; EPSG:6933; clipped to Natural Earth Jordan polygon; exact lattice origin and orientation shared with Syria Phase 04 grid",')
s=s.replace('"boundary_valid":bool(poly.is_valid),','"boundary_valid":bool(poly.is_valid),"shared_lattice_origin_epsg6933":{"x":float(origin_x),"y":float(origin_y)},"lattice_alignment_reference":"Syria Phase 04 grid origin and orientation",')
p.write_text(s,encoding="utf-8")
print("patched shared regional hex lattice", "origin_x" in s and "shared_lattice_origin_epsg6933" in s)
