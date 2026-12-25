const P=require('pptxgenjs');const p=new P();p.layout='LAYOUT_16x9';
p.theme={headFontFace:'Calibri',bodyFontFace:'Calibri'};
p.defineSlideMaster({title:'C',background:{color:'FFFFFF'},objects:[{rect:{x:0,y:0,w:0.18,h:5.625,fill:{color:'1F4E79'}}},
{placeholder:{options:{name:'title',type:'title',x:0.6,y:0.35,w:8.8,h:0.8,fontSize:28,bold:true,color:'1F4E79',align:'left'},text:''}},
{placeholder:{options:{name:'body',type:'body',x:0.6,y:1.4,w:8.8,h:3.7,fontSize:18,color:'222222',valign:'top'},text:''}}]});
const S=[['Heavy Supplier and Warehouse Analytics',['12-week programme: findings and recommendations','Data 2019–2024']],
['Sales and purchasing',['Sales 22.96 billion; purchases 312.03 billion (excluding tax)','Gross margin about 21.5%; sales down 3.8% in 2024','Collection rate 79.9%','10 of 30 products are A class']],
['Inventory needs verification first',['About 18 units received for each unit issued','All 180 product–branch records are above maximum stock','Stock does not reconcile with the ledger','Action: physical count and data review before decisions']],
['Suppliers and warehouses',['Supplier on-time delivery 84.9% across 8 suppliers','Hangzhou OEM Supplies has the highest risk score','Chennai South Hub ranks first; Ahmedabad West Hub last']],
['Customers and forecasting',['4.8% of customers inactive for 180 days or more','Forecast error (WAPE): 32.4% model, 34.1% six-month average','Too few stockout events to train a stockout classifier']],
['Recommendations',['Verify stock, then restrict replenishment of excess items','Recover 5.87 billion of outstanding receivables','Set reorder points from demand and lead time','Agree supplier delivery targets; follow up inactive customers']]];
for(const [t,b] of S){const s=p.addSlide({masterName:'C'});s.addText(t,{placeholder:'title'});s.addText(b.map((x,i)=>({text:x,options:{bullet:true,breakLine:i<b.length-1,paraSpaceAfter:12}})),{placeholder:'body'});}
p.writeFile({fileName:'week-12/final_presentation.pptx'});
