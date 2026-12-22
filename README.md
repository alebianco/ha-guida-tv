# Guida TV

An Italian TV guide for Home Assistant. It shows now and next for the
channels you pick and gives calendars for today and tomorrow. It adds a
Film sensor for any TV that reports its channel, and a dashboard card.

The guide comes from Sky Italia's public TV guide
([guidatv.sky.it](https://guidatv.sky.it)), read once every six hours.
Some antenna channels have no programmes there (Boing, Cartoonito) or are
missing (K2, Frisbee): for those, pick the channel marked *Tivù* in the
list, and its guide comes from Tivù's, the free-to-air platform's own
([tivu.tv](https://www.tivu.tv)). Tivù gives few categories, so a Tivù
channel's programmes are mostly *other*, except on the kids' channels,
where everything but a film is *kids*. Tivù's logos are white, drawn for a
dark theme.

Both APIs are undocumented and may change or go away without notice. When
one fails, the integration keeps the last guide it stored and tries again
later; Tivù is asked only when a Tivù channel is picked. This project is
not affiliated with Sky or Tivù.

## Install

**HACS:** add this repository as a custom repository of type
*Integration*, install **Guida TV** and restart Home Assistant.

**By hand:** copy `custom_components/guida_tv` into your configuration's
`custom_components` folder, at a release tag, and restart.

Then go to **Settings → Devices & services → Add integration → Guida TV**
and pick your channels. The main free channels come ticked.

### The card

The card is one file, `dist/guida-tv-card.js`. Copy it to your
configuration's `www` folder and add it as a dashboard resource:

```yaml
url: /local/guida-tv-card.js
type: module
```

## Options

| Option | Default | What it does |
|---|---|---|
| Channels | 14 main free channels | Each gets a sensor and a calendar. Unticking a channel removes both. |
| Followed media players | none | Each gets a programme sensor and a Film sensor. No longer following one removes both. |
| Shortest film | 100 min | A shorter film does not turn the Film sensor on. |
| Time on the channel | 2 min | How long a player must stay on a channel before the Film sensor turns on, so flicking through channels does not. |
| Wait after a film's end | 30 min | Sky's end times are scheduled, not real: the Film sensor stays on this long after the end, unless the channel changes. |
| Channel names | | One per line, `TV name = Sky name`, for a TV whose channel names differ from Sky's. |
| Channel attributes | | One per line, `media_player.x = attribute`, for a player that reports its channel somewhere other than `media_channel`. |

A player's channel is read from the attribute you set, or else from
`media_channel`, or else from `media_title` when the content type is
`channel`. Names match Sky's ignoring case, spaces, punctuation, accents and an
"HD" suffix. A name that matches no picked channel is logged once at INFO.

## Entities

For each picked channel, for example Italia 1:

- `sensor.guida_tv_channel_italia_1_hd`: the title on air. Its
  attributes hold the times, the genre, the category, the synopsis, the
  next programme, and `logo` and `logo_dark`: the channel's logo for light
  and dark backgrounds, served by Home Assistant.
- `calendar.guida_tv_channel_italia_1_hd`: today's and tomorrow's
  programmes. The calendars start hidden, so they stay off the Calendar
  page; automations and cards still use them. To show one, open it in
  Settings → Entities and turn on Visible.

For each followed player, for example `media_player.lg_tv`:

- `sensor.guida_tv_lg_tv_programme`: what the player shows, with the same
  attributes, the channel's name and `player`, the player's entity id.
- `binary_sensor.guida_tv_lg_tv_film`: on while a film of at least the
  shortest length is on, after the time on the channel.

The guide day runs from 06:00 to 06:00 in Rome, as on paper guides: a
film at 00:30 belongs to the evening before. Programmes are grouped into
eight categories: film, fiction, entertainment, news, sport, documentary,
kids and other.

### Recorder

The channel sensors change at every programme and their attributes carry
synopses. Keep them out of the recorder unless you want their history:

```yaml
recorder:
  exclude:
    entity_globs:
      - sensor.guida_tv_channel_*
      - calendar.guida_tv_channel_*
```

The player sensors are worth keeping: they say what was watched.

## The action

`guida_tv.get_programmes` returns programmes from the stored guide, sorted
by start. Every field is optional:

- `channels`: channel ids or Sky names. Default: all picked channels.
- `day`: `today` or `tomorrow`, a guide day. Or give `start` and `end`
  instead.
- `category`: one of the eight categories.
- `genre`: Sky's genre, such as `Film`.
- `title`: part of a title, ignoring case.

A programme is returned when it is on at any time in the window. Each one
has `channel_id`, `channel`, `title`, `start`, `end`, `minutes`, `genre`,
`subgenre`, `category` and `synopsis`.

This automation sends tomorrow evening's films at 18:00, from 20:00 into the
small hours, which still belong to tomorrow's guide day:

```yaml
triggers:
  - trigger: time
    at: "18:00:00"
actions:
  - action: guida_tv.get_programmes
    data:
      day: tomorrow
      category: film
    response_variable: guide
  - action: notify.notify
    data:
      title: Films tomorrow evening
      message: >
        {% set tomorrow = (now() + timedelta(days=1)).date() %}
        {% for p in guide.programmes %}
        {% set at = as_datetime(p.start) | as_local %}
        {% if (at.date() == tomorrow and at.hour >= 20) or at.date() > tomorrow %}{{ at.strftime('%H:%M') }} {{ p.channel }}: {{ p.title }}
        {% endif %}{% endfor %}
```

The Film sensor can start a scene:

```yaml
triggers:
  - trigger: state
    entity_id: binary_sensor.guida_tv_lg_tv_film
    to: "on"
actions:
  - action: scene.turn_on
    target:
      entity_id: scene.film
```

### Watch a channel

`guida_tv.watch` switches an LG webOS TV to a picked channel:

```yaml
action: guida_tv.watch
data:
  entity_id: media_player.lg_tv
  channel: Italia 1 HD
```

`channel` is a picked channel's id or Sky name. The LG webOS TV
integration switches channel only by the TV's own name for it, which is
often spelt differently ("Italia1 HD"), so the action reads the channel list
that integration holds for the TV and picks the matching name: a name
override first, then the same name, the HD one when Sky's is HD. The TV
sends its list once it is on; if it has not, or no channel matches, the
action says so. It works only with the LG webOS TV integration.

## Card

```yaml
type: custom:guida-tv-card
followed_player: media_player.lg_tv
default_view: now
```

| Option | Default | What it does |
|---|---|---|
| `followed_player` | none | The followed player (or its `sensor.guida_tv_…_programme`). Its channel comes first in Now and opens Today. |
| `default_view` | `now` | `now`, `today` or `tomorrow`. |
| `height` | none | A CSS length, such as `600px` or `calc(100vh - 160px)` (a bare number is pixels). The card keeps that height: the tabs and chips stay at the top and the lists scroll inside. Without it the card grows with Now's rows. |

The card editor in edit mode offers the same three options.

Channels come in the order a TV lists them: by their national antenna
number (Rai 1, Rai 2, Rai 3, Rete 4, Canale 5 and so on, with Tivù's
channels at theirs), then the channels only Sky carries, in Sky's order.

**Now** lists each channel's programme on air, with its progress and
what comes next; a category chip keeps the channels airing that category
now. The chips are the colours' legend: the lists show a programme's
category by its colour (and its name on hover). **Today** and **Tomorrow** list one channel's guide day,
opened at the programme on air. The section chips jump to morning,
afternoon, evening or night. A category chip lists that category across
all channels. In every view, tap a programme for its genre and synopsis.

While the followed player is on, each programme on air in Now has a
**Watch** button that switches the TV to its channel through
`guida_tv.watch`.

## Development

```sh
uv sync
uv run pytest            # integration tests, against Home Assistant's own pins
cd card
pnpm install
pnpm test
pnpm build               # writes dist/guida-tv-card.js; commit it
```

`scripts/ha_constraints.py` refreshes the pinned constraints from a Home
Assistant release when the test dependency is bumped.

## Licence

MIT, see [LICENSE](LICENSE).
