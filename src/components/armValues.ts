import type {Trial} from '../data/clinical-evidence/types';

/**
 * Result values in the order the arms are listed. JSON key order is not a reliable arm order.
 * When a result covers only some arms, position cannot identify them, so each value carries its arm label.
 */
export function armValues(trial: Pick<Trial, 'design'>, values: Record<string, string>): string {
  const arms = trial.design.arms;
  const rows = [
    ...arms.filter(arm => arm.key in values).map(arm => ({label: arm.label, value: values[arm.key]})),
    ...Object.keys(values).filter(key => !arms.some(arm => arm.key === key)).map(key => ({label: key, value: values[key]})),
  ];
  const everyArm = rows.length === arms.length && arms.every(arm => arm.key in values);
  // Values that name their own pooled groups are already labeled in the text.
  return rows.map(row => everyArm || /pooled/i.test(row.value) ? row.value : `${row.label}: ${row.value}`).join(' vs ');
}
