# Paperboy

A personal, noncommercial arcade tribute for Game Boy Color and the ModRetro Chromatic. Ride Maple Morning, Sunset Palms and Blue Hour in order. Each street has eight houses and six subscribers.

**[Download the v0.5 Game Boy Color ROM](https://github.com/shaunralston/Paperboy/releases/download/v0.5/Paperboy-v0.5.gbc)** · [Editable GB Studio project](https://github.com/shaunralston/Paperboy/releases/download/v0.5/Paperboy-v0.5-editable.zip)

Open the `.gbc` file in a Game Boy Color emulator and press **Start**. On Maple Morning, a delivery lowers the subscriber's flag. Watch for the tan dog crouching in the driveway past the second mailbox.

![A paper lands in a Maple Morning mailbox and its red flag drops](milestones/v0.5-maple-morning/evidence/flag-drop.gif)

## Play

Press **Start** on the cover, then **A** or **Start** at the briefing. Each depot sends you out with five papers and three lives. Your score carries between streets.

| Action | Chromatic | Codex keyboard preview |
| --- | --- | --- |
| Steer toward the houses or toward the far curb | Left / Right | Left / Right arrows |
| Pedal faster | Hold Up | Hold Up arrow |
| Slow down | Hold Down or B | Hold Down arrow or X |
| Throw one paper | Tap A | Tap Z |
| Pause or resume | Start | Enter |
| Continue after a summary or retry a street after a crash-out | Start or A | Enter or Z |

Aim for the **raised red flags**. Start near the middle of the road and throw as your front wheel passes the mailbox. A paper flies leftward toward the houses and keeps some of the bicycle's forward momentum. Riding closer to the house curb puts a porch in range. The tied bundles in the road replenish four papers, up to a capacity of nine.

Watch the rider's throwing hand. A mailbox delivery rings a bell and shows **+150** over the box. A porch delivery makes a knock and a two-note chime, with **+100** over the doorstep. A stray paper bounces where it lands. Near a subscriber, the second HUD line can suggest throwing earlier or later, or steering toward or away from the houses. You can tap A during the last five frames of a throw to send the next paper as soon as the first lands. Holding A throws once.

On Maple Morning, a subscriber's red flag tips and settles flat after either kind of delivery. Watch the driveway just past the second mailbox. The tan dog plants its front paws and crouches for about half a second before running across the road. Brake when it crouches to let it pass, or steer around it.

| Event | Result |
| --- | --- |
| First delivery to a subscriber's mailbox | +150 |
| First delivery to a subscriber's porch | +100 |
| Pass an unserved subscriber | −25 |
| Hit the mailbox or porch of a closed house | −75 |
| Collide with a trash can, dog, pedestrian or parked car | −50 and one life |

Points stop at zero. A crash gives a short recovery period. Each contact uses the tires and the obstacle's ground position. After a successful street, the summary shows your results and lets you advance. Losing all three lives lets you retry that street from its starting score. Finishing Blue Hour completes the run.

## Edit and build

Open `project.gbsproj` in GB Studio 4.3.2. Use **Game → Export As → Export ROM** for a Color Only cartridge or run the project's ModRetro Chromatic preview. Each playable street is a separate scene. Press **Select** on the cover to visit the original concept-art gallery.

The routes use GB Studio's two-axis camera and background streaming. Each 1152 × 640 street has its own tiles and seven background palettes. The top two rows use the window layer. The rider, airborne paper and moving hazards use hardware sprites. A project-local GB Studio scene type, **Paper delivery route**, handles steering, ground-contact collisions, paper trajectories and scoring in one update. It uses GB Studio's double-buffered sprite renderer and a local hook to submit the route's figures before VBlank.

| Change | Editable source |
| --- | --- |
| Scene order, title, background assignment, palettes | GB Studio scene editor and `project/` |
| Illustrated opening cover | `artwork/source/title-cover-master.png`, `artwork/source/title.py`, and `artwork/native/title.png` |
| Houses, trees, mailboxes, pavement, parked cars, target positions | `artwork/source/route_street.py` and `artwork/source/evening_streets.py` |
| Maple subscriber flag poses and background tiles | `artwork/source/route_flags.py` |
| Bike poses, dogs, walkers, bins, papers and pickups | `artwork/source/route_sprites.py` |
| Throw physics, steering, delivery scoring, hazard positions | `plugins/maple_route/engine/src/states/maple.c` |
| HUD and evening edition | `plugins/maple_route/engine/src/core/maple_ui.c` |
| Route music (*Porchlight Rag*, *Last Call at the Palms*, *Porch Lights*) and sound cues | `plugins/maple_route/engine/src/core/maple_audio.c` |

The source generators use Python, Pillow and NumPy. Run the generators in the following order from this directory to keep the backgrounds and delivery targets in sync. Reload the project after regenerating assets.

```sh
python3 artwork/source/route_street.py
python3 artwork/source/route_flags.py
python3 artwork/source/evening_streets.py
python3 artwork/source/route_targets.py
python3 artwork/source/route_sprites.py
```

To rebuild the title artwork from the cover master, run `python3 artwork/source/title.py` and then `python3 artwork/source/sync_background.py title`.

## Development history

- **v0.5** added the falling mailbox flags and a driveway dog that crouches before crossing Maple Morning. [Emulator captures and playtest results](milestones/v0.5-maple-morning/evidence/)
- **v0.4** added the throwing animation, delivery sounds, points at the landing spot and near-miss hints.
- **v0.3** joined Maple Morning, Sunset Palms and Blue Hour into one run.
- **v0.2.1** added the illustrated blue cover. **v0.2** introduced the first playable street, following the **v0.1** art studies.
