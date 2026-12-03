import { writeFile } from "node:fs/promises";
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";
import { foliageScene } from "./foliage.mjs";
import { yoshinoScene } from "./yoshino.mjs";

// GLTFExporter uses FileReader for binary Blob payloads. Node already has Blob.
if (!globalThis.FileReader) {
  globalThis.FileReader = class {
    readAsArrayBuffer(blob) {
      blob.arrayBuffer().then(
        result => { this.result=result; this.onloadend?.(); },
        error => { this.error=error; this.onerror?.(error); },
      );
    }
  };
}
if (process.argv.length !== 4 || !["yoshino","maple","birch"].includes(process.argv[2])) {
  process.stderr.write("Usage: node export-canopy.mjs <yoshino|maple|birch> <output.glb>\n");
  process.exit(2);
}
const species=process.argv[2];
const scene=species==="yoshino"?yoshinoScene():foliageScene(species);
const glb=await new GLTFExporter().parseAsync(scene,{ binary:true });
await writeFile(process.argv[3],Buffer.from(glb));
