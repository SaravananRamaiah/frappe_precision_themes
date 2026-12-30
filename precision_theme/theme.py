"""Registers this app's desk themes with Frappe.

Two things in Frappe stand between a custom theme and a working one, and
both are upstream rather than here.

1.  ``frappe.core.doctype.user.user.switch_theme`` carries a hard-coded
    allowlist::

        if theme in ["Dark", "Light", "Automatic"]:
            frappe.db.set_value("User", frappe.session.user, "desk_theme", theme)

    Anything else is dropped silently -- no error, no write. The switcher
    looks like it worked and the choice is gone on the next page load.

2.  ``User.desk_theme`` is a Select. ``frappe.db.set_value`` writes past
    Select validation, so the value lands either way, but the next time
    anyone opens and saves that User the control holds a value not in its
    own option list and the theme quietly resets. A Property Setter
    widens the list.

The stored label and the CSS token are tied together by
``frappe/www/desk.html``::

    <html data-theme-mode="{{ desk_theme.lower() }}" data-theme="{{ desk_theme.lower() }}">

so each label must lowercase to exactly the attribute the stylesheet
selects on. A label may not contain a space either: ``get_preview_html``
builds the switcher tile with an unquoted attribute,
``data-theme=${theme.name}``, which a space would terminate early.

The tokens are namespaced ``precision-*`` so the stylesheet can address
all three with one ``[data-theme^="precision-"]`` prefix selector rather
than repeating every rule three times. The friendly names shown in the
switcher live in public/js/precision_theme.js and are free text.
"""

import frappe

#: Stored ``User.desk_theme`` label -> ``data-theme`` token.
#: Each key must satisfy ``key.lower() == value``.
THEMES: dict[str, str] = {
	"Precision-Blue": "precision-blue",
	"Precision-Charcoal-Light": "precision-charcoal-light",
	"Precision-Charcoal-Night": "precision-charcoal-night",
}

#: Where users of a removed theme are sent.
DEFAULT_THEME = "Light"

_FIELD = "desk_theme"


@frappe.whitelist()
def switch_theme(theme: str) -> None:
	"""Persist the desk theme, this app's included.

	Registered against ``frappe.core.doctype.user.user.switch_theme`` through
	``override_whitelisted_methods``. That hook re-points *RPC dispatch* only;
	a direct Python call to the original still reaches the original, so the
	delegation at the end is not recursive.

	Matching is done against the live Select options rather than a fixed list,
	for two reasons:

	* The client sends ``toTitle(theme.name)``, and ``toTitle`` only uppercases
	  the first letter of each **space**-separated word -- "precision-blue"
	  arrives as "Precision-blue" and would never match a stored label exactly.
	* ``frappe.override_whitelisted_method`` returns ``overrides[-1]``. If a
	  second theme app is ever installed alongside this one, only ONE of these
	  functions is dispatched, so whichever wins has to accept the other's
	  themes too. Reading the options keeps the apps independent.
	"""
	from frappe.core.doctype.user.user import switch_theme as frappe_switch_theme

	wanted = (theme or "").strip().lower()

	for option in _current_options():
		if option.lower() == wanted:
			frappe.db.set_value("User", frappe.session.user, _FIELD, option)
			return

	frappe_switch_theme(theme)


def _base_options() -> list[str]:
	"""``desk_theme`` options as the User doctype itself declares them.

	Read from DocField, not from the live meta: the live meta already has any
	Property Setter folded in, so recomputing from it would make the list a
	fixpoint of whatever was written last. Starting from the doctype means a
	stock theme added by a future Frappe is picked up on the next migrate
	instead of being masked by a stale override.
	"""
	declared = frappe.db.get_value(
		"DocField", {"parent": "User", "fieldname": _FIELD}, "options"
	)

	if not declared:
		# Field renamed or removed upstream; fall back to what v16 ships.
		declared = "Light\nDark\nAutomatic"

	return [option for option in declared.split("\n") if option.strip()]


def _current_options() -> list[str]:
	"""The options actually in force, Property Setter included."""
	field = frappe.get_meta("User").get_field(_FIELD)
	if not field or not field.options:
		return _base_options()

	return [option for option in field.options.split("\n") if option.strip()]


def ensure_theme_options() -> None:
	"""Add this app's themes to ``User.desk_theme``. Idempotent."""
	from frappe.custom.doctype.property_setter.property_setter import make_property_setter

	existing = _current_options()

	# Start from the doctype so a new stock theme is picked up, then fold in
	# what is already live so another theme app's entries are preserved.
	options = _base_options()
	for option in existing:
		if option not in options:
			options.append(option)
	for label in THEMES:
		if label not in options:
			options.append(label)

	if options == existing:
		return

	make_property_setter(
		"User", _FIELD, "options", "\n".join(options), "Text",
		validate_fields_for_doctype=False,
	)
	frappe.clear_cache(doctype="User")


def remove_theme_options() -> None:
	"""Withdraw this app's themes and move anyone using one back to a real theme."""
	from frappe.custom.doctype.property_setter.property_setter import make_property_setter

	# Without this the desk would render data-theme="precision-blue" against a
	# stylesheet no longer served: every variable falls back to the :root
	# defaults, which mostly works and looks like a bug.
	for user in frappe.get_all("User", filters={_FIELD: ("in", list(THEMES))}, pluck="name"):
		frappe.db.set_value("User", user, _FIELD, DEFAULT_THEME, update_modified=False)

	base = _base_options()
	remaining = [option for option in _current_options() if option not in THEMES]

	if remaining == base:
		# Nothing custom left; take the override away rather than freeze the
		# stock list behind a Property Setter.
		frappe.db.delete(
			"Property Setter",
			{"doc_type": "User", "field_name": _FIELD, "property": "options"},
		)
	else:
		make_property_setter(
			"User", _FIELD, "options", "\n".join(remaining), "Text",
			validate_fields_for_doctype=False,
		)

	frappe.clear_cache(doctype="User")


def after_install() -> None:
	ensure_theme_options()


def after_migrate() -> None:
	# A migrate reloads the User doctype from its JSON; re-assert the options.
	ensure_theme_options()


def before_uninstall() -> None:
	remove_theme_options()
