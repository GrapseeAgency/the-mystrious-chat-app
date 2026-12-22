"use strict";
const MagnoliaSeasonSelector = (() => {
  const stages = Object.freeze({
    winter:Object.freeze({id:"winter",name:"Winter",frame:9564,path:"Magnolia-Dormant-Offline.html",cameraGroup:"winter-original",kind:"Exact evaluated geometry"}),
    summer:Object.freeze({id:"summer",name:"Summer",frame:9721,path:"Magnolia-Summer-Offline.html",cameraGroup:"canopy-original",kind:"Distant leaf approximation"}),
    autumn:Object.freeze({id:"autumn",name:"Autumn",frame:9825,path:"Magnolia-Autumn-Offline.html",cameraGroup:"canopy-original",kind:"Distant leaf approximation"}),
    spring:Object.freeze({id:"spring",name:"Spring",frame:9615,path:null,cameraGroup:null,kind:"Full-cup source is archived. No admitted interactive preview."})
  });
  function choose(id, sameCameraOnly=false) {
    if (!Object.hasOwn(stages,id)) return null;
    const s=stages[id];
    if (sameCameraOnly && s.cameraGroup!=="canopy-original") return null;
    return s;
  }
  return Object.freeze({choose});
})();
if (typeof module==="object") module.exports=MagnoliaSeasonSelector;
if (typeof document==="object") {
  const select=document.getElementById("season"), lock=document.getElementById("lock"),
    status=document.getElementById("selection"), view=document.getElementById("view");
  let current=null;
  function change() {
    const primary=MagnoliaSeasonSelector.choose(select.value,lock.checked);
    for (const option of select.options) option.disabled=lock.checked && !MagnoliaSeasonSelector.choose(option.value,true);
    if (lock.checked && !primary) select.value="summer";
    const s=MagnoliaSeasonSelector.choose(select.value,lock.checked), next=s?.path || null;
    status.textContent=s ? s.name+" · f"+s.frame+" · "+s.kind : "No reviewed stage selected";
    if (next===current) return;
    view.replaceChildren(); current=next;
    if (next) {
      const el=document.createElement("iframe");
      el.title=s.name+" Magnolia at its original camera"; el.src=next;
      view.append(el);
    }
  }
  select.addEventListener("change",change); lock.addEventListener("change",change);change();
}
