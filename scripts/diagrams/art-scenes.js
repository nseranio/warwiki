#!/usr/bin/env node
/**
 * Publish the illustrated figures. Each scene in art/scenes/<id>.svg is drawn by
 * art/<id>.py on credited open-license artwork; this adds the source record and
 * writes static/img/diagrams/<id>.svg. Run art/<id>.py first after an edit.
 */
const fs = require('fs');
const path = require('path');
const {withFigureMetadata} = require('./lib/metadata');
const scenes = path.join(__dirname, 'art', 'scenes');
const only = process.argv.slice(2);
for (const file of fs.readdirSync(scenes).filter(f => f.endsWith('.svg')).sort()) {
  const id = file.slice(0, -4);
  if (only.length && !only.includes(id)) continue;
  const out = path.join(__dirname, '..', '..', 'static', 'img', 'diagrams', file);
  fs.writeFileSync(out, withFigureMetadata(fs.readFileSync(path.join(scenes, file), 'utf8'), id));
  console.log(`wrote ${id}`);
}
