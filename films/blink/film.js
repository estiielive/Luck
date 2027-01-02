import { boot, artFrame } from './stage.js';
const Q = new URLSearchParams(location.search), art = Q.get('art');
if (Q.has('test')) await import('./acts/test.js');
await Promise.all(['a', 'b', 'c', 'd', 'e', 'f'].map(f => import(`./acts/${f}.js`).catch(e => { if (!Q.has('test')) throw e; })));
if (art) import('./art.js').then(m => artFrame(m.ART[art])); else { window.DUR = 1; boot(); }
