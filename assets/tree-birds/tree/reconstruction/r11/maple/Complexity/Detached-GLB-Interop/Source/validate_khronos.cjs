'use strict';
const { readFileSync, writeFileSync } = require('node:fs');
const { version } = require('gltf-validator/package.json');
const validator = require('gltf-validator');
const [input, report] = process.argv.slice(2);
if (!input || !report || version !== '2.0.0-dev.3.10') throw Error('Unexpected validator prerequisite');
validator.validateBytes(new Uint8Array(readFileSync(input)), { maxIssues: 1000, format: 'glb' }).then(result => {
  writeFileSync(report, JSON.stringify(result, null, 2) + '\n', { flag: 'wx' });
  if (result.issues.numErrors || result.issues.numWarnings) {
    console.error('GLB validation failed strict diagnostics', result.issues.numErrors, result.issues.numWarnings);
    process.exitCode = 2;
  }
}).catch(error => { console.error(error.message); process.exitCode = 1; });
