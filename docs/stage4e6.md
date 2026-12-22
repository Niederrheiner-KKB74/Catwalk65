# Stage 4e6 - Four equal stretches of the way home

[CW65-4E6.D81](../releases/stage4e6/CW65-4E6.D81) | [Hardware checklist](../releases/stage4e6/README.md) | [Memory map](memory_map.md)

Confirmed on a physical PAL MEGA65. The tester reported that the four
worlds felt noticeably better balanced than in Stage 4e5.

## Following the route

Each world spans **4,096 pixels** with a basket near the midpoint, two
moving platforms, two paths opened with a paw strike and a 6:30 clock.
The final 48 pixels frame the exit. The four worlds load together.

| World | Rides | Paw releases | Pickups | Direct route in 4e5 | Direct route in 4e6 |
|---|---|---|---:|---:|---:|
| Forest | Two lily pads | Two branches held by webs | 25 | 41.1 s | 53.9 s |
| Courtyards | Two suspended platforms | Two service walkways | 25 | 43.0 s | 60.5 s |
| Street | Two work cradles | Two fire escapes | 23 | 85.6 s | 64.3 s |
| Gardens | Swing and suspended platform | Two tied trellises | 25 | 42.2 s | 60.5 s |

These scripted times include waits for the rides at 40 game ticks per
second. The street route waits a full sweep. Exploration, detours, naps,
bonus rooms and retries take extra time. Human play times will vary.

| Forest | Courtyards |
|---|---|
| ![Ami crosses the first pond on a lily pad](img/stage4e6-lily.png) | ![The second suspended platform runs over the flooded yard](img/stage4e6-yard-return.png) |

| Street | Gardens |
|---|---|
| ![A work cradle carries Ami past the scaffolding](img/stage4e6-cradle.png) | ![Ami crosses the pond by the greenhouse](img/stage4e6-garden-rail.png) |

Wait on the bank or sill, jump onto the approaching platform, then
release the stick. The first and second lilies give around 1.0 and 0.9
seconds to board from the tested positions. The courtyard and garden
rails give 1.0 second and the work cradles 0.7 seconds. A missed jump
into the water returns Ami to dry ground for one heart unless hit
protection is active. Short street awnings give her a place to try again.

Look for a tie near the end of a raised ledge in each half of a world.
Face it and strike with the paw. Each path opens independently, near
X=1,280 and X=3,328. In the forest, climb past the basket without a
patrol blocking the exit from the vine. Beyond the courtyard basket,
the drying racks lead over a wall to the second rail. In the gardens,
look for the rose posts on the way to the greenhouse.

## Watch the branches and sills

![A chestnut starts to shake above Ami just before the first pond](img/stage4e6-chestnut.png)

The three new drops in each of these worlds are in addition to three
objects that wait for a paw strike. Each world also has 16 fish, seven
toy springs and two biscuits. The street keeps its falling flowerpots.

| Object | Position along the route in pixels |
|---|---|
| Forest chestnut | 184, 2,208, 3,744 |
| Courtyard flowerpot | 568, 1,600, 3,744 |
| Garden apple | 672, 1,600, 3,744 |

Approaching underneath starts a wobble and a warning sound. Ami has
30 ticks (0.75 seconds) to move clear. A hit costs one heart. A paw
strike from the ledge, even during the warning, earns ten points and
makes the fall harmless. Broken objects stay down after a retry.

## Verification

- A joystick replay through the assembled game reached home with three
  lives, nine hearts and 10,760 points. All eight rides carried Ami.
  The tests check both paths in each world and the retry routes.
- At takeoff, all 101 tested descents had the eight-pixel landing strip
  in view. The count by world was 21, 26, 28 and 26.
- The trail runs and separate joystick detours cover all 75 pickups.
  A separate street replay collected all 23 playable pickups in one life.
- Tests cover warning, impact, early paw strikes, debris, camera motion
  and boarding. Xemu captures above come from the release disk. The
  warning and hit were checked separately at the first chestnut.
- The cold loader expanded 42 members and rejected 153 invalid headers.
  A clean build reproduced the program and disk byte for byte.
