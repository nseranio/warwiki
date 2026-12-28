import React from 'react';
import {afterEach, beforeEach, expect, it, vi} from 'vitest';
import {cleanup, fireEvent, render, screen} from '@testing-library/react';
import EvidenceExplorer from './EvidenceExplorer';

vi.mock('./EvidenceExplorer.module.css', () => ({default: {showPane: 'showPane', frame: 'frame'}}));

beforeEach(() => {
  vi.stubGlobal('matchMedia', () => ({matches: true, addEventListener: vi.fn(), removeEventListener: vi.fn()}));
  Element.prototype.scrollIntoView = vi.fn();
  Element.prototype.scrollTo = vi.fn() as never;
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); window.history.replaceState(null, '', '/'); });

it('shows the result list again when a phone search starts with a trial open', () => {
  const {container} = render(<EvidenceExplorer />);
  fireEvent.click(container.querySelector('button[role="option"]')!);
  expect(container.querySelector('[class*="showPane"]')).not.toBeNull();
  fireEvent.change(screen.getByRole('searchbox'), {target: {value: 'ROSETTA'}});
  expect(container.querySelector('[class*="showPane"]')).toBeNull();
  expect(container.querySelectorAll('button[role="option"]').length).toBeGreaterThan(0);
});
