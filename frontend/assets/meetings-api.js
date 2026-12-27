/** OT UNION meetings API adapter. Same-origin BFF session; never stores bearer tokens. */
const API_BASE = document.querySelector('meta[name="ot-union-api-base"]')?.content?.trim().replace(/\/$/, "") || "";
export class MeetingsApiError extends Error {
  constructor(message, status=0, code="network_error"){ super(message); this.name="MeetingsApiError"; this.status=status; this.code=code; }
}
async function request(path,{method="GET",body,signal}={}){
  if(!API_BASE) throw new MeetingsApiError("API сервер болон хамгаалагдсан нэвтрэлтийн холболт тохируулагдаагүй байна.",503,"not_ready");
  let response;
  try { response=await fetch(API_BASE+path,{method,credentials:"same-origin",cache:"no-store",redirect:"error",signal,headers:{"Accept":"application/json",...(body?{"Content-Type":"application/json"}:{})},...(body?{body:JSON.stringify(body)}:{})}); }
  catch(e){ if(e?.name==="AbortError") throw e; throw new MeetingsApiError("Сервертэй холбогдож чадсангүй.",0,"network_error"); }
  if(response.status===401) throw new MeetingsApiError("Нэвтрэх шаардлагатай.",401,"unauthenticated");
  if(response.status===403) throw new MeetingsApiError("Танд энэ үйлдлийг хийх эрх алга.",403,"forbidden");
  if(response.status===503) throw new MeetingsApiError("Нэвтрэлтийн үйлчилгээ хараахан тохируулагдаагүй байна.",503,"not_ready");
  if(!response.ok) throw new MeetingsApiError("Сервер хүсэлтийг боловсруулж чадсангүй ("+response.status+").",response.status,"http_error");
  if(response.status===204) return null;
  try{return await response.json()}catch{throw new MeetingsApiError("Серверийн хариуны формат буруу байна.",response.status,"invalid_response")}
}
export const listMeetings=({signal}={})=>request("/meetings?limit=100",{signal});
export const createMeeting=(data)=>request("/meetings",{method:"POST",body:data});
export const listDecisions=(id)=>request("/meetings/"+encodeURIComponent(id)+"/decisions");
export const createDecision=(id,data)=>request("/meetings/"+encodeURIComponent(id)+"/decisions",{method:"POST",body:data});
export const updateDecisionStatus=(id,status)=>request("/meetings/decisions/"+encodeURIComponent(id)+"/status",{method:"PATCH",body:{status}});
export const listTasks=({limit=100}={})=>request("/tasks?limit="+encodeURIComponent(limit));
export const createTask=(data)=>request("/tasks",{method:"POST",body:data});
export const updateTaskStatus=(id,status)=>request("/tasks/"+encodeURIComponent(id)+"/status",{method:"PATCH",body:{status}});

export const listCompletionReports=(taskId)=>request("/tasks/"+encodeURIComponent(taskId)+"/completion-reports");
export const submitCompletionReport=(taskId,report_text)=>request("/tasks/"+encodeURIComponent(taskId)+"/completion-reports",{method:"POST",body:{report_text}});
export const reviewCompletionReport=(reportId,outcome,review_note)=>request("/tasks/completion-reports/"+encodeURIComponent(reportId)+"/review",{method:"PATCH",body:{outcome,review_note:review_note||null}});

export const listAttendance=(meetingId)=>request("/meetings/"+encodeURIComponent(meetingId)+"/attendance");
export const createAttendance=(meetingId,data)=>request("/meetings/"+encodeURIComponent(meetingId)+"/attendance",{method:"POST",body:data});
export const updateAttendance=(attendanceId,status,note)=>request("/meetings/attendance/"+encodeURIComponent(attendanceId),{method:"PATCH",body:{status,note:note||null}});

export const listMeetingMinutes=(id)=>request('/meetings/'+encodeURIComponent(id)+'/minutes');
export const createMeetingMinutes=(id,data)=>request('/meetings/'+encodeURIComponent(id)+'/minutes',{method:'POST',body:data});
