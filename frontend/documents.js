(() => {
 const input=document.getElementById('fileInput'), zone=document.getElementById('dropZone'), viewer=document.getElementById('viewer'), canvas=document.getElementById('canvas'), error=document.getElementById('fileError'), name=document.getElementById('fileName'), meta=document.getElementById('fileMeta'), download=document.getElementById('downloadLink');
 let activeUrl=null;
 function clear(){if(activeUrl){URL.revokeObjectURL(activeUrl);activeUrl=null;}canvas.replaceChildren();viewer.hidden=true;download.removeAttribute('href');}
 function show(file){
  error.textContent=''; clear();
  if(!file)return;
  const allowed=['application/pdf','image/png','image/jpeg'];
  if(!allowed.includes(file.type)){error.textContent='Зөвхөн PDF, PNG, JPG файл нээнэ.';return;}
  if(file.size>25*1024*1024){error.textContent='Файлын хэмжээ 25 MB-аас ихгүй байна.';return;}
  activeUrl=URL.createObjectURL(file);name.textContent=file.name;meta.textContent=(file.size/1024/1024).toFixed(2)+' MB · Зөвхөн таны төхөөрөмжид';
  download.href=activeUrl;download.download=file.name;
  if(file.type==='application/pdf'){const frame=document.createElement('iframe');frame.title='PDF баримт';frame.src=activeUrl;canvas.append(frame);}
  else{const img=document.createElement('img');img.alt=file.name;img.src=activeUrl;canvas.append(img);}
  viewer.hidden=false;viewer.scrollIntoView({behavior:'smooth',block:'start'});
 }
 input.addEventListener('change',()=>show(input.files&&input.files[0]));
 document.getElementById('closeViewer').addEventListener('click',clear);
 ['dragenter','dragover'].forEach(type=>zone.addEventListener(type,e=>{e.preventDefault();zone.classList.add('is-dragging')}));
 ['dragleave','drop'].forEach(type=>zone.addEventListener(type,e=>{e.preventDefault();zone.classList.remove('is-dragging')}));
 zone.addEventListener('drop',e=>show(e.dataTransfer.files&&e.dataTransfer.files[0]));
 window.addEventListener('beforeunload',()=>{if(activeUrl)URL.revokeObjectURL(activeUrl)});
})();