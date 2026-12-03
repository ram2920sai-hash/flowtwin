import {mkdir,readFile,writeFile,copyFile} from 'node:fs/promises';
await mkdir('static/vendor',{recursive:true});
for(const f of ['three.module.js','three.core.js']) await copyFile('node_modules/three/build/'+f,'static/vendor/'+f);
let orbit=await readFile('node_modules/three/examples/jsm/controls/OrbitControls.js','utf8');
await writeFile('static/vendor/OrbitControls.js',orbit.replace("from 'three'","from './three.module.js'"));
await copyFile('node_modules/three/LICENSE','static/vendor/THREE-LICENSE.txt');
await mkdir('static/fonts',{recursive:true});
for(const name of ['manrope','inter']){
  await copyFile(`node_modules/@fontsource-variable/${name}/files/${name}-latin-wght-normal.woff2`,`static/fonts/${name}.woff2`);
  await copyFile(`node_modules/@fontsource-variable/${name}/LICENSE`,`static/fonts/${name}-LICENSE.txt`);
}
