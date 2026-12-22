/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { decodeModel } from '@dream/format';
import { describe, expect, it } from 'vitest';
import { decodePack, encodePack } from './pack';

const dir = join(import.meta.dirname, '../../../apps/web/public');
describe('紧凑模型', () => {
  for (const id of ['models/street/bench', 'models/cast/eggplant', 'models/props/cake', 'nature/pine']) it(`${id} 压了再解开还是它`, () => {
    const a = decodeModel(new Uint8Array(readFileSync(join(dir, `${id}.wxm`)))), b = decodePack(encodePack(a));
    expect(b.meshes.length).toBe(a.meshes.length); expect(b.materials).toEqual(a.materials); expect(b.skeleton).toEqual(a.skeleton); expect(b.textures.length).toBe(a.textures.length);
    a.meshes.forEach((m, i) => {
      const q = b.meshes[i]!; expect(Buffer.compare(Buffer.from(q.indices.buffer), Buffer.from(m.indices.slice().buffer))).toBe(0); expect(q.submeshes).toEqual(m.submeshes);
      let d = 0, n = 0; for (let k = 0; k < m.positions.length; k++) { d = Math.max(d, Math.abs(m.positions[k]! - q.positions[k]!)); n = Math.max(n, Math.abs(m.normals[k]! - q.normals[k]!)); }
      expect(d).toBeLessThan(0.001); expect(n).toBeLessThan(0.02);
      if (m.joints) expect([...q.joints!.slice(0, 400)]).toEqual([...m.joints.slice(0, 400)]);
    });
  });
});
