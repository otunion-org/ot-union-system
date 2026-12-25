// Public news data is intentionally empty until an authorized editor publishes approved items.
const publishedNews = [];
const list = document.getElementById('newsList');
const empty = document.getElementById('emptyState');
const search = document.getElementById('newsSearch');
const category = document.getElementById('newsCategory');
function renderNews(){
  const term=(search?.value||'').trim().toLocaleLowerCase('mn');
  const selected=category?.value||'all';
  const items=publishedNews.filter(item=>(selected==='all'||item.category===selected)&&[item.title,item.summary].join(' ').toLocaleLowerCase('mn').includes(term));
  if(list) list.replaceChildren();
  if(!items.length){if(empty){empty.hidden=false;empty.querySelector('h3').textContent=publishedNews.length?'Тохирох мэдээлэл олдсонгүй':'Одоогоор нийтлэгдсэн мэдээлэл алга';empty.querySelector('p').textContent=publishedNews.length?'Хайлтын үг эсвэл ангиллаа өөрчлөөд дахин оролдоно уу.':'Шинэ мэдээ, албан мэдэгдлийг баталгаажуулсны дараа энэ хэсэгт нийтэлнэ. Баталгаажаагүй болон дотоод мэдээллийг энд харуулахгүй.';}return;}
  empty.hidden=true;
  for(const item of items){const article=document.createElement('article');article.className='news-card';const type=document.createElement('small');type.textContent=item.label||'МЭДЭЭ';const title=document.createElement('h3');title.textContent=item.title;const summary=document.createElement('p');summary.textContent=item.summary;article.append(type,title,summary);list.append(article);}
}
search?.addEventListener('input',renderNews);
category?.addEventListener('change',renderNews);
const menu=document.getElementById('menuToggle'),nav=document.getElementById('mainNav');
menu?.addEventListener('click',()=>{const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));menu.setAttribute('aria-label',open?'Цэс хаах':'Цэс нээх');});
document.getElementById('year').textContent=new Date().getFullYear();
renderNews();