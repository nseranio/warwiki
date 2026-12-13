import React, { useState, useEffect, useRef, useCallback } from 'react';
import styles from './styles.module.css';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import { AudioQueue } from './audioQueue';

/**
 * ArticleListener — device speech with optional cloud TTS (OpenAI).
 *
 * Behavior:
 *   1. On play, extract the article text and chunk it at sentence boundaries.
 *      Each section opens with a short chunk, then grows to ≤3500 characters,
 *      so the first audio arrives in seconds instead of the ~40 s a full chunk
 *      takes to generate.
 *   2. When cloud audio is enabled, fetch the current chunk plus the next one
 *      (generated while the current one plays), cached via the browser Cache
 *      API keyed by SHA-256(text). The server fixes the voice (Marin on
 *      gpt-4o-mini-tts); there is no voice or quality picker.
 *   3. Play chunks sequentially via an HTMLAudioElement; advance on 'ended'.
 *   4. On any API failure or missing API key, fall back to native
 *      speechSynthesis so the feature still works without cloud backing.
 */

// Bump the cache name whenever the server's voice, model or instructions change.
const CACHE_NAME = 'warwiki-tts-v4';
const RETIRED_CACHES = ['warwiki-tts-v1', 'warwiki-tts-v2', 'warwiki-tts-v3'];
const RETIRED_STORAGE_KEYS = ['warwiki-tts-voice', 'warwiki-tts-model'];
const MAX_CHUNK_CHARS = 3500;
// Chunk-size ramp within each section. Generation runs at roughly 90 characters
// per second plus a few seconds of overhead, and speech plays at about 15, so
// a short opener starts quickly and each chunk covers the next one's generation.
// Changing these changes the chunk text, so cached audio is regenerated.
const CHUNK_RAMP = [350, 1200, MAX_CHUNK_CHARS];
const API_ENDPOINT = '/api/tts';
// A chunk that fails mid-article is requested again after these waits before
// playback stops. A phone in the background or a brief network drop usually
// recovers within this window.
const RETRY_DELAYS_MS = [1500, 4000, 10000];

// Network failures (no HTTP status) and gateway or server faults are worth
// another try. Deliberate refusals (rate limit, budget pause, disabled) are not.
export function isRetryableAudioError(err: any): boolean {
  if (err?.name === 'AbortError') return false;
  const status = err?.status;
  if (typeof status !== 'number') return true;
  return status === 408 || status === 500 || status === 502 || status === 504;
}

const wait = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

// SHA-256 hex digest (SubtleCrypto — browser-only)
async function sha256(text: string): Promise<string> {
  const buf = new TextEncoder().encode(text);
  const hash = await crypto.subtle.digest('SHA-256', buf);
  return Array.from(new Uint8Array(hash))
    .map((b) => b.toString(16).padStart(2, '0'))
    .join('');
}

// Section metadata — maps each chapter label to its chunk index range.
interface SectionMeta {
  title: string;
  startChunkIndex: number;
  endChunkIndex: number; // inclusive
}

