import hashlib
import os

app_name = "precision_theme"
app_title = "Precision Theme"
app_publisher = "Precision"
app_description = "Precision desk themes for ERPNext: Corporate Blue, Charcoal Light and Charcoal Night"
app_email = "saravanan.ramaiah@precisionit.co.in"
app_license = "MIT"

def _asset(path: str) -> str:
	"""An /assets URL for one of this app's own public files, with a cache key on the end.

	`path` is relative to `precision_theme/public`, e.g. "css/precision_theme.css". The
	key is a digest of the file's contents, so it changes when -- and only when -- the
	file does, and a browser holding the old copy is made to fetch the new one.

	Without this the stylesheet is uncacheable in practice only in the sense that
	matters least: bench's nginx serves /assets with `Cache-Control: max-age=31536000`
	and the bare URL carries nothing to distinguish one build from the next, so a
	browser that has the file keeps it for a year. A theme fix then looks like it did
	not deploy -- the file on the server is right, the screen is wrong, and the only
	cure is a hard reload on every machine.

	Read once, at import. hooks.py is imported per worker process and these files are a
	few kilobytes, so the cost does not signify; `frappe.get_hooks` then caches the
	result, which is why a deploy needs `bench clear-cache` before the new URL is served.

	Falls back to the bare path if the file cannot be read, since a missing cache key is
	worth far less than a traceback out of hooks.py -- every request imports this.
	"""
	url = f"/assets/precision_theme/{path}"
	full = os.path.join(os.path.dirname(__file__), "public", *path.split("/"))
	try:
		with open(full, "rb") as f:
			digest = hashlib.blake2b(f.read(), digest_size=6).hexdigest()
	except OSError:
		return url

	return f"{url}?v={digest}"


# ERPNext Desk: forms, lists, reports, workspaces
#
# Both files are inert until a user picks a theme: every rule in the stylesheet
# is scoped to [data-theme^="precision-"], and the script only appends entries
# to the theme switcher's list.
#
# Both go through `_asset`, which stamps the file's own checksum onto the URL, the
# same way precision_checklist does. The script needs it as much as the stylesheet:
# it carries the switcher's theme list, so an unstamped edit there means a new theme
# never appears for anyone who has already loaded the page.
app_include_css = [_asset("css/precision_theme.css")]
app_include_js = [_asset("js/precision_theme.js")]

# No web_include_css. A selectable desk theme cannot reach the website, portal
# or login page: data-theme comes from User.desk_theme, and on those pages
# there is no signed-in user to have one. Styling them would have to be
# unconditional, and would then apply no matter which theme a user had picked.

# Installation
# ------------
# The labels have to be valid options on User.desk_theme or a choice is lost
# the next time anyone saves that User. See precision_theme/theme.py.
after_install = "precision_theme.theme.after_install"

# A migrate reloads the User doctype from its JSON; re-assert the options.
after_migrate = "precision_theme.theme.after_migrate"

# Put anyone on one of these themes back onto one that still has a stylesheet.
before_uninstall = "precision_theme.theme.before_uninstall"

# Overrides
# ---------
# frappe's switch_theme silently discards any theme outside its hard-coded
# ["Dark", "Light", "Automatic"], which would make the switcher appear to work
# while persisting nothing.
override_whitelisted_methods = {
	"frappe.core.doctype.user.user.switch_theme": "precision_theme.theme.switch_theme",
}
