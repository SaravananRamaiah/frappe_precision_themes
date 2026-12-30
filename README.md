# Precision Theme

Three selectable desk themes for ERPNext 16, in one app.

| Switch Theme entry | `data-theme`                 | Stored `User.desk_theme`   |
| ------------------ | ---------------------------- | -------------------------- |
| Corporate Blue     | `precision-blue`             | `Precision-Blue`           |
| Charcoal Light     | `precision-charcoal-light`   | `Precision-Charcoal-Light` |
| Charcoal Night     | `precision-charcoal-night`   | `Precision-Charcoal-Night` |

Nothing applies until a user picks one. Frappe Light and Timeless Night are
left exactly as they ship.

Replaces the earlier `corporate_blue` and `charcoal_orange` apps. Merging them
removed a real hazard: `frappe.override_whitelisted_method` returns
`overrides[-1]`, so two apps both overriding `switch_theme` meant only one was
ever dispatched. With one app there is one override and one Property Setter.

## Palettes

| Token               | Corporate Blue | Charcoal Light | Charcoal Night |
| ------------------- | -------------- | -------------- | -------------- |
| `--pt-primary`      | `#1769AA`      | `#E98220`      | `#F59A32`      |
| `--pt-bg`           | `#F4F7FB`      | `#F5F5F5`      | `#1F2022`      |
| `--pt-rail`         | `#123B67`      | `#292929`      | `#191A1C`      |
| `--pt-surface`      | `#FFFFFF`      | `#FFFFFF`      | `#2B2D30`      |
| `--pt-text`         | `#172B45`      | `#292929`      | `#F2F2F2`      |
| `--pt-border`       | `#DCE4ED`      | `#E2E2E2`      | `#414347`      |
| `--pt-hover`        | `#F0F6FC`      | `#FFF0DF`      | `#403225`      |

The sidebar rail is dark in all three. It is the brand surface, not a
light/dark surface, so it does not flip with the appearance.

### Contrast, and two derived tokens

Measured against WCAG 2.1:

| Pair                               | Ratio      |                           |
| ---------------------------------- | ---------- | ------------------------- |
| white on `#123B67` rail            | 11.8:1     |                           |
| white on `#292929` rail            | 14.5:1     |                           |
| white on `#191A1C` rail            | 17.4:1     |                           |
| white on `#1769AA`                 | 5.8:1      | blue buttons              |
| `#1769AA` on white                 | 5.8:1      | blue links                |
| **`#E98220` on white**             | **2.7:1**  | **fails AA, and fails 3:1 large-text** |
| **white on `#E98220`**             | **2.7:1**  | so orange buttons take dark ink |
| `#292929` on `#E98220`             | 5.3:1      | `--pt-primary-ink`        |
| `#B4600F` on white                 | 4.5:1      | `--pt-primary-text`       |
| `#F59A32` on `#1F2022`             | 7.4:1      | safe as text in Night     |
| `#3988D1` on white                 | 3.7:1      | borders and focus only    |

The orange cannot be a text colour in Charcoal Light, so that palette adds two
values the spec did not list: `--pt-primary-text` (`#B4600F`) for links and
figures, and `--pt-primary-ink` (`#292929`) for text sitting *on* an orange
fill. In Charcoal Night the orange clears 7.4:1 on the background, so
`--pt-primary-text` is just the orange itself.

Status pills are untouched in all three, the **orange** one included. Orange
means pending or warning in ERPNext; recolouring it to the brand accent would
make every warning look like a brand element and every brand element look like
a warning. The one exception is the blue pill under Corporate Blue, where blue
is the brand colour rather than a status.

## How the stylesheet is organised

1. One palette block per theme, defining a shared `--pt-*` vocabulary. This is
   the only place colours appear.
2. One mapping block translating `--pt-*` into Frappe's semantic tokens,
   written once for all three.
3. Component rules, also written once, keyed on the `[data-theme^="precision-"]`
   prefix the three tokens share.

That prefix is the reason the tokens are namespaced `precision-*`: it lets
every component rule be stated a single time instead of three. Adding a fourth
theme means adding one palette block and one entry in `theme.py` and the JS —
no new component rules.

Each block carries two selectors. `[data-theme="..."]` matches the preview tile
in the Switch Theme dialog, which is a plain `<div>` and not `:root`;
`:root[data-theme="..."]` is (0,2,0) and outranks the `:root` block in Frappe's
`css_variables.scss` outright, so the themes do not depend on load order.

## Why the tokens have no spaces

Frappe writes the token into the preview tile **unquoted** —
`<div data-theme=${theme.name}>` — so a space would end the attribute early and
break the markup. The stored label also has to lowercase to the token, because
`desk.html` renders it as `data-theme="{{ desk_theme.lower() }}"`. Hence
`Precision-Blue` → `precision-blue`. The friendly names in the switcher are
free text and live in `public/js/precision_theme.js`.

## Three things that differ from a Frappe 15 theme

v16 changed the desk shell, and stylesheets written for older versions silently
match nothing. Verified against the running DOM on list, form and workspace views:

| Written against         | Status in v16.32 | Use instead               |
| ----------------------- | ---------------- | ------------------------- |
| `.navbar`               | does not exist   | `.body-sidebar`           |
| `.standard-sidebar`     | does not exist   | `.body-sidebar`           |
| `.dashboard-widget-box` | does not exist   | `.widget`, `.frappe-card` |

There is no top navigation bar in v16. The desk chrome is a left rail,
`.body-sidebar`, 50px collapsed and 220px expanded.

Two notes on how the rail is themed, both of which matter if you edit it:

- Its background comes from `--surface-menu-bar`, which is **not** repainted.
  That token also backs the Settings dialog's left pane, whose labels are dark
  and live outside the rail. Repainting it would make that pane unreadable, so
  the element is restyled instead.
- Rail labels are painted from the `--ink-gray-*` ramp, some of it with
  `!important`. The theme re-points those tokens *inside* the rail rather than
  fighting the declarations, so nothing here needs an `!important` of its own.
  Panels that pop out of the rail are handed the tokens back — to variables,
  not fixed greys, so they follow whichever theme is active.

## Logos

| File                       | For                              |
| -------------------------- | -------------------------------- |
| `precision-logo.svg`       | light backgrounds                |
| `precision-logo-light.svg` | dark backgrounds — the rail      |

Served at `/assets/precision_theme/images/<file>`. Nothing wires them in
automatically; set one under **Website Settings → Brand HTML / App Logo** if
you want it used.

## Not covered: website, portal and login

A selectable desk theme cannot reach them. `data-theme` comes from
`User.desk_theme`, and on those pages there is no signed-in user to have one.
Styling them would have to be unconditional, and would then apply no matter
which theme a user had picked.

## Install

```bash
bench --site <site> install-app precision_theme
bench --site <site> clear-cache
```

`after_install` adds the three labels to `User.desk_theme`; `after_migrate`
re-asserts them, because a migrate reloads the User doctype from its JSON.
Uninstalling withdraws them and moves anyone still on one back to Light.

The Property Setter is merged rather than overwritten, and uninstalling removes
only this app's labels — so a second theme app on the same site survives.

## A caveat on caching

`app_include_css` points at a fixed path, and bench's nginx serves `/assets`
with `Cache-Control: max-age=31536000`. A browser that has fetched the
stylesheet once will not ask for it again, so an edit needs a hard reload to be
seen — this bit the app during development. The fix is to stamp a digest of the
file onto the URL from `hooks.py`, the way `precision_checklist._asset` does.
