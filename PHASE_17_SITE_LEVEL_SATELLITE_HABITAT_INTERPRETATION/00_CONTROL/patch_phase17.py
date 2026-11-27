from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_17_SITE_LEVEL_SATELLITE_HABITAT_INTERPRETATION\00_CONTROL\run_phase17.py")
s=p.read_text(encoding="utf-8")
s=s.replace("import matplotlib.pyplot as plt\n","")
old='''                nd=arrays["NDVI"].copy(); nd[nd==-9999]=np.nan
                fig,ax=plt.subplots(figsize=(5,5),dpi=130); im=ax.imshow(nd,vmin=-.2,vmax=.8,cmap="RdYlGn")
                ax.set_title(f"{cid} | NDVI screening | {best.datetime.date()}"); ax.axis("off")
                fig.colorbar(im,ax=ax,fraction=.046,pad=.04,label="NDVI"); fig.tight_layout()
                ndpng=OUT/"03_SPECTRAL_INDICES"/f"{cid}_NDVI.png"
                fig.savefig(ndpng,bbox_inches="tight"); plt.close(fig)
'''
new='''                nd=arrays["NDVI"].copy(); ok=nd!=-9999
                z=np.clip((np.where(ok,nd,0.0)+0.2)/1.0,0,1)
                # Simple red-yellow-green screening ramp, rendered without a GUI backend.
                red=np.clip(255*(1-z),0,255).astype("uint8")
                green=np.clip(255*z,0,255).astype("uint8")
                blue=np.full(nd.shape,35,dtype="uint8")
                nd_rgb=np.dstack([red,green,blue]); nd_rgb[~ok]=0
                ndpng=OUT/"03_SPECTRAL_INDICES"/f"{cid}_NDVI.png"
                Image.fromarray(nd_rgb).save(ndpng)
'''
if old not in s: raise SystemExit("NDVI block not found")
s=s.replace(old,new)
old2='''    fig,ax=plt.subplots(figsize=(10,10),dpi=180)
    gdf.plot(ax=ax,column="extract_ok",categorical=True,legend=True,markersize=38,edgecolor="black",linewidth=.35)
    ax.set_title("Syria pilot candidates | site-level Sentinel-2 extraction status")
    ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude"); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(OUT/"05_MAPS/PHASE17_EXTRACTION_COVERAGE.png",bbox_inches="tight"); plt.close(fig)
'''
new2='''    # Lightweight locator map from candidate point coordinates; no GUI plotting backend required.
    canvas=Image.new("RGB",(1200,1050),(248,248,245)); draw=ImageDraw.Draw(canvas)
    minx,miny,maxx,maxy=gdf.total_bounds
    pad=.04*(maxx-minx); minx-=pad; maxx+=pad; miny-=pad; maxy+=pad
    def xy(pt):
        return (int(70+(pt.x-minx)/(maxx-minx)*1060),int(970-(pt.y-miny)/(maxy-miny)*890))
    draw.rectangle((65,65,1135,975),outline=(80,80,80),width=2)
    draw.text((75,25),"Syria pilot candidates | Sentinel-2 site extraction status",fill=(20,20,20))
    for _,rr in gdf.iterrows():
        q=rr.geometry.representative_point(); px,py=xy(q)
        colour=(25,135,65) if bool(rr.extract_ok) else (190,70,45)
        draw.ellipse((px-7,py-7,px+7,py+7),fill=colour,outline=(20,20,20),width=1)
        draw.text((px+8,py-8),str(rr.candidate_id).replace("SY-P13-",""),fill=(35,35,35))
    draw.text((80,990),"Green = chip extracted | Red = no usable extraction / search issue",fill=(30,30,30))
    canvas.save(OUT/"05_MAPS/PHASE17_EXTRACTION_COVERAGE.png")
'''
if old2 not in s: raise SystemExit("Map block not found")
s=s.replace(old2,new2)
p.write_text(s,encoding="utf-8")
print("PATCH_OK",len(s.splitlines()))
