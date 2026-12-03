(()=>{"use strict";
const ar={"Desktop":"سطح المكتب","Applications":"التطبيقات","Browser":"المتصفح","Files":"الملفات","Terminal":"الطرفية","System Manager":"إدارة النظام","Desktop Settings":"إعدادات سطح المكتب","Mobile Flash Tool":"أداة تفليش الهاتف","Language":"اللغة","English":"الإنجليزية","File Manager":"مدير الملفات","Web Browser":"متصفح الويب","VoiceConnect":"الاتصال الصوتي","Choose desktop profile":"اختر نمط سطح المكتب","Appearance":"المظهر","Settings":"الإعدادات"};
const en=Object.fromEntries(Object.entries(ar).map(([k,v])=>[v,k]));
const key="koronos.web-shell.language.v1";
const isolateStyleId="koronos-bidi-isolation";
function installBidiRules(){
 if(document.getElementById(isolateStyleId))return;
 const style=document.createElement("style");style.id=isolateStyleId;
 style.textContent='[dir="rtl"] :is(code,pre,kbd,samp,.technical-value,[data-bidi="ltr"]){direction:ltr;unicode-bidi:isolate;text-align:left}[dir="rtl"] :is(input[type="url"],input[type="email"],input[data-bidi="ltr"]){direction:ltr;unicode-bidi:isolate;text-align:left}bdi{unicode-bidi:isolate}';
 document.head.append(style);
}
function translateNode(root,map){
 if(!root)return;
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
 const nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
 for(const node of nodes){
  const parent=node.parentElement;if(parent?.closest("[data-no-translate],code,pre,kbd,samp,[data-bidi='ltr']"))continue;
  const raw=node.nodeValue,trimmed=raw.trim();if(!trimmed||!map[trimmed])continue;
  const start=raw.indexOf(trimmed),end=start+trimmed.length;
  node.nodeValue=raw.slice(0,start)+map[trimmed]+raw.slice(end);
 }
 root.querySelectorAll?.("[title],[aria-label],[placeholder]").forEach(node=>{
  if(node.closest("[data-no-translate]"))return;
  for(const attr of ["title","aria-label","placeholder"]){const value=node.getAttribute(attr);if(value&&map[value])node.setAttribute(attr,map[value]);}
 });
}
function apply(lang,persist=true){
 lang=lang==="ar"?"ar":"en";const root=document.documentElement;
 root.lang=lang;document.documentElement.dir=lang==="ar"?"rtl":"ltr";root.dataset.uiLanguage=lang;installBidiRules();
 if(persist)try{localStorage.setItem(key,lang)}catch(_){}
 translateNode(document.body,lang==="ar"?ar:en);
 const selector=document.querySelector("#desktop-language");if(selector)selector.value=lang;
 document.dispatchEvent(new CustomEvent("koronos:languagechange",{detail:{language:lang,direction:root.dir}}));
 return lang;
}
function boot(){
 let lang="en";try{lang=localStorage.getItem(key)||((navigator.language||"").toLowerCase().startsWith("ar")?"ar":"en")}catch(_){}
 const nav=document.querySelector(".topbar nav");
 if(nav&&!document.querySelector("#desktop-language")){
  const label=document.createElement("label");label.className="language-picker";label.textContent="Language / اللغة ";
  const select=document.createElement("select");select.id="desktop-language";select.setAttribute("aria-label","Desktop language");
  for(const [value,text] of [["en","English"],["ar","العربية"]]){const option=document.createElement("option");option.value=value;option.textContent=text;select.append(option);}
  select.addEventListener("change",()=>apply(select.value));label.append(select);nav.append(label);
 }
 apply(lang,false);
 // Global language shortcut: Alt+Shift+L.
 document.addEventListener("keydown",event=>{if(event.altKey&&event.shiftKey&&event.code==="KeyL"){event.preventDefault();apply(document.documentElement.lang==="ar"?"en":"ar");}});
 const observer=new MutationObserver(records=>{
  const map=document.documentElement.lang==="ar"?ar:en;
  for(const record of records)for(const node of record.addedNodes)if(node.nodeType===1)translateNode(node,map);
 });
 observer.observe(document.body,{childList:true,subtree:true});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",boot,{once:true});else boot();
window.KoronosI18n={setLanguage:apply};
})();