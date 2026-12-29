// kit.jsx: short helpers over EffectCraft's scripting. Layers are added bottom to top.
var LIME=[.83,1,.18], INK=[.043,.043,.05], PAPER=[.957,.957,.94], BLUE=[.137,.25,1], SKY=[.557,.627,1], TERRA=[.88,.41,.25], YELL=[1,.745,.07], WHITE=[1,1,1];
var C, W=1080, H=1920;
function X(l){ return l.property("ADBE Transform Group"); }
function K(p, keys){ // [time, value, easeIn%, easeOut%]
  for (var i=0;i<keys.length;i++) p.setValueAtTime(keys[i][0], keys[i][1]);
  for (i=0;i<keys.length;i++){ var a=keys[i][2]===undefined?80:keys[i][2], b=keys[i][3]===undefined?20:keys[i][3], n=1; try{ n=p.keyInTemporalEase(i+1).length; }catch(e){}
    var I=[],O=[]; for (var k=0;k<n;k++){ I.push(new KeyframeEase(0,Math.max(.1,a))); O.push(new KeyframeEase(0,Math.max(.1,b))); } p.setTemporalEaseAtKey(i+1,I,O); } return p; }
function BAKE(p, t0, dt, vals){ for (var i=0;i<vals.length;i++) p.setValueAtTime(t0+i*dt, vals[i]); }
function shape(name, x, y, t0, t1){ var l=C.layers.addShape(); l.name=name; X(l).property("ADBE Position").setValue([x,y]); if(t1!==undefined) l.outPoint=t1; if(t0!==undefined) l.inPoint=t0; l.motionBlur=true; return l; }
function G(l, name){ var g=l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group"); if(name) g.name=name; return g; }
function V(g){ return g.property("ADBE Vectors Group"); }
function GT(g){ return g.property("ADBE Vector Transform Group"); }
function ell(g,w,h,x,y){ var e=V(g).addProperty("ADBE Vector Shape - Ellipse"); e.property("ADBE Vector Ellipse Size").setValue([w,h]); if(x!==undefined) e.property("ADBE Vector Ellipse Position").setValue([x,y]); return e; }
function rect(g,w,h,r,x,y){ var e=V(g).addProperty("ADBE Vector Shape - Rect"); e.property("ADBE Vector Rect Size").setValue([w,h]); e.property("ADBE Vector Rect Roundness").setValue(r||0); if(x!==undefined) e.property("ADBE Vector Rect Position").setValue([x,y]); return e; }
function path(g,v,it,ot,closed){ var s=new Shape(); s.vertices=v; s.inTangents=it||v.map(function(){return [0,0];}); s.outTangents=ot||v.map(function(){return [0,0];}); s.closed=!!closed; var e=V(g).addProperty("ADBE Vector Shape - Group"); e.property("ADBE Vector Shape").setValue(s); return e; }
function trim(g,keys){ var t=V(g).addProperty("ADBE Vector Filter - Trim"); K(t.property("ADBE Vector Trim End"),keys); return t; }
function fill(g,c){ var f=V(g).addProperty("ADBE Vector Graphic - Fill"); f.property("ADBE Vector Fill Color").setValue(c.concat([1])); return f; }
function stroke(g,c,w){ var f=V(g).addProperty("ADBE Vector Graphic - Stroke"); f.property("ADBE Vector Stroke Color").setValue(c.concat([1])); f.property("ADBE Vector Stroke Width").setValue(w); f.property("ADBE Vector Stroke Line Cap").setValue(2); return f; }
function pop(p,t,s){ s=s||100; return K(p,[[t,[0,0]],[t+.17,[s*1.12,s*1.12],70,30],[t+.30,[s,s],60,30]]); }
// a word that rises out of an invisible edge: it lives in its own small comp, whose border does the cutting
var _w=0;
function word(txt,font,size,col,x,base,w,t0,t1){ var pad=Math.round(size*.25), h=Math.round(size*1.75), cw=Math.ceil(w+2*pad), pc=app.project.items.addComp("w"+(_w++)+" "+txt,cw,h,1,C.duration,60), l=pc.layers.addText(txt), p=l.property("ADBE Text Properties").property("ADBE Text Document"), d=p.value; pc.motionBlur=true; l.motionBlur=true;
  d.font=font; d.fontSize=size; d.applyFill=true; d.fillColor=col; d.justification=ParagraphJustification.CENTER_JUSTIFY; p.setValue(d); var b=Math.round(size*1.15), q=X(l).property("ADBE Position"); K(q,[[t0-.05,[cw/2,b+h],10,0],[t0+.30,[cw/2,b],92,20]]); K(X(l).property("ADBE Rotate Z"),[[t0-.05,7],[t0+.34,0,90,10]]);
  var o=C.layers.add(pc); X(o).property("ADBE Position").setValue([x,base-b+h/2]); o.inPoint=Math.max(0,t0-.05); o.outPoint=t1; return o; }
