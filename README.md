# Safari Field Guide

Offline animal checklist and sightings log for a northern Tanzania safari (Tarangire, Serengeti, Ngorongoro, Lake Manyara). 108 species with photo, Swahili name, how to recognise it and where to look.

Open https://tritacle.github.io/safari-field-guide/ on a phone and add it to the Home Screen. After the first load it works with no signal. Sightings stay on the phone and can be sent to others as a code.

## Build

```
python3 fetch2.py .     # texts and photos from Wikipedia
python3 credits.py .    # photo authors and licences
python3 build_app.py    # writes docs/
```

Texts and photos come from Wikipedia and Wikimedia Commons; authors and licences are listed in the app under More. The typeface is Atkinson Hyperlegible (SIL Open Font License).
