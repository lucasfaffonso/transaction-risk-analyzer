// TRA: estatisticas dashboard v1; sem dependencias externas.
const ns = 'http://www.w3.org/2000/svg';
const numero = new Intl.NumberFormat('pt-BR');
const percentual = new Intl.NumberFormat('pt-BR', {maximumFractionDigits: 1});
function svg(tag, attrs = {}, texto = '') {
  const e = document.createElementNS(ns, tag);
  for (const [k,v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  if (texto) e.textContent = texto;
  return e;
}
function elemento(tag, classe, texto = '') {
  const e = document.createElement(tag); e.className = classe; e.textContent = texto; return e;
}
function grafico(container, dados) {
  container.replaceChildren();
  if (!dados.length || !dados.some(d => d.total > 0)) {
    container.append(elemento('p','texto-secundario','Nenhuma transação no intervalo do gráfico.')); return;
  }
  const w=500,h=210,l=44,r=14,t=15,b=35;
  const maior=Math.max(1,...dados.map(d=>Number(d.total)||0));
  const passo=Math.max(1,Math.ceil(maior/4)), max=passo*4;
  const x=i=>l+i*(w-l-r)/Math.max(1,dados.length-1), y=v=>h-b-v*(h-b-t)/max;
  const chart=svg('svg',{viewBox:`0 0 ${w} ${h}`,role:'img','aria-label':'Evolução diária de transações totais e de risco alto ou crítico'});
  for(let i=0;i<=4;i++) {
    const yy=y(i*passo);
    chart.append(svg('line',{x1:l,y1:yy,x2:w-r,y2:yy,stroke:'#e5e5e5'}),svg('text',{x:l-7,y:yy+4,'text-anchor':'end','font-size':11,fill:'#666'},numero.format(i*passo)));
  }
  const rotulos=[...new Set([0,Math.floor((dados.length-1)/2),dados.length-1])];
  for(const i of rotulos) { const dia=dados[i].dia; chart.append(svg('text',{x:x(i),y:h-12,'text-anchor':i===0?'start':i===dados.length-1?'end':'middle','font-size':11,fill:'#666'},dia.slice(8,10)+'/'+dia.slice(5,7))); }
  for(const [k,c] of [['total','#222'],['alto_critico','#b45309']]) {
    chart.append(svg('polyline',{points:dados.map((d,i)=>`${x(i)},${y(Number(d[k])||0)}`).join(' '),fill:'none',stroke:c,'stroke-width':2.2,'stroke-linecap':'round','stroke-linejoin':'round'}));
    for(let i=0;i<dados.length;i++) { const dot=svg('circle',{cx:x(i),cy:y(Number(dados[i][k])||0),r:dados.length<=30?2.3:1.3,fill:c}); dot.append(svg('title',{},`${dados[i].dia}: ${dados[i][k]} ${k==='total'?'transações':'alto/crítico'}`)); chart.append(dot); }
  }
  container.append(chart);
}
export function criarEstatisticasPainel(role, socket, visivel, preencher) {
  const el=s=>document.getElementById(`${role}_stats_${s}`);
  let seq=0, timer=null;
  function solicitar() {
    if(!visivel()) return;
    const id=++seq;
    clearTimeout(timer); el('estado').textContent='Atualizando…';
    socket.emit(`obter_estatisticas_${role}`,{periodo:el('periodo').value,requisicao:id});
    timer=setTimeout(()=>{if(seq===id)el('estado').textContent='Não foi possível atualizar. Tente trocar o período.';},10000);
  }
  function receber(d) {
    if(!d || !visivel()) return;
    if(d.atualizar){solicitar();return;}
    if(d.requisicao!==seq || d.periodo!==el('periodo').value) return;
    clearTimeout(timer); el('estado').textContent=''; preencher(d);
    const evolucao=Array.isArray(d.evolucao)?d.evolucao:[];
    el('intervalo').textContent=`Últimos ${d.periodo==='todos'?30:d.periodo} dias (data da transação)`;
    grafico(el('evolucao'),evolucao);
    const totalGrafico=evolucao.reduce((a,v)=>a+Number(v.total||0),0);
    const riscoGrafico=evolucao.reduce((a,v)=>a+Number(v.alto_critico||0),0);
    el('resumo').textContent=`No gráfico: ${numero.format(totalGrafico)} transações · ${numero.format(riscoGrafico)} de risco alto ou crítico.`;
    const riscos=el('riscos'); riscos.replaceChildren();
    for(const [nome,k,cor] of [['Baixo','baixo','#24784a'],['Médio','medio','#a17a08'],['Alto','alto','#b45309'],['Crítico','critico','#a53333']]) {
      const n=Number(d['risco_'+k])||0, p=d.total?100*n/d.total:0;
      const linha=elemento('div','tra-stats-risco-linha'); const label=elemento('div','tra-stats-risco-label');
      label.append(elemento('span','',nome),elemento('strong','',`${numero.format(n)} · ${percentual.format(p)}%`));
      const trilho=elemento('div','tra-stats-trilho'), barra=elemento('div','tra-stats-barra'); barra.style.width=`${Math.max(0,Math.min(100,p))}%`; barra.style.backgroundColor=cor; trilho.append(barra); linha.append(label,trilho); riscos.append(linha);
    }
    el('taxa').textContent=d.total?`${percentual.format(d.taxa_bloqueio||0)}%`:'—';
  }
  function limpar(){++seq;clearTimeout(timer);el('periodo').value='todos';el('estado').textContent='';for(const k of ['evolucao','riscos','resumo'])el(k).replaceChildren();el('taxa').textContent='—';preencher({});}
  function registrar(){el('periodo').addEventListener('change',solicitar);}
  return {solicitar,receber,limpar,registrar};
}
