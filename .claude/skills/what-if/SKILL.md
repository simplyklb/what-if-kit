---
name: what-if
description: Makes a short 3D cartoon from a "What if..." idea, with this folder's own people, pets, talking objects and places, drawn on this computer with Blender. Use it when somebody types a "What if" idea, asks for a cartoon, or wants to change one made here.
---

# What if

Somebody gives you an idea in one line. You write a tiny story, stage it in `scenes/<short-name>/scene.py`, look at the pictures yourself, fix what is wrong, and hand over `film.mp4`. They should not have to know what Blender is.

## 1. First time on this computer

Find Blender 5.2 yourself (made and tested with 5.2.6). Do not ask where it is before you have looked:
- Windows, usual place: `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`. Not there? In PowerShell, look in the other usual places (another version's folder, the Steam copy, a copy unzipped into Downloads, Documents or the Desktop):

      Get-ChildItem "$env:ProgramFiles\Blender Foundation","${env:ProgramFiles(x86)}\Steam\steamapps\common\Blender","$env:LOCALAPPDATA\Programs","$HOME\Downloads","$HOME\Documents","$HOME\Desktop" -Filter blender.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName

  The Microsoft Store copy has no normal path: try `Get-Command blender*`.
- Mac, usual place: `/Applications/Blender.app/Contents/MacOS/Blender`. Not there? `mdfind "kMDItemCFBundleIdentifier == 'org.blenderfoundation.blender'"` finds it anywhere; add `/Contents/MacOS/Blender` to what it prints.

Run it with `--version` once. If there are several, use 5.2. If there is none, or only an older one, say so plainly, ask them to install 5.2 from https://www.blender.org/download/ with the normal settings, and wait. Only if they say it is installed and you still cannot find it, ask where they put it.

It runs without opening a window. Use the full path, in quotes, from this folder:

    "<blender>" -b --factory-startup --disable-autoexec -P kit/make.py -- scenes/<name> check

In Windows PowerShell put `&` before the quoted path. Nothing else needs installing.

## 2. The story, in words first

Show them 5 to 7 lines and go on unless they object. 12 to 20 seconds, about 1 to 3 seconds a line.
- Open on the idea already happening. The title, "What if ...?", is over the first picture.
- One simple swap or impossible thing, taken seriously by everyone in it.
- Every shot changes something. The last one is a surprise that was fair.
- Words on screen are short (up to about 7 words a bubble), one bubble at a time.
- Make up your own people and jokes. Do not remake somebody else's characters or story.
- Every cartoon gets new people. Before you write the scene, run `"<blender>" -b --factory-startup --disable-autoexec -P kit/make.py -- any cast`: it draws three looks from a hat. Use one for each person, and change it only where the story needs it. Do not fall back on the look in an example or in this page, and do not give a person the same hair, top and colours as one in another scene in `scenes/`.

What this kit can do: up to about three people, dogs and cats, any object with a face, a bedroom, a kitchen, a street, an empty coloured stage, props you build. What it cannot do well: crowds, fights, fine finger work, moving lips that match speech. If the idea needs one of those, tell them and offer the nearest thing that works.

## 3. scene.py

The names below are already there; import nothing from the kit. Metres and seconds. x goes right, y goes away from us, z goes up. People are about 1.65 tall. `face=0` looks at us, 90 to the right, -90 to the left.

```python
f = Film(seconds=16, mood='morning')     # day, morning, evening, night, rainy. Make this first
room = bedroom()                         # or kitchen(), street(), plain('#ffc857'). Colours can be changed
mia = Person('Mia', at=(1.0, -.1), face=0, hair=('long', '#a8482c'), skin='#eeb48f', top=('tee', '#8f7bd0'), bottom='#5d7fc4')
rex = Pet('Rex', kind='dog', at=(.2, -.2), face=30, fur='#9a93a6')      # or kind='cat'
```

**Places** give back named spots.
- `bedroom`: `bed_seat`, `bed_feet`, `bed_height`, `nightstand`, `lamp`, `floor`, `window`, and `room['tuck'](t0, t1, mia)`, a blanket over somebody lying down
- `kitchen`: `chair` (use `c = chair(room['chair'], 20)`), `floor`, `counter` (things stand on it; people stay at y = .85 or less), `fridge_front`, `fridge_handle`, `fridge_shelf`, and `room['fridge'](t0, t1)`, which opens it and lights the room
- `street`: `pavement`, `bench`, `lamp`, `hydrant`

**Everybody**: `mood(t, how)`: calm happy grin sad worried surprised shout angry annoyed bored sleepy asleep proud chew talk. `look(t, at)`: a person, pet, thing, point, `'camera'`, `'left' 'right' 'up' 'down' 'ahead'`. `hide(t)`, `show(t)`. `put(t, at, face)` on a cut. They blink by themselves.

**People**: hair is curly, short, long, bun or none; top is sweater or tee; `size` goes from .85 to 1.1 (a child is about .8, and is too short for the seats).
- `end = mia.walk(t, (x, y), face=20)` gives the time they arrive; `turn(t, face)`
- `sit(t, on=(x, y), face=0)`: after `put(t, (0, 0))` on a cut they are already sitting, or walk to `mia.seat_front(on, face)`. `up(t)` stands up
- `lie(t, feet, z=.47)` on a cut, head to the left. `crouch(t)`
- Use the hand on the side of the thing. With `face=0` their right hand is on our left; an arm sent across the body goes through the chest. `holds(..., which='l')` for the left one
- `hand('r', t0, t1, 'up')`, or several: `(t, 'front'), (t, thing), (t, (x, y, z))`. Spots: mouth chin head up front low hip out. An arm reaches about .6
- `holds(t0, t1, thing)`, `sweat(t0, t1)`
- `do(t, clip, secs)`: Dance_Loop, Jump_Start, Hit_Head, Hit_Chest, PickUp_Table, Interact, Idle_Talking_Loop, Sitting_Talking_Loop, Push_Loop, Fixing_Kneeling, Jog_Fwd_Loop, Death01 (falls down) and the rest of the library in `kit/motions`

**Pets**: `go(t, to)`, `hop(t)`, `wag(t0, t1)`, `tongue_out(t0, t1)`.

**Things**: anything you build, with or without a face.

```python
with Thing('Mug', at=(1.55, 1.30, .96)) as mug:                       # at = where its bottom stands
    o = obj('cup', *rod((0, 0, .07), (0, 0, .12), .07, .08), toon('mug', '#e2574c')); outline(o)
    mug.face(at=(0, -.085, .10), size=.4)                             # just in front of the surface
```
Shapes: `ell(centre, (rx, ry, rz))`, `rod(a, b, radius_a, radius_b)` (a stick with round ends), `tube([points], radius)`, `box(name, centre, size, material)`. Glue several into one with `fuse(name, [shapes], material)`. Colour: `toon(name, '#hex')`; `flat=True` for something that glows. Moves: `move(t, to)`, `jolt(t, power)`, `ring(t0, t1)`, `tip(t, x, y, z)` in degrees. If a thing changes shape (opens, breaks), build it twice, each with its own face, and `hide` one and `show` the other at the same moment. Build things with care: at least three parts, rounded, an outline on each.

**The film**
- `f.shot(t, see=[mia, mug], size='wide')`: close, medium or wide. The first is at 0. `room='left'` or `'right'` leaves space for words. `side=-15` looks from the side. `soft=1.5` blurs the background. Or `f.shot(t, camera=(x, y, z), at=(x, y, z), lens=40)`
- The camera stays still. To move, cut to a new shot, every 2 to 4 seconds, and change the size when you do. In a shot where almost nothing moves, `drift=1` makes the camera creep in very slowly. Use it on a few shots, not all, and never faster than 2.
- Save the big movement for the moment that matters. In the other shots let one small thing move: a blink, a look, rain, a wagging tail.
- `f.title(0, 2.8, 'What if your mug *could talk?*')`: stars make it yellow. `f.say(t0, t1, who, words)`, `f.think(...)`, `f.label(...)`. Bubbles find their own place; `at=(.7, .2)` overrules it
- `f.sound(t, 'pop')`: pop, click, swipe, stamp, or a file in the scene's folder. Bubbles pop by themselves. `f.music('song.mp3')`: their own file, in the scene's folder. None comes with the kit; without it the film has only effects
- `f.lamp(at=(x, y, z), t0=0, t1=9)`: a warm light that can switch on and off. `f.air('dust')`: dust, rain, snow, petals

## 4. Look, fix, look again

1. Run `check` (well under a minute on a fast computer). It writes `check.png`: the whole story on one sheet, in reading order, with the times printed.
2. **Open check.png and really look**, picture by picture. Is every face visible? Does anybody float, sink in, stand inside furniture or in each other? Does a hand land on the thing? Is a bubble over a face, or pointing at the wrong one? Does the joke read without explaining?
3. Fix it, and everything printed after `look at this`. Warnings can be wrong; the picture decides. Usually two to four rounds.
4. Show them the sheet and say in one line what happens. If they are happy, or told you to just make it, run `film`. Say it can take several minutes and longer on an older computer. Run it in the background.
5. Look at a few full-size pictures in `scenes/<name>/work/f_*.png`, above all around a cut and during a movement. Then give them the path to `film.mp4`. Say plainly that you looked at stills and did not watch or hear it.

If only words or sounds changed after a film, `words` instead of `film` puts them on without drawing it all again; it never overwrites a film, it writes `film-2.mp4`. If the computer struggles, add `1` at the end (`film 1`) to draw one picture at a time. A finished scene's `work` folder can be deleted.

`scenes/alarm-clock/scene.py` is a complete example. Read it once for how the pieces fit, not for its story.
