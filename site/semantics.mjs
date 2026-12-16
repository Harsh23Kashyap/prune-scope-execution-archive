// The site's closed six-atom grammar. Every possible input is cross-checked
// against the saved exhaustive study; this is not a general Datalog engine.
export function reduceMask(mask, mode) {
  let result = 0;
  for (let group = 0; group < 2; group++) {
    const costs = [0, 1, 2].filter((c) => mask & (1 << (group * 3 + c)));
    if (costs.length) {
      const chosen = mode === "min" ? costs[0] : costs[costs.length - 1];
      result |= 1 << (group * 3 + chosen);
    }
  }
  return result;
}

export function decodeProgram(data, index) {
  if (!Number.isInteger(index) || index < 0 || index >= data.programs.length) {
    throw new Error("Choose a saved program.");
  }
  const r = data.programs[index];
  const unary = r[0] === 0;
  const serial = unary ? index + 1 : index - data.config.unary_programs + 1;
  return {
    index,
    id: `${unary ? "unary" : "join"}-${String(serial).padStart(5, "0")}`,
    cohort: unary ? "unary" : "binary_join",
    mapId: r[1],
    mapping: data.maps[r[1]],
    edges: unary ? r[2] : null,
    trigger: unary ? null : r[2],
    target: r[3],
    seed: r[4],
    mode: r[5] === 0 ? "min" : "max",
    failures: r[6],
    witness: r[7],
    pairWitness: r[8],
    contextWitness: r[9],
    reachableWitness: r[10],
    fullTrace: r[11],
    prunedTrace: r[12],
    finalProjectionEqual: r[13],
  };
}

export function indexForControls(data, p) {
  const seed = data.config.seed_masks.indexOf(p.seed);
  const mode = p.mode === "min" ? 0 : 1;
  if (seed < 0)
    throw new Error("The exit facts are outside this saved grammar.");
  if (p.cohort === "unary")
    return ((p.mapId * 16 + p.edges) * 3 + seed) * 2 + mode;
  return (
    data.config.unary_programs +
    ((((p.mapId * 3 + p.trigger) * 2 + p.target) * 3 + seed) * 2 + mode)
  );
}

export function rawConsequences(p, interpretation) {
  let result = p.seed;
  if (p.cohort === "unary") {
    for (let group = 0; group < 2; group++) {
      for (let cost = 0; cost < 3; cost++) {
        const output = p.mapping[cost];
        if (!(interpretation & (1 << (group * 3 + cost))) || output === null)
          continue;
        for (let target = 0; target < 2; target++) {
          if (p.edges & (1 << (group * 2 + target)))
            result |= 1 << (target * 3 + output);
        }
      }
    }
  } else if (interpretation & (1 << (3 + p.trigger))) {
    for (let cost = 0; cost < 3; cost++) {
      const output = p.mapping[cost];
      if (interpretation & (1 << cost) && output !== null)
        result |= 1 << (p.target * 3 + output);
    }
  }
  return result;
}

export function inspectStep(p, interpretation) {
  if (
    !Number.isInteger(interpretation) ||
    interpretation < 0 ||
    interpretation > 63
  ) {
    throw new Error("Choose one of the 64 saved interpretations.");
  }
  const reduced = reduceMask(interpretation, p.mode);
  const raw = rawConsequences(p, interpretation);
  const rawAfterPruning = rawConsequences(p, reduced);
  const left = reduceMask(raw, p.mode);
  const right = reduceMask(rawAfterPruning, p.mode);
  return {
    interpretation,
    reduced,
    raw,
    rawAfterPruning,
    left,
    right,
    equal: left === right,
  };
}

export function unpackOutcomes(encoded) {
  const bytes = atob(encoded);
  if (bytes.length % 2) throw new Error("Incomplete saved outcome table.");
  const result = new Uint16Array(bytes.length / 2);
  for (let i = 0; i < result.length; i++) {
    result[i] = bytes.charCodeAt(i * 2) | (bytes.charCodeAt(i * 2 + 1) << 8);
  }
  return result;
}

export function savedStep(outcomes, index, interpretation) {
  const packed = outcomes[index * 64 + interpretation];
  return { left: packed & 63, right: packed >> 6 };
}

export function atomsIn(mask) {
  return Array.from({ length: 6 }, (_, bit) => ({
    bit,
    group: bit < 3 ? "A" : "B",
    cost: bit % 3,
  })).filter((atom) => mask & (1 << atom.bit));
}

export function relationText(mask) {
  const atoms = atomsIn(mask);
  return atoms.length
    ? atoms.map((atom) => `${atom.group}${atom.cost}`).join(", ")
    : "∅";
}
