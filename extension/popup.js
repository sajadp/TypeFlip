function flip(text,map) {
  const inverse = Object.fromEntries(Object.entries(map).reverse().map(([k,v])=>[v,k]));
  return text.replace(/\S+/gu, word=>{
    if (/^(https?:\/\/|www\.)|@/iu.test(word)) return word;
    const keys = [...word].some(c=>c.codePointAt(0)>127 && inverse[c]) ? inverse : map;
    return [...word].map(c=>keys[c]??c).join("");
  });
}
async function init() {
  const maps=await (await fetch("layouts.json")).json();
  const layout=document.getElementById("layout");
  const result=document.getElementById("result");
  const source=document.getElementById("source");
  const copy=document.getElementById("copy");
  for(const name of Object.keys(maps)) layout.add(new Option(name,name));
  function preview(){
    result.value=flip(source.value,maps[layout.value]);
    copy.textContent="کپی نتیجه";
  }
  source.addEventListener("input",preview);
  layout.addEventListener("change",preview);
  copy.addEventListener("click",async ()=>{
    if(!result.value)return;
    try{
      await navigator.clipboard.writeText(result.value);
      copy.textContent="کپی شد";
    }catch{
      result.select();
      copy.textContent="Ctrl+C را بزنید";
    }
  });
  source.focus();
}
if(typeof document!=="undefined")init();
else module.exports=flip;
