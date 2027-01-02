import { boot, artFrame } from './stage.js';
import './acts/a.js'; import './acts/b.js'; import './acts/c.js'; import './acts/d.js';
const art = new URLSearchParams(location.search).get('art');
if (art) import('./art.js').then(m => artFrame(m.ART[art])); else { window.DUR = 1; boot(); }
