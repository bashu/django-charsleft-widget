## MODIFIED Requirements

### Requirement: Declared static assets
The widget SHALL declare its CSS (media `screen`) and its JS as form media,
resolved through the configured static files storage when the media is
rendered. Both SHALL be the unminified files when Django's `DEBUG` setting is
true at the time the media is built, and the minified files otherwise.

#### Scenario: Default storage
- **WHEN** the widget's media is rendered with the default storage, `STATIC_URL` `/static/` and `DEBUG = False`
- **THEN** it links `/static/charsleft_widget/css/charsleft.min.css` with media `screen` and `/static/charsleft_widget/js/charsleft.min.js`

#### Scenario: Debug mode
- **WHEN** the widget's media is rendered with the default storage, `STATIC_URL` `/static/` and `DEBUG = True`
- **THEN** it links `/static/charsleft_widget/css/charsleft.css` with media `screen` and `/static/charsleft_widget/js/charsleft.js`

#### Scenario: Manifest storage after collectstatic
- **WHEN** the widget's media is rendered with `ManifestStaticFilesStorage` after `collectstatic` and `DEBUG = False`
- **THEN** both URLs point to the hashed file names
