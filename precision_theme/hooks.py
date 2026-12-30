app_name = "precision_theme"
app_title = "Precision Theme"
app_publisher = "Precision"
app_description = "Precision desk themes for ERPNext: Corporate Blue, Charcoal Light and Charcoal Night"
app_email = "saravanan.ramaiah@precisionit.co.in"
app_license = "MIT"

# ERPNext Desk: forms, lists, reports, workspaces
#
# Both files are inert until a user picks a theme: every rule in the stylesheet
# is scoped to [data-theme^="precision-"], and the script only appends entries
# to the theme switcher's list.
app_include_css = ["/assets/precision_theme/css/precision_theme.css"]
app_include_js = ["/assets/precision_theme/js/precision_theme.js"]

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
