import { requestAccountResource,requestAccountFile } from "../auth/publicSession";

export type PrivateFile={id:string;media_type:string;size_bytes:number|null;section_revision:number|null;
  state:"STAGED"|"READY"|"SHARED"|"SUPERSEDED"|"DELETE_PENDING"|"DELETED"|"FAILED";revision:number;created_at:string};
export type FileList={items:PrivateFile[];quota:{retained_count:number;retained_bytes:number;reserved_bytes:number;max_count:number;max_bytes:number}};
export type FileStatus=PrivateFile&{deletion_status:"COMPLETE"|"PENDING"|"NOT_REQUESTED";physical_verified_at:string|null};
export const readPrivateFiles=(accountId:string,engagementId:string)=>requestAccountResource<FileList>(
  `/api/v1/engagements/${encodeURIComponent(engagementId)}/assessment-files/`,accountId);
export function uploadPrivateFile(accountId:string,engagementId:string,draftRevision:number,file:File,requestKey:string) {
  const body=new FormData();body.set("draft_revision",String(draftRevision));body.set("media_type",file.type);body.set("file",file);
  return requestAccountResource<PrivateFile>(`/api/v1/engagements/${encodeURIComponent(engagementId)}/assessment-files/`,accountId,
    {body,requestKey,method:"POST"});
}
export const deletePrivateFile=(accountId:string,file:PrivateFile,requestKey:string)=>requestAccountResource<FileStatus>(
  `/api/v1/assessment-files/${encodeURIComponent(file.id)}/`,accountId,
  {body:{expected_revision:file.revision},requestKey,method:"DELETE"});

export async function downloadPrivateFile(accountId:string,fileId:string) {
  const grant=await requestAccountResource<{download_url:string;expires_at:string}>(
    `/api/v1/assessment-files/${encodeURIComponent(fileId)}/access-grant/`,accountId,
    {body:{},requestKey:crypto.randomUUID(),method:"POST"});
  return requestAccountFile(grant.download_url,accountId);
}
