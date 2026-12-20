// Mark the page with the section of the super-website it belongs to,
// e.g. <body data-section="games"> for every page under games/,
// so that a section can have its own style.
// That style comes from the website of that section,
// e.g. docs/stylesheets/games.css in https://github.com/richelbilderbeek/games
//
// The site uses instant navigation, which loads pages without a browser refresh,
// so the section is set again each time Zensical reports a page load.

function set_section() {
  // The logo links to the start of the website, wherever it is hosted
  var logo = document.querySelector(".md-header__button.md-logo");
  var site_root = logo ? logo.href : new URL("/", location.href).href;
  var section = "";
  if (location.href.startsWith(site_root)) {
    section = location.href.slice(site_root.length).split(/[/?#]/)[0];
  }
  document.body.dataset.section = section;
}

document$.subscribe(set_section);
