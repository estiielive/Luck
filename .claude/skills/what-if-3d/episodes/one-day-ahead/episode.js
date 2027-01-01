// WHAT IF YOUR SHADOW WAS LIVING ONE DAY AHEAD OF YOU?   The reference film of the cutout style, 10 minutes.
// Every line of script.js gets one shot in act1.js to act5.js, and most shots cut or move again inside the line. kit.js: what the acts share.
import lines from './script.js'; import people from './people.js';
import act1 from './act1.js';
import act2 from './act2.js';
import act3 from './act3.js';
import act4 from './act4.js';
import act5 from './act5.js';
const all = [...act1, ...act2, ...act3, ...act4, ...act5], order = Object.keys(lines);
export default { preset: 'cutout', title: 'What If Your Shadow Was One Day Ahead of You?', people, lines, shots: order.map(id => all.find(s => s.id === id) || { id, set: 'wall' }) };
