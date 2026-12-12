// Shared canvas renderer for the standalone album and episode scripts.
function drawCover(g,T,title){
 const {width:W,height:H}=T.reel, k=T.cover, mid=W/2, limit=W-2*T.safe.left-28;
 const lines=title.trim().split(/\r?\n/).map(x=>x.trim()).filter(Boolean);
 g.save();g.textAlign='center';g.textBaseline='alphabetic';g.lineJoin='round';
 let size=k.maxSize;
 function fit(){g.font='bold '+size+'px '+k.font;return lines.every(s=>g.measureText(s).width<=limit)}
 while(size>k.minSize&&!fit())size--;
 if(!fit()||!lines.length||lines.length>2){g.restore();return false}
 const veil=g.createLinearGradient(0,0,0,H);
 for(const [y,a] of [[0,.22],[k.brandY,.38],[675,0],[1110,0],[1350,.56],[H,.6]])veil.addColorStop(y/H,'rgba(9,15,28,'+a+')');
 g.fillStyle=veil;g.fillRect(0,0,W,H);
 g.save();g.font='italic bold '+k.brandSize+'px '+k.font;g.shadowColor='#080c18';g.shadowBlur=14;g.shadowOffsetY=4;g.fillStyle='#fff';g.fillText('ai.cherdak',mid,k.brandY);g.restore();
 for(let i=0;i<lines.length;i++){
  const word=lines[i], y=k.bottomBaseline-(lines.length-1-i)*size*1.04;
  const depth=Math.round(size*.075);
  g.lineWidth=size*.052;g.strokeStyle='#46200e';g.save();
  g.shadowColor='#100c12';g.shadowOffsetY=8;g.shadowBlur=13;g.strokeText(word,mid,y+depth);g.restore();
  g.strokeText(word,mid,y);
  for(let j=depth;j>0;j--){g.fillStyle=j>depth*.55?k.side:k.bevel;g.fillText(word,mid,y+j)}
  const gold=g.createLinearGradient(0,y-size*.77,0,y+size*.12);
  for(let j=0;j<k.gold.length;j++)gold.addColorStop(j/(k.gold.length-1),k.gold[j]);
  g.fillStyle='#ffface';g.fillText(word,mid,y-2);g.fillStyle=gold;g.fillText(word,mid,y);
 }
 g.restore();return true
}
if(typeof module!=='undefined')module.exports=drawCover;
