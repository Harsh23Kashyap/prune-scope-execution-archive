// Cross-language application check, not browser automation.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import { decodeProgram, indexForControls, inspectStep, unpackOutcomes, savedStep } from '../site/semantics.mjs';
const data = JSON.parse(fs.readFileSync(new URL('../site/data.json', import.meta.url), 'utf8'));
const outcomes = unpackOutcomes(data.packed_outcomes_base64);
assert.equal(outcomes.length, data.programs.length * 64);
let checked = 0;
for (let index = 0; index < data.programs.length; index++) {
  const program = decodeProgram(data, index);
  assert.equal(indexForControls(data, program), index, program.id);
  let failures = 0;
  for (let interpretation = 0; interpretation < 64; interpretation++) {
    const actual = inspectStep(program, interpretation);
    const saved = savedStep(outcomes, index, interpretation);
    assert.equal(actual.left, saved.left, `${program.id}/${interpretation}/left`);
    assert.equal(actual.right, saved.right, `${program.id}/${interpretation}/right`);
    failures += !actual.equal;
    checked++;
  }
  assert.equal(failures, program.failures, program.id);
}
console.log(JSON.stringify({ passed: true, complete_program_control_round_trips: data.programs.length,
  frontend_interpretations_source_matched: checked, scope: 'Closed six-atom semantics; native UI checks remain separate' }, null, 2));
