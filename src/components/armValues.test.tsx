import {describe, expect, it} from 'vitest';
import {trials} from '../data/clinical-evidence';
import {armValues} from './armValues';

const trial = {design: {arms: [
  {key: 'low', label: '50 U'}, {key: 'high', label: '300 U'}, {key: 'ctl', label: 'placebo'},
]}} as unknown as Parameters<typeof armValues>[0];

describe('armValues', () => {
  it('follows arm order when the stored keys are in another order', () => {
    expect(armValues(trial, {ctl: '2.3%', low: '8.9%', high: '25.5%'})).toBe('8.9% vs 25.5% vs 2.3%');
  });
  it('labels each value when a result covers only some arms', () => {
    expect(armValues(trial, {ctl: '2.3%', high: '25.5%'})).toBe('300 U: 25.5% vs placebo: 2.3%');
  });
  it('leaves pooled values with their own wording', () => {
    expect(armValues(trial, {high: '9.7% (dose groups pooled)', ctl: '13.3%'})).toBe('9.7% (dose groups pooled) vs placebo: 13.3%');
  });
  it('keeps every published value next to its own arm', () => {
    for (const item of trials) for (const report of item.reports) for (const result of [...report.results, ...report.harms]) {
      if (!result.values) continue;
      const text = armValues(item, result.values);
      const expected = item.design.arms.filter(arm => arm.key in result.values!).map(arm => result.values![arm.key]);
      let from = 0;
      for (const value of expected) {
        const at = text.indexOf(value, from);
        expect(at, `${item.id}: ${value}`).toBeGreaterThanOrEqual(from);
        from = at + value.length;
      }
    }
  });
});
