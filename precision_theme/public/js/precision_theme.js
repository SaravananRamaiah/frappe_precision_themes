// Adds this app's themes to the desk theme switcher (Ctrl/Cmd + Shift + G).
//
// frappe.ui.ThemeSwitcher has no registry to add to -- fetch_themes() returns
// a hard-coded array of three objects (frappe/public/js/frappe/ui/theme_switcher.js).
// So the method is wrapped rather than replaced: a future Frappe that ships a
// fourth stock theme still comes through, and a second theme app can wrap this
// in turn.
//
// `name` is the data-theme token and must stay a single word with no spaces.
// get_preview_html() builds the tile with an *unquoted* attribute:
//
//     <div data-theme=${theme.name} ...>
//
// so a space would terminate the attribute early and break the markup. The
// token also has to survive the server round trip: User.desk_theme is rendered
// into desk.html as `data-theme="{{ desk_theme.lower() }}"`, which is why each
// stored label lowercases to exactly its token. See precision_theme/theme.py.
//
// `label` is free text and is the only thing a user sees.

frappe.provide("precision_theme");

precision_theme.THEMES = [
	{
		name: "precision-blue",
		label: __("Corporate Blue"),
		info: __("Navy rail, blue accent, light desk"),
	},
	{
		name: "precision-charcoal-light",
		label: __("Charcoal Light"),
		info: __("Charcoal rail, orange accent, light desk"),
	},
	{
		name: "precision-charcoal-night",
		label: __("Charcoal Night"),
		info: __("Charcoal rail, orange accent, dark desk"),
	},
];

precision_theme.patch_theme_switcher = function () {
	const ThemeSwitcher = frappe.ui && frappe.ui.ThemeSwitcher;
	if (!ThemeSwitcher) return false;

	const proto = ThemeSwitcher.prototype;
	if (proto.__precision_theme_patched) return true;
	proto.__precision_theme_patched = true;

	const fetch_themes = proto.fetch_themes;

	proto.fetch_themes = function () {
		return fetch_themes.call(this).then((themes) => {
			precision_theme.THEMES.forEach((theme) => {
				if (themes.some((t) => t.name === theme.name)) return;

				// Sit ahead of "Automatic", which reads as the trailing option
				// because it is a mode rather than a palette.
				const automatic = themes.findIndex((t) => t.name === "automatic");
				const at = automatic === -1 ? themes.length : automatic;
				themes.splice(at, 0, Object.assign({}, theme));
			});

			// refresh() renders from this.themes, not from what we resolve.
			this.themes = themes;
			return themes;
		});
	};

	return true;
};

// app_include_js is evaluated after frappe's desk bundle, so the class is
// normally already there. The retry covers load orders where it is not, and
// gives up rather than spinning if the desk never boots.
(function () {
	let attempts = 0;

	(function attempt() {
		if (precision_theme.patch_theme_switcher()) return;
		if (++attempts > 40) {
			// eslint-disable-next-line no-console
			console.warn("[precision_theme] ThemeSwitcher never appeared; themes not registered");
			return;
		}
		setTimeout(attempt, 50);
	})();
})();
