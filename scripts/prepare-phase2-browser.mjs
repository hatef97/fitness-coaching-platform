import { randomBytes } from "node:crypto";
import { lstat,readFile,writeFile,mkdir,readdir } from "node:fs/promises";
import { resolve } from "node:path";
import { preparePhase2 } from "./prepare-phase2.mjs";

const target=await preparePhase2({root:process.cwd(),profile:"phase2-test"});
const specifications=[
  {name:"browser_jwt_key",generate:()=>randomBytes(64).toString("hex")},
  {name:"browser_limiter_pepper",generate:()=>randomBytes(64).toString("hex")},
  {name:"browser_admin_mfa_key",generate:()=>randomBytes(32).toString("base64url")+"="},
];
const missing=[];
const markerPath=resolve(target.state,"browser","keys-initialized.json");
const marker={purpose:"phase2-browser-key-initialization",environment:"phase2-test",version:1};
let initialized=false;
try {
  const info=await lstat(markerPath);
  if(!info.isFile()||info.isSymbolicLink())throw new Error("Browser key marker must be a regular file");
  if(JSON.stringify(JSON.parse(await readFile(markerPath,"utf8")))!==JSON.stringify(marker))
    throw new Error("Browser key initialization marker mismatch");
  initialized=true;
}catch(error){if(error.code!=="ENOENT")throw error;}
// Validate every pre-existing key before creating any additive browser key.
for(const specification of specifications) {
  const path=resolve(target.state,"secrets",specification.name);
  try {
    const info=await lstat(path);
    if(!info.isFile()||info.isSymbolicLink())throw new Error("Browser key must be a regular private file");
    const value=await readFile(path);
    const trimmed=value.toString("latin1").replace(/^[\x09-\x0d ]+|[\x09-\x0d ]+$/g,"");
    if(trimmed.length<32)throw new Error("Existing browser key is invalid; refusing replacement");
    if(specification.name==="browser_admin_mfa_key") {
      const text=value.toString("ascii").trim();
      const decoded=Buffer.from(text,"base64url");
      if(!/^[A-Za-z0-9_-]{43}=$/.test(text)||decoded.length!==32||decoded.toString("base64url")+"="!==text)
        throw new Error("Existing Admin key is invalid; refusing replacement");
    }
  }catch(error) {
    if(error.code!=="ENOENT")throw error;
    missing.push({path,generate:specification.generate});
  }
}
if(initialized&&missing.length)throw new Error("Browser keys are incomplete; restore original missing keys");
// First adoption may add the new MFA key to the earlier JWT/limiter pair.
// An incomplete earlier pair, or existing fixtures with no pair, is recovery.
const missingPair=missing.filter(item=>!item.path.endsWith("browser_admin_mfa_key")).length;
if(!initialized&&missingPair) {
  let existingFixtures=false;
  try {existingFixtures=(await readdir(resolve(target.state,"browser"))).some(name=>name.startsWith("fixture-"));}
  catch(error){if(error.code!=="ENOENT")throw error;}
  if(missingPair!==2||missing.length!==3||existingFixtures)
    throw new Error("Earlier browser keys are incomplete; restore original missing keys");
}
for(const path of [resolve(target.state,"browser"),resolve(target.state,"browser","static")]) {
  await mkdir(path,{recursive:true,mode:0o700});
  const info=await lstat(path);
  if(!info.isDirectory()||info.isSymbolicLink())throw new Error("Browser state must be a regular private directory");
}
for(const specification of missing)
  await writeFile(specification.path,specification.generate()+"\n",{flag:"wx",mode:0o600});
if(!initialized)await writeFile(markerPath,JSON.stringify(marker)+"\n",{flag:"wx",mode:0o600});
console.log("Prepared isolated Phase2 browser keys; existing files preserved; no credential values printed.");
