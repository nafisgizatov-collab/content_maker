// Показываем все варианты на одном кадре. Обрезка меняет только вид миниатюр.
(() => {
  const fonts = [
    ['Nunito', 900, 146, 'Мягкий, универсальный'],
    ['Balsamiq Sans', 700, 150, 'Рисованная реплика'],
    ['Russo One', 400, 136, 'Основной шрифт'],
    ['Oswald', 700, 140, 'Узкие, плотные буквы'],
    ['Lobster', 400, 146, 'Ироничное ретро']
  ];
  const grid = el('coverGrid'), input = el('coverText'), save = el('coverSave');
  const W = 1080, H = 1920;
  let selected = fonts.findIndex(([name])=>name==='Russo One'), uploaded = null, revision = 0;
  const cards = fonts.map(([name, weight, size, note], i) => {
    const button = document.createElement('button');
    const canvas = document.createElement('canvas'), preview = document.createElement('canvas');
    preview.width=360; preview.height=640;
    const label = document.createElement('strong'), hint = document.createElement('span');
    label.textContent = num(i)+' · '+name;
    hint.textContent = note;
    button.append(preview, label, hint);
    button.onclick = () => {selected = i; updateSelection()};
    grid.append(button);
    return {button, canvas, preview, name, weight, size};
  });

  function updateSelection() {
    cards.forEach(({button}, i) => button.setAttribute('aria-pressed',String(i===selected)));
    const card = cards[selected];
    save.disabled = !uploaded || !card.ready;
    el('coverMessage').textContent = card.problem || (card.name+' · '+
      (uploaded ? 'Обложка 1080 × 1920' : 'Для экспорта выбери чистый кадр ролика.'));
  }

  function paint(card, lines) {
    // Сброс полотна перед сменой локальной примерки на загруженный кадр.
    const {canvas, name, weight} = card;
    canvas.width=W; canvas.height=H;
    const ctx=canvas.getContext('2d');
    ctx.fillStyle='#253C49'; ctx.fillRect(0,0,W,H);
    const bg=uploaded || el('room'), actor=el('actor');
    if(bg.naturalWidth){
      const scale=Math.max(W/bg.naturalWidth,H/bg.naturalHeight);
      const w=bg.naturalWidth*scale, h=bg.naturalHeight*scale;
      ctx.drawImage(bg,(W-w)/2,(H-h)/2,w,h);
    }
    if(!uploaded && actor.naturalWidth){
      const scale=Math.min(1040/actor.naturalWidth,1090/actor.naturalHeight);
      const w=actor.naturalWidth*scale, h=actor.naturalHeight*scale;
      ctx.drawImage(actor,(W-w)/2,810,w,h);
    }
    let size=card.size;
    ctx.textAlign='center';ctx.textBaseline='alphabetic';ctx.lineJoin='round';
    const setFont=()=>{ctx.font=weight+' '+size+'px "'+name+'"'}; setFont();
    while(size>84 && lines.some(s=>ctx.measureText(s).width>870)){size-=2;setFont()}
    card.problem=lines.length>2 || lines.some(s=>ctx.measureText(s).width>870)
      ? 'Сократи заголовок до двух коротких строк.' : '';
    if(card.problem)return;
    const step=size*1.12;
    const center=Number(el('coverY').value);
    const metrics=lines.map(s=>ctx.measureText(s));
    const first=center-(lines.length-1)*step/2+
      (metrics[0].actualBoundingBoxAscent-metrics[lines.length-1].actualBoundingBoxDescent)/2;
    lines.forEach((s,i)=>{
      const y=first+i*step;
      ctx.strokeStyle='#242633';ctx.lineWidth=18;
      ctx.strokeText(s,W/2,y+7);ctx.strokeText(s,W/2,y);
      ctx.fillStyle=i===1?'#FFDA77':'#FFF4DF';ctx.fillText(s,W/2,y);
    });
    card.ready=true;
  }

  async function render(){
    const ticket=++revision;
    const lines=input.value.split('\n').map(s=>s.trim()).filter(Boolean);
    cards.forEach(c=>{c.ready=false;c.problem=''});
    save.disabled=true;
    await Promise.all(cards.map(async card=>{
      try{
        const faces=await document.fonts.load(card.weight+' 100px "'+card.name+'"','Ёж '+input.value);
        if(ticket!==revision)return;
        if(!faces.length)throw Error('font');
        paint(card,lines.length?lines:['']);
        const ctx=card.preview.getContext('2d');
        ctx.imageSmoothingQuality='high';
        ctx.drawImage(card.canvas,0,0,360,640);
      } catch {
        if(ticket===revision)card.problem='Не удалось загрузить шрифт или кадр.';
      }
    }));
    if(ticket===revision)updateSelection();
  }

  el('coverRatio').onchange=e=>grid.style.setProperty('--crop',e.target.value);
  input.oninput=render; el('coverY').onchange=render;
  [el('room'),el('actor')].forEach(img=>img.addEventListener('load',()=>{if(!uploaded)render()}));
  const file=el('coverFile');
  el('coverPick').onclick=()=>file.click();
  file.onchange=async()=>{
    if(!file.files[0])return;
    const img=new Image(), url=URL.createObjectURL(file.files[0]);
    img.src=url;
    try{
      await img.decode(); uploaded=img;el('coverClear').hidden=false;render();
    }catch{el('coverMessage').textContent='Кадр не открылся. Выбери PNG или JPEG.'}
    finally{URL.revokeObjectURL(url); file.value=''}
  };
  el('coverClear').onclick=()=>{uploaded=null;el('coverClear').hidden=true;render()};
  save.onclick=()=>{
    if(!uploaded || !cards[selected].ready)return;
    const link=document.createElement('a');
    link.href=cards[selected].canvas.toDataURL('image/jpeg',.96);
    link.download='cover-'+num(selected)+'.jpg';link.click();
  };
  render();
})();
