p=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_84_VISUAL_ATLAS_REPORT\04_BUILD\build_phase84_visual_atlas.py"
s=open(p,encoding="utf-8").read()
s=s.replace('para(c,"BIODIVERSITY OBSERVATION<br/>COVERAGE & SPATIAL MONITORING GAPS",72,H-83,W-144,"title",90)',
'''c.setFillColor(WHITE); c.setFont("Arial-Bold",29); c.drawString(72,H-105,"BIODIVERSITY OBSERVATION")
c.setFont("Arial-Bold",29); c.drawString(72,H-145,"COVERAGE & SPATIAL MONITORING GAPS")''')
s=s.replace('scale=min((W-116)/iw,350/ih)\ndw,dh=iw*scale,ih*scale\nc.drawImage(hero["path"],(W-dw)/2,H-665+(350-dh)/2,dw,dh,preserveAspectRatio=True,mask="auto")',
'''scale=min((W-116)/iw,310/ih)
dw,dh=iw*scale,ih*scale
c.drawImage(hero["path"],(W-dw)/2,H-690+(310-dh)/2,dw,dh,preserveAspectRatio=True,mask="auto")''')
old='''        if len(batch)==1:
            m=batch[0]; draw_map_card(c,m,72,260,W-144,620)
        else:
            for m,(x,y) in zip(batch,positions):
                draw_map_card(c,m,x,y,cardw,cardh)'''
new='''        if len(batch)==1:
            m=batch[0]; draw_map_card(c,m,72,230,W-144,690)
        elif len(batch)==2:
            draw_map_card(c,batch[0],72,560,W-144,420)
            draw_map_card(c,batch[1],72,100,W-144,420)
        elif len(batch)==3:
            draw_map_card(c,batch[0],42,590,cardw,400)
            draw_map_card(c,batch[1],42+cardw+gapx,590,cardw,400)
            draw_map_card(c,batch[2],42,105,W-84,435)
        else:
            for m,(x,y) in zip(batch,positions):
                draw_map_card(c,m,x,y,cardw,cardh)'''
if old not in s: raise SystemExit("layout block not found")
s=s.replace(old,new)
open(p,"w",encoding="utf-8").write(s)
print("refinements applied")
