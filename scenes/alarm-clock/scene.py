f = Film(seconds=17.4, mood='morning')
room = bedroom()
mia = Person('Mia', hair=('long', '#a8482c'), skin='#eeb48f', top=('tee', '#8f7bd0'), bottom='#5d7fc4', shoes='#fff6e6', trim='#ff8f5a')
with Thing('Clock', at=(.27, .72, .578), size=1.0) as clock:
    red, gold, dark = toon('c-red', '#e2574c'), toon('c-gold', '#f2bf4a'), toon('c-dark', '#3b2a3a')
    o = obj('body', *ell((0, 0, .15), (.135, .075, .135), 40, 24), red); outline(o)
    o = obj('dial', *ell((0, -.045, .15), (.108, .040, .108), 40, 20), toon('c-dial', '#fff8e6')); outline(o, .003)
    for s in (-1, 1):
        o = obj('bell', *ell((s * .082, 0, .295), (.058, .055, .046), 24, 14), gold); outline(o, .005)
        o = obj('foot', *cap((s * .07, 0, .045), (s * .10, 0, .015), .018, .020, 5), dark); outline(o, .004)
    o = obj('hammer', *cap((0, 0, .28), (0, 0, .335), .010, .020, 5), dark); outline(o, .004)
    clock.face(at=(0, -.090, .148), size=.62)

room['tuck'](0, 4.4, mia); mia.lie(0, room['bed_feet'], z=room['bed_height'] + .02); mia.mood(0, 'asleep')
f.shot(0, see=[mia, clock], size='wide', room='right')
f.title(0, 2.7, 'What if your alarm clock *had feelings?*')
clock.mood(0, 'happy'); clock.ring(2.8, 3.8); f.sound(2.8, 'click'); f.say(2.8, 4.3, clock, 'Good morning!'); clock.mood(2.8, 'shout')

mia.put(4.4, (0, 0)); mia.sit(4.4, on=room['bed_seat'], face=30); mia.mood(4.4, 'angry'); mia.look(4.4, clock)
f.shot(4.4, see=[mia, clock], size='medium', room='right')
mia.hand('l', 4.4, 6.0, (4.4, 'up'), (5.05, (.27, .70, .93)), (5.7, 'low')); clock.mood(4.4, 'happy'); clock.look(4.4, mia); clock.jolt(5.05, 1.6); f.sound(5.05, 'stamp'); clock.mood(5.05, 'worried')

f.shot(6.4, see=clock, size='close', room='right', soft=1.5)
clock.mood(6.4, 'sad'); clock.look(6.4, mia); f.say(6.8, 7.8, clock, 'Ow.'); clock.look(8.0, 'camera'); clock.mood(8.0, 'annoyed'); f.say(8.2, 10.4, clock, 'Every day. I do one thing.')

f.shot(10.6, see=[mia, clock], size='medium', room='right')
mia.mood(10.6, 'worried'); mia.look(10.6, clock); clock.look(10.6, mia); clock.mood(10.6, 'sad'); f.say(10.9, 12.3, mia, 'I am so sorry.')

f.shot(12.6, see=clock, size='close', room='right', side=-14, soft=1.5)
clock.mood(12.6, 'proud'); clock.look(12.6, 'camera'); f.think(13.0, 15.3, clock, 'I am setting you for 3 AM.')
f.shot(15.6, see=mia, size='close', room='left')
mia.look(15.6, 'camera'); mia.mood(15.6, 'surprised'); mia.sweat(15.8, 17.4)
f.air('dust')
