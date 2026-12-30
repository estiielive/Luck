"""WHAT IF TIME STOPPED FOR EVERYONE EXCEPT YOU?       shot id: 'who: {emotion} words {a different emotion} words'
The rule, true in every picture: one second of the world is ten years for you. Everything still moves, far too slowly to see.
Seen early, understood late: Mila on the bridge, the kite, the mark at the tip of the lamp's shadow, the phone in the air, "one second"."""
LINES = dict(
  # ---- 1. HOOK
  hook1='teller: {curious} This leaf is falling. {suspense} It has been falling for three years.',
  hook2='teller: {playful} That dog is jumping. {awe} He has not landed since you were seventeen.',
  hook3='teller: {suspense} Nothing moves. Nothing breathes. {hollow} Nothing, except you.',
  title='teller: {awe} What if time stopped {suspense} for everyone except you?',
  # ---- 2. ONE ORDINARY EVENING
  even1='teller: {joy} Seven forty-two, on a Tuesday evening. {playful} You walk home the way you always walk home.',
  even2='teller: {tender} Past old Abel, who feeds the ducks, {playful} and swears he has not given them names.',
  abel1='abel: {joy} Evening, young man! {mock} Late again, I see.',
  even3='teller: {playful} Past Biscuit, who loves to chase the ball, {doubt} and has never once brought it back.',
  even4='teller: {joy} And past Mila. Seven years old, up on the bridge, with her red kite. {tender} She always waves.',
  mila1='mila: {joy} Look! Look how high it goes! {plead} Hey! You are not looking!',
  even5='teller: {weary} You are not looking. {mock} You are on the phone.',
  mum1='mum: {tender} Dinner is at eight, my love. {doubt} Are you even listening to me?',
  you1='you: {weary} Mum, I am busy. {anger} Can you just wait? One second!',
  stop1='teller: {suspense} One second, you said. {awe} And the whole world waited.',
  # ---- 3. THE STOPPED WORLD
  mum2='you: {doubt} Mum? {fear} Hello?',
  still1='teller: {hollow} No wind. No water. {suspense} No voice on the phone.',
  still2='teller: {curious} You let go of the phone. {shock} The phone does not let go of the air.',
  still3='teller: {curious} You push the ball. {doubt} It is like pushing a house.',
  river1='teller: {suspense} Then you put one careful foot {awe} on the river.',
  river2='teller: {awe} And the river holds you. {joy} You are standing on the sky.',
  river3='teller: {playful} So of course you run. {joy} Anybody would.',
  bread1='teller: {playful} You get hungry. Abel has bread. {doubt} But the bread will not come. Not at first.',
  bread2='teller: {resolve} So you hold on to it. You wait. {awe} And after one whole hour, it lets go.',
  rule1='teller: {awe} That is the rule. {suspense} You can wake a thing up. But you pay for it, with your own time.',
  rule2='teller: {playful} A leaf costs one minute. A slice of bread, one hour. {proud} The ball, an entire day.',
  duck1='teller: {doubt} And a duck {weary} costs exactly one week.',
  duck2='teller: {weary} You hold a duck for a week. {joy} And then, the duck looks at you.',
  duck3='teller: {playful} You call him Second. {tender} Because now, there are two of you.',
  # ---- 4. THREE YEARS, ONE SUNSET
  years1='teller: {joy} It is the longest summer of your life. {playful} It is also just the one evening.',
  years2='teller: {proud} You learn to juggle. You learn to dance. {mock} You get a tan, on exactly one side.',
  years3='teller: {resolve} You walk for a month, into the mountains, {suspense} to see if the world has stopped there, too.',
  years4='teller: {hollow} It has. {ache} And there is nobody to tell.',
  mirror1='teller: {playful} There is one other person who still moves. {tender} He lives in the river. He always waves back.',
  years5='teller: {playful} So you tell Abel. {tender} He turns out to be a very good listener.',
  you2='you: {playful} Happy birthday to me, Abel. {ache} Eighteen. I think.',
  years6='teller: {tender} You tell the phone that you are sorry. {ache} Every day. In case it can hear you.',
  you3='you: {guilt} I am not busy, Mum. {ache} I am really not busy anymore.',
  bridge1='teller: {tender} When you were small, she used to wait for you on that bridge. {ache} Every evening. She always had a second.',
  years7='teller: {hollow} Three years. One sunset. {weary} You stop counting the days, because there is only the one.',
  # ---- 5. THE FINGER
  line1='teller: {curious} And then you trip. {suspense} Not over a stone. Over a line.',
  line2='teller: {curious} On your very first day, you scratched a mark in the path, {doubt} right at the tip of the lamp\'s shadow.',
  line3='teller: {shock} The shadow is not on the mark. {suspense} It has moved. By one finger.',
  line4='teller: {doubt} But shadows only move {awe} when the sun does.',
  line5='teller: {awe} Time never stopped. {horror} You are just too fast to see it.',
  line6='teller: {resolve} You do the sum, in the dust. {awe} Ten years for you is one second for them.',
  line7='teller: {hollow} You asked for one second. {suspense} You got one.',
  line8='teller: {suspense} So everything is still moving. The leaf. The dog. {fear} And Mila.',
  fall1='teller: {doubt} You always thought that she was jumping. {suspense} Jumping, to catch her kite.',
  fall2='teller: {fear} You walk up onto the bridge. You look at her feet. {horror} Her feet are standing on nothing.',
  fall3='teller: {horror} The stone broke. The string snapped. {hollow} She is not jumping. She is falling.',
  you7='you: {shock} No. No, no, no. {horror} Mila!',
  fall4='teller: {cold} Two metres of air. {horror} And then, the rocks.',
  fall5='teller: {guilt} You walked past her every day, for three years. {ache} And she was falling the whole time.',
  # ---- 6. THE PRICE
  price1='teller: {resolve} You do the sum again. {suspense} She lands in seven years.',
  price2='teller: {curious} A leaf costs a minute. A duck costs a week. {fear} What does a girl cost?',
  price3='teller: {hollow} You write it down. You check it twice. {awe} Seven years.',
  price4='teller: {cold} Seven years of holding her hand, and never letting go. {ache} All the time that she has left.',
  run1='teller: {fear} So you run away. {guilt} Of course you do. {fear} You are twenty years old, and you are scared.',
  you8='you: {anger} Why me? {plead} Somebody else do it. Please. Anybody.',
  run2='teller: {ache} You run until you cannot see the bridge. {hollow} And you sit in the fog for nine days.',
  run3='teller: {tender} Second sits with you. {playful} He is a duck. He has no advice.',
  run4='teller: {ache} But you keep seeing her hand. {awe} She was never waving. She was reaching.',
  run5='teller: {resolve} So you go back. {epic} And you take it.',
  # ---- 7. SEVEN YEARS
  hold1='you: {tender} Hi, Mila. {playful} So. This might take a while.',
  hold2='teller: {tender} The first year, you tell her every story you know. {playful} The second year, you make some up.',
  hold3='teller: {weary} Your arm hurts. Then it stops hurting. {resolve} You do not let go.',
  hold3b='you: {playful} So then the dragon says, {mock} put that sandwich down.',
  hold4='teller: {ache} You cannot leave her. Not for one step. {curious} But Second can.',
  hold5='teller: {curious} One day, he brings you a leaf. {playful} So you ask him for another one.',
  hold6='teller: {awe} And leaf by leaf by leaf, {resolve} the two of you begin to build a hill.',
  hold6b='teller: {playful} He brings bread, too. {mock} He eats most of it.',
  hold7='teller: {weary} Year five. You have a beard now. {tender} You have told her about your mother. And the dinner. And the phone.',
  you4='you: {ache} I told her to wait, Mila. {guilt} Who says that to their mum?',
  hold8='teller: {awe} She falls by one grain of sand a day. You see every grain. {tender} Nobody has ever been watched so carefully.',
  hold9='teller: {suspense} Year seven. Her shoe touches the first leaf. {fear} And you remember the fog.',
  hold10='teller: {horror} Nine days in the fog. {hollow} You are nine days short.',
  hold11='teller: {doubt} Her hand is still cold as stone. {resolve} So you do the only thing that is left.',
  hold12='teller: {tender} You put your arms around her, {epic} and your back to the rocks.',
  hold13='teller: {awe} And there, in the dark, you understand the last part of the rule. {tender} You were not only waking her. {awe} She was waking you.',
  # ---- 8. THE SECOND ENDS
  end1='teller: {hollow} You close your eyes. {suspense} And then',
  mila2='mila: {shock} Whoa! {curious} Who are you?',
  end2='teller: {awe} The river. You had forgotten {joy} that it had a sound.',
  end3='teller: {joy} The dog lands. The ducks scream. {playful} Every tree in the valley is suddenly bare, {mock} and nobody will ever suspect the duck.',
  abel2='abel: {shock} Who? {anger} Who ate my bread?',
  mila3='mila: {curious} You look like the boy from the path. {playful} But old.',
  you5='you: {playful} I was on the phone. {tender} Just for a second.',
  end4='teller: {shock} The phone. {playful} It landed five years ago. {suspense} And somebody is still talking.',
  mum3='mum: {tender} Love? Are you still there? {doubt} You went quiet for a second.',
  you6='you: {ache} I am here, Mum. {joy} I am here. I am listening.',
  mum4='mum: {mock} Well, that is new. {tender} Stay right there. I am almost at the bridge.',
  end5='teller: {tender} You had ten years, and nobody to give them to. {awe} All that she ever wanted was one second.',
  end6='teller: {joy} Dinner was at eight. {tender} For once, you were early.',
  mum5='mum: {joy} Mila! You too, sweetheart! {playful} Before it gets cold!',
  mila4='mila: {joy} Coming! {playful} Just one second!',
  mila5='mila: {doubt} Um. {fear} Hello?',
)
CAST = dict(  # design + line: how the voice was invented. A cast member without them already has a voice in the kit
  teller=dict(role='a wry, lively storyteller'), you=dict(role='a young man'), mum=dict(role='a mother'),
  mila=dict(role='a bold little girl', design='A little girl, seven years old, American. Bright, bold, clear child voice, a bit cheeky, full of energy, natural film acting.', line='Look, look! It is going so high! My grandpa made this kite, and he said it can fly all the way to the moon if you believe in it.'),
  abel=dict(role='a very old, friendly man', design='A very old man, eighty years old, Irish. Creaky, breathy, friendly voice with a smile in it, slow and a little hoarse, natural film acting.', line='Sit down, sit down, young man. I have fed these ducks every evening for thirty years, and not one of them has ever said thank you.'),
)
if __name__ == '__main__':  # python3 script.py [kit folder] [build folder]: writes lines.json for the voice recorder
    import json, os, re, sys
    n = sum(len(re.sub(r'\{\w+\}|^\w+:', '', v).split()) for v in LINES.values()); print(len(LINES), 'lines,', n, 'words')
    if len(sys.argv) > 2:
        how = dict(re.findall(r"^  (\w+): \{ v: '([^']+)'", open(sys.argv[1] + '/engine/acting.js').read(), re.M)); old = {}
        how |= dict(re.findall(r"(\w+): \{ v: '([^']+)'", open(sys.argv[1] + '/engine/cutout/preset.js').read())); out = []
        for k, v in LINES.items():
            who, text = v.split(': ', 1); part = re.findall(r'\{(\w+)\} ([^{]+)', text); assert len({e for e, _ in part}) > 1, k; say = ' '.join(t.strip() for _, t in part)
            out.append(dict(id=k, spoken=say, say=say, who=who, voice='af_heart', speed=1, beats=[dict(text=t.strip(), emo=e, how=f"Speak as {CAST[who]['role']}, {how[e]}.") for e, t in part]))
        os.makedirs(sys.argv[2], exist_ok=True); json.dump(dict(voice=dict(name='teller', speed=1), cast=CAST, lines=out), open(sys.argv[2] + '/lines.json', 'w'), indent=1); print(sum(len(l['beats']) for l in out), 'beats')
