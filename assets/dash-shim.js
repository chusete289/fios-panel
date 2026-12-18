/* Sustituto mínimo de la API «dash» de Claude Data para servir el panel como web estática. */
(function(){
  var DATA=null, ERR=null, calcs={}, draws=[], onDatas=[], params={combo:['Elite Trader Funding 50K ×5','FundedNext Direct 50K','Tradeify Growth 150K','Tradeify Select 150K · oro 9:45 3×','Topstep ×5 + Bulenox ×5 · contrato real']};
  function data(id){
    if(calcs[id]){ if(!DATA) return {status:ERR?'error':'loading',data:null};
      try{var c=calcs[id];return {status:'ok',data:c.fn.apply(null,c.inputs.map(function(i){return data(i).data}))}}catch(e){return {status:'error',data:null,message:String(e)}} }
    if(ERR) return {status:'error',data:[],message:ERR};
    if(!DATA) return {status:'loading',data:[]};
    return DATA[id]?{status:'ok',data:DATA[id]}:{status:'missing',data:[]};
  }
  function run(){
    onDatas.forEach(function(f){try{f()}catch(e){console.error(e)}});
    draws.forEach(function(d){document.querySelectorAll('[data-draw="'+d.name+'"]').forEach(function(el){try{d.fn(el)}catch(e){console.error(d.name,e)}})});
  }
  window.dash={
    colors:['#3d9cff','#2fe39b','#f6c945','#9a86ff','#ff8a3d','#ff5067'],
    data:data,
    calc:function(id,o){calcs[id]=o},
    draw:function(name,fn){if(fn){draws.push({name:name,fn:fn})}else{run()}},
    onData:function(fn){onDatas.push(fn)},
    params:function(){return params},
    setParams:function(p){Object.keys(p).forEach(function(k){params[k]=p[k]});run()},
    resetParams:function(){},
    setLink:function(){}, refresh:function(){}
  };
  var t;window.addEventListener('resize',function(){clearTimeout(t);t=setTimeout(run,150)});
  document.addEventListener('DOMContentLoaded',function(){
    run();
    fetch('data.json',{cache:'no-store'}).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.json()})
      .then(function(j){DATA=j;run();var u=document.getElementById('lx-actualizado');if(u&&j.__meta){u.textContent=j.__meta.actualizado}})
      .catch(function(e){ERR=String(e);run()});
  });
})();
