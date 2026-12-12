import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { evidenceExport } from "./website/app.js";
const payload = JSON.parse(
  readFileSync(new URL("./website/evidence.json", import.meta.url)),
);
let checks = 0;
for (let i = 0; i < payload.cases.length; i++) {
  const row = payload.cases[i].record;
  for (let look = 0; look < row.stopped_looks.length; look++) {
    const out = evidenceExport(payload, i, look);
    assert.deepEqual(out.record, row);
    assert.deepEqual(out.recorded_look, row.stopped_looks[look]);
    assert.equal(out.raw_case_sha256, payload.cases[i].raw_sha256);
    assert.deepEqual(out.source_manifest, payload.source);
    checks++;
  }
}
console.log(
  `Actual application export function: ${checks} recorded views checked`,
);
