// Target-owned state/output; read the already installed pinned central runtime.
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import fs from 'node:fs';
import crypto from 'node:crypto';
const root=path.resolve(import.meta.dirname,'..');
const modules=path.join(root,'environment/openfilm/node_modules');
const checks=JSON.parse(fs.readFileSync(path.join(import.meta.dirname,'openfilm-lock.json'),'utf8'));
for(const [name,expected] of Object.entries(checks)){
 const file=path.join(modules,name);
 const actual=crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
 if(actual!==expected)throw Error('Pinned runtime changed: '+name);
}
const playwrightURL=pathToFileURL(path.join(modules,'playwright-core/index.mjs')).href;
const {chromium}=await import(playwrightURL);
const browser=process.env.VISUAL_BROWSER_EXE;
if(!browser || !fs.existsSync(browser))throw Error('Missing reviewed browser executable');
const launch=chromium.launch.bind(chromium);
chromium.launch=(options={})=>launch({...options,executablePath:browser});chromium.executablePath=()=>browser;
process.env.PATH=path.dirname(process.env.FFPROBE)+path.delimiter+path.join(root,'environment/remotion/node_modules/@remotion/compositor-win32-x64-msvc')+path.delimiter+process.env.PATH;
process.env.OPENFILM_HOME=path.join(root,'integrations/openfilm-state');
process.env.OPENFILM_LIBRARY=path.join(root,'tests/cross-project-benchmarks');
process.env.OPENFILM_NO_BROWSER='1';process.env.OPENFILM_NO_UPDATE_CHECK='1';
await import(pathToFileURL(path.join(modules,'openfilm/bin/openfilm.mjs')));
