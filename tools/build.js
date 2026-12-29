// Uso: node tools/build.js <carpeta_reportes> <index.html> <DD-MM-AAAA>
// Lee los 4 reportes de MasterKey, corre la MISMA lógica del dashboard y reemplaza
// los datos precargados (_ALL_DATA y _PARETO_DATA) y la fecha del pie. Escribe el HTML in situ.
const fs=require('fs'), vm=require('vm'), path=require('path'), XLSX=require('xlsx');
const [dir,htmlPath,fecha]=process.argv.slice(2);
if(!dir||!htmlPath||!fecha){console.error('Uso: node tools/build.js <carpeta> <index.html> <DD-MM-AAAA>');process.exit(1);}
let html=fs.readFileSync(htmlPath,'utf8');
const m=html.match(/<script>([\s\S]*?)<\/script>/g).map(s=>s.replace(/^<script>|<\/script>$/g,'')).sort((a,b)=>b.length-a.length)[0];
const dummy=new Proxy(function(){},{get:(t,p)=>p==='classList'?{add(){},remove(){}}:dummy,apply:()=>dummy,set:()=>true});
const ctx={XLSX,console,document:dummy,window:dummy,Blob:function(){},URL:{createObjectURL(){}},setTimeout,FileReader:function(){}};
ctx.window=ctx; vm.createContext(ctx);
try{vm.runInContext(m,ctx);}catch(e){}
const leer=f=>{const wb=XLSX.read(fs.readFileSync(path.join(dir,f),'binary'),{type:'binary',cellDates:true,cellNF:false,cellText:false});
  return XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]],{defval:'',raw:false,dateNF:'yyyy-mm-dd'});};
const arts=ctx.procesarArticulos(leer('Articulos.xlsx')), dem=ctx.procesarDemanda(leer('Demanda_por_cantidad_o_valor.xls')),
  oc=ctx.procesarOC(leer('Detalle_ordenes_de_compra.xlsx')), det=ctx.procesarDetalle(leer('Detalle.xls'));
const alerts=ctx.generarAlertas(arts,dem,oc,det), par=ctx.calcPareto(arts);
fs.writeFileSync(path.join(dir,'resultado.json'),JSON.stringify({alerts,par}));
const L=html.split('\n');
const i=L.findIndex(l=>l.startsWith('var _ALL_DATA')), j=L.findIndex(l=>l.startsWith('var _PARETO_DATA'));
if(i<0||j<0){console.error('No encontré las líneas de datos');process.exit(1);}
L[i]='var _ALL_DATA = '+JSON.stringify(alerts)+';'; L[j]='var _PARETO_DATA = '+JSON.stringify(par)+';';
html=L.join('\n');
const re=/archivos del \d{2}-\d{2}-\d{4}/; if(!re.test(html)){console.error('No encontré la fecha del pie');process.exit(1);}
html=html.replace(re,'archivos del '+fecha);
fs.writeFileSync(htmlPath,html);
console.log(`OK: ${alerts.length} alertas, ${par.length} ítems en Pareto, fecha ${fecha}`);