// H2 titles whose section should be excluded from audio (references, link lists,
// video and podcast cards).
const EXCLUDED_SECTION_REGEX = /^(references?|bibliography|further reading|citations?|see also|videos?|podcasts?)(?:[\s#]|$)/i;

// Interactive or data-dense blocks that do not read well aloud: technique and
// condition databases, the billing code search, video and podcast cards, landing
// link lists and footnote reference lists (GAS pages).
const SKIPPED_BLOCKS = [
  '.td-wrapper', '.cst-wrapper', '.vc-grid', '.web-grid', '.section-stack',
  '.footnotes', 'img', 'svg', 'video', 'iframe',
].join(', ');

// A <Rec> badge renders as a chip such as "AUA · Strong · B" (the full
// statement shows only when tapped). Speak it as a short aside:
// "(AUA strong recommendation, grade B)"; a bare "Guideline" chip is dropped.
export function spokenRec(label: string): string {
  const parts = label.split('·').map((part) => part.trim()).filter(Boolean);
  const words = parts.flatMap((part) => {
    if (part === 'Guideline') return [];
    if (/^[ABC]$/.test(part)) return [`grade ${part}`];
    if (/^(Strong|Moderate|Conditional|Weak)$/i.test(part)) return [`${part.toLowerCase()} recommendation`];
    if (/^(Category|Expert opinion|Clinical principle)/i.test(part)) return [part.charAt(0).toLowerCase() + part.slice(1)];
    return [part];
  });
  if (!words.length) return '';
  // "AUA" and "strong recommendation" read as one phrase; the grade follows a comma.
  const [first, ...rest] = words;
  const head = rest.length && !rest[0].startsWith('grade') ? `${first} ${rest.shift()}` : first;
  return `(${[head, ...rest].join(', ')})`;
}

// Read a table row by row: "Header: value; Header: value." Tables without a
// header row are read cell by cell.
function spokenTable(table: HTMLTableElement): string {
  const rows = Array.from(table.rows);
  const headerRow = table.tHead?.rows[0] ?? (rows[0] && Array.from(rows[0].cells).every((c) => c.tagName === 'TH') ? rows[0] : undefined);
  const headers = headerRow ? Array.from(headerRow.cells).map((c) => (c.textContent || '').trim()) : [];
  const clean = (t: string) => t.replace(/\s+/g, ' ').trim().replace(/[.;:,]+$/, '');
  return rows
    .filter((row) => row !== headerRow)
    .map((row) => {
      const cells = Array.from(row.cells).map((c) => clean(c.textContent || ''));
      const spoken = cells
        .map((cell, i) => {
          if (!cell || cell === '—' || cell === '-') return '';
          const header = clean(headers[i] || '');
          return header && i > 0 ? `${header}: ${cell}` : cell;
        })
        .filter(Boolean);
      return spoken.length ? `${spoken.join('; ')}.` : '';
    })
    .filter(Boolean)
    .join(' ');
}

// Walk the rendered article DOM and produce ordered sections, each with a
// human-readable title and its text. The first (pre-H2) block becomes
// "Introduction". Excluded sections (References) are dropped entirely.
function extractSections(): Array<{ title: string; text: string }> {
  const content = document.querySelector('article .markdown') as HTMLElement | null;
  if (!content) return [];

  const clone = content.cloneNode(true) as HTMLElement;
  clone.querySelectorAll(SKIPPED_BLOCKS).forEach((n) => n.remove());
  // Link rows ("Small renal masses · Partial nephrectomy") and "On this page:"
  // jump lines are navigation, not prose.
  clone.querySelectorAll('p').forEach((p) => {
    const links = p.querySelectorAll('a');
    const outside = Array.from(p.childNodes)
      .filter((n) => n.nodeType === Node.TEXT_NODE)
      .map((n) => n.textContent || '')
      .join('');
    const linkRow = links.length >= 2 && /^[\s·•|,/]*$/.test(outside);
    if (linkRow || /^\s*On this page:/i.test(p.textContent || '')) p.remove();
  });
  clone.querySelectorAll('.wk-rec').forEach((rec) => {
    const label = rec.querySelector('.wk-rec-chip')?.textContent || '';
    rec.replaceWith(document.createTextNode(spokenRec(label)));
  });
  clone
    .querySelectorAll('pre, code, nav, aside, .theme-doc-toc-mobile, button, .hash-link, sup, input, select')
    .forEach((n) => n.remove());
  clone.querySelectorAll('table').forEach((table) => {
    const p = document.createElement('p');
    p.textContent = spokenTable(table as HTMLTableElement);
    // Tables usually sit inside a scroll wrapper; replace the table itself.
    table.replaceWith(p);
  });
  // Subheadings: drop excluded blocks (an H3 "See also") and headings left
  // empty because their database, timeline or comparison grid was skipped.
  const level = (el: Element | null) => (el && /^H[1-6]$/.test(el.tagName) ? Number(el.tagName[1]) : 7);
  Array.from(clone.querySelectorAll(':scope > h3, :scope > h4, :scope > h5, :scope > h6')).forEach((heading) => {
    const own = level(heading);
    if (EXCLUDED_SECTION_REGEX.test((heading.textContent || '').trim())) {
      let next = heading.nextElementSibling;
      while (next && level(next) > own) {
        const after = next.nextElementSibling;
        next.remove();
        next = after;
      }
      heading.remove();
      return;
    }
    let next = heading.nextElementSibling;
    let hasText = false;
    while (next && level(next) > own) {
      if ((next.textContent || '').trim() && level(next) === 7) hasText = true;
      next = next.nextElementSibling;
    }
    if (!hasText) heading.remove();
  });
  // End list items, the title and subheadings with a stop so the voice pauses between them.
  clone.querySelectorAll('li, h1, h3, h4, h5, h6, dt, dd').forEach((el) => {
    const t = (el.textContent || '').trim();
    if (t && !/[.!?:;]$/.test(t)) el.append('.');
    el.append(' ');
  });

  const sections: Array<{ title: string; text: string }> = [];
  let currentTitle = 'Introduction';
  let currentBuf: string[] = [];
  let skipping = false;

  // Strip inline citation markers like [1], [12], [1,2], [1–3] so the TTS
  // doesn't read numbers mid-sentence. <sup> removal above catches the
  // rendered superscript citations; this regex covers any bracketed
  // numerics that slip through (footnotes in prose, raw markdown artifacts).
  const stripInlineCitations = (t: string): string =>
    t
      .replace(/\s*\[\d+(?:\s*[,–\-]\s*\d+)*\]/g, '')
      .replace(/\s+([.,;:!?])/g, '$1');

  const flush = () => {
    if (skipping) return;
    const text = stripInlineCitations(currentBuf.join(' ').replace(/\s+/g, ' ')).trim();
    if (text) sections.push({ title: currentTitle, text });
  };

  for (const node of Array.from(clone.children)) {
    const el = node as HTMLElement;
    if (el.tagName === 'H2') {
      flush();
      const title = (el.textContent || '').trim();
      if (EXCLUDED_SECTION_REGEX.test(title)) {
        skipping = true;
        currentTitle = title;
        currentBuf = [];
        continue;
      }
      skipping = false;
      currentTitle = title || 'Section';
      currentBuf = [];
      continue;
    }
    if (skipping) continue;
    const text = (el.textContent || '').trim();
    if (text) currentBuf.push(text);
  }
  flush();

  return sections;
}

// Given an ordered list of sections, produce a flat chunk array plus the
// section-to-chunk-index mapping for chapter navigation.
function buildChunkPlan(sections: Array<{ title: string; text: string }>): {
  chunks: string[];
  meta: SectionMeta[];
} {
  const chunks: string[] = [];
  const meta: SectionMeta[] = [];
  for (const s of sections) {
    const start = chunks.length;
    const sub = chunkText(s.text);
    if (!sub.length) continue;
    chunks.push(...sub);
    meta.push({ title: s.title, startChunkIndex: start, endChunkIndex: chunks.length - 1 });
  }
  return { chunks, meta };
}

// Split at sentence boundaries. Chunk k may grow to ramp[k] (the last value
// repeats) but always holds at least one whole sentence ≤ maxLen.
export function chunkText(text: string, maxLen = MAX_CHUNK_CHARS, ramp: number[] = CHUNK_RAMP): string[] {
  // Split only where whitespace follows the punctuation, so decimals ("40.4",
  // "P < 0.001") and section numbers ("§6.7.15") stay whole.
  const sentences = text.split(/(?<=[.!?])\s+/);
  const chunks: string[] = [];
  let current = '';
  const softLimit = () => Math.min(maxLen, ramp[Math.min(chunks.length, ramp.length - 1)] ?? maxLen);

  for (const raw of sentences) {
    const sentence = raw.trim();
    if (!sentence) continue;

    if (sentence.length > maxLen) {
      if (current) {
        chunks.push(current.trim());
        current = '';
      }
      let remaining = sentence;
      while (remaining.length > maxLen) {
        const cut = remaining.lastIndexOf(' ', maxLen);
        const split = cut > 0 ? cut : maxLen;
        chunks.push(remaining.slice(0, split).trim());
        remaining = remaining.slice(split);
      }
      current = remaining;
      continue;
    }

    if (current && current.length + sentence.length + 1 > softLimit()) {
      chunks.push(current.trim());
      current = sentence;
    } else {
      current = current ? current + ' ' + sentence : sentence;
    }
  }

  if (current.trim()) chunks.push(current.trim());
  return chunks;
}

// Fetch one chunk's audio as a Blob, with Cache API read-through
async function fetchChunkAudio(text: string, signal: AbortSignal): Promise<Blob> {
  const hash = await sha256(text);
  const cacheKey = `/tts-audio/${hash}.mp3`;

  if ('caches' in window) {
    try {
      const cache = await caches.open(CACHE_NAME);
      const hit = await cache.match(cacheKey);
      if (hit) return await hit.blob();
    } catch {
      /* cache unavailable — fall through */
    }
  }

  const response = await fetch(API_ENDPOINT, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
    signal,
  });

  if (!response.ok) {
    const payload = await response.json().catch(() => ({ error: `HTTP ${response.status}` }));
    const error = new Error(payload.error || `TTS request failed (${response.status})`) as Error & { status?: number };
    error.status = response.status;
    throw error;
  }

  const blob = await response.blob();

  if ('caches' in window) {
    try {
      const cache = await caches.open(CACHE_NAME);
      await cache.put(
        cacheKey,
        new Response(blob, { headers: { 'Content-Type': 'audio/mpeg' } }),
      );
    } catch {
      /* ignore cache write failure */
    }
  }

  return blob;
}

// Tiny silent MP3 used to "unlock" an Audio element during a user gesture,
// working around Chrome/Safari autoplay restrictions that otherwise reject
// a .play() call made after an awaited fetch.
const SILENT_MP3 =
  'data:audio/mp3;base64,SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjU4Ljc2LjEwMAAAAAAAAAAAAAAA//uQwAAAAAAAAAAAAAAAAAAAAAAASW5mbwAAAA8AAAAEAAABIADAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDA//////////////////////////////////////////////////////////////////8AAAAATGF2YzU4LjEzNAAAAAAAAAAAAAAAACQCgAAAAAAAAAEg4wPBn8AAAAAAAAAAAAAAAAAAAAAA//sQxAADwAABpAAAACAAADSAAAAETEFNRTMuMTAwVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//sQxCQDwAABpAAAACAAADSAAAAEVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//sQxEYDwAABpAAAACAAADSAAAAEVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//sQxGgDwAABpAAAACAAADSAAAAEVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//sQxIoDwAABpAAAACAAADSAAAAEVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//sQxKwDwAABpAAAACAAADSAAAAEVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//sQxM4DwAABpAAAACAAADSAAAAEVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//sQxPADwAABpAAAACAAADSAAAAEVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV';

// Browser-native fallback
function speakFallback(text: string, rate: number, onEnd: () => void): void {
  const synth = window.speechSynthesis;
  synth.cancel();
  const utt = new SpeechSynthesisUtterance(text);
  utt.rate = rate;
  utt.pitch = 1.0;
  utt.onend = onEnd;
  utt.onerror = onEnd;
  synth.speak(utt);
}

export default function ArticleListener(): React.ReactElement | null {
  const { siteConfig } = useDocusaurusContext();
  const cloudEnabled = siteConfig.customFields?.cloudTtsEnabled === true;
  const [supported, setSupported] = useState(true);
  const [state, setState] = useState<'idle' | 'loading' | 'playing' | 'paused' | 'error'>('idle');
  const [errorMsg, setErrorMsg] = useState<string>('');
  const [rate, setRate] = useState(1.0);
  const [usingFallback, setUsingFallback] = useState(false);
  const [showChapters, setShowChapters] = useState(false);
  const [chunkProgress, setChunkProgress] = useState<{ current: number; total: number } | null>(null);
  const [sections, setSections] = useState<SectionMeta[]>([]);
  const [currentSection, setCurrentSection] = useState<number>(0);

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const queueRef = useRef<AudioQueue | null>(null);
  const chunkUrlsRef = useRef<Map<number, string>>(new Map());
  const currentIndexRef = useRef<number>(0);
  const cancelledRef = useRef<boolean>(false);
  const sectionMetaRef = useRef<SectionMeta[]>([]);
  const deviceSessionRef = useRef(0);
  const rateRef = useRef(rate);
  // Chunk whose first failure hands over to the device voice (no retries).
  const firstChunkRef = useRef(0);
  // Chunk to restart from after a mid-article failure; null when nothing to resume.
  const resumeIndexRef = useRef<number | null>(null);
  const resumeRef = useRef<() => void>(() => undefined);

  useEffect(() => {
    if (typeof window === 'undefined') {
      setSupported(false);
      return;
    }

    const hasAudio = typeof Audio !== 'undefined';
    const hasSpeech = !!window.speechSynthesis;
    if ((!cloudEnabled || !hasAudio) && !hasSpeech) {
      setSupported(false);
      return;
    }

    // Clear audio and preferences left by the old multi-voice player.
    try {
      RETIRED_STORAGE_KEYS.forEach((key) => localStorage.removeItem(key));
    } catch {
      /* localStorage unavailable */
    }
    if ('caches' in window) {
      RETIRED_CACHES.forEach((name) => caches.delete(name).catch(() => undefined));
    }

    return () => {
      cancelledRef.current = true;
      deviceSessionRef.current++;
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.src = '';
      }
      chunkUrlsRef.current.forEach((url) => URL.revokeObjectURL(url));
      chunkUrlsRef.current.clear();
      queueRef.current?.dispose();
      queueRef.current = null;
      if (window.speechSynthesis) window.speechSynthesis.cancel();
    };
  }, [cloudEnabled]);

  // Walk the article DOM, produce sections + a flat chunk plan.
  const planArticle = useCallback((): { chunks: string[]; meta: SectionMeta[]; rawText: string } => {
    const s = extractSections();
    const { chunks, meta } = buildChunkPlan(s);
    const rawText = s.map((x) => x.text).join(' ');
    return { chunks, meta, rawText };
  }, []);

  const disposeQueue = useCallback(() => {
    chunkUrlsRef.current.forEach((url) => URL.revokeObjectURL(url));
    chunkUrlsRef.current.clear();
    queueRef.current?.dispose();
    queueRef.current = null;
    currentIndexRef.current = 0;
    resumeIndexRef.current = null;
  }, []);

  // Await chunk i's promise, create an object URL, cache it, return the URL.
  const getChunkUrl = useCallback(async (i: number): Promise<string> => {
    const existing = chunkUrlsRef.current.get(i);
    if (existing) return existing;
    const queue = queueRef.current;
    if (!queue) throw new DOMException('Playback stopped', 'AbortError');
    let blob: Blob;
    for (let attempt = 0; ; attempt++) {
      try {
        blob = await (attempt === 0 ? queue.get(i) : queue.retry(i));
        break;
      } catch (err) {
        if (queue !== queueRef.current || cancelledRef.current) {
          throw new DOMException('Playback stopped', 'AbortError');
        }
        // The opening chunk falls back to the device voice instead of retrying.
        if (i === firstChunkRef.current || attempt >= RETRY_DELAYS_MS.length || !isRetryableAudioError(err)) throw err;
        await wait(RETRY_DELAYS_MS[attempt]);
        if (queue !== queueRef.current || cancelledRef.current) {
          throw new DOMException('Playback stopped', 'AbortError');
        }
      }
    }
    if (queue !== queueRef.current || cancelledRef.current) {
      throw new DOMException('Playback stopped', 'AbortError');
    }
    const url = URL.createObjectURL(blob);
    chunkUrlsRef.current.set(i, url);
    return url;
  }, []);

  const playIndex = useCallback(
    async (i: number) => {
      if (cancelledRef.current) return;
      const queue = queueRef.current;
      if (!queue) return;
      if (i >= queue.length) {
        setState('idle');
        setChunkProgress(null);
        disposeQueue();
        return;
      }

      setChunkProgress({ current: i + 1, total: queue.length });

      // Update current-section highlight based on this chunk's section membership.
      const meta = sectionMetaRef.current;
      if (meta.length) {
        const idx = meta.findIndex((m) => i >= m.startChunkIndex && i <= m.endChunkIndex);
        if (idx >= 0) setCurrentSection(idx);
      }

      // If this chunk's audio isn't ready yet, show loading while we wait
      if (!chunkUrlsRef.current.has(i)) setState('loading');

      // Generate the next two chunks while this one loads and plays, so a
      // short network gap or a backgrounded tab has audio in hand.
      if (i + 1 < queue.length) queue.prefetch(i + 1);
      if (i + 2 < queue.length) queue.prefetch(i + 2);

      let url: string;
      try {
        url = await getChunkUrl(i);
      } catch (err: any) {
        // Handled centrally in startCloudPlayback's fallback path on chunk 0.
        // On chunks >0 (mid-article failure), surface as error.
        if (cancelledRef.current || queue !== queueRef.current || err?.name === 'AbortError') return;
        if (i === firstChunkRef.current) {
          // startCloudPlayback's .catch handler owns fallback for the opening
          // chunk — silently bail here so we don't double-set error state.
          return;
        }
        // Keep the queue and the position so playback can pick up from here.
        resumeIndexRef.current = i;
        setState('error');
        setErrorMsg(err?.message || 'Audio chunk failed');
        return;
      }
      if (cancelledRef.current || queue !== queueRef.current) return;

      if (!audioRef.current) audioRef.current = new Audio();
      const audio = audioRef.current;
      audio.src = url;
      audio.playbackRate = rate;
      audio.onended = () => {
        if (cancelledRef.current || queue !== queueRef.current) return;
        currentIndexRef.current = i + 1;
        playIndex(i + 1);
      };
      audio.onerror = () => {
        if (cancelledRef.current || queue !== queueRef.current) return;
        resumeIndexRef.current = i;
        setState('error');
        setErrorMsg('Audio playback failed');
      };
      resumeIndexRef.current = null;
      setState('playing');
      // Lock-screen and headset controls, so the phone treats this as ongoing audio.
      if (typeof navigator !== 'undefined' && 'mediaSession' in navigator && typeof MediaMetadata !== 'undefined') {
        try {
          navigator.mediaSession.metadata = new MediaMetadata({ title: document.title, artist: 'WARWIKI' });
          navigator.mediaSession.setActionHandler('play', () => {
            audio.play().catch(() => undefined);
            setState('playing');
          });
          navigator.mediaSession.setActionHandler('pause', () => {
            audio.pause();
            setState('paused');
          });
        } catch {
          /* media session unavailable */
        }
      }
      audio.play().catch((err) => {
        if (cancelledRef.current || queue !== queueRef.current) return;
        // If autoplay is rejected, surface a friendly error and stop.
        resumeIndexRef.current = i;
        setState('error');
        setErrorMsg(
          err?.message?.includes('user') || err?.name === 'NotAllowedError'
            ? 'Browser blocked autoplay — click Listen again.'
            : err?.message || 'Audio play failed',
        );
      });
    },
    [rate, disposeQueue, getChunkUrl],
  );

  // Restart from the chunk that failed, keeping everything already loaded.
  const resumeAfterError = useCallback(() => {
    const i = resumeIndexRef.current;
    const queue = queueRef.current;
    if (i === null || !queue || cancelledRef.current) return;
    resumeIndexRef.current = null;
    firstChunkRef.current = -1;
    setErrorMsg('');
    queue.retry(i).catch(() => undefined);
    playIndex(i);
  }, [playIndex]);
  resumeRef.current = resumeAfterError;

  // Pick playback back up on its own when the page returns to the front or
  // the connection comes back.
  useEffect(() => {
    if (typeof window === 'undefined') return undefined;
    const onReturn = () => {
      if (document.visibilityState === 'visible' && navigator.onLine !== false) resumeRef.current();
    };
    document.addEventListener('visibilitychange', onReturn);
    window.addEventListener('online', onReturn);
    return () => {
      document.removeEventListener('visibilitychange', onReturn);
      window.removeEventListener('online', onReturn);
    };
  }, []);

  const startCloudPlayback = useCallback(
    (plan: { chunks: string[]; meta: SectionMeta[]; rawText: string }, startIndex = 0) => {
      cancelledRef.current = false;
      setErrorMsg('');
      setUsingFallback(false);

      const { chunks, meta, rawText } = plan;
      if (!chunks.length) return;

      disposeQueue();
      sectionMetaRef.current = meta;
      setSections(meta);

      const queue = new AudioQueue(chunks, fetchChunkAudio);
      queueRef.current = queue;
      currentIndexRef.current = 0;

      // Start playing chunk 0 as soon as its promise resolves.
      // If all fetches fail, fall back to speechSynthesis.
      // Only the first-chunk promise can trigger the fallback. Later chunks
      // can still recover via error-bar surfacing inside playIndex.
      const fallbackChunkIndex = startIndex;
      firstChunkRef.current = startIndex;
      queue.get(fallbackChunkIndex).catch(() => {
        if (cancelledRef.current || queue !== queueRef.current) return;
        if (typeof window !== 'undefined' && window.speechSynthesis) {
          setUsingFallback(true);
          setState('playing');
          setChunkProgress(null);
          speakFallback(chunks.slice(startIndex).join(' '), rate, () => {
            setState('idle');
            setUsingFallback(false);
          });
        } else {
          setState('error');
          setErrorMsg('TTS unavailable');
        }
      });

      currentIndexRef.current = startIndex;
      playIndex(startIndex);
    },
    [rate, playIndex, disposeQueue],
  );

  const startDevicePlayback = useCallback((chunks: string[]) => {
    const session = ++deviceSessionRef.current;
    cancelledRef.current = false;
    setUsingFallback(true);
    setErrorMsg('');
    const speakChunk = (index: number) => {
      if (cancelledRef.current || session !== deviceSessionRef.current) return;
      if (index >= chunks.length) {
        setState('idle');
        setUsingFallback(false);
        setChunkProgress(null);
        return;
      }
      setState('playing');
      setChunkProgress({current: index + 1, total: chunks.length});
      speakFallback(chunks[index], rateRef.current, () => speakChunk(index + 1));
    };
    speakChunk(0);
  }, []);

  const handlePlay = useCallback(() => {
    if (state === 'paused') {
      if (usingFallback) {
        window.speechSynthesis.resume();
      } else if (audioRef.current) {
        audioRef.current.play();
      }
      setState('playing');
      return;
    }

    const plan = planArticle();
    if (!plan.chunks.length) return;
    if (!cloudEnabled) {
      startDevicePlayback(plan.chunks);
      return;
    }

    // Synchronously unlock the Audio element while still inside the user
    // gesture. Priming with a silent data URL prevents the NotAllowedError
    // when we later assign the real src after an awaited fetch.
    if (!audioRef.current) audioRef.current = new Audio();
    try {
      audioRef.current.src = SILENT_MP3;
      const playPromise = audioRef.current.play();
      if (playPromise && typeof playPromise.catch === 'function') {
        playPromise.catch(() => {
          /* swallow autoplay errors on the silent primer */
        });
      }
    } catch {
      /* noop — element priming failed but we'll still try the real play */
    }

    setState('loading');
    setChunkProgress(null);

    startCloudPlayback(plan, 0);
  }, [state, usingFallback, planArticle, startCloudPlayback, cloudEnabled, startDevicePlayback]);

  const jumpToSection = useCallback(
    (sectionIdx: number) => {
      const plan = planArticle();
      const target = plan.meta[sectionIdx];
      if (!target) return;
      setShowChapters(false);
      setState('loading');
      setChunkProgress(null);
      // Re-prime the Audio element while we're still in the click-gesture window.
      if (!audioRef.current) audioRef.current = new Audio();
      try {
        audioRef.current.src = SILENT_MP3;
        const p = audioRef.current.play();
        if (p && typeof p.catch === 'function') p.catch(() => {});
      } catch {
        /* */
      }
      startCloudPlayback(plan, target.startChunkIndex);
    },
    [planArticle, startCloudPlayback],
  );

  const handlePause = useCallback(() => {
    if (usingFallback) {
      window.speechSynthesis.pause();
    } else if (audioRef.current) {
      audioRef.current.pause();
    }
    setState('paused');
  }, [usingFallback]);

  const handleStop = useCallback(() => {
    cancelledRef.current = true;
    deviceSessionRef.current++;
    if (usingFallback) {
      window.speechSynthesis.cancel();
    } else if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.src = '';
    }
    disposeQueue();
    setState('idle');
    setUsingFallback(false);
  }, [usingFallback, disposeQueue]);

  const handleRateChange = useCallback(
    (newRate: number) => {
      setRate(newRate);
      rateRef.current = newRate;
      if (audioRef.current && !usingFallback) audioRef.current.playbackRate = newRate;
    },
    [usingFallback],
  );

  if (!supported) return null;

  const isLoading = state === 'loading';
  const isPlaying = state === 'playing';
  const isPaused = state === 'paused';
  const isActive = isLoading || isPlaying || isPaused;
  const isError = state === 'error';

  return (
    <div className={styles.listener} aria-label="Article listener">
      {!isActive && !isError ? (
        <button
          type="button"
          onClick={handlePlay}
          className={styles.playButton}
          aria-label="Listen to this article"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
            <path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z" />
          </svg>
          Listen to article
        </button>
      ) : (
        <div className={styles.controls}>
          {isLoading ? (
            <span className={styles.spinner} aria-label="Loading audio" />
          ) : isPaused ? (
            <button type="button" onClick={handlePlay} className={styles.controlButton} aria-label="Resume">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                <path d="M8 5v14l11-7z" />
              </svg>
            </button>
          ) : (
            <button type="button" onClick={handlePause} className={styles.controlButton} aria-label="Pause">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z" />
              </svg>
            </button>
          )}
          <button type="button" onClick={handleStop} className={styles.controlButton} aria-label="Stop">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
              <path d="M6 6h12v12H6z" />
            </svg>
          </button>
          <span className={styles.status}>
            {isLoading
              ? chunkProgress
                ? `Loading ${chunkProgress.current}/${chunkProgress.total}…`
                : 'Loading…'
              : isPaused
                ? 'Paused'
                : usingFallback
                  ? 'Playing (device voice)'
                  : chunkProgress && chunkProgress.total > 1
                    ? `Playing ${chunkProgress.current}/${chunkProgress.total}`
                    : 'Playing'}
          </span>
          <div className={styles.rateSelector} role="group" aria-label="Playback speed">
            {[1.0, 1.25, 1.5, 1.75].map((r) => (
              <button
                key={r}
                type="button"
                onClick={() => handleRateChange(r)}
                className={`${styles.rateButton} ${rate === r ? styles.rateActive : ''}`}
                aria-label={`${r}× speed`}
                aria-pressed={rate === r}
              >
                {r}×
              </button>
            ))}
          </div>
          {sections.length > 1 && !usingFallback && (
            <button
              type="button"
              onClick={() => setShowChapters((c) => !c)}
              className={`${styles.controlButton} ${showChapters ? styles.active : ''}`}
              aria-label="Chapters"
              aria-expanded={showChapters}
              title="Jump to section"
            >
              <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                <path d="M3 9h14V7H3v2zm0 4h14v-2H3v2zm0 4h14v-2H3v2zm16 0h2v-2h-2v2zm0-10v2h2V7h-2zm0 6h2v-2h-2v2z" />
              </svg>
            </button>
          )}
        </div>
      )}
      {isError && (
        <div className={styles.errorBar} role="alert">
          <span>{errorMsg || 'TTS error'}</span>
          {resumeIndexRef.current !== null && (
            <button type="button" onClick={resumeAfterError} className={styles.controlButton}>
              Resume
            </button>
          )}
          <button
            type="button"
            onClick={() => {
              disposeQueue();
              setState('idle');
              setErrorMsg('');
            }}
            className={styles.controlButton}
          >
            Dismiss
          </button>
        </div>
      )}
      {isActive && showChapters && sections.length > 1 && !usingFallback && (
        <div className={styles.chaptersPanel} role="list" aria-label="Chapter list">
          {sections.map((s, i) => (
            <button
              key={`${i}-${s.title}`}
              type="button"
              role="listitem"
              onClick={() => jumpToSection(i)}
              className={`${styles.chapterButton} ${i === currentSection ? styles.chapterActive : ''}`}
              aria-current={i === currentSection ? 'true' : undefined}
            >
              <span className={styles.chapterNumber}>{i + 1}</span>
              <span className={styles.chapterTitle}>{s.title}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
