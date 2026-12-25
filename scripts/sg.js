const fs=require('fs');const s=fs.readFileSync(process.argv[2],'utf8');
const i=s.indexOf("JSON.parse('",1609)+11;
// find end: matching closing quote not escaped
let j=i+1;while(true){if(s[j]==='\\'){j+=2;continue}if(s[j]==="'")break;j++}
const lit=s.slice(i,j+1);const str=eval(lit);const d=JSON.parse(str);
fs.writeFileSync((process.env.TQC_WORK||'/tmp')+'/work/sg.json',JSON.stringify(d));console.log(d.length);
